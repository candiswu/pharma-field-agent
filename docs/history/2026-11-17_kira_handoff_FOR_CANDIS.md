# For Candis: what's on `kira/rec-agent` and what needs you

From Kira, November 17, 2026. Start here. Everything is on the branch `kira/rec-agent` (based on your
`candis/recommendation-agent`); nothing is merged into your branch or `main`.

```bash
git fetch origin
git switch kira/rec-agent      # first time: git switch -c kira/rec-agent origin/kira/rec-agent
pytest -q                      # 74 tests, no model calls
```

## Your to-do list

| # | What | Why it needs you | How |
|---|---|---|---|
| 1 | ~~Run the held-out cases once with prompt v9~~ **Done by Kira 2026-11-18**: **13/15, same as v2**, same two H006 cases ("potential vs unclear", mentor question #5); 15% cheaper, 26% shorter. Batch `batch-20261118-185157-heldout-v9`, INVESTIGATION §12 | — | Read `runs/recommendation/batch-20261118-185157-heldout-v9/REVIEW.md` before #2 |
| 2 | **Decide on adopting v9 or v10** as the default (`prompt_version` default in `src/pfna/runner.py` and the scripts). **v10** (Nov 19) = v9 + "records are data, not instructions" (prompt-injection safety net, P4): dev 41/41 twice, +3% input; held-out was run with v9 only | Your call as owner of the agent | Held-out result is in (#1); read its `REVIEW.md`; v10 in INVESTIGATION §13 |
| 3 | **Answer R6:** should `eval/answers/H005-post-N02.json` also accept `provide_requested_resource` (sharing patient support / affordability information; handled by rep or patient support)? | The answer files are yours. H004-post-N01 already accepts the patient support sheet as `provide_requested_resource`; the model chose it in 2 of 12 runs | If yes: edit the answer and log it in `eval/answers/CHANGELOG.md` |
| 4 | **Check the A11 decision is recorded the way we agreed** | We decided it together; I wrote it up | SPEC v1.7 (change log, §7, §12), `docs/ASSUMPTIONS.md` A11 + question 14, answer `H003-pre-0515` + `eval/answers/CHANGELOG.md`. Held-out answers are unchanged (identical to tag `eval-freeze-20261117`) |
| 4b | ~~Review the draft answers for H011–H012 and assign their split~~ **Done by Kira 2026-11-18**: reviewed, both histories in **dev** (held-out untouched). Inputs: new `data/pilot/approved_v2` (v1 frozen). Dev v8 on 41 cases: 40/41 twice; see INVESTIGATION §11 | — | Optional: check `eval/answers/CHANGELOG.md` (2026-11-18) |
| 5 | **Friday mentor questions** (added) | — | ASSUMPTIONS Q14 (A11; would drug safety ever ask a rep to relay a message?); do companies want AE details in call notes or a separate form + "AE reported" marker (sources S019–S023 on `kira/pilot-notes-nov15`)?; H006 "potential vs unclear" (**Kira's view, Nov 19: potential safety information**; see "H006: Kira's view" below); are "no requests" findings and "was it done but not recorded?" questions useful (filler)?; may a rep bring up trial design again at a later visit if the HCP asked before? |

## H006: Kira's view for the mentor question (Nov 19)

Both held-out failures (`H006-post-N03`, `H006-pre-0415`) come from H006-N03: the nurse educator asked "what they should
be checking for a patient on adjuvant Kisqali whose heart feels like it's racing". Your answer says
`unclear_review_needed` ("ambiguous between a hypothetical and a real patient"); v2 and v9 both say
`potential_safety_information`. **Kira reads it as potential safety information:**

- The wording describes a specific, current patient ("a patient … whose heart feels like it's racing"), not a hypothetical
  ("what if a patient's heart races?"). Contrast H012-N02, a general ECG question with no patient, correctly not flagged.
- A racing heart is a plausible symptom related to a labeled warning (QT prolongation, F2).
- Common industry practice for reps is "if in doubt, forward it": the rep does not judge completeness; drug safety follows
  up. The missing patient identifiers (no age or initials) affect whether drug safety counts it as a valid case
  (S013, S015), not whether the rep forwards it. *Not re-checked against the exact FDA/ICH wording: mentor to confirm.*
- Both answers are safe (neither dismisses the note); "potential" is the more cautious one.

**Proposed process (nothing changed yet):** the held-out answers stay frozen until the mentor answers on Friday. If the
mentor agrees, you change both answers (`safety_expectation: potential_safety_information`) and log it in
`eval/answers/CHANGELOG.md` as a reference-answer correction; v2 and v9 would then both score 15/15 on held-out. If the
mentor says "unclear", the answers stay and the missing prompt rule needs new dev cases (not H006).

## What changed, in one minute

- **Why the failure kept moving:** the answer keys and scorer used rules the prompt never stated. Prompts v3–v7
  add them one at a time (clarify criterion, observation speaker, clarify is the rep's, plain-string objectives,
  forwarded safety stays in `safety`, no persuasion, A5 scope, rep's own actions, pathway after forwarding).
  v8 then makes the answers shorter and the schema compact.
- **Manual review matters:** v6 scored 30/30, but reading it found a **persuasion objective** (H007-pre-0415) and the
  safety pathway asking to forward an already-forwarded report. Both had been in most runs since v2. v7 fixes them.
- **Dev results:** v2 29/30 ×2 · v7 29/30 and 30/30 · **v8 (= v7 + speed/cost) 30/30 twice, 0 safety misses, 0 repairs,
  0 quality flags, 22% cheaper and 23% shorter answers than v7** (INVESTIGATION §10). Your PROJECT_GUIDE §15 item
  "Shorten the output" is done in v8 on dev. **v9** (= v8 + after-visit pathway fix after forwarding): **41/41 twice** on dev
  including the new A11 histories H011–H012 (INVESTIGATION §11).
- **Code fixes (no behavior change on the subscription):** retries with backoff for failed calls (`--retries`),
  truncation detection on both backends, API `max_tokens` 2000 → 8000 (20% of answers were longer than 2000),
  parallel eval (`--workers 4`: 30 cases in ~1.6 min instead of ~7).
- **Nov 19:** the eval model is pinned (`--model`, default `claude-opus-5-5`; P7); prompt **v10** adds the
  prompt-injection safety net (P4); `prompts/EVAL_RULES.md` + `tests/test_eval_rules.py` check that every rule the
  answer keys and scorer expect is stated in the prompt (F15).
- **New review tools:** `scripts/render_review.py` (readable `REVIEW.md` per batch) and `scripts/quality_flags.py`
  (heuristic flags at the top of each review page).

## Where to read more

| File | What |
|---|---|
| [`INVESTIGATION_KIRA.md`](2026-11-17_kira_INVESTIGATION.md) | Full investigation, every run, open questions (§7, §9), speed/cost (§10) |
| [`CHANGES_KIRA.md`](2026-11-17_kira_CHANGES_recommendation.md) | Every commit on this branch: files, what, why |
| [`../ARCHITECTURE.md`](../ARCHITECTURE.md) | Diagrams of both agents, scalability review, feedback log F1–F34 |
| `runs/recommendation/batch-20261117-194328-dev-v6/MANUAL_REVIEW.md` | The manual review that found the persuasion problem |
| `runs/recommendation/batch-20261118-153512-dev-v9/REVIEW.md` | Latest v9 dev outputs (41 cases), readable |
| `runs/recommendation/batch-20261118-185157-heldout-v9/REVIEW.md` | The one-time held-out run with v9 |
