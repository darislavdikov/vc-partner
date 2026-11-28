import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.lint_skill import (  # noqa: E402
    BANNED_PHRASES,
    CC_ONLY_FIELDS,
    CLASSIFICATIONS,
    GRADES,
    VERDICTS,
    lint,
)

GOOD = ROOT / "tests" / "fixtures" / "good"


class LintTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.skill = Path(self._tmp.name) / "skill"
        shutil.copytree(GOOD, self.skill)

    def tearDown(self):
        self._tmp.cleanup()

    # helpers
    def read(self, rel):
        return (self.skill / rel).read_text(encoding="utf-8")

    def write(self, rel, text):
        (self.skill / rel).write_text(text, encoding="utf-8")

    def set_frontmatter(self, extra_lines):
        text = self.read("SKILL.md")
        self.write("SKILL.md", text.replace("---\n\n", extra_lines + "---\n\n", 1))

    def assertError(self, errors, fragment):
        self.assertTrue(
            any(fragment in e for e in errors),
            "expected an error containing %r, got %r" % (fragment, errors),
        )

    # tests
    def test_clean_fixture_passes(self):
        self.assertEqual(lint(GOOD), [])
        self.assertEqual(lint(GOOD, portable=True), [])

    def test_missing_skill_md(self):
        (self.skill / "SKILL.md").unlink()
        self.assertError(lint(self.skill), "SKILL.md")

    def test_missing_name_frontmatter(self):
        text = self.read("SKILL.md").replace("name: vc-partner\n", "")
        self.write("SKILL.md", text)
        self.assertError(lint(self.skill), "name")

    def test_missing_description_frontmatter(self):
        text = re.sub(r"description:.*\n", "", self.read("SKILL.md"))
        self.write("SKILL.md", text)
        self.assertError(lint(self.skill), "description")

    def test_long_description(self):
        text = re.sub(
            r"description:.*\n", "description: " + "x" * 201 + "\n", self.read("SKILL.md")
        )
        self.write("SKILL.md", text)
        self.assertError(lint(self.skill), "description too long")

    def test_description_at_limit_passes(self):
        text = re.sub(
            r"description:.*\n", "description: " + "x" * 200 + "\n", self.read("SKILL.md")
        )
        self.write("SKILL.md", text)
        self.assertEqual(lint(self.skill), [])

    def test_block_scalar_description_rejected(self):
        for indicator in (">", "|", ">-", "|-"):
            with self.subTest(indicator=indicator):
                text = re.sub(
                    r"description:.*\n",
                    "description: %s\n  Folded text on the next line.\n" % indicator,
                    GOOD.joinpath("SKILL.md").read_text(encoding="utf-8"),
                )
                self.write("SKILL.md", text)
                self.assertError(lint(self.skill), "description must be on one line")

    def test_portable_rejects_model_field(self):
        self.set_frontmatter("model: opus\n")
        self.assertError(lint(self.skill, portable=True), "claude-code-only field")
        # Allowed in the normal (Claude Code) build.
        self.assertEqual(lint(self.skill), [])

    def test_portable_rejects_every_cc_only_field(self):
        for field in CC_ONLY_FIELDS:
            with self.subTest(field=field):
                shutil.rmtree(self.skill)
                shutil.copytree(GOOD, self.skill)
                self.set_frontmatter("%s: x\n" % field)
                errors = lint(self.skill, portable=True)
                self.assertError(errors, "claude-code-only field")
                self.assertError(errors, field)

    def test_missing_reference(self):
        text = self.read("SKILL.md") + "\nSee references/nope.md and templates/gone.md.\n"
        self.write("SKILL.md", text)
        errors = lint(self.skill)
        self.assertError(errors, "missing file")
        self.assertError(errors, "references/nope.md")
        self.assertError(errors, "templates/gone.md")

    def test_missing_pillar_P9(self):
        text = self.read("references/checklist.md").replace("## P9 ", "## Pillar nine ")
        self.write("references/checklist.md", text)
        self.assertError(lint(self.skill), "## P9 ")

    def test_P1_not_satisfied_by_P10(self):
        text = self.read("references/checklist.md").replace("## P1 ", "## X1 ")
        self.write("references/checklist.md", text)
        errors = lint(self.skill)
        self.assertEqual(len(errors), 1, errors)
        self.assertError(errors, "## P1 ")

    def test_missing_C17(self):
        text = self.read("references/consistency-rules.md").replace("| C17 |", "| X17 |")
        self.write("references/consistency-rules.md", text)
        self.assertError(lint(self.skill), "| C17 |")

    def test_missing_test_letter(self):
        text = self.read("references/startup-vs-business.md").replace("| E |", "| X |")
        self.write("references/startup-vs-business.md", text)
        errors = lint(self.skill)
        self.assertEqual(len(errors), 1, errors)
        self.assertError(errors, "| E |")

    def test_missing_classification_label(self):
        text = self.read("references/startup-vs-business.md").replace(
            "Structural dead end", "Dead end"
        )
        self.write("references/startup-vs-business.md", text)
        self.assertError(lint(self.skill), "Structural dead end")

    def test_missing_verdict_and_grade(self):
        text = self.read("references/grading.md").replace("Reshape", "Rework").replace(
            "Blindspot", "Gap"
        )
        self.write("references/grading.md", text)
        errors = lint(self.skill)
        self.assertError(errors, "Reshape")
        self.assertError(errors, "Blindspot")

    def test_missing_required_reference_file(self):
        (self.skill / "references" / "grading.md").unlink()
        self.assertError(lint(self.skill), "missing file")

    def test_banned_phrase_in_template(self):
        self.write("templates/memo.md", self.read("templates/memo.md") + "\nThat could work.\n")
        errors = lint(self.skill)
        self.assertError(errors, "that could work")
        self.assertError(errors, "templates/memo.md")

    def test_banned_phrase_across_line_wrap(self):
        self.write("templates/memo.md", self.read("templates/memo.md") + "\nThat could\nwork.\n")
        self.assertError(lint(self.skill), "that could work")

    def test_banned_phrase_whole_phrase_only(self):
        self.write("templates/memo.md", self.read("templates/memo.md") + "\nUninterestingly flat.\n")
        self.assertEqual(lint(self.skill), [])

    def test_skill_md_too_long(self):
        self.write("SKILL.md", self.read("SKILL.md") + "line\n" * 500)
        self.assertError(lint(self.skill), "500")

    def test_constants_verbatim(self):
        self.assertEqual(
            CC_ONLY_FIELDS,
            ("model", "effort", "context", "agent", "argument-hint", "disable-model-invocation"),
        )
        self.assertEqual(
            BANNED_PHRASES,
            (
                "interesting",
                "you might consider",
                "that could work",
                "great question",
                "it depends",
                "let me play devil's advocate",
                "there are many ways to think about this",
                "I can see why you'd think that",
            ),
        )
        self.assertEqual(
            CLASSIFICATIONS,
            (
                "Venture-shaped thesis",
                "Venture-shaped if reshaped",
                "Good business: bootstrap",
                "Needs customer discovery",
                "Structural dead end",
                "Undetermined, need X",
            ),
        )
        self.assertEqual(
            VERDICTS,
            (
                "Greenlight / deep-dive",
                "Test riskiest assumptions",
                "Reshape",
                "Bootstrap instead",
                "Pivot / stop",
            ),
        )
        self.assertEqual(GRADES, ("Solid", "Weak", "Blindspot", "Red flag", "Contradicts"))


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools" / "lint_skill.py"), *args],
            capture_output=True,
            text=True,
        )

    def test_cli_clean_exits_0(self):
        result = self.run_cli(str(GOOD), "--portable")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout, "")

    def test_cli_errors_exit_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli(tmp)
        self.assertEqual(result.returncode, 1)
        self.assertIn("SKILL.md", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
