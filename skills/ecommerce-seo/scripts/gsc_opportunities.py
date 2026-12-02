#!/usr/bin/env python3
"""Find SEO opportunities in a Google Search Console performance export.

Modes
  striking         Queries/pages at average position 4-20 with enough impressions.
  low-ctr          Rows whose CTR is far below the site's own median CTR for the same position bucket.
  cannibalization  Queries where 2+ pages each get a meaningful share of impressions
                   (needs one row per query+page: API, Looker Studio or connector export).
  all              Every mode the input supports.

Columns are detected from header names in several languages and, failing that, from the
values themselves (URLs, percentages, integers, decimals), so localized GSC exports work.
Override with --cols query=...,page=...,clicks=...,impressions=...,ctr=...,position=...

Expected CTR always comes from this site's own data, never from an industry curve.
Standard library only.

Examples
  python3 gsc_opportunities.py Queries.csv --mode striking
  python3 gsc_opportunities.py Pages.csv --mode low-ctr --min-impressions 200
  python3 gsc_opportunities.py query_page.csv --mode all --brand "acme|اکمی" --out report.md
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import statistics
import sys

def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


DIGITS = {ord("۰") + i: str(i) for i in range(10)}
DIGITS.update({ord("٠") + i: str(i) for i in range(10)})

ALIASES = {
    "query": ["query", "queries", "top queries", "search query", "keyword", "keys",
              "کوئری", "کوئری‌های برتر", "پرس‌وجو", "پرس‌وجوهای برتر", "عبارت جستجو", "استعلام‌های برتر",
              "الاستعلامات الأكثر شيوعًا", "طلبات البحث", "suchanfragen", "häufigste suchanfragen",
              "requêtes", "requêtes les plus fréquentes", "consultas", "consultas principales",
              "query principali", "consultas mais frequentes", "zapytania", "en çok yapılan sorgular",
              "запросы", "популярные запросы", "検索キーワード", "上位のクエリ", "热门查询", "인기 검색어"],
    "page": ["page", "pages", "top pages", "url", "landing page", "address",
             "صفحه", "صفحه‌ها", "صفحات برتر", "الصفحات", "الصفحات الأكثر شيوعًا", "seiten", "häufigste seiten",
             "pages les plus populaires", "páginas", "páginas principales", "pagine principali",
             "страницы", "популярные страницы", "上位のページ", "热门网页", "인기 페이지"],
    "clicks": ["clicks", "click", "کلیک", "کلیک‌ها", "النقرات", "klicks", "clics", "clic", "cliques",
               "kliknięcia", "tıklamalar", "клики", "クリック数", "点击次数", "클릭수"],
    "impressions": ["impressions", "impression", "نمایش", "نمایش‌ها", "مرات الظهور", "impressionen",
                    "impresiones", "impressioni", "impressões", "wyświetlenia", "gösterimler", "показы",
                    "表示回数", "展示次数", "노출수"],
    "ctr": ["ctr", "نرخ کلیک", "نسبة النقر إلى الظهور", "click-through rate"],
    "position": ["position", "avg position", "average position", "جایگاه", "موقعیت", "رتبه", "الموضع",
                 "posición", "posizione", "posição", "pozycja", "pozisyon", "позиция", "掲載順位", "排名", "게재순위"],
}

BUCKETS = [(1, 2), (2, 3), (3, 4), (4, 6), (6, 11), (11, 21), (21, 51), (51, 10**9)]


def bucket_of(pos: float):
    for lo, hi in BUCKETS:
        if lo <= pos < hi:
            return (lo, hi)
    return BUCKETS[0] if pos < 1 else BUCKETS[-1]


def bucket_label(b):
    lo, hi = b
    return f"{lo}+" if hi > 10**8 else (f"{lo}" if hi - lo == 1 else f"{lo}-{hi - 1}")


def parse_num(v: str, kind: str):
    """Parse numbers in any digit script and separator convention. Returns float or None."""
    if v is None:
        return None
    s = v.strip().translate(DIGITS).replace("٬", ",").replace("٫", ".").replace(" ", "").replace(" ", "")
    pct = s.endswith("%") or s.startswith("%")
    s = s.strip("%")
    if not s:
        return None
    if kind in ("clicks", "impressions"):
        s = re.sub(r"[.,'](?=\d{3}(\D|$))", "", s)  # thousand separators
        s = s.replace(",", ".")
    else:
        if "," in s and "." in s:
            s = s.replace(",", "") if s.rfind(".") > s.rfind(",") else s.replace(".", "").replace(",", ".")
        elif "," in s:
            s = s.replace(",", ".")  # decimal comma (CTR, position never need thousands)
    try:
        n = float(s)
    except ValueError:
        return None
    if kind == "ctr":
        n = n / 100 if (pct or n > 1) else n
    return n


def norm_header(h: str) -> str:
    return re.sub(r"\s+", " ", (h or "").strip().lower().replace("‌", " "))


def detect_columns(headers, rows, override=None):
    cols = {}
    hn = [norm_header(h) for h in headers]
    for field, names in ALIASES.items():
        names_n = [norm_header(n) for n in names]
        for i, h in enumerate(hn):
            if i in cols.values():
                continue
            if h in names_n:
                cols[field] = i
                break
    if override:
        for part in override.split(","):
            if "=" in part:
                f, name = part.split("=", 1)
                f, name = f.strip(), name.strip()
                if name not in headers:
                    sys.exit(f"--cols: column '{name}' not in {headers}")
                cols[f] = headers.index(name)

    # Value-based fallback for anything still missing.
    sample = rows[:200]
    free = [i for i in range(len(headers)) if i not in cols.values()]

    def values(i):
        return [r[i] for r in sample if i < len(r) and r[i].strip()]

    for i in list(free):
        vs = values(i)
        if "page" not in cols and vs and sum(v.startswith(("http://", "https://")) for v in vs) / len(vs) > 0.8:
            cols["page"] = i
            free.remove(i)
    for i in list(free):
        vs = values(i)
        if "ctr" not in cols and vs and sum("%" in v for v in vs) / len(vs) > 0.8:
            cols["ctr"] = i
            free.remove(i)
    numeric, text = [], []
    for i in free:
        vs = values(i)
        nums = [parse_num(v, "position") for v in vs]
        if vs and sum(n is not None for n in nums) / len(vs) > 0.9:
            numeric.append((i, [n for n in nums if n is not None]))
        else:
            text.append(i)
    ints = [(i, ns) for i, ns in numeric if all(float(n).is_integer() for n in ns)]
    floats = [(i, ns) for i, ns in numeric if (i, ns) not in ints]
    missing_counts = [f for f in ("clicks", "impressions") if f not in cols]
    if len(missing_counts) == 2 and len(ints) >= 2:
        a, b = sorted(ints[:2], key=lambda t: sum(t[1]))
        cols["clicks"], cols["impressions"] = a[0], b[0]
    elif len(missing_counts) == 1 and ints:
        cols[missing_counts[0]] = ints[0][0]
    for i, ns in floats:
        if "ctr" not in cols and ns and max(ns) <= 1:
            cols["ctr"] = i
        elif "position" not in cols:
            cols["position"] = i
    if "query" not in cols and text and "page" in cols:
        cols["query"] = text[0]
    elif "query" not in cols and "page" not in cols and text:
        cols["query"] = text[0]
    return cols


def load(path, override=None):
    data = sys.stdin.read() if path == "-" else read_text(path)
    dialect = csv.Sniffer().sniff(data[:4096], delimiters=",;\t") if data.strip() else csv.excel
    reader = list(csv.reader(io.StringIO(data), dialect))
    if not reader:
        sys.exit("Empty file.")
    headers, body = reader[0], [r for r in reader[1:] if any(c.strip() for c in r)]
    cols = detect_columns(headers, body, override)
    need = {"impressions", "position"}
    if not need.issubset(cols):
        sys.exit(f"Could not detect columns {sorted(need - set(cols))}. Headers: {headers}. Use --cols.")
    out = []
    for r in body:
        def g(f, kind=None):
            i = cols.get(f)
            if i is None or i >= len(r):
                return None
            return parse_num(r[i], kind or f) if kind or f in ("clicks", "impressions", "ctr", "position") else r[i].strip()
        row = {
            "query": g("query"),
            "page": g("page"),
            "clicks": g("clicks") or 0.0,
            "impressions": g("impressions") or 0.0,
            "ctr": g("ctr"),
            "position": g("position"),
        }
        if row["position"] is None or not row["impressions"]:
            continue
        if row["ctr"] is None:
            row["ctr"] = row["clicks"] / row["impressions"]
        out.append(row)
    mapping = {f: headers[i] for f, i in cols.items()}
    return out, mapping


def ctr_curve(rows, min_impr):
    by = {}
    for r in rows:
        if r["impressions"] >= min_impr:
            by.setdefault(bucket_of(r["position"]), []).append(r["ctr"])
    return {b: (statistics.median(v), len(v)) for b, v in by.items() if len(v) >= 3}


def label(r):
    if r["query"] and r["page"]:
        return f"{r['query']} → {r['page']}"
    return r["query"] or r["page"] or ""


def fmt_pct(x):
    return "n/a" if x is None else f"{x * 100:.2f}%"


def md_table(headers, rows):
    def esc(v):
        return str(v).replace("|", "\\|")
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    lines += ["| " + " | ".join(esc(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def striking(rows, curve, a):
    top = [curve[b][0] for b in curve if b[0] < 4]
    target = statistics.median(top) if top else None
    hits = [r for r in rows if a.pos_min <= r["position"] <= a.pos_max and r["impressions"] >= a.min_impressions]
    for r in hits:
        r["_potential"] = r["impressions"] * (target - r["ctr"]) if target is not None and target > r["ctr"] else 0
    hits.sort(key=lambda r: (-r["_potential"], -r["impressions"]))
    out = [f"## Striking distance (position {a.pos_min:g}–{a.pos_max:g}, impressions ≥ {a.min_impressions:g})", ""]
    if target is not None:
        out.append(f"Target CTR = median of this site's CTR medians for positions 1–3 = {fmt_pct(target)}. "
                   "Potential extra clicks = impressions × (target CTR − current CTR), assuming the row reaches positions 1–3 and demand is unchanged.")
    else:
        out.append("Not enough rows in positions 1–3 to estimate a target CTR; sorted by impressions.")
    out += ["", f"{len(hits)} rows.", ""]
    out.append(md_table(["Query / page", "Impr.", "Clicks", "CTR", "Pos.", "Potential clicks"],
                        [[label(r), int(r["impressions"]), int(r["clicks"]), fmt_pct(r["ctr"]), f"{r['position']:.1f}",
                          int(round(r["_potential"]))] for r in hits[: a.top]]))
    return "\n".join(out)


def low_ctr(rows, curve, a):
    hits = []
    for r in rows:
        b = bucket_of(r["position"])
        if r["impressions"] < a.min_impressions or b not in curve or r["position"] > 20:
            continue
        med = curve[b][0]
        if r["ctr"] < med * a.ctr_factor:
            r["_lost"] = r["impressions"] * (med - r["ctr"])
            r["_med"] = med
            hits.append(r)
    hits.sort(key=lambda r: -r["_lost"])
    out = [f"## Low CTR (CTR < {a.ctr_factor:g} × site median for the position bucket, impressions ≥ {a.min_impressions:g}, position ≤ 20)", "",
           "Site CTR curve (median CTR by position bucket, rows with enough impressions):", "",
           md_table(["Position", "Median CTR", "Rows"], [[bucket_label(b), fmt_pct(m), n] for b, (m, n) in sorted(curve.items())]),
           "", "Lost clicks = impressions × (bucket median CTR − current CTR).", "", f"{len(hits)} rows.", ""]
    out.append(md_table(["Query / page", "Impr.", "CTR", "Bucket median", "Pos.", "Lost clicks"],
                        [[label(r), int(r["impressions"]), fmt_pct(r["ctr"]), fmt_pct(r["_med"]), f"{r['position']:.1f}",
                          int(round(r["_lost"]))] for r in hits[: a.top]]))
    return "\n".join(out)


def cannibalization(rows, a):
    by = {}
    for r in rows:
        if r["query"] and r["page"]:
            by.setdefault(r["query"], []).append(r)
    found = []
    for q, rs in by.items():
        total = sum(r["impressions"] for r in rs)
        if total < a.min_impressions:
            continue
        strong = [r for r in rs if r["impressions"] / total >= a.share and r["impressions"] >= a.min_page_impressions]
        if len(strong) >= 2:
            found.append((q, total, sorted(strong, key=lambda r: -r["impressions"])))
    found.sort(key=lambda t: -t[1])
    out = [f"## Cannibalization (≥ 2 pages each with ≥ {a.share:.0%} of the query's impressions; query impressions ≥ {a.min_impressions:g})", "",
           f"{len(found)} queries.", ""]
    rows_md = []
    for q, total, rs in found[: a.top]:
        for r in rs:
            rows_md.append([q, r["page"], int(r["impressions"]), f"{r['impressions'] / total:.0%}", int(r["clicks"]), f"{r['position']:.1f}"])
    out.append(md_table(["Query", "Page", "Impr.", "Share", "Clicks", "Pos."], rows_md))
    out += ["", "Decide per query with keyword-mapping.md: merge, re-angle, or strengthen the intended page. Check revenue before removing any page."]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("input", help="CSV/TSV export, or - for stdin")
    p.add_argument("--mode", default="all", choices=["striking", "low-ctr", "cannibalization", "all"])
    p.add_argument("--cols", help="override detection: field=Header,... (fields: query,page,clicks,impressions,ctr,position)")
    p.add_argument("--min-impressions", type=float, default=100, help="minimum impressions per row/query (default 100)")
    p.add_argument("--min-page-impressions", type=float, default=20, help="cannibalization: minimum impressions per page (default 20)")
    p.add_argument("--pos-min", type=float, default=4)
    p.add_argument("--pos-max", type=float, default=20)
    p.add_argument("--ctr-factor", type=float, default=0.5, help="low-ctr: flag CTR below this × bucket median (default 0.5)")
    p.add_argument("--share", type=float, default=0.10, help="cannibalization: minimum impression share per page (default 0.10)")
    p.add_argument("--brand", help="regex of brand terms; brand queries are excluded and counted separately")
    p.add_argument("--top", type=int, default=50, help="rows per table (default 50)")
    p.add_argument("--out", help="write the Markdown report here")
    a = p.parse_args(argv)

    rows, mapping = load(a.input, a.cols)
    parts = [f"# Search Console opportunities — {a.input}", "",
             "Detected columns: " + ", ".join(f"{k} = '{v}'" for k, v in sorted(mapping.items())), f"Rows analysed: {len(rows)}"]
    if a.brand:
        rx = re.compile(a.brand, re.I)
        brand = [r for r in rows if r["query"] and rx.search(r["query"])]
        rows = [r for r in rows if not (r["query"] and rx.search(r["query"]))]
        bc, bi = sum(r["clicks"] for r in brand), sum(r["impressions"] for r in brand)
        parts.append(f"Brand queries excluded: {len(brand)} rows, {int(bc)} clicks, {int(bi)} impressions.")
    curve = ctr_curve(rows, min(a.min_impressions, 50))
    has_pairs = any(r["query"] for r in rows) and any(r["page"] for r in rows)
    modes = ["striking", "low-ctr", "cannibalization"] if a.mode == "all" else [a.mode]
    for m in modes:
        parts.append("")
        if m == "striking":
            parts.append(striking(rows, curve, a))
        elif m == "low-ctr":
            parts.append(low_ctr(rows, curve, a))
        elif m == "cannibalization":
            if has_pairs:
                parts.append(cannibalization(rows, a))
            elif a.mode == "cannibalization":
                sys.exit("Cannibalization needs one row per query AND page (API / Looker Studio / connector export).")
            else:
                parts.append("## Cannibalization\n\nSkipped: the file has no query+page pairs.")
    text = "\n".join(parts) + "\n"
    if a.out:
        write_text(a.out, text)
        print(f"Report written to {a.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
