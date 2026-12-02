# Workflow: Keyword research and keyword-to-page mapping

## Inputs

Seed list from the category tree and product attributes, Search Console queries, keyword tool exports, competitor category trees, autocomplete, and marketplace search (Amazon, the dominant local marketplace — see the locale file). Never invent search volumes: if no tool data is available, rank by Search Console impressions or label volume as "unknown".

## Steps

1. **Normalize.** Run `scripts/text_normalize.py` on the combined list to merge spelling, script and case variants (critical for Persian, Arabic, German compounds, and any market with mixed scripts).
2. **Classify intent.**
   - Transactional / commercial: "buy X", "X price", "X for sale", "best X under N" → category or product.
   - Commercial investigation: "X vs Y", "best X", "X review" → buying guide or comparison article, linking to the category.
   - Informational: "how to choose X", "how to use X" → article.
   - Navigational / brand: "brand X", "brand X model" → brand page or product.
   - Local: "X near me", "X in <city>" → store/location pages if the business has physical stores.
3. **Check the SERP.** For each head term, look at what ranks (category pages, product pages, articles, marketplaces, videos). The page type Google rewards decides the target page type. If no SERP access, mark as "SERP not verified".
4. **Cluster.** Group keywords whose top results largely overlap (same URLs ranking) into one cluster = one page. Different results = different pages.
5. **Map.** Each cluster gets exactly one URL: existing (preferred) or new. Record the gap if no page exists.
6. **Decide page type.** Category vs subcategory vs filter landing page vs brand page vs article vs product (see `category-pages.md`).

## Output table

| Cluster | Main keyword | Secondary keywords | Intent | Target URL (existing/new) | Page type | Demand (source) | Priority |
|---|---|---|---|---|---|---|---|

## Cannibalization

Signals: two or more URLs receiving impressions for the same query with rankings that alternate over time; or GSC shows the "wrong" page ranking for a commercial query (an article instead of the category).

Run `scripts/gsc_opportunities.py --mode cannibalization` on a query+page export. Then decide:

| Case | Fix |
|---|---|
| Two categories, same intent | Merge into the stronger URL, 301 the other, update internal links |
| Article outranks category for a buying query | Re-angle the article to informational intent, link from the article to the category with the commercial anchor, strengthen the category copy |
| Product outranks category for a generic query | Usually fine for long-tail; for head terms, strengthen category internal links and copy |
| Filter URL competes with the category | Canonical/robots rules from `faceted-navigation.md` |

Never fix cannibalization by noindexing a page that earns sales without checking its revenue first.
