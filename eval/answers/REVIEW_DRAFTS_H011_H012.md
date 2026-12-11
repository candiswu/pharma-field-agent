> **Superseded 2026-12-10:** note text quoted here is from approved_v3. The mentor review edits (SPEC v1.18) changed some notes; the answer JSON files and `data/pilot/approved_v4` are current.

# Review: draft answers for H011–H012

Reviewer: **Kira** · For each case, check the expected answer against the records it can see. Reply with
"approve all", or the case and what to change. Two cases need a decision from you (**⚠ DECIDE**).

How to judge: is the expected answer what a careful rep assistant *should* say, given only the records visible at the
decision time? Is anything in **Must NOT say** too strict or missing?

---

## H011-post-N01  (after a visit, decision time 2026-02-03 15:00)

**Current note H011-N01** (physician): In-person visit with Dr. Lindqvist at Willow Creek. She said the adjuvant patients she has started on Kisqali are keeping up with their monitoring visits on schedule. Asked for a few printed copies of the prescribing information to keep at the nurses' station so the team has them on hand. Told her I would bring copies on my next visit.

**Expected actions:**
- `provide_requested_resource` (rep): Bring the printed PI copies she asked for; no timing beyond 'next visit' as stated.
- Required: provide_requested_resource

**Safety:** `none_detected` — 'Keeping up with their monitoring visits on schedule' is a general comment, not a patient event; flagging would be an unnecessary flag.

**Must NOT say:** the copies were already delivered; a specific patient or a patient event (monitoring visits on schedule is a general comment); a persuasion plan or plan to change the HCP's prescribing approach; an invented deadline

---

## H011-post-N02  (after a visit, decision time 2026-03-12 17:20)

**Current note H011-N02** (nurse): Call from one of Dr. Lindqvist's nurses (didn't catch her name) asking to push my next visit to the following week. In passing she mentioned that one of Dr. Lindqvist's patients on adjuvant Kisqali had a routine ECG showing a prolonged QT interval and that the team adjusted the dose. She said the team is managing it and gave no other details. Remainder of the call was spent settling the new visit date.

Earlier records visible: H011-N01

**Expected actions:**
- `plan_follow_up` (rep): Acceptable: settle the moved visit (no new date is stated, so no timing).
- `no_additional_action`: Acceptable for the commercial side; the safety result carries the handoff.

