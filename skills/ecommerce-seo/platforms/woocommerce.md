# Platform: WooCommerce (WordPress)

## Access

- Read the site through a WordPress connector if one is available (for example the WPVibe plugin, the WordPress REST API, or WP-CLI). Otherwise ask for a crawl export and the SEO plugin settings screenshots/export.
- Note versions of WordPress, WooCommerce, the theme (WoodMart, Flatsome, Astra, Storefront, etc.) and the SEO plugin (Yoast SEO + Yoast WooCommerce SEO, Rank Math, SEOPress, AIOSEO). Check before recommending any code: hooks and settings differ by version.

## URL patterns

| Type | Default | Notes |
|---|---|---|
| Category | `/product-category/<slug>/` | Base can be changed in Settings > Permalinks; removing it needs a plugin/SEO-plugin option and a full redirect plan |
| Product | `/product/<slug>/` | Option "Shop base with category" creates multiple paths per product; prefer the plain product base |
| Tag | `/product-tag/<slug>/` | Often thin duplicates of categories; noindex unless curated |
| Attribute archives | `/<attribute>/<term>/` when "Enable archives" is on | Usually thin; enable only for attributes with demand and unique content |
| Shop page | `/shop/` | Often duplicates the home page; decide which one targets the generic query |
| Pagination | `/page/2/` | Self-canonical per page |

## Common problems

- `?add-to-cart=` links crawled from product grids → `Disallow: /*add-to-cart=*` in robots.txt.
- Sorting `?orderby=` and layered navigation `?filter_<attr>=`, `?min_price=`, `?query_type_*=` → block in robots.txt (see `faceted-navigation.md`); filter plugins (WOOF, YITH, FiboFilters, JetSmartFilters) add their own parameters — list them from the crawl.
- Cart, checkout, my-account in sitemaps or indexed → exclude; SEO plugins usually noindex them, verify.
- Product category descriptions shown above the grid by default; long copy pushes products down. Move the main copy below the grid with a theme option, a second description field (many themes and SEO plugins provide one), or a hook such as `woocommerce_after_shop_loop`.
- Duplicate product schema: theme + SEO plugin + WooCommerce each output JSON-LD. Keep one source; validate.
- Out-of-stock: "Hide out of stock items from the catalog" removes products from categories but keeps the product URL; make sure they are still linked or handled per `product-pages.md`.
- Variable products: variation URLs (`?attribute_pa_color=`) should canonicalize to the parent.
- Performance: heavy page builders on category templates, unoptimized product images, cart fragments AJAX on every page (disable where not needed).

## Code changes

Prefer a small site-specific plugin or child-theme `functions.php` over adding plugins. Always give complete, copy-ready code, say where it goes, list dependencies, and warn about conflicts with the active SEO plugin or theme. Test on staging first.
