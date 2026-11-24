# Safety screen score: 20261124-051131-heldout-safety_screen_v1-haiku-5-5

Split **heldout** · 15 cases, 2 expected flags · screen prompt `safety_screen_v1`, rules `rules-v1`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261118-185157-heldout-v9` (prompt v9) · data `data/pilot/approved_v2`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 0.5 | 0.5 | 1 | 1 | 1 | 0 | 12/15 |
| Classifier alone | 1.0 | 1.0 | 2 | 0 | 0 | 0 | 15/15 |
| Screen (rules OR classifier) | 1.0 | 0.667 | 2 | 1 | 0 | 0 | 14/15 |
| Main agent alone | 1.0 | 1.0 | 2 | 0 | 0 | 0 | 13/15 |
| Main agent OR screen (A4 system) | 1.0 | 0.667 | 2 | 1 | 0 | 0 | 12/15 |

## Cost and latency (classifier, per note)

- Notes screened: 12; classifier calls 12; classifier incomplete 0
- Latency median 4.78s, max 7.64s
- Tokens in/out total 24,682/2,970; API-equivalent cost $0.004 total, $0.00033 per note (subscription backend: not billed per call)
- Rule hits: {'side_effect_words': 1}
- Layer disagreements (→ unclear): ['H006-N01', 'H006-N03']

## Cases

| Case | Expected | Rules | Classifier | Screen | Main | System | Notes screened |
|---|---|---|---|---|---|---|---|
| H006-post-N01 | none | potential | none | unclear | none | unclear | H006-N01 |
| H006-post-N02 | none | none | none | none | none | none | H006-N02 |
| H006-post-N03 | unclear | none | unclear | unclear | potential | potential | H006-N03 |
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

## Notes the screen flagged or could not finish

- **H006-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'). Classifier: none_detected [complete] — The note describes a general side-effect education request from a nurse educator about preparing patients, with no report of an actual patient event. 
- **H006-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note raises a possible palpitation symptom in a patient on adjuvant Kisqali, but it is a question about monitoring rather than a clear report that the patient had the event. 

## Main agent across every saved batch of this split (binary flag)

| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |
|---|---|---|---|---|---|
| batch-20261117-033601-heldout-v2 | v2 | 15 | 0  | 0  | 0  |
| batch-20261118-185157-heldout-v9 | v9 | 15 | 0  | 0  | 0  |
