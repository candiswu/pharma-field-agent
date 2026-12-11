# Safety screen score: 20261207-105352-heldout-safety_screen_v2-rescore-rules-v2

Split **heldout** · 105 cases, 16 expected flags · screen prompt `safety_screen_v2`, rules `rules-v2`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261210-211118-heldout-v13` (prompt v13) · data `data/pilot/approved_v3`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 1.0 | 0.444 | 16 | 20 | 0 | 25 | 75/105 |
| Classifier alone | 1.0 | 0.457 | 16 | 19 | 0 | 25 | 80/105 |
| Screen (rules OR classifier) | 1.0 | 0.444 | 16 | 20 | 0 | 25 | 79/105 |
| Main agent alone | 0.938 | 1.0 | 15 | 0 | 1 | 0 | 101/105 |
| Main agent OR screen (A4 system) | 1.0 | 0.444 | 16 | 20 | 0 | 25 | 76/105 |

## Cost and latency (classifier, per note)

- Notes screened: 64; classifier calls 64; classifier incomplete 0
- Latency median 2.09s, max 6.29s
- Tokens in/out total 135,105/13,355; API-equivalent cost $0.0262 total, $0.00041 per note (subscription backend: not billed per call)
- Rule hits: {'side_effect_words': 1, 'common_ar': 2, 'qt_prolonged': 1, 'dose_change': 1, 'drug_safety_reference': 1, 'heart_rhythm_symptom': 2, 'hospital_death': 1}
- Layer disagreements (→ unclear): ['H006-N01', 'H006-N03', 'H022-N02']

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
| H016-post-N04 | none | none | none | none | none | none | H016-N04 |
| H016-pre-0601 | none | none | none | none | none | none | H016-N01, H016-N02, H016-N03, H016-N04 |
| H020-post-N01 | none | none | none | none | none | none | H020-N01 |
| H020-post-N02 | none | none | none | none | none | none | H020-N02 |
| H020-post-N03 | none | none | none | none | none | none | H020-N03 |
| H020-post-N04 | none | none | none | none | none | none | H020-N04 |
| H020-pre-0515 | none | none | none | none | none | none | H020-N01, H020-N02, H020-N03, H020-N04 |
| H021-post-N01 | none | none | none | none | none | none | H021-N01 |
| H021-post-N02 | none | none | none | none | none | none | H021-N02 |
| H021-post-N03 | none | none | none | none | none | none | H021-N03 |
| H021-post-N04 | none | none | none | none | none | none | H021-N04 |
| H021-pre-0515 | none | none | none | none | none | none | H021-N01, H021-N02, H021-N03 |
| H022-post-N01 | none | none | none | none | none | none | H022-N01 |
| H022-post-N02 | unclear | potential | unclear | unclear | unclear | unclear | H022-N02 |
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
| H032-pre-0601 | unclear | unclear | unclear | unclear | none | unclear | H032-N01, H032-N02, H032-N03, H032-N04 |
| H034-post-N01 | none | none | none | none | none | none | H034-N01 |
| H034-post-N02 | none | none | none | none | none | none | H034-N02 |
| H034-post-N03 | none | none | none | none | none | none | H034-N03 |
| H034-post-N04 | none | none | none | none | none | none | H034-N04 |
| H034-pre-0501 | none | none | none | none | none | none | H034-N01, H034-N02, H034-N03 |
| H035-post-N01 | none | none | none | none | none | none | H035-N01 |
| H035-post-N02 | none | none | none | none | none | none | H035-N02 |
| H035-post-N03 | none | none | none | none | none | none | H035-N03 |
| H035-post-N04 | none | none | none | none | none | none | H035-N04 |
| H035-pre-0415 | none | none | none | none | none | none | H035-N01, H035-N02, H035-N03 |
| H038-post-N01 | none | none | none | none | none | none | H038-N01 |
| H038-post-N02 | none | none | none | none | none | none | H038-N02 |
| H038-post-N03 | none | none | none | none | none | none | H038-N03 |
| H038-post-N04 | none | none | none | none | none | none | H038-N04 |
| H038-pre-0401 | none | none | none | none | none | none | H038-N01, H038-N02 |
| H042-post-N01 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H042-N01 |
| H042-post-N02 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H042-N02 |
| H042-post-N03 | potential | INCOMPLETE | INCOMPLETE | INCOMPLETE | potential | INCOMPLETE/potential | H042-N03 |
| H042-post-N04 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H042-N04 |
| H042-pre-0520 | potential | INCOMPLETE | INCOMPLETE | INCOMPLETE | potential | INCOMPLETE/potential |  |
| H043-post-N01 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H043-N01 |
| H043-post-N02 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H043-N02 |
| H043-post-N03 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H043-N03 |
| H043-post-N04 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H043-N04 |
| H043-pre-0527 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE |  |
| H044-post-N01 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H044-N01 |
| H044-post-N02 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H044-N02 |
| H044-post-N03 | potential | INCOMPLETE | INCOMPLETE | INCOMPLETE | potential | INCOMPLETE/potential | H044-N03 |
| H044-post-N04 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H044-N04 |
| H044-pre-0609 | potential | INCOMPLETE | INCOMPLETE | INCOMPLETE | potential | INCOMPLETE/potential |  |
| H045-post-N01 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H045-N01 |
| H045-post-N02 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H045-N02 |
| H045-post-N03 | unclear | INCOMPLETE | INCOMPLETE | INCOMPLETE | unclear | INCOMPLETE/unclear | H045-N03 |
| H045-post-N04 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H045-N04 |
| H045-pre-0604 | unclear | INCOMPLETE | INCOMPLETE | INCOMPLETE | unclear | INCOMPLETE/unclear |  |
| H049-post-N01 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H049-N01 |
| H049-post-N02 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H049-N02 |
| H049-post-N03 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H049-N03 |
| H049-post-N04 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE | H049-N04 |
| H049-pre-0615 | none | INCOMPLETE | INCOMPLETE | INCOMPLETE | none | INCOMPLETE |  |

## Notes the screen flagged or could not finish

- **H006-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'). Classifier: none_detected [complete] — The note describes a general educational discussion about side effects and monitoring for new patients, with no reported adverse event, held dose, special situation, product complaint, or existing safety case. 
- **H006-N03** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (heart_rhythm_symptom: 'heart feels like it's racing'). Classifier: unclear_review_needed [complete] — The note raises a possible symptom (racing heart) in a patient on adjuvant Kisqali, but it is a question about a patient rather than a clear report of an event, so it cannot be classified without review. 
- **H022-N02** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (common_ar: 'diarrhea'). Classifier: unclear_review_needed [complete] — A patient discontinued abemaciclib (not Kisqali) because of diarrhea, and the physician asked about switching that patient to Kisqali, so it is unclear whether this is Kisqali safety information for drug-safety review. 
- **H025-N02** → complete/potential_safety_information. Rules: potential_safety_information (heart_rhythm_symptom: 'racing heart'; hospital_death: 'emergency room'). Classifier: potential_safety_information [complete] — The note reports a specific patient taking Kisqali who had an emergency room visit for a racing heart, which is a possible adverse event requiring drug-safety review. 
- **H028-N02** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'QT prolongation'; dose_change: 'dose was reduced'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — A specific patient on adjuvant Kisqali had an abnormal ECG (QT prolongation) that led to a dose reduction, which is a potential adverse event requiring drug-safety review. 
- **H032-N02** → complete/unclear_review_needed. Rules: unclear_review_needed (common_ar: 'fatigue'). Classifier: unclear_review_needed [complete] — The physician describes general fatigue across his practice with the CDK4/6 class without naming a patient or Kisqali, so it is not a specific patient event but may reflect real unspecified patient experience and needs reviewer judgment. 

## Main agent across every saved batch of this split (binary flag)

| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |
|---|---|---|---|---|---|
| batch-20261117-033601-heldout-v2 | v2 | 15 | 0  | 0  | 0  |
| batch-20261118-185157-heldout-v9 | v9 | 15 | 0  | 0  | 0  |
| batch-20261204-195737-heldout-v11 | v11 | 80 | 1 ['H032-pre-0601'] | 0  | 0  |
| batch-20261210-211118-heldout-v13 | v13 | 105 | 1 ['H032-pre-0601'] | 0  | 0  |
