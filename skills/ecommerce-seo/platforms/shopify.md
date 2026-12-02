# Platform: Shopify

## Access

Read through a Shopify connector/app if available; otherwise ask for a crawl export, the theme name/version, installed SEO and filter apps, and Markets settings.

## URL patterns (fixed by Shopify)

| Type | Pattern | Notes |
|---|---|---|
| Collection | `/collections/<handle>` | Category equivalent |
| Product | `/products/<handle>` | Canonical URL |
| Product in collection | `/collections/<handle>/products/<handle>` | Duplicate path; canonical points to `/products/`, but many themes still link to this path — change the theme's product-card links to `{{ product.url }}` without `within: collection` |
| Tag filter | `/collections/<handle>/<tag>` | Thin duplicates; block or noindex unless curated |
| Storefront filters | `?filter.p.*`, `?filter.v.*` | Search & Discovery filters; block in robots.txt |
| Sorting | `?sort_by=` | Block |
| Pages, blogs | `/pages/`, `/blogs/<blog>/` | |
| Markets (international) | `/<locale>/…` subfolders or separate domains | hreflang added automatically when Markets are set up correctly; verify |

URL prefixes cannot be removed. Changing a handle needs a URL redirect (Shopify can create it automatically when editing the handle — verify the checkbox).

## Common problems

- Edit `robots.txt.liquid` to add rules; Shopify's defaults already block cart, checkout, some sort/filter patterns — check current defaults before duplicating.
- Collection descriptions render above the grid in many themes; add a metafield for below-grid copy and output it in the collection template.
- Duplicate content from the same product in many collections: fixed by linking to `/products/` URLs.
- Apps injecting scripts on every page hurt INP and LCP; audit app scripts on collection templates.
- Structured data: themes output Product JSON-LD; review apps may add a second. Keep one complete `Product` (with `offers`, ratings only if real).
- Paginated collections use `?page=2`; ensure real `<a>` links, not infinite scroll only.
- Out-of-stock products: Shopify keeps the URL; follow `product-pages.md`.
