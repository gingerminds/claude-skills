import json
import tempfile
import unittest
from pathlib import Path

from cqa import devrules

ALL = ["Laravel", "Nuxt", "Drupal", "Wordpress"]


def row(ref, **kw):
    base = {
        "ref": ref,
        "title": f"Rule {ref}",
        "category": "SÉCURITÉ",
        "subcategory": None,
        "blocking": False,
        "sections": ["Front", "Back"],
        "technos": ALL,
        "phases": ["Build"],
        "tools": ["Code"],
    }
    base.update(kw)
    return base


class IsDevRuleTest(unittest.TestCase):
    def test_build_phase_is_kept_and_recette_dropped(self):
        self.assertTrue(devrules.is_dev_rule(row(1)))
        self.assertFalse(devrules.is_dev_rule(row(2, phases=["Recette J-30"])))
        self.assertFalse(devrules.is_dev_rule(row(3, phases=[])))

    def test_server_only_row_is_dropped_but_code_plus_server_is_kept(self):
        self.assertFalse(devrules.is_dev_rule(row(4, tools=["HTTP", "SSH serveur"])))
        self.assertTrue(devrules.is_dev_rule(row(5, tools=["Code", "SSH serveur"])))

    def test_overrides_win_over_the_base_selection(self):
        overrides = {"include": {6: "why"}, "exclude": {1: "why"}}
        self.assertFalse(devrules.is_dev_rule(row(1), overrides))
        self.assertTrue(devrules.is_dev_rule(row(6, phases=["Recette J-30"]), overrides))


class OverridesTest(unittest.TestCase):
    def test_load_reads_refs_and_ignores_comment_and_bad_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "o.json"
            path.write_text(json.dumps({"_comment": "x", "exclude": {"14": "a", "x": "b"}}))
            self.assertEqual(devrules.load_overrides(path), {"include": {}, "exclude": {14: "a"}})

    def test_missing_or_broken_file_gives_no_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(devrules.load_overrides(Path(tmp) / "none.json"), {"include": {}, "exclude": {}})
            bad = Path(tmp) / "bad.json"
            bad.write_text("{")
            self.assertEqual(devrules.load_overrides(bad), {"include": {}, "exclude": {}})

    def test_non_ascii_digits_in_a_ref_are_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "o.json"
            path.write_text(json.dumps({"exclude": {"\u00b2": "x", "14": "y"}}))
            self.assertEqual(devrules.load_overrides(path)["exclude"], {14: "y"})

    def test_shipped_file_parses(self):
        shipped = Path(__file__).resolve().parents[2] / "shared" / "quality-dev-overrides.json"
        self.assertTrue(devrules.load_overrides(shipped)["exclude"])


class CacheTest(unittest.TestCase):
    def test_cache_keeps_dev_rules_with_a_ref_and_slim_fields(self):
        cache = devrules.build_cache([row(1), row(2, phases=["MEL J0"]), row(None)], None, now=1000)
        self.assertEqual([r["ref"] for r in cache["rules"]], [1])
        self.assertNotIn("phases", cache["rules"][0])
        self.assertEqual(cache["fetched_at"], 1000)

    def test_freshness(self):
        cache = devrules.build_cache([row(1)], None, now=1000)
        self.assertTrue(devrules.is_fresh(cache, 1, now=1000 + 3600))
        self.assertFalse(devrules.is_fresh(cache, 1, now=1000 + 2 * 86400))
        self.assertFalse(devrules.is_fresh(None, 1))
        self.assertFalse(devrules.is_fresh({"version": 0}, 1))


class SelectTest(unittest.TestCase):
    def setUp(self):
        self.rules = [
            devrules.slim(row(1, sections=["Front"])),
            devrules.slim(row(2, sections=["Back"], technos=["Laravel"])),
            devrules.slim(row(3, category="SEO / GEO", technos=["Drupal", "Nuxt"])),
        ]

    def refs(self, rules):
        return [r["ref"] for r in rules]

    def test_techno_and_scope(self):
        self.assertEqual(self.refs(devrules.select(self.rules, "Laravel", "B")), [2])
        self.assertEqual(self.refs(devrules.select(self.rules, "Nuxt", "FB")), [1, 3])
        self.assertEqual(self.refs(devrules.select(self.rules, "Laravel", "F")), [1])

    def test_generic_stack_keeps_only_rules_listed_for_every_techno(self):
        self.assertEqual(self.refs(devrules.select(self.rules, None, "FB")), [1])

    def test_profile_categories_are_dropped(self):
        self.assertEqual(self.refs(devrules.select(self.rules, "Nuxt", "FB", ["SEO / GEO"])), [1])

    def test_rule_without_techno_applies_to_every_stack(self):
        rules = [devrules.slim(row(9, technos=[]))]
        self.assertEqual(len(devrules.select(rules, "Laravel")), 1)
        self.assertEqual(len(devrules.select(rules, None)), 1)

    def test_techno_names_compare_without_case_or_accents(self):
        rules = [devrules.slim(row(8, technos=["WordPress", "Laravel", "Drupal", "NUXT"]))]
        self.assertEqual(len(devrules.select(rules, "Wordpress")), 1)
        self.assertEqual(len(devrules.select(rules, None)), 1)

    def test_techno_for(self):
        self.assertEqual(devrules.techno_for("Vue"), "Nuxt")
        self.assertIsNone(devrules.techno_for("react"))
        self.assertIsNone(devrules.techno_for(None))


class RenderTest(unittest.TestCase):
    def test_blocking_first_then_grouped_by_category(self):
        rules = [
            devrules.slim(row(2, blocking=False)),
            devrules.slim(row(1, blocking=True, category="ACCESSIBILITÉ")),
        ]
        text = devrules.render(rules, "Nuxt", "fb")
        self.assertLess(text.index("CQ-1 "), text.index("CQ-2 "))
        self.assertIn("### ACCESSIBILITÉ", text)
        self.assertIn("### SÉCURITÉ", text)
        self.assertIn("2 règles", text)


if __name__ == "__main__":
    unittest.main()
