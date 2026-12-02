# Workflow: Category and collection pages

Category pages (called collections on Shopify, product listing pages / PLPs elsewhere) usually carry most of a store's non-brand organic traffic. Treat each one as a landing page for one commercial intent.

## The 5-point category check (Aghaye Digital method)

Run these five checks in order for every category in scope. For each, record status (OK / Problem / Unknown) and the next action.

1. **Search Console** — clicks, impressions, CTR and average position for the category URL and its main queries. Compare with the previous equal period and the same period last year (seasonality). Flag drops > 20% in clicks.
2. **Category status on the site** — the page exists, returns 200, lists in-stock products, has a correct title, H1 and copy, and sits in the right place in the hierarchy.
3. **Indexing** — indexed in Google? If not, find why: noindex, canonical to another URL, blocked by robots.txt, "Crawled – currently not indexed" (quality/duplication), "Discovered – not indexed" (crawl priority / weak internal links), or no internal links.
4. **Pillar and cluster structure** — the parent category acts as the pillar; subcategories, key products, buying guides and comparison articles act as its cluster and link to it. Look for orphan pages and keyword cannibalization (two URLs competing for one intent).
5. **Internal links** — inbound links from the parent category, sibling subcategories, products and articles; outbound links to subcategories and related categories; anchors are varied and natural.

Finish with one table: category | 5 statuses | priority | recommended action.

## Deciding what deserves a category

| Situation | Decision |
|---|---|
| Distinct search demand + enough products (usually ≥ 4–6) | Indexable category or subcategory |
| Demand exists but few products | Keep indexable only if you can make it genuinely useful (curated selection, guide copy); otherwise target the query with an article or the parent category |
| Same intent as another category (synonyms, singular/plural, spelling variants) | Merge into one URL, 301 the other |
| Attribute/filter combination with real demand (e.g. "black leather sofas") | Create a static, indexable landing page (see `faceted-navigation.md`) |
| No demand, few products, internal organization only | Keep for navigation, `noindex,follow` or remove from navigation |
| Seasonal (e.g. Black Friday, Nowruz, Ramadan, Christmas) | Keep one permanent URL year-round; update content and products each season, do not create a new URL every year |
| Temporarily empty | Keep 200 with related categories and a "back in stock" message; do not 404 a category with history and links |
| Permanently discontinued | 301 to the closest relevant category |

## Page structure

Top of page (above the product grid):
- H1 = the main keyword in natural form (the way customers search, in the market language).
- Optional intro of 1–2 sentences. Never push the product grid below the fold with long text.
- Subcategory links or chips when the category has children.

Product grid:
- Real links (`<a href>`) to products, crawlable without JavaScript interaction.
- Sensible default sort (best-selling or relevance), not "newest" if new items are weak.

Below the grid — the buying guide:
- About 250 words by default for a standard category; up to 600–1,000 for high-competition head categories. Length follows the intent, not a quota.
- Cover: what the product range is, how to choose (criteria that really differ: size, material, power, compatibility), price range or price reference for the market, the main brands or types, and short descriptions of representative products.
- An FAQ only with questions real customers ask (from search suggestions, People Also Ask, support tickets, reviews). Two to five questions.
- Links to subcategories, related categories and the best buying guide article.

Template: `templates/category-copy.md`.

## Title and meta description

- Title: main keyword first, a differentiator (price, range size, free shipping, warranty, original/authentic) and the brand name. Fit the market's display width (about 50–60 Latin characters; check the locale file for other scripts).
- Meta description: what the page offers + a concrete reason to click + a soft call to action. Do not repeat the title. Google may rewrite it; a specific one is rewritten less often.
- Paginated pages (page 2+): same title pattern with "– Page N" appended; no duplicate copy block on page 2+.

## Structured data

- `BreadcrumbList` on every category.
- `CollectionPage` with an `ItemList` of products on the page is optional and has no rich result; add it only if it is cheap and correct.
- Do not put `Product` markup with aggregate ratings on category pages for products listed there; Product markup belongs on the product page.

See `templates/schema/breadcrumb.json` and `templates/schema/collection-itemlist.json`.

## Measuring

After changing a category: annotate the date, request indexing for the URL, and compare 28 days after recrawl vs the 28 days before, for the category URL and its query set (clicks, impressions, average position, CTR). Report the formula used.
