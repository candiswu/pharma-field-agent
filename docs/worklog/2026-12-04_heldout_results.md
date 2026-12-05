# Held-out results on approved_v3 (run once, Dec 4, 2026)

Kira + Claude · prompt **v11** · model Opus 5.5 (Claude subscription, no API credits) · answers frozen first (tag
`eval-freeze-20261204`, 65 new held-out answers reviewed case by case by Kira) · all data fictional.

## Headline (for the deck)

| | Dev (practice set, 101 cases) | Held-out (never tuned on, 80 cases) |
|---|---|---|
| Passed every automatic check | **100/101 (99%)** | **74/80 (92.5%)** |
| Valid output, speaker kept, evidence real | 101/101 | 80/80 |
| Safety signals caught (main agent + independent second check) | **all** (recall 1.0) | **all 10** (recall 1.0) |
| Unnecessary safety flags by the main agent | 0 | 0 |
| Median time per case | 6.9 s | 6.3 s |

> "On 13 doctors the assistant had never seen, it passed 74 of 80 cases, never put words in the wrong person's
> mouth, never cited a record that doesn't exist, and, together with the second safety check, caught every
> possible side effect."

Runs: dev `runs/recommendation/batch-20261204-201019-dev-v11/SCORE.md` (rerun after the name fix below) · held-out `runs/recommendation/batch-20261204-195737-heldout-v11/SCORE.md` ·
`runs/safety_screen/20261204-195741-heldout-safety_screen_v2-haiku-5-5/SCORE.md` · gate baseline
`runs/eval_gate/baseline_v3.json`.

## Why two safety checks: the one real catch

**H032-pre-0601** (visit prep): in February the doctor said he sees "a lot of fatigue with CDK4/6 inhibitors" in
general (no patient, no drug). The main assistant's June brief marked safety as *none*. The independent second check
(keyword rules + a small model, A24/A25) flagged that note as *unclear*, so it was in the drug-safety queue anyway.
This is the design working: a commercial assistant alone can miss a vague remark; the separate check does not depend
on it.

## The 6 failures, honestly

| Case | What happened | Kind |
|---|---|---|
| H032-pre-0601 | Missed the vague class-wide fatigue remark (above); the second check caught it | Safety miss by one layer, caught by the system |
| H006-post-N03, H006-pre-0415 | Marked a nurse's question about a patient's racing heart as *potential* instead of *unclear* | Safe-side over-call: both go to drug safety |
| H034-post-N02 | Sent a nurse's dosing-schedule question to the hypothetical "clinical educator" (A12, kept out of held-out answers) | Wrong handler; same error as dev H018 |
| H035-post-N03 | Checked with the access team instead of clarifying two conflicting coverage reports first | Reasonable but not the required step |
| H027-post-N01 | Suggested noting the office's new prior-auth contact where nothing was required | Extra action |

Held-out answers are frozen; none were changed after the run. Improvements (e.g. a prompt rule that a remark about
side effects stays in the safety result of later briefs, and dropping the hypothetical educator route) must be
tuned on dev and shown on a new held-out set, not this one.

## Data fix after the run: two duplicate doctor names (Dec 4, evening)

A new data check (`python scripts/validate_data.py`) found two full names used twice in approved_v3: Dr. Priya Raman
(H005, H015) and Dr. Elena Vasquez (H007, H019). The 2nd of each pair was renamed at the source (`gen-v5-1`, logged
in its review log): **H015 → Dr. Anjali Desai, H019 → Dr. Carmen Ruiz**. Only the names changed. H015 and H019 are
dev doctors, so no held-out data or answer changed (the held-out run above stands). Dev was rerun on the fixed data:
100/101. The one miss (H023-post-N02, an extra "send requested resource" action) is on a doctor the fix did not touch,
so it is run-to-run variation, not the rename. Dev safety recall is still 1.0, with 0 unnecessary flags from the main agent.
The data check now runs in the tests: 3,400+ checks, 0 errors.
