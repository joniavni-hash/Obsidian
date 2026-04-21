#!/usr/bin/env python3
"""
Scraper for the Israel Land Authority (רשות מקרקעי ישראל) tenders site:
  https://apps.land.gov.il/MichrazimSite/#/homePage

The site is an Angular SPA that talks to a REST API on the same host. This
script runs in two phases:

  1. Discovery: pull the SPA shell + the JS bundles it references and
     extract every "api/..." path it calls.
  2. Fetch:     hit each discovered endpoint with a few reasonable default
     payloads and dump the raw JSON into raw-sources/michrazim/.

The site blocks non-browser user agents via a CDN, so every request is sent
with a realistic Chrome UA plus a Referer. Requests are throttled (1 req/sec)
to be polite — this is public data but the server is single-tenant.

Usage:
    python3 scripts/scrape_land_gov_il.py                # discover + fetch
    python3 scripts/scrape_land_gov_il.py --discover     # discovery only
    python3 scripts/scrape_land_gov_il.py --endpoint PATH --payload '{}'

Requires Python 3.9+. stdlib only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Iterable

BASE = "https://apps.land.gov.il/MichrazimSite"
SHELL_URL = f"{BASE}/"
API_BASE = f"{BASE}/api"

UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)
DEFAULT_HEADERS = {
    "User-Agent": UA,
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "he-IL,he;q=0.9,en;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Referer": f"{BASE}/",
    "Origin": "https://apps.land.gov.il",
}

OUT_DIR = Path(__file__).resolve().parent.parent / "raw-sources" / "michrazim"
THROTTLE_SECONDS = 1.0


def _request(url: str, method: str = "GET", body: bytes | None = None,
             headers: dict[str, str] | None = None, timeout: int = 30) -> tuple[int, bytes, dict[str, str]]:
    hdrs = dict(DEFAULT_HEADERS)
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=body, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
            return resp.status, raw, dict(resp.headers)
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            if e.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
        except Exception:
            pass
        return e.code, raw, dict(e.headers or {})


def fetch_text(url: str) -> str:
    status, body, _ = _request(url)
    if status >= 400:
        raise RuntimeError(f"{url} -> HTTP {status}")
    return body.decode("utf-8", errors="replace")


def discover_endpoints() -> dict[str, Any]:
    """Pull index.html + every referenced JS chunk and extract api/* paths."""
    shell = fetch_text(SHELL_URL)
    time.sleep(THROTTLE_SECONDS)

    script_srcs = re.findall(r'<script[^>]+src="([^"]+)"', shell, re.IGNORECASE)
    link_hrefs = re.findall(r'<link[^>]+href="([^"]+\.js)"', shell, re.IGNORECASE)
    candidates = [s for s in script_srcs + link_hrefs if s]

    # Normalize to absolute URLs under BASE/
    js_urls: list[str] = []
    for s in candidates:
        if s.startswith("http"):
            js_urls.append(s)
        elif s.startswith("/"):
            js_urls.append("https://apps.land.gov.il" + s)
        else:
            js_urls.append(f"{BASE}/{s.lstrip('./')}")

    # De-dupe, preserve order
    seen: set[str] = set()
    js_urls = [u for u in js_urls if not (u in seen or seen.add(u))]

    endpoint_re = re.compile(r'["\'](api/[A-Za-z0-9_\-/{}:.]+)["\']')
    found: dict[str, list[str]] = {}
    for u in js_urls:
        try:
            body = fetch_text(u)
        except Exception as e:
            print(f"  [warn] {u}: {e}", file=sys.stderr)
            continue
        time.sleep(THROTTLE_SECONDS)
        for m in endpoint_re.findall(body):
            found.setdefault(m, []).append(u)

    return {
        "shell_url": SHELL_URL,
        "js_bundles": js_urls,
        "endpoints": sorted(found.keys()),
        "endpoint_sources": found,
    }


def safe_name(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_") or "root"


def save(name: str, payload: bytes | str, suffix: str = ".json") -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{name}{suffix}"
    if isinstance(payload, str):
        path.write_text(payload, encoding="utf-8")
    else:
        path.write_bytes(payload)
    return path


def try_endpoint(path: str, method: str = "GET",
                 payload: dict[str, Any] | None = None) -> dict[str, Any]:
    url = f"{API_BASE}/{path.lstrip('/')}"
    body = None
    headers: dict[str, str] = {}
    if payload is not None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
        if method == "GET":
            method = "POST"
    status, raw, resp_headers = _request(url, method=method, body=body, headers=headers)
    time.sleep(THROTTLE_SECONDS)

    result: dict[str, Any] = {
        "url": url,
        "method": method,
        "status": status,
        "bytes": len(raw),
        "content_type": resp_headers.get("Content-Type", ""),
    }
    # Try JSON decode for the log; always save the raw bytes.
    try:
        result["json"] = json.loads(raw.decode("utf-8"))
    except Exception:
        result["text_preview"] = raw[:500].decode("utf-8", errors="replace")
    return result


# Guesses for the two most common entry points on Angular SPAs.
# These are best-effort starting points; discovery will override them.
GUESS_ENDPOINTS: list[tuple[str, str, dict[str, Any] | None]] = [
    # (path, method, payload)
    ("Michraz/SearchMichrazim", "POST", {
        "michrazID": "",
        "statusMichraz": 0,
        "yeshuv": "",
        "sort": {"field": "publishDate", "direction": "desc"},
        "pageSize": 50,
        "page": 1,
    }),
    ("Michraz/GetActive", "GET", None),
    ("Michraz/GetAll", "GET", None),
    ("Michraz/GetMichrazim", "GET", None),
    ("General/GetYeshuvim", "GET", None),
    ("General/GetCodeTables", "GET", None),
]


def run_fetch(endpoints: Iterable[tuple[str, str, dict[str, Any] | None]]) -> None:
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    log: list[dict[str, Any]] = []
    for path, method, payload in endpoints:
        print(f"-> {method} {path}")
        try:
            meta = try_endpoint(path, method=method, payload=payload)
        except Exception as e:
            print(f"   error: {e}")
            log.append({"path": path, "method": method, "error": str(e)})
            continue
        name = f"{ts}_{safe_name(path)}_{method}"
        if "json" in meta:
            save(name, json.dumps(meta["json"], ensure_ascii=False, indent=2))
        elif "text_preview" in meta:
            save(name, meta.get("text_preview", ""), suffix=".txt")
        log.append({"path": path, "method": method,
                    "status": meta["status"], "bytes": meta["bytes"],
                    "content_type": meta["content_type"]})
        print(f"   http {meta['status']} {meta['bytes']}B -> {name}")
    save(f"{ts}_run_log", json.dumps(log, ensure_ascii=False, indent=2))


def main() -> int:
    p = argparse.ArgumentParser(description="Scrape apps.land.gov.il/MichrazimSite")
    p.add_argument("--discover", action="store_true", help="Discovery only; no fetch")
    p.add_argument("--endpoint", help="Call a single API path under /MichrazimSite/api/")
    p.add_argument("--method", default="GET", choices=["GET", "POST"])
    p.add_argument("--payload", help="JSON payload for the endpoint")
    args = p.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.endpoint:
        payload = json.loads(args.payload) if args.payload else None
        run_fetch([(args.endpoint, args.method, payload)])
        return 0

    print("== discovery ==")
    try:
        disco = discover_endpoints()
    except Exception as e:
        print(f"discovery failed: {e}", file=sys.stderr)
        disco = {"error": str(e)}
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    save(f"{ts}_discovery", json.dumps(disco, ensure_ascii=False, indent=2))
    discovered = disco.get("endpoints", []) if isinstance(disco, dict) else []
    print(f"   discovered {len(discovered)} api paths")
    for e in discovered:
        print(f"   - {e}")

    if args.discover:
        return 0

    print("== fetch ==")
    # Combine discovery results with guesses; de-dupe by path.
    plan: list[tuple[str, str, dict[str, Any] | None]] = []
    seen_paths: set[str] = set()
    for ep in discovered:
        path = ep[len("api/"):] if ep.startswith("api/") else ep
        if path in seen_paths:
            continue
        seen_paths.add(path)
        plan.append((path, "GET", None))
    for path, method, payload in GUESS_ENDPOINTS:
        if path in seen_paths:
            continue
        seen_paths.add(path)
        plan.append((path, method, payload))

    run_fetch(plan)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
