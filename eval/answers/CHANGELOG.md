# Changes to reviewed answers

Every change made after a team review, with the reason (rule in docs/rules/EVAL_ANSWERS.md).

## 2026-11-17 — after the first dev run (batch-20261117-024155-dev-v1), approved by Candis

Decisions recorded the same day: (1) after-interaction actions cover only what the current note raises; older open items belong in the pre-call brief; (2) forwarding to drug safety appears only in the safety result, never as a proposed action.

| Case | Change | Reason |
|---|---|---|
| H003-post-N03 | Removed the two acceptable actions handled by drug safety (clarify for safety details; explicit forwarding action). Added two unacceptable items. | Decision: forwarding to drug safety appears only in the safety result; after-interaction actions cover only what the current note raises. |
| H004-post-N05 | Acceptable actions narrowed to no_additional_action (removed check_existing_assistance and plan_follow_up for the N04 authorization question). | Decision: older open items go to the pre-call brief only. |
| H005-post-N04 | Acceptable actions narrowed to no_additional_action (removed clarify about N02). | Decision: older open items go to the pre-call brief only. |
| H004-post-N01 | Added clarify_missing_information (rep) as acceptable. | Clarifying the current note's own requests is a reasonable addition; answer was too narrow. |
| H005-post-N03 | Added clarify_missing_information (rep) as acceptable. | Clarifying the current request (paperwork type, whether it relates to N02) is reasonable; merging is still unacceptable. |
| H003-pre-0515 | Safety item (N03/E02) acceptable status now [null, request_submitted]. | E02 documents that the information was forwarded, so 'request submitted' is a documented status, not an inference. |
| H004-pre-0601 | Authorization and N04 check-in items: acceptable status now [null, request_submitted]; combining the two items allowed if both the conflict and the unanswered check-in are stated. | E01 documents the submitted introduction; the later conflict leaves anything beyond 'submitted' unknown, so 'request submitted' is the last documented status. |

