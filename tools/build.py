#!/usr/bin/env python3
"""Portable build of the vc-partner skill (Python 3.9, stdlib only).

The Claude Code plugin uses skills/vc-partner/ as is. This tool makes the
portable ZIP for claude.ai and ChatGPT: Claude Code-only frontmatter fields
removed, agents/ and evals/ left out, root folder vc-partner/.

Usage: python3 tools/build.py [src_dir] [out_zip]
Defaults: skills/vc-partner -> dist/vc-partner-portable.zip
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

try:  # imported as tools.build (tests)
    from tools.lint_skill import CC_ONLY_FIELDS, lint
except ImportError:  # run as a script: tools/ is on sys.path
    from lint_skill import CC_ONLY_FIELDS, lint

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = ROOT / "skills" / "vc-partner"
DEFAULT_OUT = ROOT / "dist" / "vc-partner-portable.zip"
ZIP_ROOT = "vc-partner"
EXCLUDED_DIRS = ("agents", "evals")
JUNK = ("__pycache__", ".DS_Store")

_CC_KEY_RE = re.compile(r"^(?:%s)\s*:" % "|".join(re.escape(f) for f in CC_ONLY_FIELDS))


class BuildError(Exception):
    pass


def strip_cc_frontmatter(text: str) -> str:
    """Drop CC_ONLY_FIELDS lines from the leading frontmatter; leave the body alone."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].strip() != "---":
        return text
    out = [lines[0]]
    dropping = False
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return "".join(out + lines[i:])
        if _CC_KEY_RE.match(line):
            dropping = True
            continue
        if dropping and line[:1] in (" ", "\t"):
            continue  # continuation of a dropped multi-line value
        dropping = False
        out.append(line)
    return text  # unterminated frontmatter: leave it for the linter to report


def _ignore(src: Path):
    def ignore(directory, names):
        skip = {n for n in names if n in JUNK}
        if Path(directory) == src:
            skip |= {n for n in names if n in EXCLUDED_DIRS}
        return skip

    return ignore


def build_portable(src: Path, out_zip: Path) -> Path:
    """Stage, strip and lint the skill, then write the portable ZIP. Returns out_zip."""
    src, out_zip = Path(src).resolve(), Path(out_zip)
    if not (src / "SKILL.md").is_file():
        raise BuildError("no SKILL.md in %s" % src)
    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / ZIP_ROOT
        shutil.copytree(src, staged, ignore=_ignore(src))
        skill_md = staged / "SKILL.md"
        skill_md.write_text(
            strip_cc_frontmatter(skill_md.read_text(encoding="utf-8")), encoding="utf-8"
        )
        errors = lint(staged, portable=True)
        if errors:
            raise BuildError("portable lint failed:\n" + "\n".join(errors))
        out_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(p for p in staged.rglob("*") if p.is_file()):
                arcname = (Path(ZIP_ROOT) / path.relative_to(staged)).as_posix()
                info = zipfile.ZipInfo(arcname, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                zf.writestr(info, path.read_bytes())
    return out_zip


def main(argv: list[str]) -> int:
    if len(argv) > 2:
        print("usage: build.py [src_dir] [out_zip]", file=sys.stderr)
        return 2
    src = Path(argv[0]) if argv else DEFAULT_SRC
    out = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUT
    try:
        result = build_portable(src, out)
    except BuildError as e:
        print(e, file=sys.stderr)
        return 1
    print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
