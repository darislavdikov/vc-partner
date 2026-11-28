import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tools.build import BuildError, build_portable, strip_cc_frontmatter  # noqa: E402
from tools.lint_skill import CC_ONLY_FIELDS, parse_frontmatter  # noqa: E402

GOOD = ROOT / "tests" / "fixtures" / "good"

CC_SKILL_MD = """---
name: vc-partner
description: A skill.
model: opus
effort: high
---

# Body

The model: line in the body must stay.
effort: high is fine here too.
"""


class StripTest(unittest.TestCase):
    def test_strip_removes_only_cc_fields(self):
        out = strip_cc_frontmatter(CC_SKILL_MD)
        fm = parse_frontmatter(out)
        self.assertEqual(fm, {"name": "vc-partner", "description": "A skill."})
        self.assertIn("The model: line in the body must stay.\n", out)
        self.assertIn("effort: high is fine here too.\n", out)
        self.assertNotIn("model: opus", out)

    def test_strip_removes_every_cc_field(self):
        extra = "".join("%s: x\n" % f for f in CC_ONLY_FIELDS)
        text = "---\nname: n\n%sdescription: d\n---\nbody\n" % extra
        self.assertEqual(strip_cc_frontmatter(text), "---\nname: n\ndescription: d\n---\nbody\n")

    def test_strip_drops_multiline_cc_value(self):
        text = "---\nname: n\nargument-hint: >\n  some text\n  more text\ndescription: d\n---\nbody\n"
        self.assertEqual(strip_cc_frontmatter(text), "---\nname: n\ndescription: d\n---\nbody\n")

    def test_strip_without_frontmatter_is_noop(self):
        text = "# No frontmatter\nmodel: opus\n"
        self.assertEqual(strip_cc_frontmatter(text), text)


class BuildTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.src = tmp / "src" / "vc-partner"
        shutil.copytree(GOOD, self.src)
        # Make the source look like the real Claude Code skill.
        skill_md = self.src / "SKILL.md"
        skill_md.write_text(
            skill_md.read_text(encoding="utf-8").replace(
                "---\n\n", "model: opus\neffort: high\n---\n\n", 1
            ),
            encoding="utf-8",
        )
        (self.src / "agents").mkdir()
        (self.src / "agents" / "second-opinion.md").write_text("agent\n", encoding="utf-8")
        (self.src / "evals").mkdir()
        (self.src / "evals" / "cases.json").write_text("[]\n", encoding="utf-8")
        self.out = tmp / "dist" / "vc-partner-portable.zip"

    def tearDown(self):
        self._tmp.cleanup()

    def names(self):
        with zipfile.ZipFile(self.out) as zf:
            return zf.namelist()

    def test_zip_root_is_vc_partner(self):
        self.assertEqual(build_portable(self.src, self.out), self.out)
        names = self.names()
        self.assertIn("vc-partner/SKILL.md", names)
        self.assertIn("vc-partner/references/checklist.md", names)
        self.assertTrue(all(n.startswith("vc-partner/") for n in names), names)

    def test_zip_has_no_agents_dir(self):
        build_portable(self.src, self.out)
        names = self.names()
        self.assertFalse([n for n in names if n.startswith("vc-partner/agents/")], names)
        self.assertFalse([n for n in names if n.startswith("vc-partner/evals/")], names)

    def test_zip_skill_md_is_stripped(self):
        build_portable(self.src, self.out)
        with zipfile.ZipFile(self.out) as zf:
            fm = parse_frontmatter(zf.read("vc-partner/SKILL.md").decode("utf-8"))
        self.assertEqual(set(fm), {"name", "description"})
        # Source is untouched.
        self.assertIn("model: opus", (self.src / "SKILL.md").read_text(encoding="utf-8"))

    def test_build_fails_when_lint_fails(self):
        (self.src / "references" / "grading.md").unlink()
        with self.assertRaises(BuildError) as cm:
            build_portable(self.src, self.out)
        self.assertIn("grading.md", str(cm.exception))
        self.assertFalse(self.out.exists())

    def test_cli_builds_zip(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "build.py"), str(self.src), str(self.out)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("vc-partner/SKILL.md", self.names())

    def test_cli_lint_failure_exits_1(self):
        (self.src / "references" / "grading.md").unlink()
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "build.py"), str(self.src), str(self.out)],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("grading.md", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