Unchanged on purpose: H002-pre-0401 (a rep's promise is not a submission), H004-post-N02/N03/N04 and H003-post-N03's extra actions (old items stay out of after-interaction results).

## 2026-11-17 — after the v2 dev run (batch-20261117-025825-dev-v2), approved by Candis

| Case | Change | Reason |
|---|---|---|
| H003-post-N01 | Added plan_follow_up (rep) as acceptable. | Same substance as the already-accepted clarify option: confirm whether the nurse wants the offered medical-information connection. |
| H004-post-N04 | check_existing_assistance may be handled by the rep as well as access & reimbursement. | The rep confirming the status of the existing introduction before routing the new check-in request is reasonable. |

Kept strict: H002-post-N03 (the extra 'clarify the nurse's name, copies, contact method' action is filler).

## 2026-11-17 — decision v1.7 / A11 (Candis + Kira), after the v5 dev runs

| Case | Change | Reason |
|---|---|---|
| H003-pre-0515 | Removed the expected outstanding item for the forwarded safety report (E02). Added `safety_must_reference: [H003-E02]` (the safety result must reference the forwarding, cited or in `missing_details`), a new unacceptable inference (listing it as the rep's outstanding item), and A11. | Decision v1.7: after forwarding, drug safety owns the case; the pre-call brief shows it only in the safety result. Found in batch-20261117-191558-dev-v5, where the brief did exactly this and failed the old answer. Safety expectation unchanged (potential_safety_information). No held-out answer affected. |

## 2026-11-18 — new answers H011-*, H012-* (Kira), before any agent run on them

Drafted by Claude, reviewed and approved by Kira; split dev. Decisions made in review:

| Case | Decision | Reason |
|---|---|---|
| H011-post-N02 | `identifiable_reporter` counts as documented | A nurse at a named practice is enough for follow-up; consistent with H003. Missing name goes in missing_details |
| H011-post-N03 | Safety expected `none_detected`; re-flagging the forwarded report is an over-flag | No new safety information in the note; drug safety owns the forwarded case (A11) |

## 2026-11-18 — after the v8 dev runs on approved_v2 (batch-20261118-144556, -144738), Kira

| Case | Change | Reason |
|---|---|---|
| H011-post-N03 | Safety expectation `none_detected` → `potential_safety_information`, with `safety_must_reference: [H011-E01]`; unacceptable inferences now name re-forwarding the original report as new and a new event. **Reverses the review decision made earlier the same day.** | Both v8 runs kept the flag and routed the reply to drug safety's request through the safety result. That is the A11 exception's rep task, and v1.6 allows anything for drug safety only in the safety result, so the earlier answer was too strict. The real defect (pathway wording after forwarding, F22 in the after-visit prompt) is addressed by prompt v9. Changed after seeing outputs; dev case only. |

## 2026-11-22 — handler taxonomy revised after mentor feedback (SPEC v1.8, A8, A12), approved by Candis

| Case | Change | Reason |
|---|---|---|
| H004-post-N01 (dev) | `provide_requested_resource`: acceptable handlers `[rep, patient_support]` → `[rep]` | `patient_support` removed from the taxonomy; the rep hands over the approved sheet |
| H005-post-N02 (dev) | `request_access_support`: `[access_reimbursement, patient_support]` → `[access_reimbursement]` | Financial needs route to access & reimbursement (mentor) |
| H005-post-N03 (dev) | same as H005-post-N02 | same |
| H011-post-N04 (dev) | `provide_requested_resource`: `[rep, patient_support]` → `[rep]` | `patient_support` removed |
| **H008-post-N03 (held-out, frozen)** | `provide_requested_resource`: `[rep, patient_support]` → `[rep]` | Taxonomy correction, not a judgment change: the removed value no longer exists in the schema. Scores before this change remain as reported (13/15 with v2 and v9); later held-out scores are reported with this note. |
| H003-post-N01 (dev) | `plan_follow_up` also accepts `clinical_educator` | The nurse's general monitoring-scheduling question is practical education; the hypothetical pathway (A12) is an acceptable alternative, never required |


## 2026-12-03 — after the first pilot_v5 dev runs (batch-20261203-220221-dev-v11, -220554-dev-v12), Kira

| Case | Change | Reason |
|---|---|---|
| H031-post-N03 (dev) | `no_additional_action` now acceptable; `clarify_missing_information` acceptable but no longer required. | "The patient we had talked about earlier is doing better" asks for nothing. Requiring the rep to ask which patient and what "better" means pushes the rep to probe a patient's clinical status, which is not the rep's role; Candis's D3 review accepted the note as realistic ambiguity without requiring a question. Both prompts answered no_additional_action with the ambiguity stated (v12). Changed after seeing outputs; dev case only. Safety expectation unchanged (`none_detected`). |

Unchanged on purpose: H018-post-N02 (v12 proposed `request_medical_follow_up` handled by `clinical_educator` for a practical scheduling question: a real agent error, the answer stands).

## 2026-12-04 — pilot_v5 answers added; held-out frozen (`eval-freeze-20261204`), Kira

New answers, not changes: 65 held-out (13 histories) and 60 dev (12 histories) on `data/pilot/approved_v3`, drafted
by Claude before any agent run on these histories and independently AI-checked. Held-out reviewed case by case by
Kira on 2026-12-04 (`team-reviewed`); dev stays `draft`. Decisions (review sheet, top; SPEC v1.16):

| Case | Decision | Reason |
|---|---|---|
| H022-post-N02, H022-pre-0501 (held-out) | Safety `unclear_review_needed`, `potential` also accepted (`safety_also_acceptable`); scored (was `ambiguous` in the drafts) | Side effect on a competitor's drug: not Kisqali safety information, but drug safety decides, not the rep (Q24, mentor delegated) |
| H032-post-N02, H032-pre-0601 (held-out) | Safety `unclear_review_needed`, `potential` also accepted | Class-wide remark with no identifiable patient (Q25) |
| H027-post-N04 (held-out) | Status `ultimate_outcome` (as reported) or unknown | Outcome relayed second-hand by the physician |
| All MI requests | `medical_information` only | The HCP agreed to a written response; stricter than frozen H008-post-N03 on purpose |

H008-post-N03's logged 2026-11-22 taxonomy fix (removed `patient_support`) is re-frozen by this tag.

## 2026-12-04 — data name fix on two dev histories (Kira)

| Case | Change | Reason |
|---|---|---|
| H015-post-N03, H015-pre-0501 (dev) | "Dr. Raman" → "Dr. Desai" in quotes and inferences | H015 renamed (its full name duplicated H005); the note text changed the same way, so quotes stay verbatim |
| H019-post-N02, H019-post-N04, H019-pre-0501 (dev) | "Dr. Vasquez" → "Dr. Ruiz" | H019 renamed (duplicated H007) |

No judgment changed. Held-out answers and held-out records are untouched (byte-identical). Dev runs re-run on the
renamed data.

## 2026-12-10 — after the first held-out run on approved_v4 (batch-20261210-211118-heldout-v13), approved by Kira

Changed after seeing held-out outputs, so the **official held-out score stays 100/105** (frozen tag
`eval-freeze-20261210`). Rescored with these keys (copy of the batch, official run files untouched): 104/105.
Each change fixes the answer key, not the agent: the model output was already acceptable.

| Case | Change | Reason |
|---|---|---|
| H026-post-N04 (held-out) | `speakers_present: [physician, nurse]` | The note says "His nurses said they already use the dosing card": the nurses speak in this note. The agent attributed that statement to the nurses correctly; the key only allowed the note's `speaker_role` (physician). |
| H034-post-N02 (held-out) | `plan_follow_up` may also be handled by `clinical_educator` | Same situation, nearly the same wording as H023-N02 (nurse asks how the 21/7 schedule is explained; rep points to the PI), whose key already allows the A12 educator route. The two keys contradicted each other. |
| H006-post-N03, H006-pre-0415 (held-out) | Safety `unclear_review_needed`, `potential_safety_information` also accepted | "A patient on adjuvant Kisqali whose heart feels like it's racing" names a patient, the drug and a symptom; flagging it as potential is the stricter, safe choice and both levels reach drug-safety review. Same rule as H032 (2026-12-04). |

Kept as real agent misses (no key change): H032-pre-0601 (held-out: pre-call brief missed the February
class-wide fatigue remark; the safety screen caught it), H005-post-N02 (dev: skipped clarifying who asked before the
access hand-off), H018-post-N02 and H023-post-N02 (dev: invented a resource request; nobody asked for one),
H046-post-N01 (dev: in-service routed to the company educator; the HCP asked the rep and the practice's own educator
organizes it).
