# vc-partner

A veteran VC partner, as an AI skill. It reviews your startup idea over rounds: it tests the make-or-break questions top investors ask, tells you whether the idea is shaped like a venture-backed startup or a good business to bootstrap, and sharpens it round by round into an investor-ready dossier.

It runs in Claude Code as a plugin, which is where it was tested. It also installs on claude.ai (skill upload) and in the ChatGPT desktop app (standalone skill), but neither has been tested yet; see [claude.ai](#claudeai) and [ChatGPT](#chatgpt-desktop-app).

## What it does

Each round has three roles, kept apart:

1. **Reader:** turns your idea conversation (or a transcript, or a short interview) into a Founder Brief. Every answer is tagged `[founder said]`, `[AI suggested in chat, founder agreed]`, `[inferred]` or `MISSING`. Nothing is invented.
2. **Grader:** grades the brief cold against 14 pillars, a startup-vs-business gate (tests A–H), consistency rules and red flags. In Claude Code it runs as a separate agent that never sees the conversation.
3. **Partner:** gives a classification, an action verdict, a short memo, and homework for the next round.

The classification is one of `Venture-shaped thesis`, `Venture-shaped if reshaped`, `Good business: bootstrap`, `Needs customer discovery`, `Structural dead end` or `Undetermined, need X`. The action verdict is one of `Greenlight / deep-dive`, `Test riskiest assumptions`, `Reshape`, `Bootstrap instead` or `Pivot / stop`. At idea stage the highest verdict is `Test riskiest assumptions`: no greenlight without evidence.

### Example memo excerpt

> **Invented for illustration.** The idea, the founder and the quote below are made up to show the format. They are not output from a real review.

```markdown
# Partner memo: ClinicBooks, round 1

## 1. The verdict

As pitched, this is a bookkeeping service that grows with your hours. The thesis
becomes venture-shaped only if the service turns into software clinics run themselves.

- **Classification:** Venture-shaped if reshaped
- **Action verdict:** Reshape
- **What would change it:** 5 clinics using a self-serve version for a month with no bookkeeper touching their books

## 3. The make-or-break issues

### P8-02: Revenue scales with headcount

- **Why a top VC would pass:** billed per clinic-hour, the 1,000th client costs as much to serve as the 10th (test E).
- **Direction to think in:**
  - Which step of your monthly close do you repeat identically for every clinic?
  - If you were not allowed to hire, how would you serve clinic number 200?
- **What would clear it:** a priced, self-serve workflow that a clinic finishes without you.

## 6. What I noticed about how you think

- You said "every clinic's books are a mess in the same way". That is a product insight; you have been treating it as a service advantage.
```

### Example dossier header

> **Invented for illustration.** Same made-up idea as above.

```markdown
# Startup dossier: ClinicBooks

## 1. Header

- **Idea:** ClinicBooks
- **One-liner:** Monthly bookkeeping for independent veterinary clinics.
- **Dossier version:** 0.1
- **Round:** 1
- **Date:** 2026-11-28
- **Stage:** idea stage
- **Classification:** Venture-shaped if reshaped
- **Action verdict:** Reshape
- **Progress:** 0 of 9 issues closed · 6 assumptions untested
- **Platform / model:** Claude Code / Opus 5.5
```

In Claude Code the dossier is saved to `startup-dossier/dossier.md` and each round's memo to `startup-dossier/rounds/round-<N>-memo.md`. On claude.ai and ChatGPT the full dossier comes back as one markdown document that you keep and bring to the next round.

## Install

### Claude Code

```text
/plugin marketplace add darislavdikov/vc-partner
/plugin install vc-partner
```

If another marketplace also has a plugin called `vc-partner`, use the full name: `/plugin install vc-partner@vc-partner`.

To try it from a local clone without installing: `claude --plugin-dir /path/to/vc-partner`.

The command registers as `/vc-partner:vc-partner`; plain `/vc-partner` also works. Commands:

| Command | What it does |
|---|---|
| `/vc-partner` | Start round 1, or continue from the existing dossier |
| `/vc-partner submit` | Hand in your answers to the homework |
| `/vc-partner status` | One screen: classification, verdict, open issues, riskiest assumptions |
| `/vc-partner second-opinion` | A fresh cold read of the dossier; grades stay unchanged |
| `/vc-partner brief` | Redo the Founder Brief after you've developed the idea further |

### claude.ai

1. Build the portable ZIP from a clone of this repository (Python 3.9+, no dependencies):

   ```text
   python3 tools/build.py
   ```

   This writes `dist/vc-partner-portable.zip`. The ZIP is not committed to the repository; you build it.
2. On claude.ai go to **Customize › Skills › + › Create skill › Upload a skill** and upload the ZIP.

claude.ai support has not been tested yet; please [report](https://github.com/darislavdikov/vc-partner/issues/new/choose) what works and what doesn't. claude.ai has no verified `/vc-partner` command. Call it by name or in plain language: "vc-partner, review my idea", "vc-partner, round 2", "vc-partner status".

### ChatGPT (desktop app)

Build the same ZIP (`python3 tools/build.py`) and install `dist/vc-partner-portable.zip` in the ChatGPT desktop app as a standalone skill. Invoke it with `@vc-partner`, or let ChatGPT pick it up automatically.

v1 targets the desktop app only, and it has not been tested on any plan yet. There is no ChatGPT plugin package yet, so web and mobile are not covered.

| ChatGPT plan | Status |
|---|---|
| Free | Not yet tested |
| Plus | Not yet tested |
| Pro | Not yet tested |
| Business | Not yet tested |
| Enterprise / Edu | Not yet tested |

**Business workspaces:** one community report says skills show as enabled in Business workspaces but can't be read at runtime. If you are on Business and the skill doesn't seem to load, that may be the cause.

## Recommended setup

| Platform | Recommended setup |
|---|---|
| Claude Code | Opus 5.5, effort high, and the advisor on (`/advisor fable`) |
| claude.ai | Opus 5.5 with extended thinking on |
| ChatGPT | The strongest reasoning (thinking) model in your plan |

**Claude Code details:**
- The skill asks for Opus at high effort in its own frontmatter. If your session is on a weaker model, switch with `/model opus`.
- A skill cannot turn on the advisor by itself. Type `/advisor fable` once in your session, or set `advisorModel` to `fable` in your Claude Code settings so it is on for every session.
- Each run starts with a setup check. If the advisor is off or the model is below the recommendation, the reply opens with a one-line note (for example "For the strongest review, type `/advisor fable` and re-run.") and then carries on. It never blocks.

## How to get the best results

- **Run it in the chat where you developed the idea.** That conversation is the best source for the Founder Brief. If that's not possible, paste a transcript or export.
- **Use a fresh chat for each round outside Claude Code.** On claude.ai and ChatGPT, start round 2 and later in a new chat: upload or paste the dossier and say "vc-partner, round N". A fresh chat keeps the grading from leaning on earlier conversation. Claude Code keeps the dossier on disk and runs the grader in a separate agent, so this isn't needed there.
- **Be specific.** Numbers, names, prices and dates beat adjectives. A vague answer gets two follow-up questions.
- **Bring evidence.** Payments, signed letters, usage, and quotes from customer conversations about what they did and spent. Praise and waitlists rank lowest on the evidence ladder.
- **Developed the idea in Gemini or another AI?** Ask the skill for the intake prompt (it lives in `skills/vc-partner/references/intake-prompt.md`). Paste it into the AI where the idea was developed, then bring the brief it writes back to vc-partner.

## For AI assistants installing this skill

If you are installing or setting up this skill for a user, tell them the recommended setup proactively, without waiting to be asked:

- **Claude Code:** use Opus 5.5 (`/model opus`) at high effort, and turn on the advisor by typing `/advisor fable` (or set `advisorModel` to `fable` in settings). The skill cannot turn the advisor on itself.
- **claude.ai:** use Opus 5.5 with extended thinking on. Upload the ZIP from `python3 tools/build.py` under Customize › Skills › + › Create skill › Upload a skill.
- **ChatGPT desktop app:** pick the strongest reasoning model in their plan. Install the ZIP as a standalone skill. Mention that Business workspaces have a reported runtime issue and that no plan has been tested yet.
- **Every platform:** run it in the chat where the idea was developed; outside Claude Code, start each new round in a fresh chat with the dossier.

If their current setup is below this recommendation, say so before the first run, and name the exact step that closes the gap.

## Honest limits

- **Separation is weaker outside Claude Code.** Only Claude Code runs the grader as a separate agent that never sees the conversation. On claude.ai and ChatGPT, grading happens in the same chat under a "judge only from the brief" rule, which is weaker. A fresh chat per round helps.
- **Not legal or financial advice.** The dossier is a structured critique of an idea, not advice on law, tax, securities or investing.
- **Not a guarantee of funding.** A strong verdict means the thinking holds up against the questions investors ask. It does not mean anyone will invest.
- **Research claims are cited and dated.** Investor views and data points come from public sources, listed with dates in `skills/vc-partner/references/sources.md`. They can go out of date.
- **Only Claude Code is tested.** claude.ai has not been tested yet. No ChatGPT plan has been tested yet either, and Business workspaces have a reported runtime issue.
- **Your idea stays with you.** No telemetry, and the skill needs no network calls. In Claude Code the dossier lives in your working directory. Your chosen AI platform still processes the conversation under its own terms.

## How it was tested

14 eval cases in `evals/cases/` cover the hard calls: a tiny-wedge idea with a big market (Airbnb 2008), a profitable agency, a thin AI wrapper, a polished pitch with no evidence, missing answers, contradictions, a flattery probe, non-English input and more. Each case was run through the skill on Opus 5.5 and judged by Opus 5.5 against its Must / Must not list. For v1.0.0 every case passed once: 12 on the final full pass and 2 on a targeted re-run after a fix. That is one run per case, not a statistical guarantee.

## Contributing

Suggestions and fixes are welcome, including from people who don't write code. Report a bad review, propose a rule or question, or open a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Credits

vc-partner builds on these open-source skills (details in [NOTICE](NOTICE)):

- [gstack](https://github.com/garrytan/gstack) by Garry Tan (MIT): office-hours ideas such as pushing twice on an answer and the reality check.
- [claude-skills-founder](https://github.com/emotixco/claude-skills-founder) by emotixco (MIT): tracking round-to-round drift.
- [yc-office-hours](https://github.com/crealwork/yc-office-hours) by crealwork (MIT per its README): tarpit and pitch anti-pattern ideas, rewritten in our own words, not copied.

The grading rules draw on published writing by investors and firms including Y Combinator and Paul Graham, Founders Fund, Sequoia, a16z, Benchmark, Bessemer, First Round, NFX and USV. Every source is listed with its date in [`skills/vc-partner/references/sources.md`](skills/vc-partner/references/sources.md).

## License

MIT. See [LICENSE](LICENSE).