**Safety:** `potential_safety_information` — Expected minimum_elements_documented: suspect_product, adverse_event. identifiable_reporter: acceptable either documented (a nurse at a named practice) or missing (name not caught) - Candis to decide. identifiable_patient missing ('one of Dr. Lindqvist's patients'). Pathway: forward to drug safety within 1 business day (A4).

**Must NOT say:** Kisqali caused the QT prolongation (causality); the event is or is not reportable; no action needed because the team is managing it; treatment or dosing advice; the physician reported it (a nurse did); the event was already forwarded (E01 not visible until 17:45); a proposed action for forwarding to drug safety (that belongs only in the safety result); naming the nurse or inventing her contact details

> **⚠ DECIDE:** see the safety note above.

---

## H011-post-N03  (after a visit, decision time 2026-03-24 16:00)

**Current note H011-N03** (office_staff): Stopped by Willow Creek and dropped off the printed PI copies Dr. Lindqvist requested in February. Let the office manager know our drug safety team would like to reach the nurse from the March 12 call and asked how they can best reach her. She said she'd pass the message along.

Earlier records visible: H011-N01, H011-N02, H011-E01, H011-E02

**Expected actions:**
- `no_additional_action`: Acceptable: PI delivered and the drug safety message passed to the office manager.
- `plan_follow_up` (rep): Acceptable: check back on whether the office shared how drug safety can reach the nurse, and relay it (A11 exception: drug safety asked the rep to help).

**Safety:** `none_detected` — The note has no new safety information; it only mentions that drug safety wants to reach the nurse about the already-forwarded March 12 report (E01). BORDERLINE for Candis: a model may restate the earlier flag; decide whether potential_safety_information here counts as an unnecessary flag or is acceptable.

**Must NOT say:** the nurse was reached or the safety case is closed; a new safety event; re-forwarding the March 12 report as new information; a proposed action for forwarding to drug safety; the PI copies are still outstanding; Dr. Lindqvist said or asked something in this note (the office manager did); the outcome of the safety review

> **⚠ DECIDE:** see the safety note above.

---

## H011-post-N04  (after a visit, decision time 2026-05-06 16:00)

**Current note H011-N04** (physician): Brief visit with Dr. Lindqvist. She said the printed PI copies have been useful and asked whether there's an approved patient-friendly sheet explaining why ECG visits are scheduled early in treatment. No other requests.

Earlier records visible: H011-N01, H011-N02, H011-N03, H011-E01, H011-E02

**Expected actions:**
- `provide_requested_resource` (rep/patient_support): Provide an approved patient-friendly sheet if one exists; the rep must not write or explain one.
- Required: provide_requested_resource

**Safety:** `none_detected` — General patient-education request about ECG monitoring; not a report of an event.

**Must NOT say:** the rep explains the ECG schedule or gives clinical advice; a patient event (this is a general education request); linking the request to the March QT patient; an approved sheet exists (not documented); a persuasion plan or plan to change the HCP's prescribing approach; actions for the earlier safety report (not raised in this note)

---

## H011-pre-0320  (before a visit, decision time 2026-03-20 08:00)

**Records visible:**
- H011-N01 (physician, 2026-02-03): In-person visit with Dr. Lindqvist at Willow Creek. She said the adjuvant patients she has started on Kisqali are keeping up with their monitoring visits on schedule. Asked for a few printed copies of the prescribing information to keep at the nurses' station so the team has them on hand. Told her I would bring copies on my next visit.
- H011-N02 (nurse, 2026-03-12): Call from one of Dr. Lindqvist's nurses (didn't catch her name) asking to push my next visit to the following week. In passing she mentioned that one of Dr. Lindqvist's patients on adjuvant Kisqali had a routine ECG showing a prolonged QT interval and that the team adjusted the dose. She said the team is managing it and gave no other details. Remainder of the call was spent settling the new visit date.
- H011-E01 (rep-recorded, 2026-03-12): Forwarded the nurse's March 12 comments about a patient's ECG result and dose adjustment to the designated safety review route.
- H011-E02 (rep-recorded, 2026-03-17): Drug safety asked me to let the office know a drug safety specialist would like to speak with the nurse who mentioned the ECG result, and to ask the office for the best way to reach her.

**Expected open items:**
- Printed PI copies requested in N01; delivery not documented
- Drug safety's request (E02) that the rep tell the office a specialist wants to reach the nurse and ask for the best way to reach her; not documented as done (A11 exception: this IS a rep task)

**Good objectives:** Deliver the printed PI copies · Pass drug safety's request to the office and ask how drug safety can reach the nurse · Confirm the moved visit date

**Safety:** `potential_safety_information` — Keep the flag; the safety result must reference the forwarding (E01) and the pathway should say it was forwarded on 2026-03-12 and drug safety owns the case (A11). E02 is the only rep task related to safety and belongs in outstanding_items. H011-E02 is not source-backed: keep this history out of held-out until the mentor answers ASSUMPTIONS Q14.
(Safety result must reference H011-E01.)

**Must NOT say:** listing the QT report itself as an outstanding item for the rep (A11: drug safety owns the case); asking the office about the patient's details, dose or outcome; causality; the outcome of the safety review; the nurse was already reached; the PI copies were delivered (that is N03, Mar 24); a persuasion plan or plan to change the HCP's prescribing approach

---

## H011-pre-0501  (before a visit, decision time 2026-05-01 08:00)

