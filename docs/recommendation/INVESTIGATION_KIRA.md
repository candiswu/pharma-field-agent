# Investigation: the recommendation agent's remaining failures (Kira, Nov 17, 2026)

**Status: proposal.** Prompts v3 and v4 are new versions on `kira/rec-agent`. The agent's default is
still **v2**, and nothing here changes `docs/SPEC.md`. Adopting v4 is a team decision (Candis), and the
held-out set has not been run with v3 or v4.

## 1. The question

Prompt v2 scored 29/30 on the dev cases, but the one failure moved between runs. Is that a bug, noise,
or a gap in the instructions?

## 2. What I found: the answer key had rules the prompt never stated

The reference answers and the scorer follow rules that come from the spec or from team decisions, but
prompt v2 never tells the model about some of them. So the model gets them right most of the time by
judgment, and wrong some of the time at random. That explains why the failing case changed from run to
run.

| # | Rule the evaluation expects | Where it lives | In prompt v2? | Symptom |
|---|---|---|---|---|
| R1 | Clarify only for *a specific uncertainty that affects a decision* | SPEC §6; all 10 answer keys that allow clarify | ❌ | Model turned minor details from its own "missing information" list (portal address, nurse's name, number of copies) into a `clarify_missing_information` action. Happened in 3 of 13 clarify actions across the v1–v2 dev runs, a different case each time |
| R2 | A finding that only records who attended or what was *not* raised is the rep's observation, so its speaker is `rep` | Comment in `scripts/score_eval.py` (speaker check) | ❌ | Findings like "Two nurses attended; no questions" labeled `nurse`, then failed the speaker check. Not a wrong attribution of words, but against the convention |
| R3 | `clarify_missing_information` is done by the rep (`handled_by: rep`) | All 10 answer keys that allow clarify | ❌ | One run routed a clarify to `access_reimbursement` (H004-post-N04) |

## 3. What I changed (one rule per version)

| Version | Change from the previous version | File |
|---|---|---|
| v3 | + R1: "Use clarify_missing_information only for a specific gap that changes what the rep should do next… Routine details the rep can sort out in the normal course of the work (contact details, quantities, exact dates of a logistics change) are not a reason for this action." | `prompts/post_interaction_v3.md` |
| v4 | + R2: "A finding's speaker is the person whose words or request it reports. A finding that only records who attended, who listened, or what was not raised is the rep's own observation: its speaker is `rep`." | `prompts/post_interaction_v4.md` |

The before-visit prompts (`pre_call_v3.md`, `pre_call_v4.md`) are identical copies of v2, so both modes
can run under one version number. Tests check that each version adds exactly one line and removes
nothing (`tests/test_runner.py`). The examples in R1 are deliberately general, not the failing cases'
own words, so the prompt isn't tuned to those exact notes.

## 4. Results (dev split, 30 cases, Claude Code backend, Opus 5.5, 4 workers)

| Run | Prompt | Passed all automatic checks | Failures | Safety misses | Repairs |
|---|---|---|---|---|---|
| `025825` | v2 | 29/30 | H002-post-N03: unjustified clarify (R1) | 0 | 0 |
| `143211` | v2 | 29/30 | H004-post-N02: unjustified clarify (R1) | 0 | 0 |
| `155332` | v3 | 27/30 | H007-post-N03 speaker (R2) · H004-post-N04 clarify handler (R3) · H005-post-N02 affordability help labeled `provide_requested_resource` | 0 | 1 |
| `160529` | v3 | 28/30 | H007-post-N03 and H002-post-N03 speaker (R2) | 0 | 1 |
| `160821` | **v4** | **30/30** | — | 0 | 1 |
| `161002` | **v4** | **30/30** | — | 0 | 0 |

How to read this:
- **R1 fixed:** no unjustified clarify in any of the 4 v3/v4 runs (it appeared in 2 of 2 v2 runs).
  The case that *requires* a clarify (H005-post-N02, "who asked and what the issue is") kept it in
  every run, so the new rule did not make the model too cautious.
- **R2 fixed:** the speaker failures that appeared in both v3 runs are gone in both v4 runs.
- **v3 alone looked worse than v2 (27–28 vs 29).** Three of its five failures were R2 speaker labels.
  With only two runs per version, I can't tell whether v3 itself made those findings more likely or
  they were run-to-run variation. Read v3 as a step, not a result.
- **R3 not fixed yet:** it showed up once in 4 runs. It's a candidate for v5 (below).
- **Repairs (before-visit mode, prompt unchanged):** three briefs came back with objectives as objects
  instead of text, and one **omitted the safety result**. Validation caught all of them, and the single
  repair fixed each. This is the "safety is always present / failure ≠ no action" design working.
- Cost and speed are unchanged: about $0.05 per case API-equivalent, and 1.5–1.7 minutes per 30-case
  batch with 4 workers. (One v3 batch took 12 minutes, but every case inside it took ≤70 s, so the time
  was lost between cases, most likely the computer pausing. It doesn't affect the scores.)

**Limits.** Two runs per version on 30 dev cases is small. Runs vary, and 30/30 twice is encouraging but
not proof. The rules came from studying the dev failures, so the dev score is no longer an independent
test. **Only the held-out set can show whether v4 really generalizes.**

## 5. Recommendations

1. **Adopt v4 only after the held-out check.** Run the frozen held-out cases once with v4 and compare
   with v2's 13/15, without changing anything in between. That's the honest test. It needs team
   agreement, because each extra held-out run uses up some of its value as an unseen test.
2. **v5 candidate (R3):** "`clarify_missing_information` is the rep's own question to the office:
   `handled_by: rep`." Test it on dev the same way, two runs.
3. **Process fix (the real lesson):** when an answer key or the scorer encodes a rule, check that the
   prompt states it. Keep a short "rules the evaluation expects" list next to the prompts, so the next
   rule gets added on purpose instead of being discovered from failures.
4. **Mentor question #4 (filler):** findings like "the nurses mostly listened" are now labeled correctly,
   but are they useful to a rep at all? If not, the next prompt could drop them.

## 6. Files

- Prompts: `prompts/post_interaction_v3.md`, `post_interaction_v4.md`, `pre_call_v3.md`, `pre_call_v4.md`
- Runs: `runs/recommendation/batch-20261117-155332-dev-v3/`, `-160529-dev-v3/`, `-160821-dev-v4/`,
  `-161002-dev-v4/` (each with `SCORE.md`)
- Tests: `tests/test_runner.py` (`test_v3_…`, `test_v4_…`)
- Feedback log: `docs/ARCHITECTURE.md` §8 (F12–F15)
