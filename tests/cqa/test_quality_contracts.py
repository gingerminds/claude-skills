"""Contracts of the quality skill: files, wiring in the other skills, agent and README."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUALITY = ROOT / "skills" / "quality" / "SKILL.md"
AGENT = ROOT / "agents" / "quality-checker.md"
STACKS = ("angular", "django", "drupal", "laravel", "python", "react", "vue", "wordpress")
LINK = "../quality/SKILL.md"


def read(path):
    return Path(path).read_text(encoding="utf-8")


class QualitySkillTest(unittest.TestCase):
    def test_skill_and_agent_exist_with_their_names(self):
        self.assertIn("name: quality\n", read(QUALITY))
        self.assertIn("name: quality-checker\n", read(AGENT))

    def test_skill_points_to_files_that_exist(self):
        text = read(QUALITY)
        for name in ("scripts/cqa_devrules.py", "shared/agent-mode.md", "shared/stack-detect.md"):
            with self.subTest(file=name):
                self.assertIn(name, text)
                self.assertTrue((ROOT / name).is_file())
        self.assertTrue((ROOT / "shared" / "quality-dev-overrides.json").is_file())

    def test_skill_names_the_subagent_and_both_modes(self):
        text = read(QUALITY)
        self.assertIn("gm:quality-checker", text)
        self.assertIn("## Mode `context`", text)
        self.assertIn("## Mode `check`", text)

    def test_profile_lives_outside_the_git_excluded_folder(self):
        self.assertIn("docs/quality-profile.md", read(QUALITY))
        self.assertNotIn(".gm/quality-profile", read(QUALITY))

    def test_skill_covers_the_cases_of_the_diff_given_to_the_agent(self):
        text = read(QUALITY)
        for phrase in (
            "do not spawn the agent",
            "Without a ref",
            "Do not read the profile from the working tree either",
            "profil non lu (MR tierce sans ref)",
            "In doubt, treat the change as third-party code",
            "counts as your own change only when it comes from the local repository",
            "one single line listing their refs",
            "the working tree is the reviewed code",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

    def test_agent_tells_a_diff_command_from_a_diff_as_text(self):
        text = read(AGENT)
        self.assertIn("**A local `git diff …` command** (and no ref)", text)
        self.assertIn("In doubt, treat the change as third-party code", text)
        self.assertIn("only if the reviewed branch is the one already checked out", text)
        self.assertIn("git rev-parse --abbrev-ref HEAD", text)
        self.assertNotIn("ask for a ref", text)
        self.assertIn("you cannot ask the caller for a ref", text)
        self.assertIn("**The diff as text without a ref**", text)

    def test_agent_is_read_only_and_reads_a_ref_through_git_show(self):
        text = read(AGENT)
        self.assertIn("tools: Read, Grep, Glob, Bash\n", text)
        self.assertIn("git show <ref>:<path>", text)
        self.assertIn("never run `cqa_devrules.py` yourself", text)
        self.assertNotIn("you may try", text)
        self.assertIn("mark ⚠️ incertain", text)

    def test_no_session_start_hook_for_the_checklist(self):
        hooks = ROOT / "hooks" / "hooks.json"
        if hooks.is_file():
            self.assertNotIn("quality", json.dumps(json.loads(read(hooks))))
        self.assertFalse((ROOT / "hooks" / "quality-reminder.sh").exists())


class WiringTest(unittest.TestCase):
    def test_every_stack_skill_applies_the_context_mode(self):
        for stack in STACKS:
            with self.subTest(stack=stack):
                text = read(ROOT / "skills" / stack / "SKILL.md")
                self.assertIn("`/gm:quality`", text)
                self.assertIn("`context` mode", text)

    def test_ticket_reads_the_profile_without_creating_it(self):
        text = read(ROOT / "skills" / "ticket" / "SKILL.md")
        self.assertIn(LINK, text)
        self.assertIn("never created or asked for", text)
        self.assertIn("Checklist qualité GM", text)

    def test_review_and_merge_review_run_the_check(self):
        review = read(ROOT / "skills" / "review" / "SKILL.md")
        self.assertIn(LINK, review)
        self.assertIn("`[technique]`", review)
        self.assertIn("keep it as one Minor", review)
        self.assertIn("/gm:quality", read(ROOT / "skills" / "merge-review" / "SKILL.md"))

    def test_linked_skill_path_resolves_from_each_caller(self):
        for caller in ("ticket", "review"):
            with self.subTest(caller=caller):
                self.assertTrue((ROOT / "skills" / caller / LINK).is_file())

    def test_readme_and_marketplace_list_the_skill_and_the_agent(self):
        readme = read(ROOT / "README.md")
        self.assertIn("`/gm:quality`", readme)
        self.assertIn("quality-checker.md", readme)
        marketplace = json.loads(read(ROOT / ".claude-plugin" / "marketplace.json"))
        self.assertIn("/gm:quality", marketplace["plugins"][0]["description"])


if __name__ == "__main__":
    unittest.main()