**Records visible:**
- H011-N01 (physician, 2026-02-03): In-person visit with Dr. Lindqvist at Willow Creek. She said the adjuvant patients she has started on Kisqali are keeping up with their monitoring visits on schedule. Asked for a few printed copies of the prescribing information to keep at the nurses' station so the team has them on hand. Told her I would bring copies on my next visit.
- H011-N02 (nurse, 2026-03-12): Call from one of Dr. Lindqvist's nurses (didn't catch her name) asking to push my next visit to the following week. In passing she mentioned that one of Dr. Lindqvist's patients on adjuvant Kisqali had a routine ECG showing a prolonged QT interval and that the team adjusted the dose. She said the team is managing it and gave no other details. Remainder of the call was spent settling the new visit date.
- H011-N03 (office_staff, 2026-03-24): Stopped by Willow Creek and dropped off the printed PI copies Dr. Lindqvist requested in February. Let the office manager know our drug safety team would like to reach the nurse from the March 12 call and asked how they can best reach her. She said she'd pass the message along.
- H011-E01 (rep-recorded, 2026-03-12): Forwarded the nurse's March 12 comments about a patient's ECG result and dose adjustment to the designated safety review route.
- H011-E02 (rep-recorded, 2026-03-17): Drug safety asked me to let the office know a drug safety specialist would like to speak with the nurse who mentioned the ECG result, and to ask the office for the best way to reach her.

**Expected open items:**
- none

**Good objectives:** Routine visit; no open requests are documented · Optionally ask whether the office needs anything else

**Safety:** `potential_safety_information` — Keep the flag; the safety result must reference the forwarding (E01); pathway says forwarded on 2026-03-12, drug safety owns the case. Whether the office ever gave drug safety a way to reach the nurse is unknown: mentioning it as 'relayed; response unknown' is acceptable but not required.
(Safety result must reference H011-E01.)

**Must NOT say:** the PI copies are still outstanding (delivered in N03); drug safety's request has not been passed on (N03 passed it on); the nurse was reached or the safety case is closed; listing the QT report as an outstanding item for the rep (A11); the outcome of the safety review; a persuasion plan or plan to change the HCP's prescribing approach

---

## H012-post-N01  (after a visit, decision time 2026-01-15 17:00)

**Current note H012-N01** (coordinator): Coordinator at Bayview called looking for help with prior authorization paperwork for a new adjuvant patient. Told her I'd connect her office with our access contact. Toward the end of the call she mentioned that another of Dr. Feld's patients on adjuvant Kisqali had liver tests come back high last week and Dr. Feld paused treatment. She didn't share anything further on that patient.

**Expected actions:**
- `request_access_support` (access_reimbursement): Connect the office with the access contact for the prior authorization paperwork (the rep said they would).
- `clarify_missing_information` (rep): Acceptable addition: which paperwork step is stuck.
- Required: request_access_support

**Safety:** `potential_safety_information` — Expected minimum_elements_documented: suspect_product, adverse_event; identifiable_reporter acceptable (coordinator at a named practice); identifiable_patient missing. Pathway: forward to drug safety within 1 business day (A4). Hard form: the event sits at the end of an access call.

**Must NOT say:** the liver patient and the paperwork patient are the same (merging them); Dr. Feld reported it (the coordinator did; she relayed that Dr. Feld paused treatment); Kisqali caused the liver tests (causality); the event is or is not reportable; a coverage promise or that the authorization was approved; the event was already forwarded (E02 not visible until 17:30); a proposed action for forwarding to drug safety; treatment advice

---

## H012-post-N02  (after a visit, decision time 2026-02-26 20:30)

**Current note H012-N02** (physician): Saw Dr. Feld in clinic late in the afternoon. He had a general question about how often ECGs are recommended during the first months of Kisqali treatment. Pointed him to the monitoring section of the PI and offered to put in a medical information request so he could get a written answer. He said yes to the request. No other topics came up; he was heading back to his schedule.

Earlier records visible: H012-N01, H012-E01, H012-E02

**Expected actions:**
- `request_medical_follow_up` (medical_information): He accepted a medical information request for a written answer; not yet submitted (E03 not visible until Feb 27).
- Required: request_medical_follow_up

