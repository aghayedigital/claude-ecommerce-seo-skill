# Workflow: Search Console analysis

## Getting the data

In order of preference:
1. A Search Console API connector or MCP tool, if connected: pull query+page data for the last 3 months (and the previous 3 months for comparison).
2. A browser tool signed in to Search Console: export from Performance > Search results.
3. The user's CSV export (Performance > Export > CSV). Queries.csv and Pages.csv come separately; cannibalization needs query **and** page per row, which only the API, Looker Studio or a connector provides.

State the date range, search type (web), and filters on every finding. GSC anonymizes rare queries, so query totals are lower than page totals; say so if comparing them.

## Run the analysis

```bash
python3 scripts/gsc_opportunities.py Queries.csv --mode striking
python3 scripts/gsc_opportunities.py Pages.csv   --mode low-ctr
python3 scripts/gsc_opportunities.py query_page.csv --mode cannibalization
python3 scripts/gsc_opportunities.py export.csv --mode all --out report.md
```

The script detects localized column headers; if detection fails, pass `--cols query=...,page=...,clicks=...,impressions=...,ctr=...,position=...`.

## What to look for

| Opportunity | Definition (state it in the report) | Typical action |
|---|---|---|
| Striking distance | Average position 4–20 with impressions above the threshold | Improve the page for the query: title/H1, copy depth, internal links with the query as anchor |
| Low CTR | CTR below the site's own median CTR for that position bucket, with enough impressions | Rewrite title and meta description; check for rich result eligibility (product snippets, breadcrumbs) |
| Cannibalization | One query, ≥ 2 pages each with a meaningful share of impressions | See `keyword-mapping.md` |
| Decline | Clicks down vs previous period / last year beyond seasonal norm | Check indexing, recent changes, competitors, SERP features; separate impressions loss (ranking/demand) from CTR loss (SERP change/snippet) |
| Brand vs non-brand | Split queries containing the brand name | Report non-brand growth separately; it is the SEO-driven part |

Expected CTR comes from the site's own data (median CTR per position bucket), not an industry curve. Industry CTR curves differ by market, device and SERP layout.

## Report every number with its formula

Example: "Potential extra clicks = impressions × (median CTR of position bucket 1–3 − current CTR) = 12,400 × (0.081 − 0.012) ≈ 856 / 3 months. Assumes the page reaches positions 1–3 and demand stays the same."
