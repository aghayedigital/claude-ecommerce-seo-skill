# Changelog

## 0.9.0 — 2026-12-02

Renamed and rebuilt as **Ecommerce SEO Pilot**: a store SEO assistant that works on any platform and in any language.

### Breaking
- Plugin renamed `amoo-ehsan-seo` → `ecommerce-seo-pilot`; marketplace `aghayedigital-seo` → `aghayedigital`; skill folder `amoo-ehsan-seo` → `ecommerce-seo`. Reinstall with:
  `/plugin marketplace add aghayedigital/claude-ecommerce-seo-skill` then `/plugin install ecommerce-seo-pilot@aghayedigital`.

### Added
- Skill entry point with ground rules, engagement onboarding and a module router (instructions in English; answers in the user's language and site copy in the market language).
- Workflows: site audit, category pages (5-point category check), product pages, keyword mapping and cannibalization, faceted navigation and pagination, international SEO and hreflang, Search Console analysis, internal linking (automatic keyword linking design rules), reporting.
- Platform modules: WooCommerce, Shopify, and other platforms (Magento / Adobe Commerce, BigCommerce, PrestaShop, Wix, Squarespace, OpenCart, Salla, Zid, headless).
- Locale modules: English, Persian, plus a template for new markets.
- Templates: Product, BreadcrumbList and CollectionPage JSON-LD; category copy; report.
- Scripts: `gsc_opportunities.py`, `text_normalize.py`, `hreflang_check.py`, with tests and fixtures.
- Multilingual evals (`evals/evals.json`).

## 0.1.0 — 2026-11-17

- First skeleton: Persian ecommerce category SEO skill.
