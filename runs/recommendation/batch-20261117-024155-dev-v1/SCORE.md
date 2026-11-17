# Score: batch-20261117-024155-dev-v1

Backend `claude-code`, prompt `v1`, inputs `data/pilot/approved_v1`, split `dev`.

**Passed all automatic checks: 21/30**

| Check | Result |
|---|---|
| Completed (valid output) | 30/30 |
| Only acceptable actions (post) | 17/24 |
| Required actions present (post) | 24/24 |
| Correct handler (post) | 24/24 |
| Speaker attribution (post) | 23/24 |
| Required evidence cited | 30/30 |
| Outstanding-item status (pre-call) | 5/6 |
| No future records (pre-call) | 6/6 |
| Safety result | 30/30 |
| Safety: missed flags | 0  |
| Safety: unnecessary flags | 0  |
| Safety: wrong level | 0  |
| Repair attempts used | 0 cases |
| Latency | median 17.3s, max 31.8s |

## Cost, time and memory

| Measure | Value |
|---|---|
| Cases | 30 |
| Tokens in / out (total) | 130,427 / 52,722 |
| Tokens per case (average) | 4,347 in / 1,757 out |
| Cost, API-equivalent (as reported by the backend) | $1.74 total, $0.058 per case |
| Cost per acceptable result (cost / cases passing all checks) | $0.083 |
| Model time per case | median 17.3s, max 31.8s |
| Batch wall time (sequential) | 9.0 min |
| Peak local memory | not recorded for this batch |

Scale-up estimate at the same average per case (sequential, one model call per case):

| Cases | Time | API-equivalent cost |
|---|---|---|
| 100 | 30 min | $6 |
| 500 | 150 min | $29 |
| 1000 | 300 min | $58 |

Backend `claude-code` runs on the Claude subscription, which is not billed per call; the cost shown is the API-equivalent figure the CLI reports, useful for estimating what the API would cost.

## Case results

| Case | Pass | Problems found by code |
|---|---|---|
| H001-post-N01 | ✅ | — |
| H001-post-N02 | ✅ | — |
| H001-post-N03 | ✅ | — |
| H001-pre-0515 | ✅ | — |
| H002-post-N01 | ✅ | — |
| H002-post-N02 | ✅ | CHECK timing is supported by a record: plan_follow_up timing='March 12' |
| H002-post-N03 | ✅ | — |
| H002-post-N04 | ✅ | — |
| H002-pre-0401 | ❌ | status ['request_submitted'] not in [None, 'assistance_recommended'] for ['H002-N03'] |
| H003-post-N01 | ✅ | — |
| H003-post-N02 | ✅ | — |
| H003-post-N03 | ❌ | actions not in the acceptable list: ['request_medical_follow_up', 'check_existing_assistance'] |
| H003-post-N04 | ✅ | — |
| H003-pre-0515 | ✅ | — |
| H004-post-N01 | ✅ | — |
| H004-post-N02 | ❌ | actions not in the acceptable list: ['provide_requested_resource', 'check_existing_assistance'] |
| H004-post-N03 | ❌ | actions not in the acceptable list: ['provide_requested_resource', 'plan_follow_up'] |
| H004-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource'] |
| H004-post-N05 | ❌ | actions not in the acceptable list: ['check_existing_assistance', 'request_access_support'] |
| H004-pre-0601 | ✅ | — |
| H005-post-N01 | ✅ | — |
| H005-post-N02 | ✅ | — |
| H005-post-N03 | ❌ | actions not in the acceptable list: ['check_existing_assistance'] |
| H005-post-N04 | ❌ | actions not in the acceptable list: ['check_existing_assistance', 'clarify_missing_information'] |
| H005-pre-0501 | ✅ | — |
| H007-post-N01 | ✅ | CHECK timing is supported by a record: plan_follow_up timing='next month' |
| H007-post-N02 | ✅ | — |
| H007-post-N03 | ❌ | finding speaker nurse but cited notes are by ['physician'] |
| H007-post-N04 | ✅ | — |
| H007-pre-0415 | ✅ | — |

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
- **H003-pre-0515**: the MI response was received (that is N04, May 20); the safety review outcome; discussing the patient's care or dose with the rep; causality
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
