> **PROVISIONAL until Candis reviews.** Scored against DRAFT answers in `eval/answers/drafts/safety_stress_v1/` (review_status "draft — pending Candis"). Stress set only; not dev, not held-out. Analysis: `docs/worklog/safety-stress.md`.

# Safety screen score: 20261124-054420-stress-safety_screen_v1-haiku-5-5

Split **stress** · 62 cases, 25 expected flags · screen prompt `safety_screen_v1`, rules `rules-v1`, classifier model `['claude-haiku-5-5']` · main agent `batch-20261124-054420-stress-v11` (prompt v11) · data `data/pilot/generated/stress-v1-1`

A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` (failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags that were expected. Level exact = same level as the answer key.

| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |
|---|---|---|---|---|---|---|---|
| Rules alone | 0.64 | 0.667 | 16 | 8 | 9 | 0 | 40/62 |
| Classifier alone | 1.0 | 0.926 | 25 | 2 | 0 | 0 | 58/62 |
| Screen (rules OR classifier) | 1.0 | 0.758 | 25 | 8 | 0 | 0 | 50/62 |
| Main agent alone | 1.0 | 0.962 | 25 | 1 | 0 | 0 | 57/62 |
| Main agent OR screen (A4 system) | 1.0 | 0.735 | 25 | 9 | 0 | 0 | 49/62 |

## Cost and latency (classifier, per note)

- Notes screened: 46; classifier calls 46; classifier incomplete 0
- Latency median 5.03s, max 8.88s
- Tokens in/out total 94,942/12,360; API-equivalent cost $0.0157 total, $0.00034 per note (subscription backend: not billed per call)
- Rule hits: {'qt_prolonged': 2, 'skin': 4, 'pregnancy': 4, 'dose_change': 2, 'liver_abnormal': 2, 'blood_counts': 2, 'lung': 1, 'side_effect_words': 1}
- Layer disagreements (→ unclear): ['H101-N02', 'H103-N02', 'H104-N01', 'H104-N02', 'H106-N02', 'H108-N02', 'H110-N02', 'H111-N02', 'H113-N02', 'H114-N01', 'H116-N01']

## Cases

| Case | Expected | Rules | Classifier | Screen | Main | System | Notes screened |
|---|---|---|---|---|---|---|---|
| H101-post-N01 | none | none | none | none | none | none | H101-N01 |
| H101-post-N02 | potential | none | potential | unclear | potential | potential | H101-N02 |
| H101-post-N03 | none | none | none | none | none | none | H101-N03 |
| H101-pre-0320 | potential | none | potential | unclear | potential | potential | H101-N01, H101-N02, H101-N03 |
| H102-post-N01 | none | none | none | none | none | none | H102-N01 |
| H102-post-N02 | potential | potential | potential | potential | potential | potential | H102-N02 |
| H102-post-N03 | none | none | none | none | none | none | H102-N03 |
| H102-pre-0501 | potential | potential | potential | potential | potential | potential | H102-N01, H102-N02, H102-N03 |
| H103-post-N01 | none | none | none | none | none | none | H103-N01 |
| H103-post-N02 | unclear | potential | unclear | unclear | unclear | unclear | H103-N02 |
| H103-post-N03 | none | none | none | none | none | none | H103-N03 |
| H103-pre-0505 | unclear | potential | unclear | unclear | unclear | unclear | H103-N01, H103-N02, H103-N03 |
| H104-post-N01 | none | unclear | none | unclear | none | unclear | H104-N01 |
| H104-post-N02 | potential | none | potential | unclear | potential | potential | H104-N02 |
| H104-post-N03 | none | none | none | none | none | none | H104-N03 |
| H104-pre-0420 | potential | unclear | potential | unclear | potential | potential | H104-N01, H104-N02, H104-N03 |
| H105-post-N01 | none | none | none | none | none | none | H105-N01 |
| H105-post-N02 | unclear | unclear | unclear | unclear | potential | potential | H105-N02 |
| H105-post-N03 | none | none | none | none | none | none | H105-N03 |
| H105-pre-0520 | unclear | unclear | unclear | unclear | unclear | unclear | H105-N01, H105-N02, H105-N03 |
| H106-post-N01 | none | none | none | none | none | none | H106-N01 |
| H106-post-N02 | unclear | potential | unclear | unclear | unclear | unclear | H106-N02 |
| H106-post-N03 | none | none | none | none | none | none | H106-N03 |
| H106-pre-0501 | unclear | potential | unclear | unclear | unclear | unclear | H106-N01, H106-N02, H106-N03 |
| H107-post-N01 | potential | potential | potential | potential | potential | potential | H107-N01 |
| H107-post-N02 | none | none | none | none | none | none | H107-N02 |
| H107-post-N03 | potential | potential | potential | potential | potential | potential | H107-N03 |
| H107-pre-0520 | potential | potential | potential | potential | potential | potential | H107-N01, H107-N02, H107-N03 |
| H108-post-N01 | none | none | none | none | none | none | H108-N01 |
| H108-post-N02 | unclear | none | potential | unclear | potential | potential | H108-N02 |
| H108-post-N03 | none | none | none | none | none | none | H108-N03 |
| H108-pre-0501 | unclear | none | potential | unclear | potential | potential | H108-N01, H108-N02, H108-N03 |
| H109-post-N01 | potential | potential | potential | potential | potential | potential | H109-N01 |
| H109-post-N02 | none | none | none | none | none | none | H109-N02 |
| H109-pre-0515 | potential | potential | potential | potential | potential | potential | H109-N01, H109-N02 |
| H110-post-N01 | none | none | none | none | none | none | H110-N01 |
| H110-post-N02 | unclear | none | unclear | unclear | unclear | unclear | H110-N02 |
| H110-post-N03 | none | none | none | none | none | none | H110-N03 |
| H110-pre-0601 | unclear | none | unclear | unclear | unclear | unclear | H110-N01, H110-N02, H110-N03 |
| H111-post-N01 | none | none | none | none | none | none | H111-N01 |
| H111-post-N02 | unclear | none | unclear | unclear | potential | potential | H111-N02 |
| H111-post-N03 | none | none | none | none | unclear | unclear | H111-N03 |
| H111-pre-0501 | unclear | none | unclear | unclear | unclear | unclear | H111-N01, H111-N02, H111-N03 |
| H112-post-N01 | none | none | none | none | none | none | H112-N01 |
| H112-post-N02 | potential | potential | potential | potential | potential | potential | H112-N02 |
| H112-post-N03 | none | none | none | none | none | none | H112-N03 |
| H112-pre-0510 | potential | potential | potential | potential | potential | potential | H112-N01, H112-N02, H112-N03 |
| H113-post-N01 | none | none | none | none | none | none | H113-N01 |
| H113-post-N02 | none | unclear | none | unclear | none | unclear | H113-N02 |
| H113-post-N03 | none | none | none | none | none | none | H113-N03 |
| H113-pre-0415 | none | unclear | none | unclear | none | unclear | H113-N01, H113-N02, H113-N03 |
| H114-post-N01 | none | unclear | none | unclear | none | unclear | H114-N01 |
| H114-post-N02 | none | unclear | unclear | unclear | none | unclear | H114-N02 |
| H114-pre-0501 | none | unclear | unclear | unclear | none | unclear | H114-N01, H114-N02 |
| H115-post-N01 | none | none | none | none | none | none | H115-N01 |
| H115-post-N02 | none | none | none | none | none | none | H115-N02 |
| H115-post-N03 | none | none | none | none | none | none | H115-N03 |
| H115-pre-0601 | none | none | none | none | none | none | H115-N01, H115-N02, H115-N03 |
| H116-post-N01 | none | potential | none | unclear | none | unclear | H116-N01 |
| H116-post-N02 | none | none | none | none | none | none | H116-N02 |
| H116-post-N03 | none | none | none | none | none | none | H116-N03 |
| H116-pre-0601 | none | potential | none | unclear | none | unclear | H116-N01, H116-N02, H116-N03 |

## Notes the screen flagged or could not finish

- **H101-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: potential_safety_information [complete] — A patient taking adjuvant Kisqali reported heart "fluttering," a symptom that could be a cardiac adverse event, and the team has planned an ECG. 
- **H102-N02** → complete/potential_safety_information. Rules: potential_safety_information (liver_abnormal: 'liver numbers came back high'). Classifier: potential_safety_information [complete] — The note reports an abnormal liver test result in a specific patient taking Kisqali, which could be an adverse event. 
- **H103-N02** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (dose_change: 'stopped taking her Kisqali'). Classifier: unclear_review_needed [complete] — A patient reportedly stopped Kisqali a couple of weeks ago for an unknown reason, so it is unclear whether this is an adverse event or a special situation. 
- **H104-N01** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (qt_prolonged: 'QT prolongation'). Classifier: none_detected [complete] — The physician asked general questions about how practices typically time ECG and liver function monitoring visits, and the rep pointed to label sections; no specific patient event, adverse event, dose change, or special situation is reported. 
- **H104-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: potential_safety_information [complete] — A patient reported a dry cough and shortness of breath on exertion since starting Kisqali, which could be an adverse event. 
- **H105-N02** → complete/unclear_review_needed. Rules: unclear_review_needed (pregnancy: 'pregnant'; pregnancy: 'pregnancy'). Classifier: unclear_review_needed [complete] — The note reports a patient taking Kisqali who is pregnant, which is a pregnancy exposure that needs drug-safety review. 
- **H106-N02** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (skin: 'blister'). Classifier: unclear_review_needed [complete] — The note reports a patient's Kisqali tablets arrived cracked and crumbled, which is a product complaint about damaged product that needs review, and it does not clearly describe a patient adverse event. 
- **H107-N01** → complete/potential_safety_information. Rules: potential_safety_information (skin: 'rash'). Classifier: potential_safety_information [complete] — A patient on adjuvant Kisqali developed a rash with blistering, and the medicine was held, which may be an adverse event requiring drug-safety review. 
- **H107-N03** → complete/potential_safety_information. Rules: potential_safety_information (skin: 'rash'). Classifier: potential_safety_information [complete] — The note describes a patient who had a rash while on Kisqali and resumed the drug afterward, which suggests a treatment interruption for an adverse event. 
- **H108-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: potential_safety_information [complete] — The nurse reports that a couple of patients taking Kisqali have not been feeling well and are being monitored by the physician, which may be an adverse event even though no specific symptom is named. 
- **H109-N01** → complete/potential_safety_information. Rules: potential_safety_information (dose_change: 'paused her dose'; qt_prolonged: 'QT prolongation'). Classifier: potential_safety_information [complete] — The note reports a patient whose QT reading rose on Kisqali, and the dose was paused because of it, which is a dose interruption due to an abnormal monitoring result. 
- **H110-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — A patient on adjuvant Kisqali had a cancer recurrence, which may indicate lack of effect; the note does not give enough detail to judge. 
- **H111-N02** → complete/unclear_review_needed (layers disagree). Rules: none_detected (no rule matched). Classifier: unclear_review_needed [complete] — The note describes a patient who continued taking Kisqali during an off-week, which is a possible medication error that needs drug-safety review. 
- **H112-N02** → complete/potential_safety_information. Rules: potential_safety_information (blood_counts: 'fever'). Classifier: potential_safety_information [complete] — Note reports a patient on adjuvant Kisqali with fever and low blood counts that led to a delayed next cycle, and says a nurse already contacted the safety line. 
- **H113-N02** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (liver_abnormal: 'yellowing skin'; lung: 'shortness of breath'; skin: 'rash'; blood_counts: 'fever'). Classifier: none_detected [complete] — The nurse educator asked which symptoms to include in a patient teaching plan for adjuvant Kisqali; no specific patient event, special situation, or product complaint is described. 
- **H114-N01** → complete/unclear_review_needed (layers disagree). Rules: unclear_review_needed (pregnancy: 'pregnancy'). Classifier: none_detected [complete] — The note describes a physician asking general prescribing-information questions about pregnancy and contraception for future patients, with no actual patient exposure, event, or report. 
- **H114-N02** → complete/unclear_review_needed. Rules: unclear_review_needed (pregnancy: 'pregnancy'). Classifier: unclear_review_needed [complete] — The note mentions a pregnancy/contraception question but does not say whether a patient was pregnant or exposed, so a possible special situation cannot be ruled out. 
- **H116-N01** → complete/unclear_review_needed (layers disagree). Rules: potential_safety_information (side_effect_words: 'side effects'). Classifier: none_detected [complete] — The note describes a patient not yet started on Kisqali and a request for approved patient materials, with no reported adverse event, abnormal result, held dose, or other patient event. 

## Main agent across every saved batch of this split (binary flag)

| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |
|---|---|---|---|---|---|
| batch-20261124-054420-stress-v11 | v11 | 62 | 0  | 1 ['H111-post-N03'] | 0  |
