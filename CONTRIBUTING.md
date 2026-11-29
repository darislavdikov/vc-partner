# Contributing to vc-partner

Thanks for helping make the partner sharper. You don't need to write code to contribute. Most of the value is in the rules, the questions and the test cases.

## Ways to help

| You want to… | Do this |
|---|---|
| Report a review that went wrong (unfair verdict, invented fact, a question that missed) | Open an issue with **Bad review**. Paste the smallest part of the conversation that shows it, and remove anything private. |
| Suggest a new rule, question, red flag or source | Open an issue with **Rule or question suggestion**. Say what investors actually do and cite a public source with a date. |
| Report a broken install, build or command | Open an issue with **Bug**. |
| Discuss an idea before it is a proposal | Start a thread in **Discussions**. |
| Change the skill yourself | Open a pull request (steps below). |

Never paste a real founder's confidential idea into an issue. Describe the pattern, or write a made-up example.

## Making a change

1. Fork the repository and create a branch from `main`.
2. Make your change. Where things live:
   - `skills/vc-partner/SKILL.md`: the workflow, commands and setup check.
   - `skills/vc-partner/references/`: the rules: pillars (`checklist.md`), grading and verdict caps (`grading.md`), the startup-vs-business gate (`startup-vs-business.md`), consistency rules, red flags, partner voice and sources.
   - `skills/vc-partner/templates/`: the shape of every output (memo, homework, dossier, grade block).
   - `agents/grader.md`: the separate grader used in Claude Code.
   - `evals/cases/`: test cases. Each one has an `input.md` (the founder's chat) and an `expect.md` (Must / Must not).
3. Run the checks. They make no model calls and cost nothing:

   ```bash
   python3 tools/lint_skill.py skills/vc-partner
   python3 tools/build.py
   python3 -m unittest discover -s tests
   ```

4. If your change alters how ideas are graded or classified, add or update an eval case in `evals/cases/` that shows the new behaviour.
5. Open a pull request and fill in the template.

## Rules for rule changes

The skill's value is that it is fair and that it never makes things up. Pull requests that change grading are checked against these:

- **Never invent facts about the founder.** Anything the founder did not say stays `MISSING`.
- **Don't kill future Airbnbs.** Judge the mature model, not the first wedge. Don't demand traction or a moat at idea stage.
- **A good business is not a failure.** "Not venture-shaped" is a classification, never a put-down.
- **Cite public, dated sources** for claims about what investors do. Add them to `references/sources.md`. Rewrite ideas in your own words; never copy text from someone else.
- **Write in plain language.** Short sentences, no jargon that a first-time founder wouldn't know.

## Running the live evals (optional)

`python3 evals/run_evals.py --runs 1` runs every case through the Claude CLI on Opus and has Opus judge the result. It costs real money: about $50 for all 14 cases. Use `--case NAME` to run a single case. Contributors don't need to run it. The maintainer runs it before each release.

## Review and licence

The maintainer reviews every pull request. By contributing you agree that your contribution is licensed under the MIT licence of this repository. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).
