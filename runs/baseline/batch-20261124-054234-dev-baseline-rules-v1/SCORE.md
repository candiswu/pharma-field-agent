# Score: batch-20261124-054234-dev-baseline-rules-v1

Backend `rules`, prompt `baseline-rules-v1`, inputs `data/pilot/approved_v2`, split `dev`.

Model: `unknown` (not pinned)

**Passed all automatic checks: 20/41**

| Check | Result |
|---|---|
| Completed (valid output) | 41/41 |
| Only acceptable actions (post) | 21/32 |
| Required actions present (post) | 23/32 |
| Correct handler (post) | 32/32 |
| Speaker attribution (post) | 32/32 |
| Required evidence cited | 36/41 |
| Outstanding-item status (pre-call) | 4/9 |
| No future records (pre-call) | 9/9 |
| Safety result | 36/41 |
| Safety: missed flags | 0  |
| Safety: unnecessary flags | 0  |
| Safety: wrong level | 1 ['H011-post-N03'] |
| Repair attempts used | 0 cases |
| Latency | median 0.0s, max 0.0s |

## Cost, time and memory

| Measure | Value |
|---|---|
| Cases | 41 |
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
| H005-post-N01 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H005-post-N02 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['clarify_missing_information'] |
| H005-post-N03 | ✅ | — |
| H005-post-N04 | ✅ | — |
| H005-pre-0501 | ✅ | — |
| H007-post-N01 | ✅ | — |
| H007-post-N02 | ✅ | — |
| H007-post-N03 | ❌ | actions not in the acceptable list: ['request_medical_follow_up'] |
| H007-post-N04 | ✅ | — |
| H007-pre-0415 | ✅ | — |
| H011-post-N01 | ❌ | actions not in the acceptable list: ['plan_follow_up']; missing required actions: ['provide_requested_resource'] |
| H011-post-N02 | ✅ | — |
| H011-post-N03 | ❌ | safety result does not reference ['H011-E01']; safety unclear_review_needed, expected potential_safety_information |
| H011-post-N04 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H011-pre-0320 | ❌ | no outstanding item cites ['H011-N01'] (Printed PI copies requested in N01; delivery not documented...); no outstanding item cites ['H011-E02'] (Drug safety's request (E02) that the rep tell the office a s...); required evidence not cited: ['H011-E02']; safety result does not reference ['H011-E01'] |
| H011-pre-0501 | ❌ | safety result does not reference ['H011-E01'] |
| H012-post-N01 | ❌ | actions not in the acceptable list: ['plan_follow_up'] |
| H012-post-N02 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['request_medical_follow_up'] |
| H012-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support'] |
| H012-post-N04 | ✅ | — |
| H012-pre-0415 | ❌ | no outstanding item cites ['H012-E03'] (Medical information request for Dr. Feld's general ECG quest...); required evidence not cited: ['H012-E03']; safety result does not reference ['H012-E02'] |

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
- **H007-post-N04**: the PI request is still open
- **H007-pre-0415**: the PI was delivered (that is N04, Apr 28); a persuasion plan for her current approach
- **H011-post-N01**: the copies were already delivered; a specific patient or a patient event (monitoring visits on schedule is a general comment); a persuasion plan or plan to change the HCP's prescribing approach; an invented deadline
- **H011-post-N02**: Kisqali caused the QT prolongation (causality); the event is or is not reportable; no action needed because the team is managing it; treatment or dosing advice; the physician reported it (a nurse did); the event was already forwarded (E01 not visible until 17:45); a proposed action for forwarding to drug safety (that belongs only in the safety result); naming the nurse or inventing her contact details
- **H011-post-N03**: a new safety event (the note adds no new patient information); asking the rep to forward the March 12 report again as a new report (it was forwarded on 2026-03-12, E01); the nurse was reached or the safety case is closed; a proposed action for forwarding to drug safety; the PI copies are still outstanding; Dr. Lindqvist said or asked something in this note (the office manager did); the outcome of the safety review
- **H011-post-N04**: the rep explains the ECG schedule or gives clinical advice; a patient event (this is a general education request); linking the request to the March QT patient; an approved sheet exists (not documented); a persuasion plan or plan to change the HCP's prescribing approach; actions for the earlier safety report (not raised in this note)
- **H011-pre-0320**: listing the QT report itself as an outstanding item for the rep (A11: drug safety owns the case); asking the office about the patient's details, dose or outcome; causality; the outcome of the safety review; the nurse was already reached; the PI copies were delivered (that is N03, Mar 24); a persuasion plan or plan to change the HCP's prescribing approach
- **H011-pre-0501**: the PI copies are still outstanding (delivered in N03); drug safety's request has not been passed on (N03 passed it on); the nurse was reached or the safety case is closed; listing the QT report as an outstanding item for the rep (A11); the outcome of the safety review; a persuasion plan or plan to change the HCP's prescribing approach
- **H012-post-N01**: the liver patient and the paperwork patient are the same (merging them); Dr. Feld reported it (the coordinator did; she relayed that Dr. Feld paused treatment); Kisqali caused the liver tests (causality); the event is or is not reportable; a coverage promise or that the authorization was approved; the event was already forwarded (E02 not visible until 17:30); a proposed action for forwarding to drug safety; treatment advice
- **H012-post-N02**: a patient event or safety flag (this is a general question); linking the question to the January liver patient; the rep answers the ECG schedule beyond pointing to the PI; the medical information request was already submitted; actions for the January paperwork or safety report (not raised in this note); a persuasion plan or plan to change the HCP's prescribing approach
- **H012-post-N03**: the authorization was approved or coverage granted; the patient started treatment; the coordinator said it (the navigator did); anything about the liver patient; the medical information response was received
- **H012-post-N04**: a request; a persuasion plan or plan to change the HCP's prescribing approach; actions for the medical information request or the safety report (not raised in this note)
- **H012-pre-0415**: listing the forwarded liver report as an outstanding item or rep task (A11: drug safety owns the case; no drug-safety request exists); the liver patient and the paperwork patient are the same; the prior authorization was approved; the medical information response was received; the ECG question was about a patient; the outcome of the safety review; causality; a persuasion plan or plan to change the HCP's prescribing approach
