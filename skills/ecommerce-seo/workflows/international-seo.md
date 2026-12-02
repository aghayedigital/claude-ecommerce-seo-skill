# Workflow: International and multilingual store SEO

## 1. Decide the structure

| Option | Example | When |
|---|---|---|
| ccTLD | `shop.de`, `shop.fr` | Strong local presence, separate operations per country, budget to build authority per domain |
| Subfolder | `shop.com/de/`, `shop.com/fr-ca/` | Default choice for most stores: shares domain authority, easiest to run (Shopify Markets, WPML, Polylang and most platforms support it) |
| Subdomain | `de.shop.com` | Only when technically required (separate platform per market) |
| Parameter (`?lang=de`) | — | Avoid |

Never decide language automatically by IP with a forced redirect: crawlers mostly come from one country and will only see one version. Suggest the right version with a banner instead.

## 2. Localize, don't just translate

- Keyword research per market: the same product is searched with different words (UK "trainers" vs US "sneakers"; Persian vs Dari terms; Gulf vs Levantine Arabic). Use the locale file and run `keyword-mapping.md` per market.
- Category tree may differ per market (sizes, seasons, regulations, best sellers).
- Prices in local currency, local shipping and returns, local payment methods, local trust signals.
- URL slugs in the local language (or transliterated, per locale file), consistent per market.

## 3. hreflang

Rules:
- Each page lists all its language/region alternates **and itself**.
- Every alternate links back (return links); missing return links make Google ignore the pair.
- Codes: language in ISO 639-1 (`de`, `fa`), optionally plus region in ISO 3166-1 alpha-2 (`de-AT`, `en-GB`). A region alone (`-GB`) is invalid. `en-UK` is invalid (use `en-GB`).
- `x-default` for the fallback / language selector page.
- hreflang URLs must be canonical, indexable, 200 URLs. Never point hreflang to a URL whose canonical points elsewhere.
- Use one method per site: HTML `<link>` tags, HTTP headers (for PDFs) or the XML sitemap. Sitemaps scale best for large stores.

Validate with `scripts/hreflang_check.py` on a crawler export or the sitemap.

Search engine support differs: Google and Yandex use hreflang; Bing relies more on the `content-language` meta/header and other signals; Baidu does not use hreflang. Check the locale file for the market.

## 4. Currency and pricing

- One URL per market, showing that market's currency. Do not change currency on the same URL by IP; crawlers will see only one.
- Structured data `priceCurrency` must match the page.
- Merchant Center feeds per country.

## 5. Verify

- GSC: filter performance by country; check that each market's version ranks in its country (wrong-version ranking = hreflang or localization problem).
- Spot-check search results with the market's location/language settings.
