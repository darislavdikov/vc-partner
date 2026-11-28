#!/usr/bin/env python3
"""Structure linter for the vc-partner skill (Python 3.9, stdlib only).

Usage: python3 tools/lint_skill.py <skill_dir> [--portable]
Prints one error per line and exits 1 if there are errors.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

# Constants, verbatim from Global Constraints.
CC_ONLY_FIELDS = (
    "model",
    "effort",
    "context",
    "agent",
    "argument-hint",
    "disable-model-invocation",
)
BANNED_PHRASES = (
    "interesting",
    "you might consider",
    "that could work",
    "great question",
    "it depends",
    "let me play devil's advocate",
    "there are many ways to think about this",
    "I can see why you'd think that",
)
CLASSIFICATIONS = (
    "Venture-shaped thesis",
    "Venture-shaped if reshaped",
    "Good business: bootstrap",
    "Needs customer discovery",
    "Structural dead end",
    "Undetermined, need X",
)
VERDICTS = (
    "Greenlight / deep-dive",
    "Test riskiest assumptions",
    "Reshape",
    "Bootstrap instead",
    "Pivot / stop",
)
GRADES = ("Solid", "Weak", "Blindspot", "Red flag", "Contradicts")

DESCRIPTION_MAX = 200
SKILL_MD_MAX_LINES = 500
BLOCK_SCALAR_INDICATORS = (">", "|", ">-", "|-")

_PATH_RE = re.compile(r"(?<![\w/.-])((?:references|templates)/[A-Za-z0-9_\-/]+(?:\.[A-Za-z0-9]+)?)")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    """Return the `key: value` pairs of the leading `---` block, or None if absent."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line and not line.startswith((" ", "\t", "#")):
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip().strip("\"'")
    return None


def _read(skill_dir: Path, rel: str, errors: list[str]) -> str | None:
    path = skill_dir / rel
    if not path.is_file():
        errors.append("missing file: %s" % rel)
        return None
    return path.read_text(encoding="utf-8")


def check_skill_md(skill_dir: Path, portable: bool = False) -> list[str]:
    errors: list[str] = []
    text = _read(skill_dir, "SKILL.md", errors)
    if text is None:
        return errors
    fm = parse_frontmatter(text)
    if fm is None:
        return ["SKILL.md: no frontmatter block"]
    for key in ("name", "description"):
        if not fm.get(key):
            errors.append("SKILL.md: frontmatter missing %s" % key)
    desc = fm.get("description", "")
    if desc in BLOCK_SCALAR_INDICATORS:
        errors.append("SKILL.md: description must be on one line (no YAML block scalar)")
    if len(desc) > DESCRIPTION_MAX:
        errors.append(
            "SKILL.md: description too long (%d > %d chars)" % (len(desc), DESCRIPTION_MAX)
        )
    if portable:
        for field in CC_ONLY_FIELDS:
            if field in fm:
                errors.append("SKILL.md: claude-code-only field in portable build: %s" % field)
    for rel in sorted(set(_PATH_RE.findall(text))):
        if not (skill_dir / rel).exists():
            errors.append("SKILL.md: missing file %s" % rel)
    n_lines = len(text.splitlines())
    if n_lines > SKILL_MD_MAX_LINES:
        errors.append("SKILL.md: %d lines (max %d)" % (n_lines, SKILL_MD_MAX_LINES))
    return errors


def check_checklist(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    rel = "references/checklist.md"
    text = _read(skill_dir, rel, errors)
    if text is not None:
        for i in range(1, 15):
            if not re.search(r"^## P%d\s" % i, text, re.M):
                errors.append("%s: missing heading '## P%d '" % (rel, i))
    return errors


def check_consistency_rules(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    rel = "references/consistency-rules.md"
    text = _read(skill_dir, rel, errors)
    if text is not None:
        for i in range(1, 20):
            if not re.search(r"\|\s*C%d\s*\|" % i, text):
                errors.append("%s: missing row '| C%d |'" % (rel, i))
    return errors


def check_startup_vs_business(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    rel = "references/startup-vs-business.md"
    text = _read(skill_dir, rel, errors)
    if text is not None:
        for letter in "ABCDEFGH":
            if not re.search(r"\|\s*%s\s*\|" % letter, text):
                errors.append("%s: missing test row '| %s |'" % (rel, letter))
        for label in CLASSIFICATIONS:
            if label not in text:
                errors.append("%s: missing classification '%s'" % (rel, label))
    return errors


def check_grading(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    rel = "references/grading.md"
    text = _read(skill_dir, rel, errors)
    if text is not None:
        for label in VERDICTS:
            if label not in text:
                errors.append("%s: missing verdict '%s'" % (rel, label))
        for label in GRADES:
            if label not in text:
                errors.append("%s: missing grade '%s'" % (rel, label))
    return errors


def find_banned_phrases(text: str) -> list[str]:
    """Banned phrases present in text (case-insensitive, whole phrase)."""
    text = text.replace("’", "'")
    return [
        p
        for p in BANNED_PHRASES
        if re.search(r"(?<!\w)%s(?!\w)" % re.escape(p).replace(r"\ ", r"\s+"), text, re.I)
    ]


def check_banned_phrases(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    for path in sorted((skill_dir / "templates").glob("*.md")):
        for phrase in find_banned_phrases(path.read_text(encoding="utf-8")):
            rel = path.relative_to(skill_dir).as_posix()
            errors.append("%s: banned phrase '%s'" % (rel, phrase))
    return errors


def lint(skill_dir: Path, portable: bool = False) -> list[str]:
    """Return a list of error strings; empty means the skill is clean."""
    skill_dir = Path(skill_dir)
    return (
        check_skill_md(skill_dir, portable)
        + check_checklist(skill_dir)
        + check_consistency_rules(skill_dir)
        + check_startup_vs_business(skill_dir)
        + check_grading(skill_dir)
        + check_banned_phrases(skill_dir)
    )


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--portable"]
    if len(args) != 1:
        print("usage: lint_skill.py <skill_dir> [--portable]", file=sys.stderr)
        return 2
    errors = lint(Path(args[0]), portable="--portable" in argv)
    for e in errors:
        print(e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
