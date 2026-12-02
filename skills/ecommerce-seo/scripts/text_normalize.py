#!/usr/bin/env python3
"""Normalize and de-duplicate keyword lists across scripts and spelling variants.

Groups variants that a search engine user would consider the same query:
letter variants (Arabic vs Persian yeh/kaf), digits in any script, zero-width
non-joiner vs space vs nothing (Persian), diacritics, tatweel, case.

Input: a text file with one keyword per line, or a CSV (use --column and
optionally --metric to sum a number such as impressions or volume).
Output: CSV with group key, display form, variant count, metric sum, variants.

Standard library only.

Examples:
  python3 text_normalize.py keywords.txt --lang fa
  python3 text_normalize.py queries.csv --column query --metric impressions --lang fa --out groups.csv
  echo "كتاب ها" | python3 text_normalize.py - --lang fa --show-key
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import unicodedata
from collections import OrderedDict

def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


ZWNJ = "‌"
ZW_CHARS = "​‍⁠﻿"  # zero-width space/joiner/word-joiner/BOM
TATWEEL = "ـ"

DIGIT_MAP = {}
for i in range(10):
    DIGIT_MAP[ord("۰") + i] = str(i)  # Persian (Extended Arabic-Indic)
    DIGIT_MAP[ord("٠") + i] = str(i)  # Arabic-Indic

FA_LETTERS = str.maketrans({
    "ي": "ی",  # ARABIC YEH -> FARSI YEH
    "ى": "ی",  # ALEF MAKSURA -> FARSI YEH
    "ك": "ک",  # ARABIC KAF -> KEHEH
    "ة": "ه",  # TEH MARBUTA -> HEH
    "ۀ": "ه",  # HEH WITH YEH ABOVE -> HEH (analysis key only)
})
FA_KEY_LETTERS = str.maketrans({
    "آ": "ا",  # ALEF MADDA -> ALEF  (آیفون ~ ایفون)
    "أ": "ا",
    "إ": "ا",
    "ؤ": "و",  # WAW HAMZA -> WAW
    "ئ": "ی",  # YEH HAMZA -> YEH
})
AR_LETTERS = str.maketrans({
    "ی": "ي",  # FARSI YEH -> ARABIC YEH
    "ک": "ك",  # KEHEH -> ARABIC KAF
})
AR_KEY_LETTERS = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي",  # ALEF MAKSURA -> YEH (key only)
    "ة": "ه",  # TEH MARBUTA -> HEH (key only)
})


def strip_marks(s: str) -> str:
    """Remove combining marks (Arabic harakat, Latin accents after NFD)."""
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")


def clean(s: str, lang: str = "auto") -> str:
    """Return a display-safe normalized form: correct letters/digits, tidy spaces, keep ZWNJ."""
    s = unicodedata.normalize("NFKC", s)
    for ch in ZW_CHARS:
        s = s.replace(ch, "")
    s = s.replace(TATWEEL, "").translate(DIGIT_MAP)
    lang = detect_lang(s) if lang == "auto" else lang
    if lang == "fa":
        s = s.translate(FA_LETTERS)
    elif lang == "ar":
        s = s.translate(AR_LETTERS)
    s = re.sub(r"\s*" + ZWNJ + r"+\s*", ZWNJ, s)  # ZWNJ next to spaces -> just ZWNJ
    s = re.sub(r"\s+", " ", s).strip()
    return s


def key(s: str, lang: str = "auto") -> str:
    """Return the grouping key: variants of the same query share a key."""
    lang = detect_lang(s) if lang == "auto" else lang
    s = clean(s, lang)
    if lang == "fa":
        s = s.translate(FA_KEY_LETTERS)
    elif lang == "ar":
        s = s.translate(AR_KEY_LETTERS)
    s = strip_marks(s).casefold()
    if lang == "fa":
        # Users write ZWNJ, space or nothing between stems and affixes: ignore all three.
        s = s.replace(ZWNJ, "").replace(" ", "")
    else:
        s = s.replace(ZWNJ, "")
        s = re.sub(r"[\s\-_]+", " ", s).strip()
    return s


def detect_lang(s: str) -> str:
    """Very small heuristic: Persian-specific letters -> fa, other Arabic script -> ar, else generic."""
    if re.search("[پچژگیک‌]", s):  # پ چ ژ گ ی ک ZWNJ
        return "fa"
    if re.search("[؀-ۿ]", s):
        return "ar"
    return "generic"


def resolve_lang(texts, lang: str) -> str:
    """For --lang auto on a whole list: Arabic-script lines follow the list's majority (fa or ar)."""
    if lang != "auto":
        return lang
    fa = ar = 0
    for t in texts:
        d = detect_lang(t or "")
        fa += d == "fa"
        ar += d == "ar"
    return "fa" if fa >= ar and fa > 0 else ("ar" if ar > 0 else "generic")


