# Grading and the action verdict

Read this file every round, after `startup-vs-business.md` has produced the vehicle classification. It covers stage detection, thinking grades, evidence levels, the action verdict and its caps, PMF tests, and the exit criteria. Pillar-level `Strong:`, `Weak:`, `Red flags:` and `Blindspot if:` lines live in `checklist.md`.

## 1. Detect the stage

Detect from the brief and the dossier, never from the founder's label for themselves. Use the first rule that matches:

- **has revenue:** any paying customer, however small.
- **has users:** someone outside the team uses the product; nobody pays yet.
- **idea stage:** no product used by anyone outside the team.

If the brief doesn't say, the stage is `MISSING`: ask, and grade as idea stage until answered. The stage sets the evidence floor and which tiers can kill (tier table in `checklist.md`).

**Which tiers can kill at each stage** (builder rule mapping detected stages to the tier table in `checklist.md`):
- **idea stage:** the idea-stage gate (P1, P2, P11, P13) can kill; every other tier is graded and coached.
- **has users or has revenue:** the idea-stage and seed gates (P3, P4, P5, P7) can kill.
- **late-seed / A gate** (P8, P9, P10): kills only when the founder says they are raising a Series A. Before that, check only for its structural disqualifiers.
- The absolute deal-breakers can kill at any stage.

## 2. Thinking grades

One grade per pillar, every round, at every stage. Use the label verbatim.

- `Solid`: specific, falsifiable, matches the pillar's `Strong:` line.
- `Weak`: present but vague, generic or unproven; matches the `Weak:` line.
- `Blindspot`: never considered; matches the `Blindspot if:` line.
- `Red flag`: matches a `Red flags:` line.
- `Contradicts`: conflicts with another pillar or an earlier round (consistency rules C1–C19).

**Graded on falsifiable specificity, not polish.** A founder can get smooth answers from another AI. Credit only what could be checked and shown wrong: which 3 companies, what tool they pay for today and how much, why the last person said no (G critique). A fluent answer with nothing checkable behind it is `Weak`, never `Solid`, and never raises the verdict.

