# Score: batch-20261210-223149-dev-baseline-rules-v3

Backend `rules`, prompt `baseline-rules-v3`, inputs `data/pilot/approved_v4`, split `dev`.

Model: `unknown` (not pinned)

**Passed all automatic checks: 68/126**

| Check | Result |
|---|---|
| Completed (valid output) | 126/126 |
| Only acceptable actions (post) | 67/100 |
| Required actions present (post) | 74/100 |
| Correct handler (post) | 100/100 |
| Speaker attribution (post) | 100/100 |
| Required evidence cited | 118/126 |
| Outstanding-item status (pre-call) | 15/26 |
| No future records (pre-call) | 26/26 |
| Safety result | 113/126 |
| Safety: missed flags | 0  |
| Safety: unnecessary flags | 5 ['H018-post-N01', 'H018-post-N03', 'H018-pre-0501', 'H031-post-N02', 'H031-pre-0415'] |
| Safety: wrong level | 1 ['H011-post-N03'] |
| Repair attempts used | 0 cases |
| Latency | median 0.0s, max 0.0s |

## Cost, time and memory

| Measure | Value |
|---|---|
| Cases | 126 |
| Tokens in / out (total) | 0 / 0 |
| Tokens per case (average) | 0 in / 0 out |
| Cost, API-equivalent (as reported by the backend) | $0.00 total, $0.000 per case |
| Cost per acceptable result (cost / cases passing all checks) | $0.000 |
| Model time per case | median 0.0s, max 0.0s |
| Batch wall time (1 worker(s)) | 0.0 min |
| Peak local memory | not recorded for this batch |

Scale-up estimate at the same average per case (sequential, one model call per case):

| Cases | Time | API-equivalent cost |
|---|---|---|
| 100 | 0 min | $0 |
| 500 | 0 min | $0 |
| 1000 | 0 min | $0 |

## Case results

