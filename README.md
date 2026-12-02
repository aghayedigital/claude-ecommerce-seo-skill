# Ecommerce SEO Pilot

**An ecommerce SEO assistant for Claude. Works for online stores on any platform, in any language and any market.**

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.9.0-blue.svg)](https://github.com/aghayedigital/claude-ecommerce-seo-skill/releases)
[![Claude Code plugin](https://img.shields.io/badge/Claude%20Code-plugin-orange.svg)](#install)

English | [فارسی](README.fa.md)

Ecommerce SEO Pilot gives Claude a working method for SEO specialists who run online stores. It turns store data into prioritized actions you can check: what to change, where, how, and how to measure the result. It works on WooCommerce, Shopify, Magento, BigCommerce, PrestaShop, hosted builders and custom builds. Claude replies in your language and writes site copy in your market's language.

Made by Ehsan Ahmadzade, [Aghaye Digital](https://www.aghayedigital.com/).

## What it does

| Area | What you get |
|---|---|
| Store audit | Crawling, indexing, architecture, templates and Core Web Vitals, sorted into P1–P3 findings with evidence, owner and how to verify each fix |
| Category / collection pages | The 5-point category check, rules for when a page deserves to be a category, page structure, and copy templates for titles, meta descriptions and buying guides |
| Product pages | Template checks, `Product` / merchant listing structured data, what to do with out-of-stock and discontinued products |
| Keyword mapping | Intent classification, SERP-based clustering, one URL per intent, cannibalization fixes |
| Faceted navigation | Decisions for filters, sorting, parameters and pagination, plus crawl budget clean-up in the right order |
| International SEO | Choosing a domain or folder structure, localization, hreflang rules, currency handling |
| Search Console | Striking-distance queries, low CTR measured against your own site's CTR curve, cannibalization, with every formula shown |
| Internal linking | Manual link structure, plus design rules for automatic keyword linking that works in any script |
| Reporting | A report template for clients or management |

### Built-in scripts (Python standard library only)

- `gsc_opportunities.py` finds opportunities in a Search Console export. It reads localized column headers in English, Persian, Arabic, German, French, Spanish, Russian, Japanese and more. If it can't read a header, it works out the column from the values.
- `text_normalize.py` merges keyword variants across scripts and spellings: Arabic vs Persian letters, half-space (ZWNJ) vs space, digits in any script, diacritics and case.
- `hreflang_check.py` validates hreflang from sitemaps or a crawler CSV. It checks codes, self-references, return links and x-default.

### Market modules

`locales/en.md` and `locales/fa.md` are covered in depth. For any other market, Claude works through `locales/_TEMPLATE.md` and tells you that market has no dedicated module yet. [Add your market](CONTRIBUTING.md#add-a-market-locale).

## Install

### Claude Code / Cowork (plugin)

```
/plugin marketplace add aghayedigital/claude-ecommerce-seo-skill
/plugin install ecommerce-seo-pilot@aghayedigital
```

### Claude.ai (skill)

Download `ecommerce-seo.zip` from the [latest release](https://github.com/aghayedigital/claude-ecommerce-seo-skill/releases) and upload it under Settings → Capabilities → Skills.

## Connect your data (recommended)

The skill works with whatever you have and tells you when data is missing:

- **Search Console:** a Search Console connector or MCP, [Claude in Chrome](https://support.claude.com/en/articles/12012173-getting-started-with-claude-in-chrome) signed in to the property, or a CSV export.
- **The store:** for WordPress/WooCommerce, the [WPVibe plugin](https://wordpress.org/plugins/vibe-ai/) or the REST API. For Shopify and others, the admin or exports.
- **Crawler and keyword tools:** exports from Screaming Frog, Sitebulb, Ahrefs, Semrush and similar tools.

By default the skill only reads your live site. It changes something only after you approve that specific change, and it reminds you to back up first.

## Example prompts

- "Audit the SEO of our Shopify store and give me the top 10 actions."
- "Map these 300 keywords to our category tree and find the cannibalization."
- "Here's our Search Console export. Find the quick wins."
- «سئوی صفحه دسته‌بندی گوشی سامسونگ سایتم را بررسی کن»
- „Schreib einen Kaufberater-Text für unsere Kategorie Bürostühle aus Leder.“
- «كيف نبني hreflang لمتجرنا في السعودية والإمارات؟»

## Repository layout

```
skills/ecommerce-seo/
├── SKILL.md            entry point: rules, onboarding, module router
├── workflows/          audit, categories, products, keywords, facets, international, GSC, linking, reporting
├── platforms/          woocommerce, shopify, other platforms
├── locales/            en, fa, _TEMPLATE
├── templates/          JSON-LD schema, category copy, report
└── scripts/            gsc_opportunities, text_normalize, hreflang_check
evals/                  multilingual test prompts with expected behaviour
tests/                  script tests (python3 -m unittest discover -s tests)
```

## Roadmap

- [x] Platform- and language-independent core, with Persian and English modules
- [x] Scripts for Search Console, keyword normalization and hreflang
- [x] Multilingual evals
- [ ] 1.0: eval run results and more real-store methodology
- [ ] Community locales (ar, de, es, fr, tr, ru, …) and platform modules

## Contributing

Issues and pull requests are welcome, especially new market locales. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE) © Ehsan Ahmadzade (Aghaye Digital)
