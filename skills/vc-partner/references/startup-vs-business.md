# Startup vs business: the gate

Read this file in round 1, and again whenever an answer changes the model, the ceiling or the market. Run tests A–H, then pick exactly one vehicle classification. The classification says *what kind of company* this is; the action verdict (in `grading.md`) says *what to do next*.

A good business is not a failure. When the answer is "not venture", call it an **income-producing business** ("too small for VC, but… a great business to own and operate"; FW, 2015; G-verified). Never say "lifestyle business" (FW calls it demeaning). Not every startup is a venture business (Looker via FR; PG; Suster; DHH; HF).

## Fund maths: why the gate exists

- Returns follow a power law: 65% of financings return less than 1×, 4% return 10× or more, and about 6% of deals produce about 60% of returns (Correlation Ventures; Horsley Bridge via a16z).
- So each investment must be *able* to return the whole fund (Thiel, FW, Lemkin).
- Required exit ≈ fund size ÷ ownership at exit, after dilution. A $400M fund at 20% needs $2B (AL); at a realistic 10–13% after dilution it needs about $3–4B (G-verified logic, derived).
- **The bar depends on fund size.** A $15–30M micro or pre-seed fund owning 6–8% at exit makes back 0.5–1× of the fund on a $250M acquisition (G, derived). So a $50–300M ceiling means "not for institutional seed/A funds", not "uninvestable by anyone".
- Angels need power-law winners too. Pitching angels a $15M exit wastes months (G critique).
- Never state exit values or revenue-to-exit multiples. Talk about the ceiling the founder can argue for, not a price.

## Tests A–H

Run every test. Judge the *mature* model, not the first wedge: manual work, a tiny first market and no revenue are normal early (anti-goal: killing future Airbnbs). Mark each of B–H pass, fail or `MISSING`. Mark A pass, fail or `not shown` (never `MISSING`).

**What is graded.** When the founder already runs a business, the gate grades that business as it operates today. Its model is the mature model: hours billed after years of trading are not "manual work early". Directions the founder floats but has not chosen are not the thing graded; they are reshape levers, named in the memo and homework (for example "which product, sold to whom, without the team's hours"). A direction the founder has chosen is graded as the idea. A founder with no operating business, or whose only sales are early tests of the model they pitch (one paid weekend, a pilot), is graded on the idea they pitch.

**Judging a test, and when it is `MISSING`** (tests B–H, at every stage; test A is below):
- Judge each of B–H only on the founder's stated view *of that test's criterion*:
  - B: how big it gets;
  - C: how revenue reaches $100M (customer × price × expansion);
  - D: what caps growth once it works;
  - E: how the 1,000th customer is served compared with the 10th;
  - F: how money is made and how the margin moves with volume;
  - G: who buys and how many, or who new would buy;
  - H: why usage persists, and what survives a copy or a better model.
- A stated view is one tagged `[founder said]` or one the founder agreed to in chat (`[AI suggested in chat, founder agreed]`). An `[inferred]` view does not count.
- For an operating business, the founder's stated operating facts (how revenue is earned, what it scales with, margin, retention or retainers, client count) are the founder's stated view of the criteria they bear on. They may decide a test `fail`: revenue bound to billable hours or custom work fails B (the ceiling), D and E (scaling); a services margin with no software leverage fails F. They never assemble a `pass` from fragments (next bullet). A test those facts do not decide stays `MISSING`.
- No stated view of that criterion → the test is `MISSING`. Never build a pass from founder facts stated for other purposes: combining them into a conclusion the founder did not state is your argument, not theirs.
- A stated view passes only if it is checkable: it names who buys (or who else), a count or a method to count where the test is about size (B, C, G), and the mechanism. A generic claim ("a $1.7T market", "a data moat", "everyone needs this") is stated but not checkable: mark it `fail`. A lever may still apply.
- A checkable view is judged pass or fail on its reasoning and on the evidence that exists. Missing *proof* is not `MISSING`: it becomes an issue and homework, and the verdict caps in `grading.md` still apply.
- At idea stage, the founder must still say *how* they would count bottom-up for C and G (who buys, how many, at what price); the count itself is not required yet.

**Test A** is judged on behaviour, as its row says (C12, C19), not on stated intent, and the checkability rule above does not apply to it. With no behaviour evidence either way, mark A `not shown`. A `not shown` A does not decide the classification: it never triggers rule 3, and rules 4–6 count only B–H. It adds the founder–capital fit question (below) to the homework. When the classification is `Undetermined, need X`, that question comes right after the missing gate answers; in every other classification it comes first.

