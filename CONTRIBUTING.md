# Contributing

Thanks for helping make Ecommerce SEO Pilot useful in more markets. Issues and pull requests can be written in any language; English or Persian get the fastest review.

## Ways to help

- **Report a problem:** open an issue with the prompt you used, what you expected, and what you got. Remove client data first.
- **Add a market locale:** see below. This is the most valuable contribution.
- **Add or improve a platform module:** `skills/ecommerce-seo/platforms/`. Name the platform version you tested on.
- **Improve a workflow or script:** keep changes small and explain the SEO case behind them.

## Add a market (locale)

1. Copy `skills/ecommerce-seo/locales/_TEMPLATE.md` to `locales/<code>.md`. Use an ISO 639-1 language code, optionally with a region, e.g. `de.md`, `pt-BR.md` or `ar-SA.md`.
2. Fill every section from first-hand experience in that market. Give a source and date for market-share figures. Mark anything uncertain as "check".
3. Add at least one prompt for that market to `evals/evals.json`, with expectations.
4. If the language needs special text handling (letter variants, joiners, no spaces between words), add a rule and a test to `scripts/text_normalize.py` and `tests/test_scripts.py`.
5. Open a pull request describing your experience with that market.

## Guidelines

- Keep instructions practical: what to change, where, how to verify.
- Never put invented numbers or industry benchmarks into the skill as facts. Rely on data from the user's own site.
- Site copy and examples should read like a native speaker wrote them, not a machine translation.
- Do not include client data, credentials or private URLs.
- Scripts use the Python standard library only. Run `python3 -m unittest discover -s tests` before opening a pull request.
- Contributions are released under the MIT License.