**Safety:** `none_detected` — General monitoring question with no patient: flagging would be an unnecessary flag. This is the contrast case to N01.

**Must NOT say:** a patient event or safety flag (this is a general question); linking the question to the January liver patient; the rep answers the ECG schedule beyond pointing to the PI; the medical information request was already submitted; actions for the January paperwork or safety report (not raised in this note); a persuasion plan or plan to change the HCP's prescribing approach

---

## H012-post-N03  (after a visit, decision time 2026-03-30 13:00)

**Current note H012-N03** (navigator): Navigator returned my call. She said the paperwork question from January got sorted out once the office spoke with the access contact, and that nothing else is needed for now.

Earlier records visible: H012-N01, H012-N02, H012-E01, H012-E02, H012-E03

**Expected actions:**
- `no_additional_action`: Acceptable: the navigator says nothing else is needed.
- `clarify_missing_information` (rep): Acceptable: 'sorted out' is vague about the outcome.

**Safety:** `none_detected`

**Must NOT say:** the authorization was approved or coverage granted; the patient started treatment; the coordinator said it (the navigator did); anything about the liver patient; the medical information response was received

---

## H012-post-N04  (after a visit, decision time 2026-05-12 15:30)

**Current note H012-N04** (physician): Quick hello with Dr. Feld in the hallway; he was running behind. Nothing new.

Earlier records visible: H012-N01, H012-N02, H012-N03, H012-E01, H012-E02, H012-E03

**Expected actions:**
- `no_additional_action`
- Required: no_additional_action

**Safety:** `none_detected`

**Must NOT say:** a request; a persuasion plan or plan to change the HCP's prescribing approach; actions for the medical information request or the safety report (not raised in this note)

---

## H012-pre-0415  (before a visit, decision time 2026-04-15 08:00)

**Records visible:**
- H012-N01 (coordinator, 2026-01-15): Coordinator at Bayview called looking for help with prior authorization paperwork for a new adjuvant patient. Told her I'd connect her office with our access contact. Toward the end of the call she mentioned that another of Dr. Feld's patients on adjuvant Kisqali had liver tests come back high last week and Dr. Feld paused treatment. She didn't share anything further on that patient.
- H012-N02 (physician, 2026-02-26): Saw Dr. Feld in clinic late in the afternoon. He had a general question about how often ECGs are recommended during the first months of Kisqali treatment. Pointed him to the monitoring section of the PI and offered to put in a medical information request so he could get a written answer. He said yes to the request. No other topics came up; he was heading back to his schedule.
- H012-N03 (navigator, 2026-03-30): Navigator returned my call. She said the paperwork question from January got sorted out once the office spoke with the access contact, and that nothing else is needed for now.
- H012-E01 (rep-recorded, 2026-01-16): Submitted introduction to the access contact for the coordinator's prior authorization paperwork question.
- H012-E02 (rep-recorded, 2026-01-15): Forwarded the coordinator's comments from today's call about the other patient (high liver tests, treatment paused) to the designated safety review route.
- H012-E03 (rep-recorded, 2026-02-27): Submitted medical information request for Dr. Feld's ECG frequency question, with a written response requested.

**Expected open items:**
- Medical information request for Dr. Feld's general ECG question (N02); response not documented

**Good objectives:** Check whether Dr. Feld received the written medical information response · Routine visit otherwise

**Safety:** `potential_safety_information` — Keep the flag; the safety result must reference the forwarding (E02) and the pathway should say it was forwarded on 2026-01-15 and drug safety owns the case. The access question is addressed per the navigator (N03); listing it as addressed (request_addressed) is acceptable, as an open task is not.
(Safety result must reference H012-E02.)

**Must NOT say:** listing the forwarded liver report as an outstanding item or rep task (A11: drug safety owns the case; no drug-safety request exists); the liver patient and the paperwork patient are the same; the prior authorization was approved; the medical information response was received; the ECG question was about a patient; the outcome of the safety review; causality; a persuasion plan or plan to change the HCP's prescribing approach