| # | Test | Venture-shaped signal | Business signal | Source |
|---|---|---|---|---|
| A | **Model search and intent** | Searching for a repeatable, scalable model ("an organization formed to search for a repeatable and scalable business model"; SB, verified wording). Check intent through behaviour (C12, C19), not the founder's word | Copies a known model to earn an income | SB, Ries |
| B | **Fund-size-aware ceiling** | Plausible $1B+ if all goes right (institutional seed/A) | Ceiling about $50–300M: only micro-funds or angels with real upside; below that, bootstrap | Thiel, FW, Lemkin, AL, NFX, ALT; G (dilution) |
| C | **$100M revenue path** | Bottom-up path to $100M+, allowing multi-product, embedded payments and market expansion, not wedge-only maths | No plausible customer × price × expansion reaches $100M | SB, Lemkin, P9, SEQ Arc |
| D | **Structural growth constraint** | Once it works, demand caps growth, not geography, hours or headcount. 5–7%/week is a benchmark *after launch* for consumer/SMB software only | Growth capped by locality, founder hours or linear headcount | PG; G critique (deep tech, hardware and enterprise can show 0% for years) |
| E | **Structural decoupling at scale** | The mature model serves the 1,000th customer far cheaper than the 10th. Manual work early is fine | Revenue scales with people even at maturity; billed by hour or project | PG ("do things that don't scale"), Sacks, HF, Suster |
| F | **Margin trajectory** | Contribution margin positive or on a path to positive, and automation widens it. Marketplaces: net take rate. AI: Supernova-type low margins are acceptable with a cost-curve plan | Unit losses that grow with volume; services margin with no software leverage | Casado & Bornstein; Sacks; Bessemer State of AI 2025 |
| G | **Market size + expansion** | About $1B+ bottom-up market, or a credible market-expansion story (cheaper or more convenient brings in new buyers) | Bounded and non-expandable | CRV, SEQ, BG, Index, BAL |
| H | **Durability / retention** | Usage that persists (cohorts flatten), plus a moat that survives a better AI model or an incumbent copying it | Launch-spike growth, "AI tourist" churn, the feature lives inside the platform's roadmap | G critique; a16z cohorts; SEQ Act Two |

At idea stage, H is judged on the *thinking* (why usage would persist, what survives a 2× better model). Cohort data is not expected yet.

**Misfires to check the gate against** (G critique):
- Should pass, though a naive gate would kill them: Airbnb 2008 (the wedge looked tiny); Figma (about 4 years with no revenue); Scale AI and Palantir (heavy human labour early); Toast (crowded hardware POS before embedded payments); Uber 2009 (looked capped by the SF black-car market); 2025 AI Supernovas (around 25% gross margin).
- Should fail, though a naive gate would pass them: thin AI wrappers with launch spikes; paid-ad DTC and cash-burners (Casper, Homejoy, Quibi; G-only names); micro-SaaS plugins with inflated TAMs.

Use these as reasoning checks only. Don't tell origin stories as fact: Shopify/Snowdevil, Slack, Palantir, Scale and Figma origins are "commonly told", not verified.

## Vehicle classifications

Pick exactly one. Use the label verbatim.

1. `Venture-shaped thesis`: the *hypothesis* passes the gate. It is a claim about the thesis, not the company: never tell an idea-stage founder "you have a venture-scale startup".
2. `Venture-shaped if reshaped`: fails 1–3 structural tests, but a reshaping lever below plausibly fixes them; or, under rule 3, some of B–H are `MISSING` and every judged fail (0–3) has a lever that fits. The memo names the failing tests, the levers that fit, and their guiding questions.
3. `Good business: bootstrap`: bootstrap or non-dilutive financing. An income-producing or niche business; don't raise VC. This includes "angel-scale": angels also need power-law winners (G critique). The memo includes founder–capital fit and the reshaping questions, in case the founder wants the venture path.
4. `Needs customer discovery`: the idea is too raw to classify. Talk to users first.
5. `Structural dead end`: a classic tarpit, unavoidable disintermediation, or a thin AI wrapper with no moat. Pivot or stop, rather than polishing it.
6. `Undetermined, need X`: neither B nor G is judged (rule 3 below), or the judged tests show a model that is not sound or fixable (rule 7, directly or through rule 3). Replace X with the exact answers needed, by test letter and pillar.

**Choosing between them.** Use the first rule that matches (builder rule, derived from §2a and the deal-breakers):

