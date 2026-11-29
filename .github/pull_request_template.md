## What this changes

<!-- One or two sentences. Link the issue if there is one: Fixes #... -->

## Why

<!-- For a rule change: what investors actually do, with a public, dated source. -->

## Checklist

- [ ] `python3 tools/lint_skill.py skills/vc-partner` passes
- [ ] `python3 tools/build.py` passes
- [ ] `python3 -m unittest discover -s tests` passes
- [ ] If grading or classification changed, an eval case in `evals/cases/` shows the new behaviour
- [ ] No facts are invented about founders, and nothing confidential is included
- [ ] Any new source is listed with its date in `skills/vc-partner/references/sources.md`
