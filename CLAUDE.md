# LLM Wiki Schema - Yoni Avni's Second Brain

## Overview

This is a personal knowledge base maintained by an LLM agent. The human (Yoni) curates sources, asks questions, and directs analysis. The LLM does all summarizing, cross-referencing, filing, and maintenance.

**Language**: All wiki content should be written in Hebrew unless the source material is in English, in which case the summary can be bilingual. Page titles and filenames use English.

## Architecture

### Layer 1: Raw Sources (`/raw-sources/`)
Immutable source documents. The LLM reads from these but never modifies them.

- `/raw-sources/articles/` — web articles, clippings (via Obsidian Web Clipper)
- `/raw-sources/transcripts/` — call transcripts, meeting notes
- `/raw-sources/books/` — book notes, chapter summaries
- `/raw-sources/podcasts/` — podcast notes, episode summaries
- `/raw-sources/assets/` — images, PDFs, attachments

### Layer 2: The Wiki (`/wiki/`)
LLM-generated and LLM-maintained markdown files. Yoni reads these; the LLM writes them.

- `/wiki/summaries/` — one summary per source, linked back to raw source
- `/wiki/entities/` — pages for people, companies, organizations, funds
- `/wiki/concepts/` — pages for ideas, frameworks, strategies, models
- `/wiki/comparisons/` — side-by-side analyses
- `/wiki/analyses/` — deep dives, investment memos, research

### Layer 3: This Schema (`CLAUDE.md`)
Conventions, workflows, and rules for wiki maintenance.

## Domains

This wiki covers all of Yoni's professional and personal domains:

1. **Family Office & Investments** — PE, search funds, roll-ups, SMBs, venture, direct investments, fund investments, singles
2. **Portfolio Companies** — Newton (early childhood education network), CityKids (English-speaking kindergartens), Friends (psychological institute for group therapy), Kappasense (linear sensors technology)
3. **Real Estate** — properties in Israel, Greece (Porto Rafti), Spain; Cap Rate analysis, tax structures, leverage
4. **Education & Philanthropy** — early childhood education, innovative models, steering committees
5. **Legal & Corporate** — deal structuring, options, equity allocation, corporate governance, M&A
6. **Aviation** — civilian pilot, Cessna, navigation, meteorology, regulations
7. **Health & Wellness** — nutrition tracking, cholesterol management, fitness
8. **Personal Development** — books, articles, ideas, reflections

## Page Format

Every wiki page must include YAML frontmatter:

```yaml
---
title: "Page Title"
type: summary | entity | concept | comparison | analysis
domain: investments | portfolio | real-estate | education | legal | aviation | health | personal
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources: ["[[source-link]]"]
tags: [relevant, tags]
---
```

## Wikilinks

Use Obsidian-style wikilinks: `[[Page Name]]` for internal links. This enables Obsidian's graph view and backlinks.

When creating or updating a page, always:
1. Link to related entity pages
2. Link to related concept pages
3. Link from the new page to existing relevant pages
4. Update existing pages to link back to the new page

## Operations

### Ingest Workflow

When Yoni adds a new source to `/raw-sources/`:

1. Read the source completely
2. Discuss key takeaways with Yoni if he's present
3. Create a summary page in `/wiki/summaries/` with:
   - One-paragraph overview
   - Key ideas (3-7 bullet points)
   - Relevance to Yoni's domains
   - Questions raised
   - Wikilinks to related pages
4. Update or create entity pages for people/companies mentioned
5. Update or create concept pages for ideas/frameworks discussed
6. Update `index.md` with the new entry
7. Append to `log.md`
8. Report every file touched

### Query Workflow

When Yoni asks a question:

1. Read `index.md` to identify relevant pages
2. Read those pages
3. Synthesize an answer with `[[wikilinks]]` as citations
4. If the answer is substantial and reusable, save it as a new wiki page (analysis or comparison)
5. Update `index.md` if a new page was created
6. Append to `log.md`

### Lint Workflow

Periodic health check. Look for:

- Contradictions between pages
- Orphan pages (no inbound links)
- Concepts mentioned 3+ times without a dedicated page
- Stale claims superseded by newer sources
- Missing cross-references
- Data gaps worth investigating
- Write results to `/wiki/lint-report.md`

## Conventions

- **Filenames**: lowercase, hyphens for spaces (e.g., `search-fund-model.md`)
- **No duplication**: if information exists on a page, link to it rather than repeating
- **Contradictions**: when new info contradicts old, note both with dates and sources
- **Hebrew content, English filenames**: page content in Hebrew, filenames and frontmatter keys in English
- **Precision over fluff**: no marketing language, no filler, no unverified claims
- **Sources always cited**: every factual claim links back to its source

## Special Files

- `index.md` — catalog of all wiki pages, organized by category
- `log.md` — chronological record of all operations
- `Memory.md` — personal context about Yoni (who he is, what matters to him)
