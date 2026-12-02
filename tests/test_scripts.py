"""Tests for the bundled scripts. Run: python3 -m unittest discover -s tests"""
import importlib.util
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "ecommerce-seo" / "scripts"
FIX = ROOT / "tests" / "fixtures"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(script, *args):
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                          capture_output=True, text=True)


class TextNormalize(unittest.TestCase):
    tn = load("text_normalize")

    def test_persian_variants_share_key(self):
        variants = ["كتاب ها", "کتاب‌ها", "کتابها", "کتاب ‌ها"]
        self.assertEqual(len({self.tn.key(v, "fa") for v in variants}), 1)

    def test_digits_and_alef(self):
        self.assertEqual(self.tn.key("آیفون ۱۳", "fa"), self.tn.key("ایفون 13", "fa"))

    def test_clean_keeps_zwnj_and_fixes_letters(self):
        self.assertEqual(self.tn.clean("قيمت كتاب‌ها", "fa"), "قیمت کتاب‌ها")

    def test_generic_casefold(self):
        self.assertEqual(self.tn.key("Straße", "generic"), self.tn.key("STRASSE", "generic"))

    def test_arabic(self):
        self.assertEqual(self.tn.key("أحذية رياضية", "ar"), self.tn.key("احذيه رياضيه", "ar"))

    def test_grouping_auto(self):
        groups = self.tn.group([("كتاب ها", 10), ("کتاب‌ها", 5), ("iPhone", 1), ("IPHONE", 1)], "auto")
        self.assertEqual(len(groups), 2)
        book = [g for g in groups if g["metric"] == 15][0]
        self.assertEqual(book["display"], "کتاب‌ها")


class Gsc(unittest.TestCase):
    g = load("gsc_opportunities")

    def test_parse_num(self):
        p = self.g.parse_num
        self.assertEqual(p("۱٬۲۳۴", "impressions"), 1234)
        self.assertEqual(p("1.234", "impressions"), 1234)
        self.assertAlmostEqual(p("3,5%", "ctr"), 0.035)
        self.assertAlmostEqual(p("0.035", "ctr"), 0.035)
        self.assertAlmostEqual(p("12,7", "position"), 12.7)

    def test_persian_headers(self):
        rows, mapping = self.g.load(str(FIX / "gsc_queries_fa.csv"))
        self.assertEqual(set(mapping), {"query", "clicks", "impressions", "ctr", "position"})
        self.assertEqual(len(rows), 60)

    def test_value_detection(self):
        rows, mapping = self.g.load(str(FIX / "gsc_pages_unknown_headers.csv"))
        self.assertEqual(mapping["page"], "A")
        self.assertEqual(mapping["impressions"], "C")
        self.assertEqual(mapping["position"], "E")

    def test_cannibalization(self):
        r = run("gsc_opportunities.py", FIX / "gsc_query_page.csv", "--mode", "cannibalization")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("leather office chair", r.stdout)
        self.assertNotIn("| ergonomic chair |", r.stdout)

    def test_all_modes(self):
        r = run("gsc_opportunities.py", FIX / "gsc_queries_fa.csv", "--mode", "all")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Striking distance", r.stdout)
        self.assertIn("Skipped", r.stdout)


class Hreflang(unittest.TestCase):
    h = load("hreflang_check")

    def test_codes(self):
        c = self.h.check_code
        for ok in ["en", "en-GB", "fa-IR", "zh-Hant-TW", "es-419", "x-default"]:
            self.assertTrue(c(ok)[0], ok)
        for bad in ["en-UK", "gb", "en_GB", "english", "en-EU", "xx"]:
            self.assertFalse(c(bad)[0], bad)

    def test_good_sitemap(self):
        r = run("hreflang_check.py", FIX / "hreflang_good.xml")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_bad_csv(self):
        r = run("hreflang_check.py", FIX / "hreflang_bad.csv")
        self.assertEqual(r.returncode, 1)
        for msg in ["use GB", "missing return link", "no self-referencing", "different URLs", "no x-default"]:
            self.assertIn(msg, r.stdout)


if __name__ == "__main__":
    unittest.main()
