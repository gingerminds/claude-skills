import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import cqa_devrules
from cqa import devrules
from cqa.notion_api import NotionError

ALL = ["Laravel", "Nuxt", "Drupal", "Wordpress"]


def page(ref, title="Rule", category="SÉCURITÉ", phase="Build", technos=None, tools=None):
    def multi(values):
        return {"type": "multi_select", "multi_select": [{"name": v} for v in values]}

    return {
        "id": f"page-{ref}",
        "properties": {
            "Réf modèle": {"type": "rich_text", "rich_text": [{"plain_text": f"CQ-{ref}"}]},
            "Tâche": {"type": "title", "title": [{"plain_text": title}]},
            "Catégorie": {"type": "select", "select": {"name": category}},
            "Mise en ligne": {"type": "select", "select": {"name": "Bloquant"}},
            "Section": multi(["Front", "Back"]),
            "Technos concernées": multi(technos or ALL),
            "Phase": multi([phase]),
            "Outils requis": multi(tools or ["Code"]),
        },
    }


class Env:
    """Run the CLI with a temporary cache and the Notion variables set or unset."""

    def __init__(self, test, with_notion=True):
        self.tmp = tempfile.TemporaryDirectory()
        test.addCleanup(self.tmp.cleanup)
        env = {"XDG_CACHE_HOME": self.tmp.name}
        if with_notion:
            env.update({"NOTION_TOKEN": "t", "GM_CQA_REFERENCE": "0123456789abcdef0123456789abcdef"})
        patcher = mock.patch.dict(os.environ, env, clear=True)
        patcher.start()
        test.addCleanup(patcher.stop)

    def run(self, argv, client=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cqa_devrules.main(argv, client=client)
        return code, out.getvalue(), err.getvalue()


class FakeClient:
    def __init__(self, pages, error=None):
        self.pages, self.error, self.calls = pages, error, 0

    def database(self, object_id):
        self.calls += 1
        if self.error:
            raise self.error
        return {"data_sources": [{"id": "ds"}]}

    def query_data_source(self, ds_id):
        return self.pages


class ShowTest(unittest.TestCase):
    def test_refreshes_a_missing_cache_and_prints_dev_rules_only(self):
        env = Env(self)
        client = FakeClient([page(1, "Keep me"), page(2, phase="Recette J-30")])
        code, out, _ = env.run(["show", "--stack", "vue"], client)
        self.assertEqual(code, 0)
        self.assertIn("CQ-1 Keep me", out)
        self.assertNotIn("CQ-2", out)
        self.assertTrue(cqa_devrules.cache_path().is_file())

    def test_second_call_uses_the_cache(self):
        env = Env(self)
        client = FakeClient([page(1)])
        env.run(["show", "--stack", "vue"], client)
        env.run(["show", "--stack", "vue"], client)
        self.assertEqual(client.calls, 1)

    def test_without_category_tolerates_case_and_accents(self):
        env = Env(self)
        client = FakeClient([page(1, category="SEO / GEO"), page(2, category="SÉCURITÉ")])
        _, out, _ = env.run(["show", "--stack", "vue", "--without-category", "seo-geo"], client)
        self.assertNotIn("CQ-1 ", out)
        self.assertIn("CQ-2 ", out)

    def test_json_output(self):
        env = Env(self)
        _, out, _ = env.run(["show", "--stack", "laravel", "--scope", "B", "--json"], FakeClient([page(1)]))
        self.assertEqual([rule["ref"] for rule in json.loads(out)], [1])

    def test_no_cache_and_no_variables_is_exit_3(self):
        env = Env(self, with_notion=False)
        code, out, err = env.run(["show", "--stack", "vue"])
        self.assertEqual(code, 3)
        self.assertEqual(out, "")
        self.assertIn("indisponibles", err)

    def test_stale_cache_is_kept_when_notion_fails(self):
        env = Env(self)
        env.run(["show", "--stack", "vue"], FakeClient([page(1)]))
        cache = cqa_devrules.read_cache(cqa_devrules.cache_path())
        cache["fetched_at"] = 1
        cqa_devrules.cache_path().write_text(json.dumps(cache))
        broken = FakeClient([], error=NotionError(500, "x", "down"))
        code, out, err = env.run(["show", "--stack", "vue"], broken)
        self.assertEqual(code, 0)
        self.assertIn("CQ-1 ", out)
        self.assertIn("périmé", err)

    def test_template_without_data_source_is_exit_3_not_a_traceback(self):
        env = Env(self)
        client = FakeClient([])
        client.database = lambda object_id: {"data_sources": []}
        code, _, err = env.run(["show", "--stack", "vue"], client)
        self.assertEqual(code, 3)
        self.assertTrue(err)

    def test_unwritable_cache_still_prints_the_rules(self):
        env = Env(self)
        blocker = Path(env.tmp.name) / "gm"
        blocker.write_text("a file where the cache folder should be")
        code, out, err = env.run(["show", "--stack", "vue"], FakeClient([page(1)]))
        self.assertEqual(code, 0)
        self.assertIn("CQ-1 ", out)
        self.assertIn("Cache non écrit", err)

    def test_changed_overrides_or_reference_make_the_cache_stale(self):
        overrides = {"include": {}, "exclude": {1: "x"}}
        self.assertNotEqual(devrules.cache_key(overrides, "a"), devrules.cache_key(overrides, "b"))
        self.assertNotEqual(devrules.cache_key(overrides, "a"), devrules.cache_key({}, "a"))
        cache = devrules.build_cache([], overrides, key="k1")
        self.assertTrue(devrules.is_fresh(cache, 1, key="k1"))
        self.assertFalse(devrules.is_fresh(cache, 1, key="k2"))


class MissingReferenceTest(unittest.TestCase):
    def test_cache_age_alone_decides_when_the_reference_is_unset(self):
        env = Env(self)
        env.run(["show", "--stack", "vue"], FakeClient([page(1)]))
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("GM_CQA_REFERENCE", None)
            os.environ.pop("NOTION_TOKEN", None)
            code, out, err = env.run(["show", "--stack", "vue"])
        self.assertEqual(code, 0)
        self.assertIn("CQ-1 ", out)
        self.assertEqual(err, "")


class RefreshTest(unittest.TestCase):
    def test_refresh_prints_the_count(self):
        env = Env(self)
        code, out, _ = env.run(["refresh"], FakeClient([page(1), page(2, phase="MEL J0")]))
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["rules"], 1)


if __name__ == "__main__":
    unittest.main()