def line_lang(text: str, list_lang: str) -> str:
    if list_lang in ("fa", "ar") and not re.search("[\u0600-\u06ff]", text):
        return "generic"  # Latin brand names etc. inside a Persian/Arabic list
    return list_lang


def score_display(variant: str, count: int) -> tuple:
    """Prefer the most frequent variant; on ties prefer one using ZWNJ (correct Persian form)."""
    return (count, ZWNJ in variant, -len(variant))


def group(rows, lang):
    lang = resolve_lang([t for t, _ in rows], lang)
    groups: "OrderedDict[str, dict]" = OrderedDict()
    for text, metric in rows:
        if not text or not text.strip():
            continue
        ll = line_lang(text, lang)
        k = key(text, ll)
        if not k:
            continue
        g = groups.setdefault(k, {"variants": OrderedDict(), "metric": 0.0})
        c = clean(text, ll)
        g["variants"][c] = g["variants"].get(c, 0) + 1
        g["metric"] += metric
    out = []
    for k, g in groups.items():
        display = max(g["variants"].items(), key=lambda kv: score_display(kv[0], kv[1]))[0]
        out.append({
            "key": k,
            "display": display,
            "variants": len(g["variants"]),
            "rows": sum(g["variants"].values()),
            "metric": g["metric"],
            "all_variants": " | ".join(g["variants"].keys()),
        })
    return out


def parse_metric(v: str) -> float:
    if v is None:
        return 0.0
    v = v.translate(DIGIT_MAP).replace("٬", "").replace(",", "").replace(" ", "").replace("%", "")
    v = v.replace("٫", ".")
    try:
        return float(v)
    except ValueError:
        return 0.0


def read_rows(path, column, metric):
    data = sys.stdin.read() if path == "-" else read_text(path)
    if column is None:
        return [(line, 0.0) for line in data.splitlines()]
    reader = csv.DictReader(io.StringIO(data))
    if column not in reader.fieldnames:
        sys.exit(f"Column '{column}' not found. Columns: {reader.fieldnames}")
    if metric and metric not in reader.fieldnames:
        sys.exit(f"Metric column '{metric}' not found. Columns: {reader.fieldnames}")
    return [(r[column], parse_metric(r[metric]) if metric else 0.0) for r in reader]


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="text file (one keyword per line), CSV with --column, or - for stdin")
    p.add_argument("--column", help="CSV column holding the keyword")
    p.add_argument("--metric", help="CSV column to sum per group (impressions, clicks, volume)")
    p.add_argument("--lang", default="auto", choices=["auto", "fa", "ar", "generic"], help="language rules (default: auto per line)")
    p.add_argument("--out", help="write CSV here instead of stdout")
    p.add_argument("--show-key", action="store_true", help="print clean form and key for each input line, no grouping")
    a = p.parse_args(argv)

    rows = read_rows(a.input, a.column, a.metric)
    if a.show_key:
        list_lang = resolve_lang([t for t, _ in rows], a.lang)
        for text, _ in rows:
            ll = line_lang(text, list_lang)
            print(f"{clean(text, ll)}\t{key(text, ll)}")
        return 0

    groups = group(rows, a.lang)
    groups.sort(key=lambda g: (-g["metric"], -g["rows"], g["display"]))
    out = open(a.out, "w", encoding="utf-8-sig", newline="") if a.out else sys.stdout
    w = csv.writer(out)
    w.writerow(["display", "variants", "rows", "metric_sum", "all_variants", "key"])
    for g in groups:
        metric = int(g["metric"]) if g["metric"] == int(g["metric"]) else round(g["metric"], 2)
        w.writerow([g["display"], g["variants"], g["rows"], metric, g["all_variants"], g["key"]])
    if a.out:
        out.close()
        merged = sum(1 for g in groups if g["variants"] > 1)
        print(f"{len(rows)} lines -> {len(groups)} groups ({merged} with merged variants). Written to {a.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
