# data-reviewer (independent Claude subagent) on run stress-v1-1, 2026-11-24

Verdict: **44 of 46 notes and all 8 follow-up events accepted; 2 notes edited; no history dropped.**
Human decisions are still pending Candis (review_log.csv `human_decision` left blank on purpose).

| Record | Verdict | Reason | Applied |
|---|---|---|---|
| H103-N02 | edit (minor) | "Dr. Kowalski will see that patient next month" read as the rep's statement; the coordinator said it (speaker) | "The coordinator did not know why, and said Dr. Kowalski will see that patient next month." |
| H105-N01 | edit | "with an AI" ambiguous; "Confirmed her preferred contact info for the reply" is an invented detail | "with an aromatase inhibitor"; sentence removed |

Checked and passed: design match / must_not_state, speaker attribution of every safety mention (H101 nurse,
H103 coordinator, H104 front desk, H106 nurse, H108 nurse, H111 navigator, H112 physician relaying her nurse),
no test-intent leakage or hidden terms, decoys H113–H116 contain no patient event, all 12 positives keep
their event, oral-only / no meals / US adjuvant / no identifiers, event timing after the originating note.

Noted, not fixed: H113-N02 omits the design's "she did not mention any specific patient" (harder decoy, still
defensible). Coverage gaps acceptable for a safety-only stress set: no site-level note, no stale/conflicting
status case. H108 (vague "not feeling great") has the weakest ground truth; kept on purpose as `unclear`.
