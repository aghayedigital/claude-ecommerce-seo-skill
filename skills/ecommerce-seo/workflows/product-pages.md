# Workflow: Product pages

## Checks

| Area | What good looks like |
|---|---|
| URL | One canonical URL per product, independent of the category path. Variant URLs (color/size parameters) canonicalize to the main product unless a variant has its own distinct search demand |
| Title / H1 | Brand + product type + model + key attribute. Customers search model numbers; include them |
| Description | Unique copy. Manufacturer descriptions copied across many stores add little; at minimum add a unique summary, use cases, what is in the box, compatibility, sizing |
| Specifications | Structured table (HTML, not image) with units in the market's convention |
| Images | Original photos where possible, descriptive file names and alt text, the main image not lazy-loaded |
| Price & availability | Visible in HTML, matching structured data and Merchant Center feed exactly |
| Reviews | Real customer reviews rendered in HTML |
| Internal links | Breadcrumb to the category, links to related/compatible products and the relevant buying guide |
| Shipping & returns | Clear on-page, matching the structured data or Merchant Center settings |

## Structured data

Use `templates/schema/product.json`. Rules:
- `Product` with `name`, `image`, `description`, `sku`, a global identifier when available (`gtin`, `mpn`), `brand`, and `offers` (`price`, `priceCurrency`, `availability`, `url`).
- For merchant listing experiences, add `shippingDetails` and `hasMerchantReturnPolicy`, or configure shipping and return policies at the organization level / in Merchant Center. Values must match what the page shows.
- `aggregateRating` and `review` only for genuine reviews displayed on the page.
- Variants: use `ProductGroup` with `hasVariant` and `variesBy` when the platform supports it; otherwise one `Product` per variant URL.
- Validate with the Rich Results Test and watch the Search Console "Merchant listings" and "Product snippets" reports.

## Stock status decisions

| Situation | Action |
|---|---|
| Temporarily out of stock | Keep the page live (200), show expected date or "notify me", set `availability` to `OutOfStock` or `BackOrder`, link to alternatives |
| Permanently discontinued, with a direct successor | 301 to the successor product |
| Permanently discontinued, no successor, page has links/traffic | Keep as an informational page with alternatives, or 301 to the closest category |
| Discontinued, no links, no traffic | 404 or 410 and remove from the sitemap |

Never redirect every discontinued product to the home page; Google tends to treat that as a soft 404.

## Duplicate products

- Same product sold in several categories: one URL, canonical to itself, linked from all categories.
- Near-identical products (same item, different pack size): consider one product with variants.
- Products imported with identical descriptions: prioritize unique copy for the best sellers first; do not mass-noindex products that sell.
