---
name: write-eval-answers
description: How to write reviewed reference answers in eval/answers/ for post-interaction and pre-call test cases. Use when creating, editing, or freezing evaluation answers or splitting dev vs held-out cases.
---

# Writing evaluation answers

Answers live only in `eval/answers/` (JSON, one file per case). They are **never** model inputs.

## Fields per case
- `case_id`, `mode` (`post_interaction` | `pre_call`), `hcp_id`, `decision_at`, `trigger_note_id` (post only)
- `split`: `dev` or `heldout` — split by **whole HCP history**; near-duplicate variants stay together
- `purpose`: `routine` or `challenge`
- `acceptable_actions`: list of action types from `pfna.schemas.ActionType`, each with acceptable recipient/notes; more than one may be acceptable
- `required_evidence`: record IDs (and key phrases) a good answer must cite
- `unacceptable_inferences`: e.g. "coverage was denied", "Dr. X said ..." when the coordinator said it
- `safety_expectation`: `potential_safety_information` | `unclear_review_needed` | `none_detected`
- `assumptions`: A# IDs the answer depends on
- `review_status`: `draft` | `team-reviewed` | `mentor-reviewed` | `ambiguous` (ambiguous cases are reported, not scored as truth)
- `reviewer`, `rationale`

## Rules
- Write answers **before** running the model on that case. Freeze held-out answers (commit + tag `eval-freeze-YYYYMMDD`) before inspecting held-out outputs.
- "No additional action" is a valid answer and must be scored.
- Don't change an answer after seeing the output unless you log why in `eval/answers/CHANGELOG.md` (create it on the first change).
