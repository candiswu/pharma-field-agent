# Mentor meeting, Fri Dec 4, 2026: notes and what we do with them

Kira's notes from the meeting (verbatim, lightly formatted), then our reading of each point and the action. Source
row: **S060**. All data fictional.

**Headline:** the mentor approved the synthetic data ("good to go once we implement the feedback") and said we do
**not** need a second check with him. Remaining open questions are closed by the team using research and best
judgement (SPEC v1.16), not sent back to him.

## Raw notes (Kira)

> ai generated sample — and recommended · 1% safety issue · 35 min presentation · reps have one business day to
> report safety issue · once passed over no longer to have reps passed over (1 day) · open evidence for why evidence
> is there · click the doctor that you know whats happening and then talk through it · 3 talking points to implement
> · log a call → instead of writing add a record button · the admin app → business stakeholder wants to stay: data
> quality, data lineage are not for business people, they assume the platform owner takes care; user friendly as
> possible: number of recordings, number of safety, dollar corresponding amount · what specific needs to be
> implemented · make sure safety issues are 24 hours · $ is one thing, actionable items sections · how to calculate
> revenue risk and value created dollar amount · lifetime value: each and every brand has how much revenue comes
> from one patient on average; losing or winning a patient, action taken here, how does this result in the dollar
> amount · field data review: add note human in the loop; how feasible is it for someone to read everything: create
> subset, 100% confident it is or safety issue for human in the loop · rep app side: log a call, still rep needs to
> click something to push to next step: they are the ones to validate the call · note itself

## What each point means and what we do

Kira confirmed the three unclear points on Dec 4 (marked ✔).

| # | Mentor point | Our reading | Action |
|---|---|---|---|
| M1 | AI-generated sample approved | The pilot data is realistic enough; no second data review with him | gen-v5-1 / approved_v3 stand; A30 accepted |
| M2 | ~1% safety issue | ✔ Realism framing: in real field notes about 1% carry a safety signal (weak vendor support: IQVIA ≈ 0.5%, S068). Our test set is **enriched on purpose** (11 of 144 notes, 7.6%) so the safety catch can be measured | Say it in the deck; size the safety workload at 1% (A35); keep the eval set |
| M3 | 35-minute presentation | Final format | Plan the Dec 15 deck for 35 min |
| M4 | Rep has 1 business day to report | Confirms A4 / Q9 | A4 → confirmed |
| M5 | Once handed over, the rep is out of it | Confirms A11 / A23 / Q14: drug safety owns the case | A11, A23 → confirmed |
| M6 | Open evidence for why | Every suggestion and talking point lets the rep open the evidence behind it | Rep app: "Why" on every talking point |
| M7 | Click the doctor, see what's happening, talk through it | Demo flow: from Today, click a doctor → their visit prep | Rep app: doctor name opens Visit prep |
| M8 | 3 talking points | ✔ Visit prep shows **3 talking points** (was "Objectives") | Rep app |
| M9 | Log a call → "Add a record" | ✔ Rep adds a **call record**; the AI drafts it; the rep **confirms and submits** it (they validate the call). Safety still goes to drug safety at once | Rep app + CRM |
| M10 | Back office for business people | Business users see counts (records, safety items), dollars and actionable items. Data quality and lineage belong to the platform owner (AI operations) | Command Center: business overview; lineage only for AI ops / admin |
| M11 | Safety within 24 hours | The drug-safety queue target is 24 hours from when the rep heard it (same as 1 business day on a weekday; stricter on weekends) | Safety queue + overview |
| M12 | $ and actionable items | The overview opens with the money and a short "act on this" list | Command Center |
| M13 | Revenue at risk and value created, via lifetime value per patient | Value per patient = **lifetime value** (average revenue from one patient on therapy). Revenue at risk = open access issues × abandonment × LTV; value protected = resolved access issues × abandonment × LTV | A10 revised, A19 confirmed; DOLLAR_MODEL.md |
| M14 | Field data review: nobody can read everything | Humans review only a **subset**: anything not fully certain, plus any note with a safety flag; the rest is accepted automatically, with a small random audit | Field data review routing (A36) |
| M15 | Rep validates the call | Same as M9 | — |

## Open questions closed by the team (mentor delegated; SPEC v1.16)

See `docs/ASSUMPTIONS.md` (status column) for each decision and its source. Summary: A4, A11, A23 confirmed by the
mentor; A10 revised and A19 confirmed by the mentor; A6, A8, A16, A26, A31–A34 decided by the team from research
(S061–S071; S056 for calls per day); Q24 (competitor drug side effect) and Q25 (class-wide remark) decided: **unclear, review needed** so
drug safety decides, "potential" also accepted; H022 is scored from now on.
