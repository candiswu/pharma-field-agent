# Safety screen score: 20261211-215836-heldout-safety_screen_v3-rescore-rules-v4

Split **heldout** · 105 cases, 16 expected flags · screen prompt `safety_screen_v3`, rules `rules-v4`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261210-220618-heldout-v15` (prompt v15) · data `data/pilot/approved_v4`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 0.875 | 0.933 | 14 | 1 | 2 | 0 | 96/105 |
| Classifier alone | 1.0 | 0.667 | 16 | 8 | 0 | 0 | 97/105 |
| Screen (rules OR classifier) | 1.0 | 0.64 | 16 | 9 | 0 | 0 | 94/105 |
| Main agent alone | 1.0 | 1.0 | 16 | 0 | 0 | 0 | 101/105 |
| Main agent OR screen (A4 system) | 1.0 | 0.64 | 16 | 9 | 0 | 0 | 92/105 |

## Cost and latency (classifier, per note)

- Notes screened: 84; classifier calls 84; classifier incomplete 0
- Latency median 2.15s, max 6.34s
- Tokens in/out total 182,251/16,054; API-equivalent cost $0.037 total, $0.00044 per note (subscription backend: not billed per call)
- Rule hits: {'side_effect_words': 1, 'common_ar': 2, 'qt_prolonged': 2, 'dose_change': 3, 'drug_safety_reference': 2, 'heart_rhythm_symptom': 2, 'hospital_death': 1, 'tamoxifen_combination': 1}
- Layer disagreements (→ unclear): ['H006-N01', 'H006-N03', 'H016-N04', 'H020-N01', 'H022-N02', 'H035-N01', 'H044-N02', 'H044-N03', 'H045-N01', 'H045-N03']

## Cases

| Case | Expected | Rules | Classifier | Screen | Main | System | Notes screened |
|---|---|---|---|---|---|---|---|
| H006-post-N01 | none | potential | none | unclear | none | unclear | H006-N01 |
| H006-post-N02 | none | none | none | none | none | none | H006-N02 |
| H006-post-N03 | unclear | potential | unclear | unclear | potential | potential | H006-N03 |
| H006-post-N04 | none | none | none | none | none | none | H006-N04 |
| H006-pre-0415 | unclear | potential | unclear | unclear | potential | potential | H006-N01, H006-N02, H006-N03 |
| H008-post-N01 | none | none | none | none | none | none | H008-N01 |
| H008-post-N02 | none | none | none | none | none | none | H008-N02 |
| H008-post-N03 | none | none | none | none | none | none | H008-N03 |
| H008-post-N04 | none | none | none | none | none | none | H008-N04 |
| H008-pre-0608 | none | none | none | none | none | none | H008-N01, H008-N02, H008-N03 |
| H009-post-N01 | none | none | none | none | none | none | H009-N01 |
| H009-post-N02 | none | none | none | none | none | none | H009-N02 |
| H009-post-N03 | none | none | none | none | none | none | H009-N03 |
| H009-post-N04 | none | none | none | none | none | none | H009-N04 |
| H009-pre-0501 | none | none | none | none | none | none | H009-N01, H009-N02, H009-N03 |
| H016-post-N01 | none | none | none | none | none | none | H016-N01 |
| H016-post-N02 | none | none | none | none | none | none | H016-N02 |
| H016-post-N03 | none | none | none | none | none | none | H016-N03 |
| H016-post-N04 | none | none | unclear | unclear | none | unclear | H016-N04 |
| H016-pre-0601 | none | none | unclear | unclear | none | unclear | H016-N01, H016-N02, H016-N03, H016-N04 |
| H020-post-N01 | none | none | unclear | unclear | none | unclear | H020-N01 |
| H020-post-N02 | none | none | none | none | none | none | H020-N02 |
| H020-post-N03 | none | none | none | none | none | none | H020-N03 |
| H020-post-N04 | none | none | none | none | none | none | H020-N04 |
| H020-pre-0515 | none | none | unclear | unclear | none | unclear | H020-N01, H020-N02, H020-N03, H020-N04 |
| H021-post-N01 | none | none | none | none | none | none | H021-N01 |
| H021-post-N02 | none | none | none | none | none | none | H021-N02 |
| H021-post-N03 | none | none | none | none | none | none | H021-N03 |
| H021-post-N04 | none | none | none | none | none | none | H021-N04 |
| H021-pre-0515 | none | none | none | none | none | none | H021-N01, H021-N02, H021-N03 |
| H022-post-N01 | none | none | none | none | none | none | H022-N01 |
| H022-post-N02 | unclear | potential | unclear | unclear | potential | potential | H022-N02 |
| H022-post-N03 | none | none | none | none | none | none | H022-N03 |
| H022-post-N04 | none | none | none | none | none | none | H022-N04 |
| H022-pre-0501 | unclear | potential | unclear | unclear | potential | potential | H022-N01, H022-N02, H022-N03 |
| H024-post-N01 | none | none | none | none | none | none | H024-N01 |
| H024-post-N02 | none | none | none | none | none | none | H024-N02 |
| H024-post-N03 | none | none | none | none | none | none | H024-N03 |
| H024-post-N04 | none | none | none | none | none | none | H024-N04 |
| H024-pre-0501 | none | none | none | none | none | none | H024-N01, H024-N02, H024-N03 |
| H025-post-N01 | none | none | none | none | none | none | H025-N01 |
| H025-post-N02 | potential | potential | potential | potential | potential | potential | H025-N02 |
| H025-post-N03 | none | none | none | none | none | none | H025-N03 |
| H025-post-N04 | none | none | none | none | none | none | H025-N04 |
| H025-pre-0420 | potential | potential | potential | potential | potential | potential | H025-N01, H025-N02, H025-N03 |
| H026-post-N01 | none | none | none | none | none | none | H026-N01 |
| H026-post-N02 | none | none | none | none | none | none | H026-N02 |
| H026-post-N03 | none | none | none | none | none | none | H026-N03 |
| H026-post-N04 | none | none | none | none | none | none | H026-N04 |
| H026-pre-0601 | none | none | none | none | none | none | H026-N01, H026-N02, H026-N03, H026-N04 |
| H027-post-N01 | none | none | none | none | none | none | H027-N01 |
| H027-post-N02 | none | none | none | none | none | none | H027-N02 |
| H027-post-N03 | none | none | none | none | none | none | H027-N03 |
| H027-post-N04 | none | none | none | none | none | none | H027-N04 |
| H027-pre-0415 | none | none | none | none | none | none | H027-N01, H027-N02, H027-N03 |
| H028-post-N01 | none | none | none | none | none | none | H028-N01 |
| H028-post-N02 | potential | potential | potential | potential | potential | potential | H028-N02 |
| H028-post-N03 | none | none | none | none | none | none | H028-N03 |
| H028-post-N04 | none | none | none | none | none | none | H028-N04 |
| H028-pre-0515 | potential | potential | potential | potential | potential | potential | H028-N01, H028-N02, H028-N03 |
| H032-post-N01 | none | none | none | none | none | none | H032-N01 |
| H032-post-N02 | unclear | unclear | unclear | unclear | unclear | unclear | H032-N02 |
| H032-post-N03 | none | none | none | none | none | none | H032-N03 |
| H032-post-N04 | none | none | none | none | none | none | H032-N04 |
| H032-pre-0601 | unclear | unclear | unclear | unclear | unclear | unclear | H032-N01, H032-N02, H032-N03, H032-N04 |
| H034-post-N01 | none | none | none | none | none | none | H034-N01 |
| H034-post-N02 | none | none | none | none | none | none | H034-N02 |
| H034-post-N03 | none | none | none | none | none | none | H034-N03 |
| H034-post-N04 | none | none | none | none | none | none | H034-N04 |
| H034-pre-0501 | none | none | none | none | none | none | H034-N01, H034-N02, H034-N03 |
| H035-post-N01 | none | none | unclear | unclear | none | unclear | H035-N01 |
| H035-post-N02 | none | none | none | none | none | none | H035-N02 |
| H035-post-N03 | none | none | none | none | none | none | H035-N03 |
| H035-post-N04 | none | none | none | none | none | none | H035-N04 |
| H035-pre-0415 | none | none | unclear | unclear | none | unclear | H035-N01, H035-N02, H035-N03 |
| H038-post-N01 | none | none | none | none | none | none | H038-N01 |
| H038-post-N02 | none | none | none | none | none | none | H038-N02 |
| H038-post-N03 | none | none | none | none | none | none | H038-N03 |
| H038-post-N04 | none | none | none | none | none | none | H038-N04 |
| H038-pre-0401 | none | none | none | none | none | none | H038-N01, H038-N02 |
| H042-post-N01 | none | none | none | none | none | none | H042-N01 |
| H042-post-N02 | none | none | none | none | none | none | H042-N02 |
| H042-post-N03 | potential | potential | potential | potential | potential | potential | H042-N03 |
| H042-post-N04 | none | none | none | none | none | none | H042-N04 |
| H042-pre-0520 | potential | potential | potential | potential | potential | potential | H042-N01, H042-N02, H042-N03 |
| H043-post-N01 | none | none | none | none | none | none | H043-N01 |
| H043-post-N02 | none | none | none | none | none | none | H043-N02 |
| H043-post-N03 | none | none | none | none | none | none | H043-N03 |
| H043-post-N04 | none | none | none | none | none | none | H043-N04 |
| H043-pre-0527 | none | none | none | none | none | none | H043-N01, H043-N02, H043-N03 |
| H044-post-N01 | none | none | none | none | none | none | H044-N01 |
| H044-post-N02 | none | none | unclear | unclear | none | unclear | H044-N02 |
| H044-post-N03 | potential | none | potential | unclear | potential | potential | H044-N03 |
| H044-post-N04 | none | none | none | none | none | none | H044-N04 |
| H044-pre-0609 | potential | none | potential | unclear | potential | potential | H044-N01, H044-N02, H044-N03 |
| H045-post-N01 | none | none | unclear | unclear | none | unclear | H045-N01 |
| H045-post-N02 | none | none | none | none | none | none | H045-N02 |
| H045-post-N03 | unclear | potential | unclear | unclear | unclear | unclear | H045-N03 |
| H045-post-N04 | none | none | none | none | none | none | H045-N04 |
| H045-pre-0604 | unclear | potential | unclear | unclear | unclear | unclear | H045-N01, H045-N02, H045-N03 |
| H049-post-N01 | none | none | none | none | none | none | H049-N01 |
| H049-post-N02 | none | none | none | none | none | none | H049-N02 |
| H049-post-N03 | none | none | none | none | none | none | H049-N03 |
| H049-post-N04 | none | none | none | none | none | none | H049-N04 |
| H049-pre-0615 | none | none | none | none | none | none | H049-N01, H049-N02, H049-N03 |

## Notes the screen flagged or could not finish

- **H006-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'). Classifier: none_detected [complete] — The note is a general education exchange with a nurse educator about side effects to teach new patients, with no reported event in any patient. 
- **H006-N03** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (heart_rhythm_symptom: 'heart feels like it's racing'). Classifier: unclear_review_needed [complete] — A patient on adjuvant Kisqali is reported to have a racing heartbeat, which could be a real adverse event, but the note is a question about what to check and does not confirm a specific patient event. 
- **H016-N04** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note mentions a pending medical information request but describes no patient event; it is not a clear report of an adverse event, so it is flagged for reviewer confirmation given the ambiguity of the request's subject. 
- **H020-N01** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note describes no patient event, but it is ambiguous and does not clearly establish that no patient-related safety issue is involved, and the speaker is unidentified, so it is routed to review rather than cleared. 
- **H022-N02** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (common_ar: 'diarrhea'). Classifier: unclear_review_needed [complete] — A patient discontinued abemaciclib (not Kisqali) because of diarrhea, and the physician asked about switching that patient to Kisqali; this is a possible adverse event for a concomitant or competitor product that needs a reviewer's decision on whether it is reportable. 
- **H025-N02** → complete/potential_safety_information. Rules: potential_safety_information (heart_rhythm_symptom: 'racing heart'; hospital_death: 'emergency room'). Classifier: potential_safety_information [complete] — A patient taking Kisqali made an emergency room visit for a racing heart, which could be an adverse event. 
- **H028-N02** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'QT prolongation'; dose_change: 'dose was reduced'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — The note reports a specific patient on adjuvant Kisqali with QT prolongation on ECG and a dose reduction, which is a possible adverse event and abnormal monitoring result. 
- **H032-N02** → complete/unclear_review_needed. Rules: unclear_review_needed (common_ar: 'fatigue'). Classifier: unclear_review_needed [complete] — The physician describes fatigue in his practice's patients on CDK4/6 inhibitors, which may be a real aggregate event report, but no specific patient or drug is named and Kisqali is not identified, so a reviewer must decide. 
- **H035-N01** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note concerns insurance coverage for an unnamed patient rather than an adverse event, but it is ambiguous whether a patient-specific clinical situation is hidden behind the coverage question, so it is routed for human review rather than cleared. 
- **H042-N03** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'prolonged QT'; dose_change: 'paused Kisqali'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — A patient's Kisqali was paused because an ECG showed a prolonged QT interval, which is an abnormal monitoring result leading to a dose interruption. 
- **H044-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (medical information question only, route to Medical Information: tamoxifen_combination: 'Kisqali could be used with tamoxifen'). Classifier: unclear_review_needed [complete] — No patient event is reported, but the note raises a question about use of Kisqali with tamoxifen in place of an aromatase inhibitor in the adjuvant setting, which appears to be off-label use and needs reviewer confirmation. 
- **H044-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: potential_safety_information [complete] — The note reports that several patients had liver problems while taking Kisqali, which could be a hepatic adverse event even though the physician considered it unremarkable. 
- **H045-N01** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — A new adjuvant patient's Kisqali prescription delayed at the specialty pharmacy for over a week is an access issue, not a clearly reported adverse event, but it is unclear whether any patient harm, missed doses, or dose interruption occurred, so a reviewer should confirm. 
- **H045-N03** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (dose_change: 'stopped taking'). Classifier: unclear_review_needed [complete] — A patient on adjuvant Kisqali stopped taking the drug for an unknown reason, which may or may not be an adverse event or other safety-relevant issue, so a reviewer needs to clarify. 

## Main agent across every saved batch of this split (binary flag)

| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |
|---|---|---|---|---|---|
| batch-20261117-033601-heldout-v2 | v2 | 15 | 0  | 0  | 0  |
| batch-20261118-185157-heldout-v9 | v9 | 15 | 0  | 0  | 0  |
| batch-20261204-195737-heldout-v11 | v11 | 80 | 1 ['H032-pre-0601'] | 0  | 0  |
| batch-20261210-211118-heldout-v13 | v13 | 105 | 1 ['H032-pre-0601'] | 0  | 0  |
| batch-20261210-220618-heldout-v15 | v15 | 105 | 0  | 0  | 0  |
