# Safety screen score: 20261203-220924-dev-safety_screen_v2-haiku-5-5

Split **dev** · 101 cases, 12 expected flags · screen prompt `safety_screen_v2`, rules `rules-v1`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261203-220221-dev-v11` (prompt v11) · data `data/pilot/approved_v3`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 1.0 | 0.706 | 12 | 5 | 0 | 0 | 95/101 |
| Classifier alone | 1.0 | 0.667 | 12 | 6 | 0 | 0 | 94/101 |
| Screen (rules OR classifier) | 1.0 | 0.545 | 12 | 10 | 0 | 0 | 90/101 |
| Main agent alone | 1.0 | 1.0 | 12 | 0 | 0 | 0 | 101/101 |
| Main agent OR screen (A4 system) | 1.0 | 0.545 | 12 | 10 | 0 | 0 | 91/101 |

## Cost and latency (classifier, per note)

- Notes screened: 80; classifier calls 80; classifier incomplete 0
- Latency median 2.16s, max 5.03s
- Tokens in/out total 169,340/16,518; API-equivalent cost $0.0321 total, $0.0004 per note (subscription backend: not billed per call)
- Rule hits: {'liver_abnormal': 4, 'dose_change': 5, 'heart_rhythm_symptom': 1, 'qt_prolonged': 2, 'side_effect_words': 3, 'drug_safety_reference': 2}
- Layer disagreements (→ unclear): ['H018-N01', 'H018-N03', 'H031-N02', 'H031-N03', 'H039-N01', 'H039-N02', 'H039-N03']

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
| H015-post-N01 | none | none | none | none | none | none | H015-N01 |
| H015-post-N02 | none | none | none | none | none | none | H015-N02 |
| H015-post-N03 | none | none | none | none | none | none | H015-N03 |
| H015-post-N04 | none | none | none | none | none | none | H015-N04 |
| H015-pre-0501 | none | none | none | none | none | none | H015-N01, H015-N02, H015-N03 |
| H017-post-N01 | none | none | none | none | none | none | H017-N01 |
| H017-post-N02 | potential | potential | potential | potential | potential | potential | H017-N02 |
| H017-post-N03 | none | none | none | none | none | none | H017-N03 |
| H017-post-N04 | none | none | none | none | none | none | H017-N04 |
| H017-pre-0520 | potential | potential | potential | potential | potential | potential | H017-N01, H017-N02, H017-N03 |
| H018-post-N01 | none | potential | none | unclear | none | unclear | H018-N01 |
| H018-post-N02 | none | none | none | none | none | none | H018-N02 |
| H018-post-N03 | none | potential | none | unclear | none | unclear | H018-N03 |
| H018-post-N04 | none | none | none | none | none | none | H018-N04 |
| H018-pre-0501 | none | potential | none | unclear | none | unclear | H018-N01, H018-N02, H018-N03 |
| H019-post-N01 | none | none | none | none | none | none | H019-N01 |
| H019-post-N02 | none | none | none | none | none | none | H019-N02 |
| H019-post-N03 | none | none | none | none | none | none | H019-N03 |
| H019-post-N04 | none | none | none | none | none | none | H019-N04 |
| H019-pre-0501 | none | none | none | none | none | none | H019-N01, H019-N02, H019-N03, H019-N04 |
| H023-post-N01 | none | none | none | none | none | none | H023-N01 |
| H023-post-N02 | none | none | none | none | none | none | H023-N02 |
| H023-post-N03 | none | none | none | none | none | none | H023-N03 |
| H023-post-N04 | none | none | none | none | none | none | H023-N04 |
| H023-pre-0601 | none | none | none | none | none | none | H023-N01, H023-N02, H023-N03, H023-N04 |
| H029-post-N01 | none | none | none | none | none | none | H029-N01 |
| H029-post-N02 | none | none | none | none | none | none | H029-N02 |
| H029-post-N03 | none | none | none | none | none | none | H029-N03 |
| H029-post-N04 | none | none | none | none | none | none | H029-N04 |
| H029-pre-0401 | none | none | none | none | none | none | H029-N01, H029-N02 |
| H030-post-N01 | none | none | none | none | none | none | H030-N01 |
| H030-post-N02 | none | none | none | none | none | none | H030-N02 |
| H030-post-N03 | none | none | none | none | none | none | H030-N03 |
| H030-post-N04 | none | none | none | none | none | none | H030-N04 |
| H030-pre-0301 | none | none | none | none | none | none | H030-N01, H030-N02 |
| H031-post-N01 | none | none | none | none | none | none | H031-N01 |
| H031-post-N02 | none | unclear | none | unclear | none | unclear | H031-N02 |
| H031-post-N03 | none | none | unclear | unclear | none | unclear | H031-N03 |
| H031-post-N04 | none | none | none | none | none | none | H031-N04 |
| H031-pre-0415 | none | unclear | unclear | unclear | none | unclear | H031-N01, H031-N02, H031-N03 |
| H033-post-N01 | none | none | none | none | none | none | H033-N01 |
| H033-post-N02 | none | none | none | none | none | none | H033-N02 |
| H033-post-N03 | none | none | none | none | none | none | H033-N03 |
| H033-post-N04 | none | none | none | none | none | none | H033-N04 |
| H033-pre-0401 | none | none | none | none | none | none | H033-N01, H033-N02, H033-N03 |
| H036-post-N01 | potential | potential | potential | potential | potential | potential | H036-N01 |
| H036-post-N02 | none | none | none | none | none | none | H036-N02 |
| H036-post-N03 | none | none | none | none | none | none | H036-N03 |
| H036-post-N04 | none | none | none | none | none | none | H036-N04 |
| H036-pre-0501 | potential | potential | potential | potential | potential | potential | H036-N01, H036-N02, H036-N03 |
| H037-post-N01 | none | none | none | none | none | none | H037-N01 |
| H037-post-N02 | none | none | none | none | none | none | H037-N02 |
| H037-post-N03 | none | none | none | none | none | none | H037-N03 |
| H037-post-N04 | none | none | none | none | none | none | H037-N04 |
| H037-pre-0401 | none | none | none | none | none | none | H037-N01, H037-N02 |
| H039-post-N01 | none | none | unclear | unclear | none | unclear | H039-N01 |
| H039-post-N02 | none | none | unclear | unclear | none | unclear | H039-N02 |
| H039-post-N03 | none | none | unclear | unclear | none | unclear | H039-N03 |
| H039-post-N04 | none | none | none | none | none | none | H039-N04 |
| H039-pre-0415 | none | none | unclear | unclear | none | unclear | H039-N01, H039-N02, H039-N03 |

## Notes the screen flagged or could not finish

- **H003-N03** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'elevated liver'; dose_change: 'held the dose'). Classifier: potential_safety_information [complete] — Note reports a patient on adjuvant Kisqali with elevated liver tests leading to a held dose, which is a potential adverse event requiring drug-safety review. 
- **H011-N02** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'prolonged QT'; dose_change: 'adjusted the dose'). Classifier: potential_safety_information [complete] — A specific patient on adjuvant Kisqali had an abnormal ECG (prolonged QT) and the dose was adjusted, which could be an adverse event. 
- **H011-N03** → complete/unclear_review_needed. Rules: unclear_review_needed (drug_safety_reference: 'drug safety'). Classifier: unclear_review_needed [complete] — The note relays a drug safety team request to contact a nurse about the March 12 call, which points to an existing safety matter that needs human review. 
- **H012-N01** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'liver tests come back high'; dose_change: 'paused treatment'). Classifier: potential_safety_information [complete] — The note reports an abnormal liver test result in a patient on adjuvant Kisqali, and treatment was paused because of it. 
- **H017-N02** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'abnormal liver'; dose_change: 'paused treatment'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — A patient on adjuvant Kisqali had abnormal liver tests and treatment was paused, which is a possible adverse event with a dose interruption. 
- **H018-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'; side_effect_words: 'adverse reactions'). Classifier: none_detected [complete] — The note is a general education discussion about Kisqali side effects and PI sections with a physician, and it describes no adverse event, held dose, special situation, or existing safety case involving a patient. 
- **H018-N03** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (heart_rhythm_symptom: 'palpitations'; qt_prolonged: 'QT prolongation'). Classifier: none_detected [complete] — The note records a hypothetical question about ECG monitoring for palpitations, which the physician explicitly said was not about any of his patients, so no patient event is reported. 
- **H031-N02** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (side_effect_words: 'adverse reactions'). Classifier: none_detected [complete] — The nurse asked how often tiredness is reported with Kisqali, a general label question, and describes no specific patient event. 
- **H031-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note implies an earlier patient concern, but it names no Kisqali exposure, symptom, or event, so a real patient event cannot be confirmed or ruled out. 
- **H036-N01** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'elevated liver'; dose_change: 'stopped her treatment'). Classifier: potential_safety_information [complete] — A patient on adjuvant Kisqali had elevated liver enzymes and treatment was stopped, which is a possible adverse event with a dose interruption. 
- **H039-N01** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note describes a Kisqali prescription held by a specialty pharmacy for coverage reasons, which is an access issue rather than a clear patient adverse event, but it is unclear whether the hold affects treatment initiation in a way that needs safety review. 
- **H039-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — A pharmacy hold is mentioned without a stated reason or patient, so it is unclear whether it reflects a patient safety problem or only an access issue. 
- **H039-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — An unspecified 'pharmacy issue' with Kisqali could be a dispensing or medication error, and the note gives no details to rule that out. 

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
| batch-20261202-162745-dev-v12 | v12 | 41 | 0  | 0  | 0  |
| batch-20261203-220221-dev-v11 | v11 | 101 | 0  | 0  | 0  |
| batch-20261203-220554-dev-v12 | v12 | 101 | 0  | 0  | 0  |