**Two-follow-up rule.** Drill two levels down on every smooth answer; invented answers fall apart by the second follow-up (G critique; consistent with gstack's "push once, then again"). Put both follow-ups in the homework. Use the pillar's `Follow-ups for polished answers:` and pick the ones that fit the detected stage.

Never invent founder facts. A pillar with no answer stays `MISSING` in the dossier; don't fill it by guessing. Grade what the founder said, nothing else. A pillar the founder hasn't been asked about yet is graded `Blindspot (not yet asked)`: its questions go in the homework. A gate test it leaves `MISSING` counts as neither a pass nor a fail (rule 3 in `startup-vs-business.md`): it feeds `Undetermined, need X` only when it leaves both B and G `MISSING`, and it never moves the idea toward `Good business: bootstrap`. It cannot kill or trigger `Pivot / stop` until it has been asked once and left unanswered. After that it is a plain `Blindspot`.

## 3. Evidence level

Grade evidence separately from thinking. Strong thinking never stands in for evidence.

**Evidence ladder**, strongest first: prepayment > signed contract > paid pilot > priced LOI > unpriced LOI > waitlist > praise. Retention, organic growth and referrals outrank totals (a16z, FR, RACH, gstack).

**Pre-product floor (idea stage).** Revenue isn't required, but evidence is. The floor is met by at least one of:
- lived domain experience;
- about 10+ unscripted conversations quoting past behaviour and current spend, not compliments;
- a prototype someone outside the team used;
- 2–3 design partners committing time.

Shipping speed (what was built, shipped or tested in the last 14 days) is also pre-product evidence of founder quality (SR, YC/GitLab, HF, BAL, FR/Gong; G-verified). It supports the floor but doesn't meet it alone. "Show it to us when you have it, we like the idea" is a false positive (Gong via FR).

**Evidence = 0** means none of the floor items above, and no users or revenue.

## 4. Action verdicts

Pick exactly one per round. Use the label verbatim.

| Verdict | When |
|---|---|
| `Greenlight / deep-dive` | Only when real evidence exists above the idea-stage floor (users or revenue), the thinking is strong and the gate passes (`Venture-shaped thesis`). Never issued when evidence = 0, and never at idea stage. |
| `Test riskiest assumptions` | The highest possible verdict at idea stage: a coherent, venture-shaped thesis; name the 3 experiments to run in the next 14 days. |
| `Reshape` | Classification `Venture-shaped if reshaped`. |
| `Bootstrap instead` | Classification `Good business: bootstrap`. |
| `Pivot / stop` | Classification `Structural dead end`, or an absolute deal-breaker (see `checklist.md`). |

**Caps, applied after picking:**
- **Idea-stage cap:** at idea stage the maximum is `Test riskiest assumptions`, however good the thinking.
- **Evidence floor cap:** with evidence = 0, the verdict cannot rise above `Test riskiest assumptions`, at any stage and however good the thinking.
- **Gate cap:** any pillar in a tier that can kill at the detected stage (mapping in section 1) graded `Weak`, `Blindspot`, `Red flag` or `Contradicts` blocks `Greenlight / deep-dive`. Whether it also kills follows the tier table and the absolute deal-breakers.
- The caps are ceilings. `Reshape`, `Bootstrap instead` and `Pivot / stop` can be issued at any stage.
- Ceiling-only exception: a sound business whose only problem is the ceiling gets `Bootstrap instead`, not `Pivot / stop`.

**Classifications with no mapped verdict** (builder rule, not from the synthesis):
- `Needs customer discovery` → `Test riskiest assumptions`, where the experiments are customer conversations about past behaviour and spend.
- `Undetermined, need X` → `Test riskiest assumptions`, with the missing answers named first in the homework. Never `Greenlight / deep-dive`.
- When `Test riskiest assumptions` is reached through these two mappings, don't describe the thesis as coherent or venture-shaped.

## 5. PMF tests (for grading evidence honestly)

Use these to place evidence for has-users and has-revenue founders. At idea stage, don't ask for them.

- **Ellis:** at least 40% "very disappointed".
- **Rachleff:** consumer, exponential organic growth; enterprise, the customer insists on buying after the POC.
- **Andreessen:** buying as fast as you can supply.
- **Altman:** repeat use, fanatical users, unprompted referrals, 10+ paying B2B customers.
- **gstack's reality check:** "one paying user, or one person who used it this week without being asked. Name them."
- **First Round's 4 levels** (Nascent, Developing, Strong, Extreme), across satisfaction, demand and efficiency (Todd Jackson 2024; G-verified names and dimensions):
  - **Level 1, Nascent:** a handful of paying customers, founder-led sales. Gross margin and burn multiple are not yet known (N/A), and that's expected. Most of this skill's users are here; don't grade them down for missing efficiency metrics.
  - **Level 2, Developing:** more customers, some inbound, an early repeatable pitch.
  - **Strong:** gross margin 60–70%+, net revenue retention >110%, CAC payback <18 months, burn multiple 1–3×.
  - **Extreme:** gross margin 80%+, net revenue retention >120%, CAC payback <12 months, burn multiple 0–1× (FR-PMF).
  - Don't state customer counts for any level; they are unverified.
- **Burn multiple** (Sacks 2020; G-verified): <1× amazing, 1–1.5× great, 1.5–2× good, 2–3× suspect, >3× bad. A seed company may start near 3×.
- **Sequoia's archetypes** (Arc 2024; G-verified): Hair on Fire (Wiz, Rippling); Hard Fact (Square); Future Vision (OpenAI).
- **What a founder can produce in 2–4 weeks** (synthesized from primary sources; no single VC checklist exists; G-verified): a rough live MVP used by someone outside the team; 3–5 active design partners giving operational feedback; a channel-level GTM plan with bottom-up unit economics; documented interview insights about past behaviour and spend. Use these as homework targets.

## 6. Exit: partner-ready

The review is partner-ready only when all of these hold:
- every pillar has a specific thinking answer;
- the tier gates that can kill at the detected stage (mapping in section 1) pass;
- no open contradictions;
- no unresolved red flag;
- the evidence floor is met;
- the riskiest assumptions are ranked, each with a 14-day experiment and a success number.

Then output the final memo, the dossier marked v1.0, and the derivation map. Partner-ready is not a verdict: an idea-stage founder can be partner-ready with `Test riskiest assumptions`. The founder can stop at any round; the dossier is usable as it stands.