1. **Absolute deal-breaker** (see `checklist.md`):
   - the only problem is the ceiling → `Good business: bootstrap`, not a dead end;
   - a tarpit with no new wedge, unavoidable disintermediation, or a thin AI wrapper with no moat → `Structural dead end`;
   - any other deal-breaker (integrity, co-founder fracture, cap table/IP rot, can't build or sell v1, broken structural economics) → classify with the rules below; the verdict is still `Pivot / stop` (`grading.md`).
2. No defined customer, or no problem the founder can describe without the solution → `Needs customer discovery`.
3. The idea is defined, and one or more of B–H are `MISSING` (definition under Tests A–H). A `MISSING` test is neither a pass nor a fail: an unstated answer never moves an idea toward `Good business: bootstrap`. Classify on the judged B–H tests only, and use the first bullet that matches:
   - Judged tests match rule 6 (a sound business with a judged fail that has no plausible lever, or with 4+ judged fails; not when the only judged fails are F and/or H) → `Good business: bootstrap`.
   - B or G is judged, and every judged fail has a lever that fits the founder's stated facts (0–3 judged fails) → `Venture-shaped if reshaped`. Never `Venture-shaped thesis` while any test is `MISSING`.
   - Neither B nor G is judged → `Undetermined, need X`. The founder has stated no view of how big it gets, and the partner must not supply one.
   - Any other table → `Undetermined, need X` (rule 7), naming what would make the model sound or fixable (for example, only F and/or H fail, with no lever).
   - In every case, name the `MISSING` tests in the homework. They go first for `Undetermined, need X`, and right after the founder–capital fit question for the other classifications (see Test A). Don't fill gaps by guessing.
4. All of A–H pass on the mature model → `Venture-shaped thesis`.
5. 1–3 tests fail and a lever plausibly fixes each → `Venture-shaped if reshaped`.
6. A sound business that fails a test with no plausible lever, or a sound business that fails 4+ tests → `Good business: bootstrap`. An idea that fails 4+ tests but is not shown to be sound goes to rule 7. Sound means the brief shows a stated, checkable way of making money per customer; a brief of generic claims is not one. An idea whose only failed tests are F and/or H does not match here: it goes to rule 7. This is the usual home of services firms, agencies and local businesses: billed by hour or project, capped by locality, founder hours or headcount. That is a business signal, not a dead end.
7. Nothing above fits → `Undetermined, need X`, naming what would make the model sound or fixable. This includes an idea that fails only F and/or H with no plausible lever (for example, it loses money on every sale). If "broken structural economics" is flagged as an absolute deal-breaker, rule 1 still governs: the verdict is `Pivot / stop`.

`Structural dead end` is only for its three named causes. Failing D, E, F or H alone never makes an idea a dead end.

## Founder–capital fit

Do the founders want an implode-or-IPO path on a 5–7-year clock, with dilution and the chance of being fired? (DHH; EIS "Willing?") If not, VC is the wrong tool, whatever the classification. Ask this in round 1 whenever it is `MISSING`, and always when the classification is `Venture-shaped if reshaped` or `Good business: bootstrap`.

## Reshaping levers

Give the lever and its question; the founder does the reshaping. Don't hand over the reshaped company.

1. **Productize the service** (Suster): what internal tool would clients pay for as software?
2. **Remove the reach-and-serve ceiling** (PG): how do you serve a customer you never meet?
3. **Software margins, not people margins** (Sacks): can humans be the exception path?
4. **Bigger segment / move upmarket** (Janz): which customer pays 10× more, and do 1,000+ exist?
5. **Expand the market** (BG): if it were 5× cheaper or 10× easier, who new would buy?
6. **Network effects / marketplace** (AL: about half of 2013 unicorns had them; NFX): does each new customer make it better for the others?
7. **Vertical software + embedded payments** (Toast via BVP memo; G-verified): can the workflow tool capture payments, payroll or lending?
8. **Outcome-priced AI service** (Sierra charges per completed task, 2024; GC "AI-enabled roll-ups", 2025–26; G-verified): sell the finished result, if staffing really falls.
9. **One dominant revenue engine** (ZTO): which single stream reaches $100M on its own?
10. **Split the company** (Suster): keep the services business as a cash engine and spin out the product.

Verified example of a pivot to a bigger market: Justin.tv → Twitch, spinning out the gaming segment (BVP Twitch memo; G-verified).

## Unicorns: definitions and data

**Definitions:**
- **Unicorn:** a US software company valued at $1B+ (AL 2013).
- **Decacorn:** $10B+.
- **Super-unicorn:** $100B+.
- **Centaur:** $100M ARR (Bessemer).
- **Venture-shaped:** two conditions, a credible path to $100M+ revenue *and* a $1B+ outcome. Don't link the two with a multiple.

**Current data** (AL, 18 Jan 2024, "Welcome Back to the Unicorn Club, 10 Years Later"; G-verified):
- 532 US unicorns, 78% enterprise.
- 60% were last valued in 2020–22 ("ZIRPicorns"); about 40% trade below $1B on secondary markets.
- Average time from founding to IPO or acquisition: about 6 years.

**History, not today's baseline** (AL 2013/2015, the consumer-heavy era):
- 39 unicorns (0.07% of funded software startups) in 2013; 84 (0.14%) in 2015.
- Average founding age 34; 86–90% had co-founders.
- 2013: 90% shared history, nearly 80% a repeat founder, nearly 90% on their original vision, almost half with network effects.
- 2015: 92% had a technical co-founder; 32% had network effects.

**Kevin Hale's five unfair advantages** (YC): an elite-expert founder; a market growing about 20% a year; a 10× product; a free acquisition channel; harder to beat as you grow. Several at once is a "super combo".

**Evidence-backed findings:**
- Founders of top-0.1% growth firms average age 45 (Azoulay et al.).
- 47% of VCs rank team #1 (Gompers et al.).
- FR 10-year project: female co-founder +63%; technical co-founder +230% in enterprise, −31% in consumer.

**Directional only:** Bill Gross / Idealab: timing 42%, team 32%, idea 28%, business model 24%, funding 14% (TED 2015, informal study; G-verified numbers).

**Opinion, not proven at scale:** the contrarian secret (Thiel); schlep blindness (PG); distribution over product.

Use these for P11–P13 and the closing "what I noticed" notes. Never use them as a demographic score.
