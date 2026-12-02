# Workflow: Faceted navigation, sorting, parameters and pagination

Filters and sorting can generate millions of URLs from a few thousand products. The goal: crawlers spend their time on pages that should rank; filter combinations with real demand become proper landing pages; everything else stays out of the crawl.

## 1. Inventory

From a crawl or the GSC Crawl stats / Pages reports, list every parameter and path pattern: filters (`?color=`, `?filter_*`, `/tag/`), sorting (`?orderby=`, `?sort_by=`), view (`?view=grid`, `?per_page=`), session/tracking (`?sessionid=`, `utm_*`), cart actions (`?add-to-cart=`), internal search (`?s=`, `/search`), pagination (`/page/2/`, `?page=2`, `?p=2`).

For each pattern: number of URLs found, number indexed, clicks in GSC.

## 2. Decide per pattern

| Pattern | Typical decision |
|---|---|
| Single filter with real search demand (brand, type, color for fashion, size for some categories) | Build a static landing page with a clean URL, unique title/H1/copy, self-canonical, in the sitemap, linked from the category |
| Other single filters and multi-filter combinations | Not crawlable: block in robots.txt or keep in URL fragments / non-link UI; do not rely on canonical alone |
| Sorting, view mode, items-per-page | Block in robots.txt; canonical to the unsorted URL as a backup |
| Internal search results | Block in robots.txt (and `noindex` if already indexed — remove the robots block until they drop out, then re-add) |
| Cart, checkout, account, add-to-cart actions | Block in robots.txt |
| Tracking parameters | Canonical to the clean URL; do not link internally with tracking parameters |

Notes:
- `noindex` removes a page from the index but Google still crawls it, so it does not save crawl budget. robots.txt saves crawling but a blocked URL can still be indexed (without content) if linked externally.
- Canonical is a hint, not a directive; combinations that differ a lot from the canonical target may be ignored.
- Order of operations when cleaning an index full of filter URLs: first `noindex` and wait until they drop out, then block in robots.txt. Blocking first hides the `noindex` from Google.

## 3. Pagination

- Each paginated page (`page/2`, `?page=2`) returns 200, is self-canonical (not canonical to page 1), and links to the next and previous pages with real `<a href>` links.
- `rel="prev/next"` is not used by Google for indexing; it is harmless to keep (other engines may read it).
- Do not `noindex` page 2+ by default; products only linked from deep pages would lose their discovery path.
- "Load more" and infinite scroll must also expose paginated URLs with real links.
- Avoid a "view all" page if it is slow; if used, it can be the canonical target only if it loads fast.
- Page 2+: no duplicate category copy; title gets "– Page N".

## 4. Verify

- Re-crawl after changes: parameter URL count should fall; real pages stay reachable.
- GSC Crawl stats: share of crawl requests to parameter URLs over the following weeks.
- GSC Pages: the "Duplicate…" and "Crawled – not indexed" buckets for parameter URLs shrink.
