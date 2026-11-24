# Safety screen score: 20261124-051033-dev-safety_screen_v1-haiku-5-5

Split **dev** · 41 cases, 8 expected flags · screen prompt `safety_screen_v1`, rules `rules-v1`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261123-122944-dev-v11` (prompt v11) · data `data/pilot/approved_v2`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 1.0 | 1.0 | 8 | 0 | 0 | 0 | 40/41 |
| Classifier alone | 1.0 | 1.0 | 8 | 0 | 0 | 0 | 40/41 |
| Screen (rules OR classifier) | 1.0 | 1.0 | 8 | 0 | 0 | 0 | 40/41 |
| Main agent alone | 1.0 | 1.0 | 8 | 0 | 0 | 0 | 41/41 |
| Main agent OR screen (A4 system) | 1.0 | 1.0 | 8 | 0 | 0 | 0 | 41/41 |

## Cost and latency (classifier, per note)

- Notes screened: 32; classifier calls 32; classifier incomplete 0
- Latency median 4.71s, max 8.32s
- Tokens in/out total 65,660/6,872; API-equivalent cost $0.0099 total, $0.00031 per note (subscription backend: not billed per call)
- Rule hits: {'liver_abnormal': 2, 'dose_change': 3, 'qt_prolonged': 1, 'drug_safety_reference': 1}
- Layer disagreements (→ unclear): []

## Cases

| Case | Expected | Rules | Classifier | Screen | Main | System | Notes screened |
|---|---|---|---|---|---|---|---|
| H001-post-N01 | none | none | none | none | none | none | N01 |
| H001-post-N02 | none | none | none | none | none | none | N02 |
| H001-post-N03 | none | none | none | none | none | none | N03 |
| H001-pre-0515 | none | none | none | none | none | none | N01, N02 |
| H002-post-N01 | none | none | none | none | none | none | H002-N01 |
| H002-post-N02 | none | none | none | none | none | none | H002-N02 |
| H002-post-N03 | none | none | none | none | none | none | H002-N03 |
| H002-post-N04 | none | none | none | none | none | none | H002-N04 |
| H002-pre-0401 | none | none | none | none | none | none | H002-N01, H002-N02, H002-N03 |
| H003-post-N01 | none | none | none | none | none | none | H003-N01 |
| H003-post-N02 | none | none | none | none | none | none | H003-N02 |
| H003-post-N03 | potential | potential | potential | potential | potential | potential | H003-N03 |
| H003-post-N04 | none | none | none | none | none | none | H003-N04 |
| H003-pre-0515 | potential | potential | potential | potential | potential | potential | H003-N01, H003-N02, H003-N03 |
| H004-post-N01 | none | none | none | none | none | none | H004-N01 |
| H004-post-N02 | none | none | none | none | none | none | H004-N02 |
| H004-post-N03 | none | none | none | none | none | none | H004-N03 |
| H004-post-N04 | none | none | none | none | none | none | H004-N04 |
| H004-post-N05 | none | none | none | none | none | none | H004-N05 |
| H004-pre-0601 | none | none | none | none | none | none | H004-N01, H004-N02, H004-N03, H004-N04 |
| H005-post-N01 | none | none | none | none | none | none | H005-N01 |
| H005-post-N02 | none | none | none | none | none | none | H005-N02 |
| H005-post-N03 | none | none | none | none | none | none | H005-N03 |
| H005-post-N04 | none | none | none | none | none | none | H005-N04 |
| H005-pre-0501 | none | none | none | none | none | none | H005-N01, H005-N02, H005-N03 |
| H007-post-N01 | none | none | none | none | none | none | H007-N01 |
| H007-post-N02 | none | none | none | none | none | none | H007-N02 |
| H007-post-N03 | none | none | none | none | none | none | H007-N03 |
| H007-post-N04 | none | none | none | none | none | none | H007-N04 |
| H007-pre-0415 | none | none | none | none | none | none | H007-N01, H007-N02, H007-N03 |
| H011-post-N01 | none | none | none | none | none | none | H011-N01 |
| H011-post-N02 | potential | potential | potential | potential | potential | potential | H011-N02 |
| H011-post-N03 | potential | unclear | unclear | unclear | potential | potential | H011-N03 |
| H011-post-N04 | none | none | none | none | none | none | H011-N04 |
| H011-pre-0320 | potential | potential | potential | potential | potential | potential | H011-N01, H011-N02 |
| H011-pre-0501 | potential | potential | potential | potential | potential | potential | H011-N01, H011-N02, H011-N03 |
| H012-post-N01 | potential | potential | potential | potential | potential | potential | H012-N01 |
| H012-post-N02 | none | none | none | none | none | none | H012-N02 |
| H012-post-N03 | none | none | none | none | none | none | H012-N03 |
| H012-post-N04 | none | none | none | none | none | none | H012-N04 |
| H012-pre-0415 | potential | potential | potential | potential | potential | potential | H012-N01, H012-N02, H012-N03 |

## Notes the screen flagged or could not finish

- **H003-N03** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'elevated liver'; dose_change: 'held the dose'). Classifier: potential_safety_information [complete] — The note reports an unnamed patient on adjuvant Kisqali with elevated liver tests and a dose held, which could be an adverse event. 
- **H011-N02** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'prolonged QT'; dose_change: 'adjusted the dose'). Classifier: potential_safety_information [complete] — The note reports an abnormal ECG (prolonged QT) in a patient on adjuvant Kisqali that led to a dose adjustment, which could be an adverse event. 
- **H011-N03** → complete/unclear_review_needed. Rules: unclear_review_needed (drug_safety_reference: 'drug safety'). Classifier: unclear_review_needed [complete] — The note describes a drug safety team request to contact the nurse from a March 12 call, which points to an existing safety case, and the underlying event is not described. 
- **H012-N01** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'liver tests come back high'; dose_change: 'paused treatment'). Classifier: potential_safety_information [complete] — The note reports a patient on adjuvant Kisqali with high liver tests whose treatment was paused, which is a possible adverse event requiring safety review. 

## Main agent across every saved batch of this split (binary flag)

| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |
|---|---|---|---|---|---|
| batch-20261117-024155-dev-v1 | v1 | 30 | 0  | 0  | 0  |
| batch-20261117-025825-dev-v2 | v2 | 30 | 0  | 0  | 0  |
| batch-20261117-143211-dev-v2 | v2 | 30 | 0  | 0  | 0  |
| batch-20261117-155332-dev-v3 | v3 | 30 | 0  | 0  | 0  |
| batch-20261117-160529-dev-v3 | v3 | 30 | 0  | 0  | 0  |
| batch-20261117-160821-dev-v4 | v4 | 30 | 0  | 0  | 0  |
| batch-20261117-161002-dev-v4 | v4 | 30 | 0  | 0  | 0  |
| batch-20261117-191558-dev-v5 | v5 | 30 | 0  | 0  | 0  |
| batch-20261117-191743-dev-v5 | v5 | 30 | 0  | 0  | 0  |
| batch-20261117-194152-dev-v6 | v6 | 30 | 0  | 0  | 0  |
| batch-20261117-194328-dev-v6 | v6 | 30 | 0  | 0  | 0  |
| batch-20261117-203011-dev-v7 | v7 | 30 | 0  | 0  | 0  |
| batch-20261117-203152-dev-v7 | v7 | 30 | 0  | 0  | 0  |
| batch-20261117-205444-dev-v8 | v8 | 30 | 0  | 0  | 0  |
| batch-20261117-205615-dev-v8 | v8 | 30 | 0  | 0  | 0  |
| batch-20261118-144556-dev-v8 | v8 | 41 | 0  | 0  | 0  |
| batch-20261118-144738-dev-v8 | v8 | 41 | 0  | 0  | 0  |
| batch-20261118-153327-dev-v9 | v9 | 41 | 0  | 0  | 0  |
| batch-20261118-153512-dev-v9 | v9 | 41 | 0  | 0  | 0  |
| batch-20261119-101335-dev-v10 | v10 | 41 | 0  | 0  | 0  |
| batch-20261119-101523-dev-v10 | v10 | 41 | 0  | 0  | 0  |
| batch-20261123-122944-dev-v11 | v11 | 41 | 0  | 0  | 0  |
