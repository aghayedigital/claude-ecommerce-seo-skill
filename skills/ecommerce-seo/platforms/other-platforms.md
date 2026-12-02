# Other platforms

Always confirm the version and installed extensions before giving platform-specific steps; when unsure, give the principle and ask the user to confirm the setting name in their admin.

## Magento / Adobe Commerce
- Settings: Stores > Configuration > Catalog > Search Engine Optimization: "Use categories path for product URLs" = No; "Use canonical link meta tag" = Yes for categories and products.
- Layered navigation parameters and `?product_list_order=`, `?product_list_limit=`, `?product_list_mode=` → block.
- Multi-store views per language/country: hreflang is not native in all versions; use an extension or sitemap hreflang.
- Full-page cache and Varnish affect what crawlers see; verify rendered HTML.

## BigCommerce
- Category and product URL templates are configurable under Settings > SEO; changing them needs redirects (BigCommerce can create them).
- Faceted search parameters and `?sort=` → block.
- Multi-storefront / multi-currency: one URL per market for SEO; verify hreflang setup.

## PrestaShop
- Friendly URLs must be on; product URLs can include category paths — choose one canonical form.
- Layered navigation module creates filter URLs (`?q=`); block or noindex.
- Multi-language via `/<iso>/` subfolders; check hreflang output of the theme/module.

## Wix and Squarespace
- Limited control of URL structure and robots.txt; focus on titles, copy, structured data, internal links and site speed.
- Check that product/category pages are server-rendered and that variants do not create duplicates.

## OpenCart
- Enable SEO URLs; avoid `index.php?route=product/product&product_id=` URLs being linked.
- Filter and sort parameters → block.

## Salla and Zid (Middle East / Gulf)
- Hosted platforms with limited technical control; focus on Arabic keyword research by market dialect, category copy, product descriptions, titles and structured data where editable.
- Verify how the platform handles Arabic slugs and duplicate URLs before recommending changes.

## Custom / headless (Next.js, Hydrogen, Nuxt, etc.)
- Server-side render or statically generate category and product pages; products and links must exist in the initial HTML.
- Generate canonical, hreflang, robots meta and JSON-LD on the server.
- Make filters client-side state or fragments unless a filter page is a deliberate landing page.
- Return real 404/410 status codes, not a 200 "not found" page.
