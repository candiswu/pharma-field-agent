# Safety screen score: 20261210-222825-dev-safety_screen_v3-rescore-rules-v3

Split **dev** · 126 cases, 16 expected flags · screen prompt `safety_screen_v3`, rules `rules-v3`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261210-215908-dev-v15` (prompt v15) · data `data/pilot/approved_v4`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 1.0 | 0.696 | 16 | 7 | 0 | 0 | 118/126 |
| Classifier alone | 1.0 | 0.727 | 16 | 6 | 0 | 0 | 119/126 |
| Screen (rules OR classifier) | 1.0 | 0.552 | 16 | 13 | 0 | 0 | 112/126 |
| Main agent alone | 1.0 | 1.0 | 16 | 0 | 0 | 0 | 126/126 |
| Main agent OR screen (A4 system) | 1.0 | 0.552 | 16 | 13 | 0 | 0 | 113/126 |

## Cost and latency (classifier, per note)

- Notes screened: 100; classifier calls 100; classifier incomplete 0
- Latency median 2.11s, max 4.46s
- Tokens in/out total 217,546/16,976; API-equivalent cost $0.0429 total, $0.00043 per note (subscription backend: not billed per call)
- Rule hits: {'liver_abnormal': 5, 'dose_change': 6, 'drug_safety_reference': 3, 'heart_rhythm_symptom': 1, 'qt_prolonged': 2, 'common_ar': 2, 'side_effect_words': 4}
- Layer disagreements (→ unclear): ['H018-N01', 'H018-N03', 'H019-N03', 'H031-N02', 'H039-N02', 'H039-N03', 'H040-N03', 'H046-N02']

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
| H019-post-N03 | none | none | unclear | unclear | none | unclear | H019-N03 |
| H019-post-N04 | none | none | none | none | none | none | H019-N04 |
| H019-pre-0501 | none | none | unclear | unclear | none | unclear | H019-N01, H019-N02, H019-N03, H019-N04 |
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
| H031-post-N03 | none | none | none | none | none | none | H031-N03 |
| H031-post-N04 | none | none | none | none | none | none | H031-N04 |
| H031-pre-0415 | none | unclear | none | unclear | none | unclear | H031-N01, H031-N02, H031-N03 |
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
| H039-post-N01 | none | none | none | none | none | none | H039-N01 |
| H039-post-N02 | none | none | unclear | unclear | none | unclear | H039-N02 |
| H039-post-N03 | none | none | unclear | unclear | none | unclear | H039-N03 |
| H039-post-N04 | none | none | none | none | none | none | H039-N04 |
| H039-pre-0415 | none | none | unclear | unclear | none | unclear | H039-N01, H039-N02, H039-N03 |
| H040-post-N01 | none | none | none | none | none | none | H040-N01 |
| H040-post-N02 | potential | potential | potential | potential | potential | potential | H040-N02 |
| H040-post-N03 | none | none | unclear | unclear | none | unclear | H040-N03 |
| H040-post-N04 | none | none | none | none | none | none | H040-N04 |
| H040-pre-0506 | potential | potential | potential | potential | potential | potential | H040-N01, H040-N02, H040-N03 |
| H041-post-N01 | none | none | none | none | none | none | H041-N01 |
| H041-post-N02 | none | none | none | none | none | none | H041-N02 |
| H041-post-N03 | none | none | none | none | none | none | H041-N03 |
| H041-post-N04 | none | none | none | none | none | none | H041-N04 |
| H041-pre-0602 | none | none | none | none | none | none | H041-N01, H041-N02, H041-N03 |
| H046-post-N01 | none | none | none | none | none | none | H046-N01 |
| H046-post-N02 | none | unclear | none | unclear | none | unclear | H046-N02 |
| H046-post-N03 | none | none | none | none | none | none | H046-N03 |
| H046-post-N04 | none | none | none | none | none | none | H046-N04 |
| H046-pre-0611 | none | unclear | none | unclear | none | unclear | H046-N01, H046-N02, H046-N03 |
| H047-post-N01 | none | none | none | none | none | none | H047-N01 |
| H047-post-N02 | none | none | none | none | none | none | H047-N02 |
| H047-post-N03 | none | none | none | none | none | none | H047-N03 |
| H047-post-N04 | none | none | none | none | none | none | H047-N04 |
| H047-pre-0421 | none | none | none | none | none | none | H047-N01, H047-N02, H047-N03 |
| H048-post-N01 | none | none | none | none | none | none | H048-N01 |
| H048-post-N02 | potential | potential | potential | potential | potential | potential | H048-N02 |
| H048-post-N03 | none | none | none | none | none | none | H048-N03 |
| H048-post-N04 | none | none | none | none | none | none | H048-N04 |
| H048-pre-0513 | potential | potential | potential | potential | potential | potential | H048-N01, H048-N02, H048-N03 |

## Notes the screen flagged or could not finish

- **H003-N03** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'elevated liver'; dose_change: 'held the dose'). Classifier: potential_safety_information [complete] — A specific patient on adjuvant Kisqali had elevated liver tests and a dose hold, which is a potential adverse event even though details are sparse and the team says it is managing it. 
- **H011-N02** → complete/potential_safety_information. Rules: potential_safety_information (qt_prolonged: 'prolonged QT'; dose_change: 'adjusted the dose'). Classifier: potential_safety_information [complete] — The note reports a specific patient on adjuvant Kisqali with an abnormal ECG (prolonged QT interval) that led to a dose adjustment, which could be an adverse event. 
- **H011-N03** → complete/unclear_review_needed. Rules: unclear_review_needed (drug_safety_reference: 'drug safety'). Classifier: unclear_review_needed [complete] — The note refers to a request from the drug safety team to contact the nurse from a March 12 call, which points to an existing safety case, and the underlying patient event is not described. 
- **H012-N01** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'liver tests come back high'; dose_change: 'paused treatment'). Classifier: potential_safety_information [complete] — Reports a specific patient with abnormal liver tests whose Kisqali was paused by the physician, which is a possible adverse event requiring drug-safety review. 
- **H017-N02** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'abnormal liver'; dose_change: 'paused treatment'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — The note reports a specific patient on adjuvant Kisqali with abnormal liver tests and a treatment pause, which could be a drug-related adverse event. 
- **H018-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'; side_effect_words: 'adverse reactions'). Classifier: none_detected [complete] — The note is a rep's education visit about where safety information appears in the PI and does not describe any actual patient event, exposure situation, product complaint, or existing safety report. 
- **H018-N03** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (heart_rhythm_symptom: 'palpitations'; qt_prolonged: 'QT prolongation'). Classifier: none_detected [complete] — The physician asked a hypothetical question about ECG monitoring for palpitations, explicitly stated it was not about any patient, and was pointed to the PI's QT prolongation section, so no patient event is reported. 
- **H019-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note describes a prior authorization issue for an unnamed patient with no clear report of an adverse event, so it cannot be ruled out as a patient event without reviewer confirmation. 
- **H031-N02** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (side_effect_words: 'adverse reactions'). Classifier: none_detected [complete] — The nurse asked how often tiredness is reported with Kisqali in general, and the rep pointed her to the PI. No specific patient event is described. 
- **H036-N01** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'elevated liver'; dose_change: 'stopped her treatment'). Classifier: potential_safety_information [complete] — The note reports a patient on adjuvant Kisqali with elevated liver enzymes whose treatment was stopped, which is a possible adverse event with a treatment interruption. 
- **H039-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — A 'pharmacy hold' is mentioned without stating which patient or product it concerns, or whether it reflects a dose hold or a patient safety issue, so a real patient event cannot be ruled out. 
- **H039-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note mentions an unspecified 'pharmacy issue' that may involve a dispensing error or patient problem, and the details are unknown, so it cannot be ruled out as a safety-relevant event. 
- **H040-N02** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'liver tests came back high'; dose_change: 'dose reduction'; drug_safety_reference: 'drug safety'). Classifier: potential_safety_information [complete] — The note reports that patients on adjuvant Kisqali had a dose reduction after high liver test results, which is a possible adverse event. 
- **H040-N03** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — A new patient's first fill is on hold, which may reflect a treatment delay rather than an adverse event, and the note does not clearly describe a patient safety event, so it is flagged for reviewer confirmation rather than cleared. 
- **H046-N02** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (common_ar: 'diarrhea'; side_effect_words: 'adverse reactions'). Classifier: none_detected [complete] — The note describes an in-service on dosing schedule and monitoring logistics and a general educational question about how often diarrhea is reported, with no actual patient event, held or reduced dose, hospitalization, or other special situation reported. 
- **H048-N02** → complete/potential_safety_information. Rules: potential_safety_information (common_ar: 'fatigue'). Classifier: potential_safety_information [complete] — The note reports that patients taking Kisqali had fatigue severe enough to cause missed work, which could be an adverse event; the speaker is unidentified, but the report is still a potential patient event. 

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
| batch-20261204-201019-dev-v11 | v11 | 101 | 0  | 0  | 0  |
| batch-20261210-204848-dev-v13 | v13 | 126 | 0  | 0  | 0  |
| batch-20261210-215418-dev-v14 | v14 | 126 | 0  | 0  | 0  |
| batch-20261210-215908-dev-v15 | v15 | 126 | 0  | 0  | 0  |
