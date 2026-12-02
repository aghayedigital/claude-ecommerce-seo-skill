#!/usr/bin/env python3
"""Validate hreflang annotations offline.

Input (one or more files):
  * XML sitemap(s) with <xhtml:link rel="alternate" hreflang="..." href="..."/> entries
  * CSV with one row per annotation: source URL, hreflang code, target URL
    (header names detected: url/source/address, hreflang/lang/language/code, href/target/alternate;
    or pass --cols source=...,code=...,target=...)

Checks
  ERROR  invalid language/region code (e.g. en-UK, region without language, unknown language)
  ERROR  same code points to different URLs on one page
  ERROR  missing return link (A → B, but B does not list A)
  ERROR  page does not reference itself
  WARN   return link uses a different code than the page uses for itself
  WARN   target not present in the input (cannot verify its return links)
  WARN   no x-default in the cluster
  INFO   one URL used for several codes (fine if intentional)

Exit code 1 when any ERROR is found. Standard library only.

Examples
  python3 hreflang_check.py sitemap-products.xml sitemap-categories.xml
  python3 hreflang_check.py screaming_frog_hreflang.csv --out hreflang_report.md
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


ISO639_1 = set("""aa ab ae af ak am an ar as av ay az ba be bg bh bi bm bn bo br bs ca ce ch co cr cs cu cv cy da de dv dz ee el en eo es et eu
fa ff fi fj fo fr fy ga gd gl gn gu gv ha he hi ho hr ht hu hy hz ia id ie ig ii ik io is it iu ja jv ka kg ki kj kk kl km kn ko kr ks ku kv kw
ky la lb lg li ln lo lt lu lv mg mh mi mk ml mn mr ms mt my na nb nd ne ng nl nn no nr nv ny oc oj om or os pa pi pl ps pt qu rm rn ro ru rw sa
sc sd se sg si sk sl sm sn so sq sr ss st su sv sw ta te tg th ti tk tl tn to tr ts tt tw ty ug uk ur uz ve vi vo wa wo xh yi yo za zh zu""".split())

ISO3166_A2 = set("""AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH
CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT
GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD
ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA
RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ
VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW XK""".split())

CODE_RX = re.compile(r"^(?P<lang>[A-Za-z]{2,3})(?:-(?P<script>[A-Za-z]{4}))?(?:-(?P<region>[A-Za-z]{2}|\d{3}))?$")

ALIASES = {
    "source": ["source", "url", "address", "page", "loc", "from"],
    "code": ["hreflang", "lang", "language", "code", "hreflang code", "locale"],
    "target": ["href", "target", "alternate", "alternate url", "hreflang url", "to"],
}


def check_code(code: str):
    """Return (ok, message)."""
    if code.lower() == "x-default":
        return True, ""
    m = CODE_RX.match(code)
    if not m:
        return False, f"'{code}' is not language[-Script][-REGION]"
    lang, region = m.group("lang").lower(), m.group("region")
    if len(lang) == 2 and lang not in ISO639_1:
        if lang.upper() in ISO3166_A2:
            return False, f"'{code}': '{lang}' is a country code, not a language (hreflang needs a language first, e.g. en-{lang.upper()})"
        return False, f"'{code}': unknown ISO 639-1 language '{lang}'"
    if region and not region.isdigit():
        r = region.upper()
        if r == "UK":
            return False, f"'{code}': use GB, not UK (e.g. {lang}-GB)"
        if r == "EU":
            return False, f"'{code}': EU is not a country; list each country or use the language alone"
        if r not in ISO3166_A2:
            return False, f"'{code}': unknown ISO 3166-1 region '{region}'"
    return True, ""


def read_sitemap(text):
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9", "xhtml": "http://www.w3.org/1999/xhtml"}
    root = ET.fromstring(text)
    out = []
    for url in root.findall("sm:url", ns):
        loc = (url.findtext("sm:loc", default="", namespaces=ns) or "").strip()
        for link in url.findall("xhtml:link", ns):
            if link.get("rel") == "alternate" and link.get("hreflang"):
                out.append((loc, link.get("hreflang").strip(), (link.get("href") or "").strip()))
    return out


def read_csv(text, override):
    dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t")
    rows = list(csv.reader(io.StringIO(text), dialect))
    headers = [h.strip() for h in rows[0]]
    hn = [h.lower() for h in headers]
    cols = {}
    for f, names in ALIASES.items():
        for n in names:
            if n in hn and hn.index(n) not in cols.values():
                cols[f] = hn.index(n)
                break
    if override:
        for part in override.split(","):
            f, name = part.split("=", 1)
            cols[f.strip()] = headers.index(name.strip())
    if set(cols) != {"source", "code", "target"}:
        sys.exit(f"Could not detect source/code/target columns in {headers}. Use --cols source=...,code=...,target=...")
    return [(r[cols["source"]].strip(), r[cols["code"]].strip(), r[cols["target"]].strip())
            for r in rows[1:] if len(r) > max(cols.values()) and r[cols["source"]].strip()]


def analyse(annotations):
    pages = defaultdict(dict)       # source -> code(lower) -> set(targets)
    original_code = {}
    for src, code, tgt in annotations:
        pages[src].setdefault(code.lower(), set()).add(tgt)
        original_code[code.lower()] = code
    issues = []

    def add(level, url, msg):
        issues.append((level, url, msg))

    bad_codes = set()
    for code in original_code.values():
        ok, msg = check_code(code)
        if not ok:
            bad_codes.add(code.lower())
            urls = [s for s, m in pages.items() if code.lower() in m]
            add("ERROR", f"{len(urls)} page(s), e.g. {urls[0]}", msg)

    for src, m in pages.items():
        for code, tgts in m.items():
            if len(tgts) > 1:
                add("ERROR", src, f"code '{original_code[code]}' points to {len(tgts)} different URLs: {', '.join(sorted(tgts))}")
        all_targets = {t for ts in m.values() for t in ts}
        if src not in all_targets:
            add("ERROR", src, "no self-referencing hreflang")
        self_codes = {c for c, ts in m.items() if src in ts}
        by_target = defaultdict(set)
        for c, ts in m.items():
            for t in ts:
                by_target[t].add(c)
        for tgt, codes in by_target.items():
            if tgt == src:
                continue
            if tgt not in pages:
                add("WARN", src, f"target {tgt} not in the input; return link cannot be verified")
                continue
            back = {c for c, ts in pages[tgt].items() if src in ts}
            if not back:
                add("ERROR", src, f"missing return link: {tgt} does not list {src}")
            elif self_codes and not (back & self_codes):
                add("WARN", src, f"{tgt} lists this page as {sorted(original_code[c] for c in back)}, "
                                 f"but the page calls itself {sorted(original_code[c] for c in self_codes)}")
        if len(by_target) and any(len(cs - {"x-default"}) > 1 for cs in by_target.values()):
            for t, cs in by_target.items():
                if len(cs - {"x-default"}) > 1:
                    add("INFO", src, f"{t} used for several codes: {sorted(original_code[c] for c in cs)}")

    # x-default per cluster (connected components)
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for src, m in pages.items():
        for ts in m.values():
            for t in ts:
                parent[find(src)] = find(t)
    clusters = defaultdict(set)
    for src in pages:
        clusters[find(src)].add(src)
    for members in clusters.values():
        if not any("x-default" in pages[s] for s in members):
            add("WARN", sorted(members)[0], f"cluster of {len(members)} page(s) has no x-default")
    return pages, issues


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("inputs", nargs="+", help="sitemap XML and/or CSV files")
    p.add_argument("--cols", help="CSV override: source=Header,code=Header,target=Header")
    p.add_argument("--out", help="write the Markdown report here")
    p.add_argument("--max", type=int, default=200, help="max issues listed per level (default 200)")
    a = p.parse_args(argv)

    ann = []
    for path in a.inputs:
        text = read_text(path)
        ann += read_sitemap(text) if text.lstrip().startswith("<") else read_csv(text, a.cols)
    if not ann:
        sys.exit("No hreflang annotations found.")
    pages, issues = analyse(ann)
    counts = {lvl: sum(1 for i in issues if i[0] == lvl) for lvl in ("ERROR", "WARN", "INFO")}
    lines = ["# hreflang check", "",
             f"Annotations: {len(ann)} · Pages: {len(pages)} · Errors: {counts['ERROR']} · Warnings: {counts['WARN']} · Info: {counts['INFO']}", ""]
    for lvl in ("ERROR", "WARN", "INFO"):
        sel = [i for i in issues if i[0] == lvl]
        if not sel:
            continue
        lines += [f"## {lvl} ({len(sel)})", "", "| URL | Issue |", "|---|---|"]
        lines += [f"| {u} | {m} |" for _, u, m in sel[: a.max]]
        if len(sel) > a.max:
            lines.append(f"| … | {len(sel) - a.max} more |")
        lines.append("")
    if not issues:
        lines.append("No issues found.")
    text = "\n".join(lines) + "\n"
    if a.out:
        write_text(a.out, text)
        print(f"Report written to {a.out}", file=sys.stderr)
    else:
        sys.stdout.write(text)
    return 1 if counts["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
