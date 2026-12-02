# Workflow: Store SEO audit

Goal: a prioritized list of problems with evidence, actions, owners and verification steps. Not a generic checklist dump: report only what you checked and what you found.

## 0. Scope

- Count indexable URL types: categories, subcategories, products, brands, tags/attributes, filter URLs, blog, static pages. Use the sitemap, a crawl export, or the platform's admin.
- Identify the money pages: top categories and products by revenue (ask) or by clicks (Search Console).
- Read the platform file in `platforms/` and the locale file in `locales/`.

## 1. Crawling and indexing

| Check | How | Problem signals |
|---|---|---|
| robots.txt | Fetch `/robots.txt` | Blocks CSS/JS, blocks categories, no sitemap line, crawl traps allowed (cart, checkout, add-to-cart, sort, session params) |
| XML sitemaps | Fetch sitemap index | Non-canonical, redirected, 404 or noindex URLs inside; categories or products missing; filter URLs listed |
| Index coverage | Search Console > Pages | "Crawled – currently not indexed" or "Discovered – not indexed" on categories/products; spikes in "Duplicate without user-selected canonical" |
| Canonicals | Crawl export or page source | Categories canonicalized to page 1 from page 2+; products canonical to a category path variant; canonical pointing to redirected/noindex URLs |
| Status codes | Crawl export | Internal links to 3xx/4xx; redirect chains; soft 404 on empty categories |
| Rendering | Compare raw HTML vs rendered | Product grid, prices or links only present after JavaScript and not in rendered HTML that Google sees |

## 2. Site architecture

- Click depth: every selling category ≤ 3 clicks from the home page; products ≤ 4.
- Category hierarchy matches how customers search (by type, use, brand, audience), not how the warehouse is organized.
- URL structure: readable, stable, one URL per product (no duplicate paths through multiple categories).
- Orphans: categories or products with no internal links (sitemap/crawl comparison).
- Thin or empty categories: 0–2 products, or duplicate of another category. Decide: merge, enrich, or noindex (see `category-pages.md`).

## 3. Faceted navigation and pagination

Read `faceted-navigation.md`. Report: number of crawlable parameter URLs vs real pages (from the crawl or GSC crawl stats), which filter combinations deserve their own indexable landing page.

## 4. Page templates

Check one representative URL per template (home, category, subcategory, product, brand, blog post):
- Title and H1 pattern, meta description pattern, uniqueness across the template.
- Unique copy on categories (see `category-pages.md`), unique descriptions on products (see `product-pages.md`).
- Structured data validity (Rich Results Test / Schema validator) — use `templates/schema/`.
- Breadcrumbs visible and marked up.

## 5. Performance (Core Web Vitals)

Use field data first (Search Console Core Web Vitals report, CrUX / PageSpeed Insights field section), lab data second. Current "good" thresholds at the 75th percentile: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1. Category pages are usually the worst template (large grids, filter scripts, lazy-loading mistakes on the LCP image). Group findings by template, not by URL.

## 6. Content and E-E-A-T signals for stores

- About, contact, shipping, returns, warranty and payment pages exist, are linked sitewide and match the structured data.
- Reviews: real, on-page, attributed. Never recommend fake or incentivized reviews.
- Brand/manufacturer information, original product photos, specifications.

## 7. Search Console performance

Run `workflows/search-console.md`. Bring the top opportunities into the audit.

## 8. Output

Use `templates/report.md`. Order by priority:
- **P1** — blocks revenue pages from being crawled, indexed or ranked (robots/noindex/canonical errors on categories or products, broken migrations, mass soft 404s).
- **P2** — clear ranking upside on pages with demand (striking-distance categories, cannibalization, missing category copy, thin product templates, CWV failures on money templates).
- **P3** — hygiene and long-term (orphan blog posts, minor schema warnings, image alt text).

Each row: issue, evidence (URL + number + source), action, owner, effort (S/M/L), verification step.
