# Workflow: Internal linking

## Manual structure first

- Navigation: top categories in the main menu; subcategories in dropdowns or category page chips. Keep the menu crawlable (real links in HTML).
- Category → subcategories, top products, the buying guide.
- Product → its category (breadcrumb), related and compatible products, the buying guide.
- Article → the category and products it discusses, with commercial anchors where natural.
- Sitewide footer: service pages (shipping, returns, contact), not a keyword-stuffed link block.

Audit: inbound internal link count per category from a crawl export, compared with its revenue/priority. Money pages with few inbound links are the first fix.

## Automatic keyword linking (Aghaye Digital method)

A list of `keyword → target URL` pairs; wherever the keyword appears in body content, it becomes a link to its target. Use this workflow to design such a system, review an existing plugin/app/script, or build the keyword list from the pages' target keywords (from `keyword-mapping.md`).

Design rules:
1. **Render-time, not stored.** Insert links when the page is rendered (a content filter), never by rewriting content in the database. Turning the tool off returns the site to its previous state; fixing a mistake does not require restoring a backup — which on a store would lose orders placed since.
2. **One keyword, one target.** Each keyword maps to exactly one URL; phrases with different intents never point to the same page ("one intent, one page" at link level).
3. **Longest match wins.** If "leather office chair" is in the list, "chair" must not be linked from inside it.
4. **Hands off existing links and protected areas.** Never link inside existing `<a>` tags, headings (optional, configurable), code, scripts, styles, HTML attributes, menus, headers, footers, buttons, or the target page itself.
5. **Whole words only, script-aware.** Match on word boundaries that work for the language: Unicode-aware boundaries; for Persian, treat the zero-width non-joiner (U+200C) as part of the word so a keyword is not linked inside a longer word with suffixes; for languages without spaces (Chinese, Japanese, Thai) use a tokenizer or exact phrase lists; for German, beware of compounds. Normalize letter variants before matching (see `scripts/text_normalize.py`).

Extra controls:
- Max links per page (e.g. 1 link per 150–250 words, overall cap), and max one link per target per page.
- Rotate between the keyword's natural variants so not every anchor is identical.
- Page-builder compatibility (Elementor, Gutenberg blocks, Shopify sections): test that the filter reaches the builder's output.
- Exclusions list (URLs, post types, categories).
- Test before rollout: generate a preview on 5–10 representative pages, show the user the before/after, get approval, then enable sitewide. Re-crawl afterwards to confirm no links to redirects/404s.
