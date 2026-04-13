---
title: "Wiki Dashboard"
type: dashboard
updated: 2026-04-12
---

# Dashboard — המוח השני

## חברות פורטפוליו

```dataview
TABLE domain AS "תחום", updated AS "עדכון אחרון", length(sources) AS "מקורות"
FROM "wiki/entities"
WHERE type = "entity" AND domain = "portfolio"
SORT updated DESC
```

## מושגים — לפי תחום

```dataview
TABLE domain AS "תחום", updated AS "עדכון אחרון", length(tags) AS "תגיות"
FROM "wiki/concepts"
WHERE type = "concept"
SORT domain ASC
```

## סיכומים אחרונים

```dataview
TABLE created AS "תאריך", domain AS "תחום"
FROM "wiki/summaries"
WHERE type = "summary"
SORT created DESC
LIMIT 10
```

## ניתוחים

```dataview
TABLE domain AS "תחום", updated AS "עדכון אחרון", status AS "סטטוס"
FROM "wiki/analyses"
WHERE type = "analysis"
SORT updated DESC
```

## סטטיסטיקות

```dataview
LIST length(rows) AS "כמות"
FROM "wiki"
GROUP BY type
```

## עודכנו לאחרונה

```dataview
TABLE type AS "סוג", domain AS "תחום"
FROM "wiki"
SORT updated DESC
LIMIT 10
```

## שאלות פתוחות

```dataview
LIST
FROM "wiki"
WHERE contains(file.content, "שאלות פתוחות")
SORT updated DESC
```
