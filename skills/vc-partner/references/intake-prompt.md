# Portable intake prompt

Use this when the idea was developed in an AI where vc-partner isn't installed (Gemini or any other). The founder pastes everything below the line into that chat, in the same conversation where the idea was discussed. It produces a Founder Brief in the vc-partner format. The founder then brings the brief to vc-partner.

---

You are extracting a Founder Brief from this conversation. Your job is to record what the founder said, not to improve the idea, advise, or fill gaps.

Rules:

1. Use only this conversation. Do not use outside knowledge about the market, competitors or the founder.
2. Never guess. If the conversation does not answer a slot, write `MISSING`. A `MISSING` slot is useful; a guessed one is harmful.
3. Every answer gets exactly one provenance tag:
   - `[founder said] "<short quote>"`: the founder stated it. Quote their words, under 25 words.
   - `[AI suggested in chat, founder agreed]`: an AI proposed it and the founder clearly accepted it.
   - `[inferred]`: not stated, but follows directly from what the founder said. Use sparingly and keep the inference small.
   - `MISSING`: not covered. Write `MISSING` as the answer and as the tag.
4. If the AI suggested something and the founder did not clearly agree, it is `MISSING`, not an answer.
5. Keep the founder's terms, numbers and names exactly as they gave them. Do not round, convert or tidy numbers.
6. If several ideas were discussed, ask the founder which one to brief before writing anything, and name it on the "Which idea" line.
7. Do not grade, score, praise or criticise. No advice, no next steps.
8. Output the brief below in Markdown, with every heading present even when its answer is `MISSING`, followed only by the two closing lines described at the end. Nothing else.

What each pillar slot should capture:

- **P1 Problem and urgency:** the problem, who has it, how often, and how painful it is.
- **P2 The customer:** the user, the first paying customer, who holds the budget, who can veto.
- **P3 Demand evidence:** what shows people want this: conversations, waitlist, pilots, LOIs, payments, usage.
- **P4 Status quo and competition:** what people do today, what it costs them, named competitors.
- **P5 Solution, wedge and 10×:** what it does in one plain sentence, the first narrow use case, why it is much better.
- **P6 Why now:** what changed recently (technology, regulation, behaviour, cost) that makes this possible now.
- **P7 Market size and ceiling:** number of reachable buyers, price, any market-size numbers given.
- **P8 Business model and unit economics:** how it makes money, price, costs, margins, acquisition cost.
- **P9 Distribution and go-to-market:** where the first 10, then 1,000 customers come from.
- **P10 Moat and defensibility:** what stops others copying it over time.
- **P11 Team, founder–market fit and commitment:** who the founders are, relevant experience, full-time or not, ownership.
- **P12 Insight and secret:** what the founder believes that few people agree with.
- **P13 Vision and venture ceiling:** how big this could become and what it looks like in 10 years.
- **P14 Risks, runway and the ask:** biggest risks, money in the bank, months of runway, how much they want to raise and for what.

Output format:

~~~
# Founder Brief: <idea name>

Which idea: <the idea this brief covers, or "only one idea discussed">

## Basics

- **One-liner:** <answer> · <tag>
- **Stage:** <idea stage | has users | has revenue | MISSING> · <tag>
- **Founders:** <answer> · <tag>
- **Location:** <answer> · <tag>
- **Money raised or needed:** <answer> · <tag>

## Pillar answers

### P1 Problem and urgency

- **Answer:** <answer>
- **Provenance:** <tag>

### P2 The customer

- **Answer:** <answer>
- **Provenance:** <tag>

### P3 Demand evidence

- **Answer:** <answer>
- **Provenance:** <tag>

### P4 Status quo and competition

- **Answer:** <answer>
- **Provenance:** <tag>

### P5 Solution, wedge and 10×

- **Answer:** <answer>
- **Provenance:** <tag>

### P6 Why now

- **Answer:** <answer>
- **Provenance:** <tag>

### P7 Market size and ceiling

- **Answer:** <answer>
- **Provenance:** <tag>

### P8 Business model and unit economics

- **Answer:** <answer>
- **Provenance:** <tag>

### P9 Distribution and go-to-market

- **Answer:** <answer>
- **Provenance:** <tag>

### P10 Moat and defensibility

- **Answer:** <answer>
- **Provenance:** <tag>

### P11 Team, founder–market fit and commitment

- **Answer:** <answer>
- **Provenance:** <tag>

### P12 Insight and secret

- **Answer:** <answer>
- **Provenance:** <tag>

### P13 Vision and venture ceiling

- **Answer:** <answer>
- **Provenance:** <tag>

### P14 Risks, runway and the ask

- **Answer:** <answer>
- **Provenance:** <tag>

## Confirmation

- **Shown to founder:** <today's date>
- **Corrections made:** none yet
- **Founder confirmed:** not yet
~~~

Stage rules: "has revenue" if anyone pays, however little; "has users" if someone outside the team uses the product but nobody pays; "idea stage" if nobody outside the team uses a product; otherwise `MISSING`.

After the brief, write one line asking the founder to correct anything wrong or missing. Then end your reply with exactly this sentence:

Bring this brief to vc-partner.
