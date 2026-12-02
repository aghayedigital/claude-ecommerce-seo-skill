# Locale: Persian / Iran (`fa`, `fa-IR`)

Also relevant for Persian-speaking audiences in Afghanistan (Dari, `fa-AF`) and the diaspora, with different vocabulary and spelling habits; do not merge them into one keyword set without checking.

## Market
- Search engine: Google is dominant for Persian search in Iran; local engines have marginal share. Bing and Yandex are minor. (Check current figures before quoting a number.)
- Marketplaces and price comparison that compete for product queries and are strong keyword sources: Digikala (marketplace), Torob (price comparison — ranks for "price" queries and is itself a traffic channel for stores), Basalam, Divar (classifieds).
- Platforms: WooCommerce on WordPress is the most common for independent stores; local hosted store builders also exist. Shopify is generally not available to Iranian merchants.
- Seasonal peaks: Nowruz (late March), Yalda (December), the start of the school year (Mehr, September), Ramadan, local "Black Friday"-style sales (often in late November), plus price surges tied to currency changes.

## Language and script
- Arabic script, right-to-left.
- Letter variants: users and copy-pasted data mix Arabic `ي` (U+064A) and `ك` (U+0643) with Persian `ی` (U+06CC) and `ک` (U+06A9). Page copy must use the Persian forms; normalize keyword lists with `scripts/text_normalize.py --lang fa` before counting or clustering.
- Zero-width non-joiner (ZWNJ, U+200C, «نیم‌فاصله»): correct copy uses it (`می‌شود`, `کتاب‌ها`), but many users type a space or nothing instead (`میشود`, `کتاب ها`). Treat these as the same keyword for research; write the correct ZWNJ form on the page.
- Digits: users type Persian (۰-۹), Arabic-Indic (٠-٩) and Latin (0-9) digits, especially in model numbers. Normalize for analysis; in titles, keep model numbers in the form buyers search (usually Latin for model codes, e.g. `A54`).
- Brand and model names are searched in both Latin and Persian script (`سامسونگ` and `samsung`, `ایفون`/`آیفون`/`iphone`). Include both where natural (title in one, H1 or copy in the other).
- Common spelling variants: with or without `آ` vs `ا` (`آیفون`/`ایفون`), with or without hamza, plural `ها` attached or separate.

## Keyword research notes
- Commercial modifiers: `خرید` (buy), `قیمت` (price), `ارزان` (cheap), `اصل` (original/authentic), `بهترین` (best), `مدل` (model), `فروش` (sale), `عمده` (wholesale), `تهران` and other city names, `اقساطی` (installments), `دست دوم` (second-hand; different intent).
- "`قیمت X`" queries are very common and often dominated by Torob/Digikala; the category page needs visible, up-to-date prices to compete.
- Keyword tools have limited Persian coverage; rely on Search Console, Google autocomplete, People Also Ask, and marketplace search suggestions. Label volume as "unknown" when no reliable source exists.

## On-page conventions
- Title: about 60–65 Persian characters is a safe display budget on desktop; check pixel width in a SERP preview tool that supports RTL.
- URL slugs: both Persian slugs (percent-encoded in the address bar) and English/transliterated slugs are common. Pick one convention per site and keep it; never change existing ranking slugs just for style.
- Currency: buyers think in Toman; prices are usually displayed in Toman (`تومان`). In structured data, `priceCurrency` must be `IRR`, so the `price` value must be in **Rial** (Toman × 10), matching the displayed price after conversion. A Toman number with `IRR` understates the price tenfold.
- Numbers in prices: Persian digits with thousand separators on the page are normal; JSON-LD values must use Latin digits without separators.

## Trust signals and mandatory items
- e-Namad (`اینماد`) trust badge from the e-commerce development center is expected by buyers and required for many payment gateways; Samandehi (`ساماندهی`) registration is also common.
- Payment gateways (ZarinPal, IDPay, bank gateways), cash on delivery, delivery times by city, return policy, warranty (`گارانتی`) and "original product" guarantee (`ضمانت اصالت`) strongly affect conversion and should be visible on category and product pages.

## Examples
- Category title: `خرید گوشی سامسونگ | قیمت روز و گارانتی اصلی - <Brand>`
- Meta description: `قیمت روز گوشی‌های سامسونگ سری A و S را مقایسه کنید؛ گارانتی ۱۸ ماهه، ارسال سریع به سراسر ایران و امکان پرداخت در محل.`
- Category intro: `همه‌ی مدل‌های گوشی سامسونگ را با قیمت به‌روز و گارانتی معتبر این‌جا می‌بینید؛ برای انتخاب سریع‌تر، از فیلتر سری و حافظه استفاده کنید.`
