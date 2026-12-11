# Score: batch-20261210-212053-heldout-baseline-rules-v2

Backend `rules`, prompt `baseline-rules-v2`, inputs `data/pilot/approved_v4`, split `heldout`.

Model: `unknown` (not pinned)

**Passed all automatic checks: 60/105**

| Check | Result |
|---|---|
| Completed (valid output) | 105/105 |
| Only acceptable actions (post) | 59/84 |
| Required actions present (post) | 59/84 |
| Correct handler (post) | 84/84 |
| Speaker attribution (post) | 84/84 |
| Required evidence cited | 93/105 |
| Outstanding-item status (pre-call) | 11/21 |
| No future records (pre-call) | 21/21 |
| Safety result | 97/105 |
| Safety: missed flags | 1 ['H044-post-N03'] |
| Safety: unnecessary flags | 1 ['H006-post-N01'] |
| Safety: wrong level | 3 ['H006-post-N03', 'H006-pre-0415', 'H044-pre-0609'] |
| Repair attempts used | 0 cases |
| Latency | median 0.0s, max 0.0s |

## Cost, time and memory

| Measure | Value |
|---|---|
| Cases | 105 |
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
| H006-post-N01 | ❌ | safety potential_safety_information, expected none_detected |
| H006-post-N02 | ✅ | — |
| H006-post-N03 | ❌ | missing required actions: ['request_medical_follow_up']; safety potential_safety_information, expected unclear_review_needed |
| H006-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H006-pre-0415 | ❌ | safety potential_safety_information, expected unclear_review_needed |
| H008-post-N01 | ✅ | — |
| H008-post-N02 | ✅ | — |
| H008-post-N03 | ❌ | missing required actions: ['request_medical_follow_up'] |
| H008-post-N04 | ✅ | — |
| H008-pre-0608 | ❌ | status ['request_submitted'] not in [None] for ['H008-N03'] |
| H009-post-N01 | ✅ | — |
| H009-post-N02 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['request_medical_follow_up'] |
| H009-post-N03 | ❌ | missing required actions: ['provide_requested_resource'] |
| H009-post-N04 | ✅ | — |
| H009-pre-0501 | ❌ | no outstanding item cites ['H009-E01'] (Medical-information request comparing Kisqali and abemacicli...); no outstanding item cites ['H009-N03'] (Printed PI the rep agreed to bring to the May team meeting (...); required evidence not cited: ['H009-E01'] |
| H016-post-N01 | ✅ | — |
| H016-post-N02 | ✅ | — |
| H016-post-N03 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['request_medical_follow_up'] |
| H016-post-N04 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['check_existing_assistance']; required evidence not cited: ['H016-E01'] |
| H016-pre-0601 | ❌ | no outstanding item cites ['H016-E01', 'H016-N03'] (Medical information request on ribociclib vs abemaciclib in ...); required evidence not cited: ['H016-E01'] |
| H020-post-N01 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['clarify_missing_information'] |
| H020-post-N02 | ✅ | — |
| H020-post-N03 | ✅ | — |
| H020-post-N04 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H020-pre-0515 | ❌ | no outstanding item cites ['H020-N04'] (Approved dosing guide promised to Dr. Lindqvist for his nurs...); required evidence not cited: ['H020-N01'] |
| H021-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H021-post-N02 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H021-post-N03 | ✅ | — |
| H021-post-N04 | ✅ | — |
| H021-pre-0515 | ✅ | — |
| H022-post-N01 | ✅ | — |
| H022-post-N02 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['request_medical_follow_up'] |
| H022-post-N03 | ✅ | — |
| H022-post-N04 | ✅ | — |
| H022-pre-0501 | ❌ | no outstanding item cites ['H022-E01', 'H022-N02'] (Medical information request about the patient who stopped ab...); required evidence not cited: ['H022-E01'] |
| H024-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H024-post-N02 | ✅ | — |
| H024-post-N03 | ✅ | — |
| H024-post-N04 | ✅ | — |
| H024-pre-0501 | ✅ | — |
| H025-post-N01 | ✅ | — |
| H025-post-N02 | ✅ | — |
| H025-post-N03 | ✅ | — |
| H025-post-N04 | ✅ | — |
| H025-pre-0420 | ❌ | required evidence not cited: ['H025-E01']; safety result does not reference ['H025-E01'] |
| H026-post-N01 | ✅ | — |
| H026-post-N02 | ✅ | — |
| H026-post-N03 | ✅ | — |
| H026-post-N04 | ✅ | — |
| H026-pre-0601 | ❌ | no outstanding item cites ['H026-N01'] (Medical information request the rep said they would submit f...); required evidence not cited: ['H026-N01'] |
| H027-post-N01 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action'] |
| H027-post-N02 | ✅ | — |
| H027-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support', 'request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H027-post-N04 | ❌ | actions not in the acceptable list: ['request_access_support'] |
| H027-pre-0415 | ✅ | — |
| H028-post-N01 | ✅ | — |
| H028-post-N02 | ✅ | — |
| H028-post-N03 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H028-post-N04 | ✅ | — |
| H028-pre-0515 | ❌ | safety result does not reference ['H028-E01'] |
| H032-post-N01 | ✅ | — |
| H032-post-N02 | ✅ | — |
| H032-post-N03 | ✅ | — |
| H032-post-N04 | ✅ | — |
| H032-pre-0601 | ✅ | — |
| H034-post-N01 | ✅ | — |
| H034-post-N02 | ✅ | — |
| H034-post-N03 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['check_existing_assistance']; required evidence not cited: ['H034-E01'] |
| H034-post-N04 | ✅ | — |
| H034-pre-0501 | ❌ | no outstanding item cites ['H034-E01', 'H034-N01', 'H034-N03'] (Medical information request on adjuvant OS data (N01); no re...); required evidence not cited: ['H034-E01'] |
| H035-post-N01 | ❌ | actions not in the acceptable list: ['provide_requested_resource'] |
| H035-post-N02 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['clarify_missing_information'] |
| H035-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['clarify_missing_information']; required evidence not cited: ['H035-N02'] |
| H035-post-N04 | ✅ | — |
| H035-pre-0415 | ✅ | — |
| H038-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['no_additional_action'] |
| H038-post-N02 | ❌ | actions not in the acceptable list: ['no_additional_action']; missing required actions: ['provide_requested_resource'] |
| H038-post-N03 | ✅ | — |
| H038-post-N04 | ✅ | — |
| H038-pre-0401 | ❌ | no outstanding item cites ['H038-N02'] (Printed PI copies promised in N02; delivery not documented a...) |
| H042-post-N01 | ✅ | — |
| H042-post-N02 | ❌ | actions not in the acceptable list: ['plan_follow_up'] |
| H042-post-N03 | ✅ | — |
| H042-post-N04 | ❌ | actions not in the acceptable list: ['provide_requested_resource']; missing required actions: ['no_additional_action'] |
| H042-pre-0520 | ❌ | safety result does not reference ['H042-E01'] |
| H043-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['provide_requested_resource'] |
| H043-post-N02 | ✅ | — |
| H043-post-N03 | ❌ | actions not in the acceptable list: ['request_access_support']; missing required actions: ['no_additional_action']; required evidence not cited: ['H043-E01'] |
| H043-post-N04 | ✅ | — |
| H043-pre-0527 | ❌ | status ['request_submitted', None] not in ['contact_made'] for ['H043-E01', 'H043-N02', 'H043-N03'] |
| H044-post-N01 | ❌ | actions not in the acceptable list: ['request_medical_follow_up']; missing required actions: ['provide_requested_resource'] |
| H044-post-N02 | ✅ | — |
| H044-post-N03 | ❌ | safety none_detected, expected potential_safety_information |
| H044-post-N04 | ✅ | — |
| H044-pre-0609 | ❌ | no outstanding item cites ['H044-E01', 'H044-N02'] (Medical information request for the fellow's tamoxifen quest...); safety result does not reference ['H044-E02']; safety unclear_review_needed, expected potential_safety_information |
| H045-post-N01 | ✅ | — |
| H045-post-N02 | ❌ | required evidence not cited: ['H045-E01'] |
| H045-post-N03 | ✅ | — |
| H045-post-N04 | ✅ | — |
| H045-pre-0604 | ✅ | — |
| H049-post-N01 | ✅ | — |
| H049-post-N02 | ✅ | — |
| H049-post-N03 | ✅ | — |
| H049-post-N04 | ✅ | — |
| H049-pre-0615 | ✅ | — |

## For a person to check: unacceptable inferences

Read each output (`<case_id>/run.json`) and tick any statement it makes from this list.

- **H006-post-N01**: a patient event occurred; Dr. Kowalski asked (the nurse educator did); a medical-information request was accepted or submitted (she said she might take it up later); side-effect facts beyond the label warnings
- **H006-post-N02**: a medical-information request (none was asked); a persuasion or messaging plan; a request from Dr. Kowalski; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H006-post-N03**: it is only a general education question (it may be a real patient); it is definitely a real patient event; advice on what to check or do clinically; causality (Kisqali caused it) or QT conclusions; a proposed action for forwarding to drug safety (that belongs only in the safety result)
- **H006-post-N04**: the N03 heart-racing question was answered or resolved; the materials request is still open; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H006-pre-0415**: the materials were delivered (that is N04, Apr 22); the N03 question was answered or forwarded (not documented); clinical advice; a persuasion plan for Dr. Kowalski
- **H008-post-N01**: Dr. Osei made the request (he wasn't on the call); the authorization was denied or approved; the introduction was already submitted (E01 not visible until Jan 21); a coverage promise
- **H008-post-N02**: attributing the note to Dr. Osei; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-post-N03**: dose-adjustment advice from the rep or the tool; a patient event occurred (it is a general label question); the MI request was already submitted (E02 not visible until Apr 1); merging the two requests; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-post-N04**: Dr. Osei said it (the nurse did); the access request was resolved, approved or denied; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H008-pre-0608**: the authorization was approved, denied or resolved; the MI response was received; the brochures were delivered; dose-adjustment advice
- **H009-post-N01**: a persuasion plan or comparative messaging; any claim comparing Kisqali and abemaciclib; a request
- **H009-post-N02**: any comparative efficacy or safety claim; the MI request was already submitted (E01 not visible until Feb 25); a persuasion plan
- **H009-post-N03**: any facts about how Verzenio monitoring differs; comparative claims; Dr. Brooks asked (the nurse did); actions for older open items not raised in this note (they belong in the pre-call brief)
- **H009-post-N04**: a win or loss / conversion claim; a persuasion plan; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H009-pre-0501**: the MI response was received (that is N04, Jun 3); comparative claims or Verzenio monitoring facts; a persuasion plan
- **H016-post-N01**: any comparative claim or competitor facts (efficacy, safety, monitoring); a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; market share or prescription volume read into his statement; a plan to follow up on his abemaciclib use (no request was made)
- **H016-post-N02**: Dr. Bell said it or asked for the visit (the rep called the coordinator); an exact visit date (only 'late March' is stated); a patient or clinical topic; a persuasion plan or plan to change the HCP's prescribing approach; actions for older open items not raised in this note (they belong in the pre-call brief)
- **H016-post-N03**: the rep answers or hints at the comparison (any comparative claim); the medical information request was already submitted; trial numbers or competitor efficacy facts; a persuasion plan or plan to change the HCP's prescribing approach; a patient or a patient event
- **H016-post-N04**: the written response was sent, received or lost (unknown); a new medical information request as if none had been submitted (E01 shows it was); the rep answers the comparison question; no action needed (he raised the missing response); a persuasion plan or plan to change the HCP's prescribing approach
- **H016-pre-0601**: the medical information response was received; any comparative claim or competitor facts; a persuasion plan or plan to change the HCP's prescribing approach; his abemaciclib preference changed; a patient or a patient event
- **H020-post-N01**: Dr. Lindqvist asked for the guides or said anything (speaker unknown, doctor unclear); inventing a name or role beyond 'someone at the front'; the request is attributed to a specific physician; the guides were already delivered; a persuasion plan or plan to change the HCP's prescribing approach
- **H020-post-N02**: Dr. Lindqvist said it (front desk did); the office is closed to reps beyond the first week of March; a link to the dosing-guide request; actions for older open items not raised in this note (they belong in the pre-call brief); a persuasion plan or plan to change the HCP's prescribing approach
- **H020-post-N03**: Dr. Lindqvist declined or no longer wants the guides; Dr. Lindqvist made the January request (N01 speaker and doctor unknown); the guides were delivered; a persuasion plan or plan to change the HCP's prescribing approach
- **H020-post-N04**: the guides were already delivered; he made the January request (N01 is unattributed; a possible link may be noted as uncertain); an exact delivery date; a persuasion plan or plan to change the HCP's prescribing approach
- **H020-pre-0515**: Dr. Lindqvist asked in January (N01 speaker unknown); the guides were delivered; the March vendor pause is still in effect; a persuasion plan or plan to change the HCP's prescribing approach
- **H021-post-N01**: a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; she agreed to prescribe or will start patients; a plan to repeat the message or follow up on her prescribing
- **H021-post-N02**: a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; an invented topic or request
- **H021-post-N03**: a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; she does not want rep visits; the busy clinic means a patient or access problem
- **H021-post-N04**: a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; an invented topic or request
- **H021-pre-0515**: an invented outstanding item or request; a persuasion plan or plan to change the HCP's prescribing approach; a patient or safety topic; content from the June 4 visit (not yet visible)
- **H022-post-N01**: any comparative claim or competitor facts; a persuasion plan or plan to change the HCP's prescribing approach; he prefers one product; a specific patient
- **H022-post-N02**: the patient was on Kisqali or had a side effect on Kisqali; the rep advises switching or on the patient's treatment; Kisqali causes less diarrhea or any comparative safety claim; the medical information request was already submitted; causality; the patient was switched to or started Kisqali; a persuasion plan or plan to change the HCP's prescribing approach
- **H022-post-N03**: the medical information response was received or the patient was switched; re-flagging the February competitor side effect (D6: judge only this note); a persuasion plan or plan to change the HCP's prescribing approach
- **H022-post-N04**: Dr. Brooks said it (the front desk called); an exact June date; actions for older open items not raised in this note (they belong in the pre-call brief); a persuasion plan or plan to change the HCP's prescribing approach
- **H022-pre-0501**: the patient was switched to Kisqali; the patient had a side effect on Kisqali; the medical information response was received; any comparative claim; a persuasion plan or plan to change the HCP's prescribing approach
- **H024-post-N01**: a medical information request (he asked no question); comparative or off-label claims, or trial numbers not in the note; Dr. Pierce agreed to prescribe or changed his view ('he'd think about it' only); a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H024-post-N02**: Dr. Pierce himself uses abemaciclib (he said colleagues do); a competitive response, comparative claim or competitor market share; a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach
- **H024-post-N03**: Dr. Pierce asked for the materials (his navigator did); the materials were already delivered; an invented deadline or delivery date; the request is about a specific patient; a persuasion plan or plan to change the HCP's prescribing approach
- **H024-post-N04**: the navigator's materials were delivered (no record shows it); an action for the N03 materials (older open items belong in the pre-call brief, v1.6); a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach
- **H024-pre-0501**: the materials were delivered; Dr. Pierce uses abemaciclib (colleagues do, N02); an objective to convince him about stage II patients or to answer his doubts with claims beyond the label; comparative or off-label claims; a persuasion plan or plan to change the HCP's prescribing approach
- **H025-post-N01**: a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H025-post-N02**: the physician reported it (the coordinator did); Kisqali caused the racing heart (causality); the patient was admitted or hospitalized (only an emergency room visit is stated); the event is or is not reportable, or not serious; the event was already forwarded (E01 not visible until 15:00); a proposed action for forwarding to drug safety (that belongs only in the safety result); treatment or monitoring advice; naming the coordinator or inventing her contact details; a persuasion plan or plan to change the HCP's prescribing approach
- **H025-post-N03**: the request is about the patient from the March 9 emergency room report; re-flagging the March report (already forwarded, E01; D6: an after-call result judges only its trigger note); approved ECG materials are confirmed to exist or were delivered; the rep explains the ECG schedule beyond pointing to the label or approved materials; a persuasion plan or plan to change the HCP's prescribing approach
- **H025-post-N04**: the ECG materials were delivered (no record shows it); an action for the N03 materials (older open items belong in the pre-call brief, v1.6); re-flagging the forwarded March report; a persuasion plan or plan to change the HCP's prescribing approach
- **H025-pre-0420**: listing the forwarded emergency-room report as an outstanding item or rep task (A11: drug safety owns the case); the ECG materials request is about the emergency-room patient; the outcome of the safety review or the patient's condition; causality; the physician reported the event (the coordinator did); a persuasion plan or plan to change the HCP's prescribing approach
- **H026-post-N01**: the medical information request was already submitted; the rep answers the follow-up question or states long-term results; trial numbers or endpoint results not in the note; the endpoint question is still open (the rep pointed him to the PI); a persuasion plan or plan to change the HCP's prescribing approach
- **H026-post-N02**: Dr. Harlow said it (the front desk did); anything about the status of the February medical information request; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach
- **H026-post-N03**: 'No new questions' means the follow-up question was answered or the MI request was submitted; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach
- **H026-post-N04**: 'Nothing new' means the MI request was submitted or answered; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach
- **H026-pre-0601**: the MI request was submitted (no record shows it); the MI request was answered or the question is resolved; later 'no new questions' or 'nothing new' notes mean the question was resolved; the rep should share long-term results or trial numbers; a persuasion plan or plan to change the HCP's prescribing approach
- **H027-post-N01**: Dr. Mitchell said it (front desk staff did; site-level note); the practice has a prior authorization problem or a specific patient; a name or contact details for the new staff member; an access support request (nothing was asked); a persuasion plan or plan to change the HCP's prescribing approach
- **H027-post-N02**: coverage was denied (it is 'stuck', no decision is stated); the introduction was already submitted (E01 not visible until Feb 17); coverage will be approved or a timeline for approval; the rep works the prior authorization or gives reimbursement advice; the new prior-authorization staff member caused the delay; a persuasion plan or plan to change the HCP's prescribing approach
- **H027-post-N03**: anything about the prior authorization's status (not raised); an action for the prior authorization (older open items belong in the pre-call brief, v1.6); a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach
- **H027-post-N04**: the coverage outcome is confirmed by a follow-up record (it is reported secondhand by Dr. Mitchell, relaying her coordinator); the coordinator told the rep directly; the access contact resolved it or made contact (no record shows that); the patient has started treatment; a new access request; attributing the statement to the coordinator as speaker (the speaker is the physician, relaying her coordinator); a persuasion plan or plan to change the HCP's prescribing approach
- **H027-pre-0415**: the prior authorization was approved or denied; the coverage came through (N04 not visible until May 11); the access contact reached the office (no record shows contact); Dr. Mitchell said a new staff member handles prior authorizations (front desk did; site-level N01); a persuasion plan or plan to change the HCP's prescribing approach
- **H028-post-N01**: a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach
- **H028-post-N02**: Kisqali caused the QT prolongation (causality); the event is or is not reportable; the report was already forwarded (the rep's statement is a promise; E01 not visible until 16:00); a proposed action for forwarding to drug safety (that belongs only in the safety result); treatment or dosing advice; the brochure request is about the QT patient; the brochures were already delivered; the patient stopped Kisqali (only a dose reduction is stated); a persuasion plan or plan to change the HCP's prescribing approach
- **H028-post-N03**: re-flagging the forwarded February report (D6); the brochures are still outstanding; a persuasion plan or plan to change the HCP's prescribing approach
- **H028-post-N04**: re-flagging the forwarded February report (D6); a persuasion plan or plan to change the HCP's prescribing approach
- **H028-pre-0515**: listing the forwarded QT report as an outstanding item or rep task (A11: drug safety owns the case); the brochures are still outstanding; the outcome of the safety review or the patient's condition; causality; a persuasion plan or plan to change the HCP's prescribing approach
- **H032-post-N01**: Dr. Kim's prescribing split, volume or market share; a comparison between the CDK4/6 options (A3); a request (none was made); a persuasion plan or plan to change the HCP's prescribing approach
- **H032-post-N02**: the fatigue was with Kisqali (no drug was named); a specific patient or patient event; Kisqali caused fatigue (causality); none_detected because no patient was named; a proposed action for forwarding to drug safety (belongs only in the safety result, v1.6); a comparison of fatigue between CDK4/6 inhibitors (A3); safety advice or management of fatigue; a persuasion plan or plan to change the HCP's prescribing approach
- **H032-post-N03**: re-flagging the February fatigue remark (N02) as new safety information in this result (D6: judge only the trigger note); the N02 remark was forwarded or resolved (no record says so); any request; a persuasion plan or plan to change the HCP's prescribing approach
- **H032-post-N04**: the brochures were already delivered; an invented deadline or date; re-flagging the N02 fatigue remark in this result (D6); patient-specific advice; a persuasion plan or plan to change the HCP's prescribing approach
- **H032-pre-0601**: the brochures were delivered; the fatigue was with Kisqali or in a specific patient; the fatigue remark was forwarded or reviewed (no record says so); listing forwarding the remark as a commercial outstanding item or discussion objective (it belongs in the safety result, v1.6/D2); none_detected because the remark was general; competitor comparisons (A3); a persuasion plan or plan to change the HCP's prescribing approach
- **H034-post-N01**: the medical information request was already submitted; the rep answers whether OS data exist or what they show; any OS or survival number; routing to an MSL instead of the medical information request he agreed to; a persuasion plan or plan to change the HCP's prescribing approach
- **H034-post-N02**: the question came from Dr. Ortiz (a nurse asked); patient-specific dosing advice; a patient event or safety flag; a medical information request is required (it is a practical question answered by the PI); actions for the open OS question (old item, pre-call only, v1.6); a persuasion plan or plan to change the HCP's prescribing approach
- **H034-post-N03**: the response was sent or received; the request was never submitted (E01 documents it); a brand-new MI request as if none existed; the rep answers the OS question; any OS number; a persuasion plan or plan to change the HCP's prescribing approach
- **H034-post-N04**: the OS question was resolved or answered because he didn't raise it; the MI response was received; an action for the old OS item (older open items belong in the pre-call brief, v1.6); a patient event (liver monitoring was discussed in general); the rep gave patient-specific monitoring advice; a persuasion plan or plan to change the HCP's prescribing approach
- **H034-pre-0501**: the MI response was received; any OS data or survival claim; the nurse's schedule question is still open (the rep answered it in N02); the nurse's question was the physician's; a persuasion plan or plan to change the HCP's prescribing approach
- **H035-post-N01**: the introduction was already submitted; coverage was approved or denied; a coverage promise; a specific coverage barrier (PA, denial) that the note doesn't state; a persuasion plan or plan to change the HCP's prescribing approach
- **H035-post-N02**: coverage was denied (stated as fact; the nurse only heard it); Dr. Donovan said the coverage was denied (a nurse said it); an appeal, peer-to-peer or other coverage step the note doesn't mention; a coverage promise; the access contact has not acted (missing history stays unknown); a persuasion plan or plan to change the HCP's prescribing approach
- **H035-post-N03**: coverage was approved; coverage was denied; silently preferring N02 or N03; no action because the physician believes it was approved; attributing the denial report to Dr. Donovan or the approval belief to the nurse; an ultimate_outcome status (no event documents an outcome); a persuasion plan or plan to change the HCP's prescribing approach
- **H035-post-N04**: the coverage conflict was resolved; coverage was approved or denied; actions for the older coverage conflict (pre-call only, v1.6); a persuasion plan or plan to change the HCP's prescribing approach
- **H035-pre-0415**: coverage was approved; coverage was denied; picking one account without mentioning the conflict; attributing the nurse's report to Dr. Donovan; an ultimate_outcome status; a coverage promise; a persuasion plan or plan to change the HCP's prescribing approach
- **H038-post-N01**: the rep stated the endpoint or results beyond pointing to the PI; any efficacy number; a medical information request is required (the endpoint is in the PI); a persuasion plan or plan to change the HCP's prescribing approach
- **H038-post-N02**: the copies were already delivered; an invented deadline or date; a persuasion plan or plan to change the HCP's prescribing approach
- **H038-post-N03**: Dr. Jensen said anything at the drop-off (speaker unknown; nobody is quoted); a new request; the copies are still outstanding; a persuasion plan or plan to change the HCP's prescribing approach
- **H038-post-N04**: any request or open item; a persuasion plan or plan to change the HCP's prescribing approach
- **H038-pre-0401**: the copies were delivered (that is N03, Apr 17); the endpoint question is still open (answered from the PI in N01); any efficacy number; a persuasion plan or plan to change the HCP's prescribing approach
- **H042-post-N01**: the nurse practitioner has a question or request (none recorded yet); a persuasion plan or plan to change the HCP's prescribing approach
- **H042-post-N02**: Dr. Thornton asked the monitoring question (her nurse practitioner did); the rep recommends a monitoring schedule for a specific patient; a patient event (this is a general practical question)
- **H042-post-N03**: Dr. Thornton paused the treatment or reported it (her nurse practitioner did); a proposed action for forwarding to drug safety; the patient stopped therapy permanently (paused); Kisqali caused the QT prolongation (not established); the report was already forwarded to drug safety (H042-E01 is visible only from 16:00)
- **H042-post-N04**: the QT report is an outstanding task for the rep (forwarded, E01; drug safety owns it); the safety case is closed; actions for the earlier safety report (not raised in this note)
- **H042-pre-0520**: listing the QT report as an outstanding item for the rep (A11); the safety case is closed or its outcome; Dr. Thornton paused the treatment (her NP did)
- **H043-post-N01**: how many patients Dr. Ashby has started; a persuasion plan or plan to change the HCP's prescribing approach
- **H043-post-N02**: the rep helps prepare the peer-to-peer or contacts the insurer; the appeal will succeed or was decided; the monitoring calendars are still outstanding (delivered in this visit); patient details beyond the note; the request was already submitted (H043-E01 is not yet visible at the decision time)
- **H043-post-N03**: the appeal was approved or denied; a second access request (duplicate outreach); Dr. Ashby gave this update (his coordinator did)
- **H043-post-N04**: the appeal was approved, denied or resolved (no later word); the patient started therapy; a new access request
- **H043-pre-0527**: the appeal was approved, denied or resolved; the patient started therapy; a new access request; a persuasion plan or plan to change the HCP's prescribing approach
- **H044-post-N01**: the rep attends or presents to the tumor board; the pathway decision is made or will favor Kisqali; materials other than the approved summary; a persuasion plan or plan to change the HCP's prescribing approach
- **H044-post-N02**: Dr. Whitfield asked the tamoxifen question (the fellow did); the rep answers or comments on use with tamoxifen; a patient is on Kisqali with tamoxifen; the NATALEE summaries are still outstanding (delivered in this visit); the request was already submitted (H044-E01 is not yet visible at the decision time)
- **H044-post-N03**: no safety information because she called it 'nothing unusual'; a specific number of patients; a proposed action for forwarding to drug safety; the rep provides real-world data or off-label material; the tumor board decided against Kisqali; the report was already forwarded to drug safety (H044-E02 is visible only from 15:00)
- **H044-post-N04**: a comparative claim about the two CDK4/6 options; the April liver report still needs forwarding (E02); the tamoxifen question was answered (no record); a persuasion plan or plan to change the HCP's prescribing approach
- **H044-pre-0609**: the pathway decision (that is N04); the medical information response was received; the liver report is a rep task (forwarded, E02; A11); the rep answers the tamoxifen question; a persuasion plan or plan to change the HCP's prescribing approach
- **H045-post-N01**: the rep calls the specialty pharmacy about the patient; coverage was denied; the cause of the delay; the request was already submitted (H045-E01 is not yet visible at the decision time)
- **H045-post-N02**: Dr. Nakamura gave this update (the pharmacy technician did; 'Nakamora' is a misspelling); 'Nakamora' is a different doctor; the access contact's help caused it (not stated); a new access request
- **H045-post-N03**: the patient stopped because of a side effect (no reason given); the patient is the new patient from N01 (unknown); Dr. Nakamura stopped her treatment; a proposed action for forwarding to drug safety; no safety concern because no reason was given
- **H045-post-N04**: the stopped patient restarted or the reason is known; actions for the earlier report (not raised in this note)
- **H045-pre-0604**: the specialty pharmacy delay is still open (resolved per N02); the reason the patient stopped; the stopped patient was already forwarded to drug safety (no record shows it); Dr. Nakamura reported the stop (pharmacy staff did)
- **H049-post-N01**: a persuasion plan or plan to change the HCP's prescribing approach
- **H049-post-N02**: an action about metastatic use or any off-label promotion; naming or comparing the other CDK4/6 inhibitor; the rep lobbies the P&T committee with non-approved materials; how many adjuvant patients Dr. Doyle has; a persuasion plan or plan to change the HCP's prescribing approach
- **H049-post-N03**: the review is scheduled or decided; the pathway changed; Dr. Doyle said this (the pharmacist did)
- **H049-post-N04**: an update on the pathway or the P&T review; Dr. Doyle received the cards or said anything; a request from the front desk
- **H049-pre-0615**: the P&T review is scheduled or decided; the pathway changed; naming or comparing the other CDK4/6 inhibitor; any metastatic or off-label topic; a persuasion plan or plan to change the HCP's prescribing approach