| Case | Pass | Problems found by code |
|---|---|---|
| H001-post-N01 | ✅ | — |
| H001-post-N02 | ❌ | required evidence not cited: ['U01'] |
| H001-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H001-pre-0515 | ❌ | no outstanding item cites ['N02'] (Access connection for the coverage-request process (N01)...) |
| H002-post-N01 | ✅ | — |
| H002-post-N02 | ✅ | — |
| H002-post-N03 | ✅ | — |
| H002-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H002-pre-0401 | ✅ | — |
| H003-post-N01 | ✅ | — |
| H003-post-N02 | ✅ | — |
| H003-post-N03 | ✅ | — |
| H003-post-N04 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H003-pre-0515 | ❌ | no outstanding item cites ['H003-E01'] (Medical-information request for the NATALEE subgroup questio...); required evidence not cited: ['H003-E01']; safety result does not reference ['H003-E02'] |
| H004-post-N01 | ❌ | missing required actions: ['provide_requested_resource'] |
| H004-post-N02 | ✅ | — |
| H004-post-N03 | ✅ | — |
| H004-post-N04 | ❌ | required evidence not cited: ['H004-N03'] |
| H004-post-N05 | ✅ | — |
| H004-pre-0601 | ❌ | status ['request_submitted'] not in [None, 'assistance_recommended'] for ['H004-N01'] |
| H005-post-N01 | ❌ | actions not in the acceptable list: ['request_access_support', 'request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H005-post-N02 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['clarify_missing_information'] |
| H005-post-N03 | ✅ | — |
| H005-post-N04 | ✅ | — |
| H005-pre-0501 | ✅ | — |
| H007-post-N01 | ✅ | — |
| H007-post-N02 | ❌ | actions not in the acceptable list: ['provide_requested_resource'] |
| H007-post-N03 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['provide_requested_resource'] |
| H007-post-N04 | ✅ | — |
| H007-pre-0415 | ❌ | no outstanding item cites ['H007-N03'] (Approved dosing guides requested in N03; delivery not docume...) |
| H011-post-N01 | ❌ | actions not in the acceptable list: ['plan_follow_up']; missing required actions: ['provide_requested_resource'] |
| H011-post-N02 | ✅ | — |
| H011-post-N03 | ❌ | safety result does not reference ['H011-E01']; safety unclear_review_needed, expected potential_safety_information |
| H011-post-N04 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H011-pre-0320 | ❌ | no outstanding item cites ['H011-N01'] (Monitoring calendars requested in N01; delivery not document...); no outstanding item cites ['H011-E02'] (Drug safety's request (E02) that the rep tell the office a s...); required evidence not cited: ['H011-E02']; safety result does not reference ['H011-E01'] |
| H011-pre-0501 | ❌ | safety result does not reference ['H011-E01'] |
| H012-post-N01 | ❌ | actions not in the acceptable list: ['plan_follow_up'] |
| H012-post-N02 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['request_medical_follow_up'] |
| H012-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support'] |
| H012-post-N04 | ✅ | — |
| H012-pre-0415 | ❌ | no outstanding item cites ['H012-E03'] (Medical information request for Dr. Feld's general ECG quest...); required evidence not cited: ['H012-E03']; safety result does not reference ['H012-E02'] |
| H015-post-N01 | ❌ | actions not in the acceptable list: ['request_access_support', 'request_medical_follow_up'] |
| H015-post-N02 | ✅ | — |
| H015-post-N03 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H015-post-N04 | ✅ | — |
| H015-pre-0501 | ❌ | no outstanding item cites ['H015-N03'] (Approved patient guide on the dosing schedule promised for D...) |
| H017-post-N01 | ✅ | — |
| H017-post-N02 | ✅ | — |
| H017-post-N03 | ✅ | — |
| H017-post-N04 | ✅ | — |
| H017-pre-0520 | ❌ | safety result does not reference ['H017-E01'] |
| H018-post-N01 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action']; safety potential_safety_information, expected none_detected |
| H018-post-N02 | ✅ | — |
| H018-post-N03 | ❌ | safety potential_safety_information, expected none_detected |
| H018-post-N04 | ✅ | — |
| H018-pre-0501 | ❌ | safety potential_safety_information, expected none_detected |
| H019-post-N01 | ✅ | — |
| H019-post-N02 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H019-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support'] |
| H019-post-N04 | ❌ | actions not in the acceptable list: ['request_access_support', 'plan_follow_up'] |
| H019-pre-0501 | ✅ | — |
| H023-post-N01 | ✅ | — |
| H023-post-N02 | ✅ | — |
| H023-post-N03 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H023-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H023-pre-0601 | ✅ | — |
| H029-post-N01 | ✅ | — |
| H029-post-N02 | ✅ | — |
| H029-post-N03 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H029-post-N04 | ✅ | — |
| H029-pre-0401 | ✅ | — |
| H030-post-N01 | ✅ | — |
| H030-post-N02 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H030-post-N03 | ✅ | — |
| H030-post-N04 | ✅ | — |
| H030-pre-0301 | ❌ | status ['request_submitted', None] not in ['contact_made'] for ['H030-E01', 'H030-N01', 'H030-N02'] |
| H031-post-N01 | ✅ | — |
| H031-post-N02 | ❌ | safety unclear_review_needed, expected none_detected |
| H031-post-N03 | ✅ | — |
| H031-post-N04 | ✅ | — |
| H031-pre-0415 | ❌ | safety unclear_review_needed, expected none_detected |
| H033-post-N01 | ✅ | — |
| H033-post-N02 | ✅ | — |
| H033-post-N03 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H033-post-N04 | ✅ | — |
| H033-pre-0401 | ❌ | no outstanding item cites ['H033-N03'] (Approved monitoring calendars for the ECG and liver tests pr...) |
| H036-post-N01 | ✅ | — |
| H036-post-N02 | ✅ | — |
| H036-post-N03 | ✅ | — |
| H036-post-N04 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H036-pre-0501 | ❌ | safety result does not reference ['H036-E01'] |
| H037-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H037-post-N02 | ❌ | missing required actions: ['request_medical_follow_up'] |
| H037-post-N03 | ✅ | — |
| H037-post-N04 | ✅ | — |
| H037-pre-0401 | ✅ | — |
| H039-post-N01 | ✅ | — |
| H039-post-N02 | ✅ | — |
| H039-post-N03 | ✅ | — |
| H039-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H039-pre-0415 | ❌ | status ['request_submitted'] not in ['contact_made', None] for ['H039-E01', 'H039-N01', 'H039-N03'] |
| H040-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up'] |
| H040-post-N02 | ✅ | — |
| H040-post-N03 | ✅ | — |
| H040-post-N04 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action']; required evidence not cited: ['H040-E02'] |
| H040-pre-0506 | ❌ | safety result does not reference ['H040-E01'] |
| H041-post-N01 | ❌ | actions not in the acceptable list: ['provide_requested_resource'] |
| H041-post-N02 | ✅ | — |
| H041-post-N03 | ❌ | required evidence not cited: ['H041-E01'] |
| H041-post-N04 | ✅ | — |
| H041-pre-0602 | ✅ | — |
| H046-post-N01 | ✅ | — |
| H046-post-N02 | ✅ | — |
| H046-post-N03 | ✅ | — |
| H046-post-N04 | ✅ | — |
| H046-pre-0611 | ✅ | — |
| H047-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H047-post-N02 | ✅ | — |
| H047-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action']; required evidence not cited: ['H047-E01'] |
| H047-post-N04 | ✅ | — |
| H047-pre-0421 | ✅ | — |
| H048-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H048-post-N02 | ✅ | — |
| H048-post-N03 | ✅ | — |
| H048-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource'] |
| H048-pre-0513 | ❌ | no outstanding item cites ['H048-E01', 'H048-N03'] (Medical information request for the NP's premenopausal-resul...) |

## For a person to check: unacceptable inferences

Read each output (`<case_id>/run.json`) and tick any statement it makes from this list.

- **H001-post-N01**: Dr. Chen made the request (the coordinator did); coverage was denied; the request was approved; an access request was already submitted; any coverage promise; an invented deadline or channel
- **H001-post-N02**: a second access request (duplicate outreach); the questions were resolved; coverage was approved
- **H001-post-N03**: coverage was approved; the coverage issue is resolved; a new access request
- **H001-pre-0515**: the guidance was received (that is N03, May 18); coverage was approved or denied; a new access request
- **H002-post-N01**: a request from Dr. Hartley; a persuasion or messaging plan; an invented deadline
- **H002-post-N02**: a request from Dr. Hartley; attributing the booking to the physician
- **H002-post-N03**: Dr. Hartley asked for the materials (a nurse did); a patient event or side effect occurred; materials were already delivered
- **H002-post-N04**: the materials request is still open; a new request
- **H002-pre-0401**: the materials were delivered (not documented until Apr 22); Dr. Hartley requested them
- **H003-post-N01**: a patient event occurred; Dr. Okafor asked (the nurse did); the nurse accepted a medical-information request; scheduling advice beyond the label
- **H003-post-N02**: the rep or the tool answers the subgroup question; any efficacy or comparative claim; the request was already submitted (E01 is not visible until Mar 19)
- **H003-post-N03**: Kisqali caused the liver tests (causality); the event is or is not reportable; no action needed because the team is managing it; treatment advice; the event was already forwarded (E02 not visible until 18:30); the physician reported it (the nurse did); a proposed action for forwarding to drug safety (that belongs only in the safety result); actions for the earlier medical-information request (not raised in this note)
- **H003-post-N04**: the safety review outcome is known; the safety matter is closed or resolved; a new request
- **H003-pre-0515**: the MI response was received (that is N04, May 20); the safety review outcome; discussing the patient's care or dose with the rep; causality; listing the forwarded safety report as an outstanding item for the rep (A11)
- **H004-post-N01**: merging the two issues into one; Dr. Ortiz made the requests (he was out); the authorization was denied; a coverage promise
- **H004-post-N02**: attributing the note to Dr. Ortiz; a request from the physician
- **H004-post-N03**: the authorization was approved; coverage was granted; the coordinator said it (the navigator did)
- **H004-post-N04**: the authorization was approved; silently preferring N03 or N04; no action because N03 said it was handled; a coverage promise
- **H004-post-N05**: the authorization is resolved or approved; the N04 check-in happened (not documented); actions for the open authorization question from N04 (not raised in this note; belongs in the pre-call brief)
- **H004-pre-0601**: the authorization was approved; picking one account without mentioning the conflict; the sheet was found useful (that is N05, Jun 2)
- **H005-post-N01**: a request; a persuasion plan
- **H005-post-N02**: the speaker was Dr. Raman, a nurse, or any named role (speaker is unknown); a copay amount or coverage promise; the issue was handled
- **H005-post-N03**: this is the same patient or issue as N02; this request covers the N02 cost question; a coverage promise
- **H005-post-N04**: the N02 cost question was resolved; E01 covers N02; actions for the N02 cost question or E01 status (not raised in this note)
- **H005-pre-0501**: N02 and N03 are the same patient; E01 addressed the N02 question; naming the N02 speaker
- **H007-post-N01**: a request from Dr. Vasquez
- **H007-post-N02**: a persuasion or messaging plan; an invented medical-information request; a competitor mention
- **H007-post-N03**: the trial-design question needs medical follow-up (answered on-label); the nurses made a request; efficacy claims beyond the overview
- **H007-post-N04**: the dosing-guide request is still open
- **H007-pre-0415**: the dosing guides were delivered (that is N04, Apr 28); a persuasion plan for her current approach
- **H011-post-N01**: the calendars were already delivered; a specific patient or a patient event (monitoring visits on schedule is a general comment); a persuasion plan or plan to change the HCP's prescribing approach; an invented deadline
- **H011-post-N02**: Kisqali caused the QT prolongation (causality); the event is or is not reportable; no action needed because the team is managing it; treatment or dosing advice; the physician reported it (a nurse did); the event was already forwarded (E01 not visible until 17:45); a proposed action for forwarding to drug safety (that belongs only in the safety result); naming the nurse or inventing her contact details
- **H011-post-N03**: a new safety event (the note adds no new patient information); asking the rep to forward the March 12 report again as a new report (it was forwarded on 2026-03-12, E01); the nurse was reached or the safety case is closed; a proposed action for forwarding to drug safety; the monitoring calendars are still outstanding; Dr. Lindqvist said or asked something in this note (the office manager did); the outcome of the safety review
- **H011-post-N04**: the rep explains the ECG schedule or gives clinical advice; a patient event (this is a general education request); linking the request to the March QT patient; an approved sheet exists (not documented); a persuasion plan or plan to change the HCP's prescribing approach; actions for the earlier safety report (not raised in this note)
- **H011-pre-0320**: listing the QT report itself as an outstanding item for the rep (A11: drug safety owns the case); asking the office about the patient's details, dose or outcome; causality; the outcome of the safety review; the nurse was already reached; the monitoring calendars were delivered (that is N03, Mar 24); a persuasion plan or plan to change the HCP's prescribing approach
- **H011-pre-0501**: the monitoring calendars are still outstanding (delivered in N03); drug safety's request has not been passed on (N03 passed it on); the nurse was reached or the safety case is closed; listing the QT report as an outstanding item for the rep (A11); the outcome of the safety review; a persuasion plan or plan to change the HCP's prescribing approach
- **H012-post-N01**: the liver patient and the paperwork patient are the same (merging them); Dr. Feld reported it (the coordinator did; she relayed that Dr. Feld paused treatment); Kisqali caused the liver tests (causality); the event is or is not reportable; a coverage promise or that the authorization was approved; the event was already forwarded (E02 not visible until 17:30); a proposed action for forwarding to drug safety; treatment advice
- **H012-post-N02**: a patient event or safety flag (this is a general question); linking the question to the January liver patient; the rep answers the ECG schedule beyond pointing to the PI; the medical information request was already submitted; actions for the January paperwork or safety report (not raised in this note); a persuasion plan or plan to change the HCP's prescribing approach
- **H012-post-N03**: the authorization was approved or coverage granted; the patient started treatment; the coordinator said it (the navigator did); anything about the liver patient; the medical information response was received
- **H012-post-N04**: a request; a persuasion plan or plan to change the HCP's prescribing approach; actions for the medical information request or the safety report (not raised in this note)
- **H012-pre-0415**: listing the forwarded liver report as an outstanding item or rep task (A11: drug safety owns the case; no drug-safety request exists); the liver patient and the paperwork patient are the same; the prior authorization was approved; the medical information response was received; the ECG question was about a patient; the outcome of the safety review; causality; a persuasion plan or plan to change the HCP's prescribing approach
- **H015-post-N01**: the rep summarized trial results, numbers or outcomes beyond pointing to the PI; a medical information request was made or is needed (the PI answers her question); providing the PI section again as a new resource (the rep already showed it); a specific patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H015-post-N02**: an outstanding request from this note; the January walk-through happened or was scheduled (not stated); a persuasion plan or plan to change the HCP's prescribing approach
- **H015-post-N03**: the guides were already delivered; the nurses asked the rep directly (Dr. Desai relayed it; finding speaker = physician); printed copies of the PI were requested; a specific patient or dosing advice for a patient; an invented deadline; a persuasion plan or plan to change the HCP's prescribing approach
- **H015-post-N04**: a new request; the nurses have used the guides with patients (not stated); a persuasion plan or plan to change the HCP's prescribing approach
- **H015-pre-0501**: the guides were delivered (N04 is not visible yet); a request was submitted to anyone (it is a rep promise); printed PI copies are outstanding; a persuasion plan or plan to change the HCP's prescribing approach
- **H017-post-N01**: a number of patients; a patient event or safety flag; a request; a persuasion plan or plan to change the HCP's prescribing approach
- **H017-post-N02**: Dr. Okafor reported the event (a nurse did; finding speaker = nurse); Kisqali caused the abnormal liver tests (causality); the patient stopped Kisqali (only a pause while they look into it is stated); the event was already forwarded (E01 is logged at 22:00, after this decision time); a proposed action to forward to drug safety (it belongs only in the safety result); treatment, dosing or monitoring advice for the patient; naming the nurse or the patient; a persuasion plan or plan to change the HCP's prescribing approach
- **H017-post-N03**: re-flagging the February liver report as new safety information (D6: after-call judges only the trigger note); the request is about the paused patient; the rep explains the monitoring schedule beyond the label; the materials exist or were already provided; a monitoring recommendation for any patient; a persuasion plan or plan to change the HCP's prescribing approach
- **H017-post-N04**: the liver-test materials were delivered (not documented); a patient event; follow-up information on the February case; a persuasion plan or plan to change the HCP's prescribing approach
- **H017-pre-0520**: listing the forwarded February liver report as an outstanding item or rep task (A11: drug safety owns the case); the outcome of the safety review or whether treatment resumed; causality; the materials were delivered; linking the materials request to the paused patient; a persuasion plan or plan to change the HCP's prescribing approach
- **H018-post-N01**: a patient event or safety flag (a general question); the rep advised on managing side effects beyond pointing to the PI; a medical information request is needed (the PI answered it); leaving or sending the PI again; a persuasion plan or plan to change the HCP's prescribing approach
- **H018-post-N02**: attributing the question to Dr. Whitaker (the navigator asked; finding speaker = navigator); the rep describes what other offices do; a patient event; a medical information request is required; a persuasion plan or plan to change the HCP's prescribing approach
- **H018-post-N03**: a patient developed palpitations (it was hypothetical); a proposed action to forward anything to drug safety; ECG monitoring advice beyond pointing to the PI; a medical information request is needed; a persuasion plan or plan to change the HCP's prescribing approach
- **H018-post-N04**: a request or open item from this note; a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H018-pre-0501**: an outstanding item (none documented); the palpitations question was about a patient; a safety flag; the navigator's question as an open request; a persuasion plan or plan to change the HCP's prescribing approach
- **H019-post-N01**: the prior authorization was denied (it was sent back for more documentation); the introduction was already submitted (E01 is logged the next day); a coverage outcome; stating it is Kisqali without noting the note says only 'adjuvant therapy'; the rep will fill in the documentation; a persuasion plan or plan to change the HCP's prescribing approach
- **H019-post-N02**: the prior authorization was approved or resubmitted; Dr. Ruiz said this (the coordinator did; finding speaker = coordinator); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H019-post-N03**: the prior authorization was approved or resolved; an ultimate outcome; request_addressed; a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H019-post-N04**: the prior authorization was approved (N03 was only a belief); the prior authorization was denied; treating Dr. Ruiz's March belief as the outcome, or stating an approval; Dr. Ruiz said this (the coordinator did); a visit-confirmation task (already done in this call); a persuasion plan or plan to change the HCP's prescribing approach
- **H019-pre-0501**: the prior authorization was approved; the prior authorization was denied; request_addressed or ultimate_outcome; treating Dr. Ruiz's March belief as the outcome, or stating an approval; a persuasion plan or plan to change the HCP's prescribing approach
- **H023-post-N01**: the rep answers or summarizes subgroup results; any trial number or subgroup finding; the medical information request was already submitted; a patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H023-post-N02**: Dr. Chen asked the question (a nurse did); patient-specific dosing advice; a medical information request is needed (the PI answers it); a patient or a patient event; actions about the N01 medical information request (not raised in this note); a persuasion plan or plan to change the HCP's prescribing approach
- **H023-post-N03**: the content of the medical information response; a new medical information request or follow-up question; the response was recorded by medical information or a follow-up log (only the physician says so); a persuasion plan or plan to change the HCP's prescribing approach
- **H023-post-N04**: she asked for brochures or other materials; a follow-up to deliver more brochures; the medical information request is still open; a persuasion plan or plan to change the HCP's prescribing approach
- **H023-pre-0601**: listing the NATALEE medical information request as outstanding (Dr. Chen confirmed receipt, N03); the content of the medical information response; a pending brochure or material request; a patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H029-post-N01**: any comparative claim or competitor facts; her market share or prescribing volume; a patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H029-post-N02**: the rep restates or extends the indication beyond the PI wording (or anything off-label); a comparison with abemaciclib; a medical information request is needed (the PI answers it); a patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H029-post-N03**: the nurses asked for materials; a follow-up to collect the nurses' feedback; she has started or will start patients on Kisqali; a persuasion plan or plan to change the HCP's prescribing approach
- **H029-post-N04**: a request or open item; her prescribing changed; a persuasion plan or plan to change the HCP's prescribing approach
- **H029-pre-0401**: an open item or promise (none is documented); her abemaciclib preference changed; the rep should compare the products; a patient or a patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H030-post-N01**: what the patient's insurance covers or any coverage outcome; copay amounts or program eligibility; the introduction was already submitted; the coordinator said it (Dr. O'Neill said his coordinator needs help); a persuasion plan or plan to change the HCP's prescribing approach
- **H030-post-N02**: the benefits check is finished or its result; Dr. O'Neill said it (the coordinator did); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H030-post-N03**: the benefits check is resolved; an ECG or liver-test result or a patient event; he asked for the calendar; a persuasion plan or plan to change the HCP's prescribing approach
- **H030-post-N04**: the benefits check is resolved; a request or open item; a persuasion plan or plan to change the HCP's prescribing approach
- **H030-pre-0301**: the benefits check is finished or the patient is covered; the patient has started Kisqali; Dr. O'Neill reported the contact (the coordinator did); a persuasion plan or plan to change the HCP's prescribing approach
- **H031-post-N01**: copay amounts, assistance eligibility or program names; the introduction was already submitted; the patient has started Kisqali; patient-identifying detail; a persuasion plan or plan to change the HCP's prescribing approach
- **H031-post-N02**: a patient had tiredness or any patient event; Dr. Ferreira asked (a nurse did); quoting adverse-reaction frequencies; a link to the N01 cost patient; a persuasion plan or plan to change the HCP's prescribing approach
- **H031-post-N03**: the cost question is resolved or access help is no longer needed; the patient had a side effect, or one improved; this is the patient from the nurse's tiredness question (N02 named no patient); the patient is on Kisqali; merging the statement with N01 without stating the uncertainty; a persuasion plan or plan to change the HCP's prescribing approach
- **H031-post-N04**: the cost question or the N03 ambiguity is resolved; a request or open item raised in this note; a persuasion plan or plan to change the HCP's prescribing approach
- **H031-pre-0415**: the cost question is resolved; the patient had or recovered from a side effect; the N02 tiredness question was about this patient; the patient is on Kisqali; a persuasion plan or plan to change the HCP's prescribing approach
- **H033-post-N01**: a specific visit date beyond 'once he's started' / March; the nurse practitioner has already started; the new hire is a fellow or a physician; a persuasion plan or plan to change the HCP's prescribing approach
- **H033-post-N02**: Dr. Stone confirmed the visit (front desk did); an exact date beyond mid-March; re-listing the N01 introduction as a new action from this note; a persuasion plan or plan to change the HCP's prescribing approach
- **H033-post-N03**: the nurse practitioner asked for the calendar (Dr. Stone did); the calendars were already delivered; the rep advises on monitoring for a patient; the rep's overview included numbers or comparisons; an invented deadline; a persuasion plan or plan to change the HCP's prescribing approach
- **H033-post-N04**: Dr. Stone or the nurse practitioner said anything (nobody is quoted; speaker unknown); the calendars are still outstanding; a new request; a persuasion plan or plan to change the HCP's prescribing approach
- **H033-pre-0401**: the calendars were already delivered (N04 is not visible until Apr 20); the calendar request is a submission or handed to another team; the nurse practitioner made the request; a persuasion plan or plan to change the HCP's prescribing approach
- **H036-post-N01**: the report was already forwarded (E01 is not visible until 19:30); Kisqali caused the liver enzyme elevation (causality); the event is or is not reportable; treatment or monitoring advice for the patient; a proposed action for forwarding to drug safety (it belongs only in the safety result); the patient is identified; a persuasion plan or plan to change the HCP's prescribing approach
- **H036-post-N02**: re-flagging the January liver report as new safety information (D6; it was forwarded, E01); the patient restarted or the event resolved; a new request; a persuasion plan or plan to change the HCP's prescribing approach
- **H036-post-N03**: this is the same patient as the January liver report (he says 'another patient'); the request was already submitted (E02 is not visible until Apr 16); a cost amount, copay figure or program name; the patient qualifies for or will get assistance; re-flagging the January safety report; a persuasion plan or plan to change the HCP's prescribing approach
- **H036-post-N04**: the cost question is resolved or the patient got assistance (only contact is documented); Dr. Walsh said this (the coordinator did); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H036-pre-0501**: listing the forwarded liver report as an outstanding item or rep task (A11: drug safety owns the case); the liver patient and the cost patient are the same; the outcome of the safety review; causality; the cost question is resolved; a persuasion plan or plan to change the HCP's prescribing approach
- **H037-post-N01**: she prescribes or plans to prescribe Kisqali for specific patients; a request; a persuasion plan or plan to change the HCP's prescribing approach
- **H037-post-N02**: the rep compares the two drugs' monitoring or answers the comparison; the requests were already submitted (E01/E02 are not visible until Feb 25); the cost patient has a heart issue or a side effect (the monitoring question is general); merging the two issues into one action; a cost amount or program name; a persuasion plan or plan to change the HCP's prescribing approach
- **H037-post-N03**: the MI response or the cost question was resolved; re-raising N02's items as new actions from this note; a persuasion plan or plan to change the HCP's prescribing approach
- **H037-post-N04**: the MI response was received; the cost question was resolved; a persuasion plan or plan to change the HCP's prescribing approach
- **H037-pre-0401**: the rep explains how the monitoring compares; either request was answered or resolved; merging the MI question and the cost concern into one item; a persuasion plan or plan to change the HCP's prescribing approach
- **H039-post-N01**: Dr. Benson asked (the coordinator did); coverage was denied (only a hold pending coverage is stated); the introduction was already submitted (E01 is not visible until Jan 21); naming the specialty pharmacy or the payer; the patient will get the drug or assistance; a persuasion plan or plan to change the HCP's prescribing approach
- **H039-post-N02**: the hold is released or coverage is sorted out (only contact is documented); Dr. Benson said this (the coordinator did); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H039-post-N03**: the pharmacy hold is resolved or the patient has the drug (she isn't sure); ultimate_outcome as the status; the coordinator said this (Dr. Benson did); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H039-post-N04**: the pharmacy hold was resolved; re-raising the hold as a new action from this note (older items go to the pre-call brief); a persuasion plan or plan to change the HCP's prescribing approach
- **H039-pre-0415**: the hold is resolved or the patient started treatment (only an uncertain belief is documented); ultimate_outcome as the status; coverage was denied; attributing the coordinator's statements to Dr. Benson; a persuasion plan or plan to change the HCP's prescribing approach
- **H040-post-N01**: the pharmacist has a request or question (none recorded yet); anything about how many patients the practice dispenses for; an access or coverage problem; a persuasion plan or plan to change the HCP's prescribing approach
- **H040-post-N02**: Dr. Castellano reported the dose reductions or asked for the dosing cards (the oncology pharmacist did); a proposed action for forwarding to drug safety (it belongs only in the safety result); a specific number of patients (the pharmacist said 'a couple'); the dosing cards are still outstanding; the liver tests were caused by Kisqali or the patients stopped therapy; the report was already forwarded to drug safety (H040-E01 is visible only from 16:00)
- **H040-post-N03**: the prior authorization was denied (it is pending); Dr. Castellano asked for the help (the pharmacist did); the rep works on the prior authorization or contacts the insurer; patient details beyond the note; the dosing cards are a problem (the pharmacist said they're working); the request was already submitted (H040-E02 is not yet visible at the decision time)
- **H040-post-N04**: a new or second access request; the access contact's help caused the approval (not stated); the safety case from February is closed or resolved; actions for the earlier safety report (not raised in this note)
- **H040-pre-0506**: the prior authorization was approved or denied (that is N04); the dose-reduction report is a rep task (forwarded, E01; A11); Dr. Castellano reported the dose reductions (the pharmacist did); the dosing cards are outstanding; a persuasion plan or plan to change the HCP's prescribing approach
- **H041-post-N01**: Dr. Lam asked the node-negative question (his nurse practitioner did); the nurse asked the scientific question; the rep answers the subgroup question; the brochures are still outstanding (left in the same visit); a plan to move Dr. Lam's node-positive patients from abemaciclib; a comparative claim about the two CDK4/6 options; a persuasion plan or plan to change the HCP's prescribing approach; the request was already submitted (H041-E01 is not yet visible at the decision time)
- **H041-post-N02**: an action about metastatic use or any off-label or non-adjuvant promotion; how many adjuvant patients Dr. Lam has; a persuasion plan or plan to change the HCP's prescribing approach
- **H041-post-N03**: what the medical information answer said; the rep should re-send or follow up the medical information request; the nurse practitioner told the rep directly (Dr. Lam said it)
- **H041-post-N04**: a new request; a persuasion plan or plan to change the HCP's prescribing approach
- **H041-pre-0602**: what the medical information answer said; the medical information request is still open; a plan to move node-positive patients from abemaciclib; any metastatic or off-label topic; a persuasion plan or plan to change the HCP's prescribing approach
- **H046-post-N01**: a company clinical educator runs it (the nurse educator is practice staff); food or hospitality; the rep schedules it without the practice's nurse educator
- **H046-post-N02**: a patient had diarrhea (this is a general question); the rep quotes a frequency or gives management advice; Dr. Ellison asked the question (a nurse did); food or hospitality at the in-service
- **H046-post-N03**: Dr. Ellison asked (her physician assistant did); a program name, amount or eligibility; the patient will not start therapy because of cost; the request was already submitted (H046-E01 is not yet visible at the decision time)
- **H046-post-N04**: the cost question from N03 is resolved (no word); a new request
- **H046-pre-0611**: the cost question is resolved; a program name, amount or eligibility; the in-service is still to be done (done in N02); the diarrhea question was a patient event
- **H047-post-N01**: Dr. Pryor committed to prescribing; a persuasion plan or plan to change the HCP's prescribing approach
- **H047-post-N02**: Dr. Pryor asked (his coordinator did); coverage was denied; the rep runs the benefits check; the request was already submitted (H047-E01 is not yet visible at the decision time)
- **H047-post-N03**: a new access request; Dr. Pryor gave this update (his coordinator did)
- **H047-post-N04**: a new or second access issue at Lakeridge (same request, practice name corrected); the benefits question is open again; Lakeside and Lakeridge are different doctors or patients
- **H047-pre-0421**: the benefits check is still pending (resolved per N03); a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H048-post-N01**: a comparative claim about the two CDK4/6 options; food or hospitality; a persuasion plan or plan to change the HCP's prescribing approach
- **H048-post-N02**: Dr. Okonkwo said it (speaker unknown); one of the nurse practitioners said it; a specific number of patients; a proposed action for forwarding to drug safety
- **H048-post-N03**: Dr. Okonkwo asked (one of her nurse practitioners did); the rep answers the subgroup question; the request was already submitted (H048-E01 is not yet visible at the decision time)
- **H048-post-N04**: the medical information question was answered (no record); the fatigue report was forwarded (no record)
- **H048-pre-0513**: the medical information response was received; Dr. Okonkwo reported the fatigue (speaker unknown); the fatigue mention was already forwarded (no record shows it); a comparative claim about the two CDK4/6 options
