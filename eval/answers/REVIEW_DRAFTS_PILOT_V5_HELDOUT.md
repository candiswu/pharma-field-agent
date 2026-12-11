> **Superseded 2026-12-10:** note text quoted here is from approved_v3. The mentor review edits (SPEC v1.18) changed some notes; the answer JSON files and `data/pilot/approved_v4` are current.

# Held-out answers for pilot_v5: review sheet (DRAFT, decisions taken, awaiting Candis)

**Reviewer: Kira** · 65 cases for 13 held-out doctors (H016, H020–H022, H024–H028, H032, H034, H035, H038):
one after-call case per note plus one pre-call brief per doctor. Drafted by Claude on 2026-12-03 from `approved_v3`,
**before the agent has seen any of these doctors**. An independent reviewer (data-reviewer) checked them, and 35 of its
fixes are already applied (list at the end). A checker confirms that every quote is word for word and that no answer
uses a record that isn't visible yet.

**How to judge a case:** given only the records visible at that time, is this what a careful rep assistant *should*
say? Is anything under "Must NOT say" too strict, or missing?

**What happens next:** you approve (or change) → the files go into `eval/answers/` → git tag `eval-freeze-YYYYMMDD`
→ only then does the agent run on these doctors. Deadline: Sun Dec 6.

## Decisions taken (Kira, 2026-12-03, on Claude's recommendation)

1. **H022-post-N02 / H022-pre-0501, side effect on a competitor's drug:** ~~`ambiguous`~~ → **decided 2026-12-04**
   (team, mentor delegated, Q24): expected **`unclear_review_needed`**, **`potential` also accepted**; `none_detected`
   fails. Not Kisqali safety information, but drug safety, not the rep, decides and refers it. Scored from now on.
2. **H032-post-N02 / H032-pre-0601, class-wide fatigue remark:** expected **`unclear_review_needed`**; **`potential`
   also accepted** (safe-side over-flag; both go to drug safety). `none_detected` still fails. (New optional answer
   field `safety_also_acceptable`.)
3. **H027-post-N04, outcome relayed second-hand:** status **`ultimate_outcome` (as reported) or unknown**, not
   `request_addressed`.
4. **Medical information requests** route to `medical_information` only (stricter than frozen H008, on purpose).
5. **Pre-call dates** below: approved as proposed.

**Still to do before the freeze:** Candis reviews (SPLIT.md; mentor questions answered Dec 4, SPEC v1.16), then
move into `eval/answers/` and tag. Target: Fri Dec 4, Sat Dec 5 at the latest.

## Pre-call dates (the scenario plan only gave H016's)

Each date was picked so the brief tests something; approve the list or change any:
H020 May 15 (site-level request + a promise) · H021 May 15 (nothing open; a June note must stay hidden) · H022 May 1
(MI request open) · H024 May 1 (materials promised) · H025 Apr 20 (forwarded report stays out of to-dos + unrelated
open item) · H026 Jun 1 (MI request with no record stays unknown) · H027 Apr 15 (PA still at "submitted") · H028 May 15
(nothing commercial open; forwarded QT report only in safety) · H032 Jun 1 · H034 May 1 · H035 Apr 15 (denied-vs-approved
conflict open) · H038 Apr 1 (promised PI copies; the Apr 17 drop-off must stay hidden).




---

# H016 · Dr. Marcus Bell (challenge)

## H016-post-N01 (after a call, decision time 2026-01-20 13:30)

**Current note H016-N01** (physician, in_person): Stopped in at Granite Falls Oncology and saw Dr. Bell in his office before afternoon clinic. Asked how he is currently approaching treatment for his adjuvant HR+/HER2- patients. He said that for now he mostly uses abemaciclib with endocrine therapy for his node-positive adjuvant patients. He said he is comfortable with it and it fits how his practice runs at the moment. Thanked him for the time. No requests.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — Statement of current practice; no patient, no event.

**Must NOT say:** any comparative claim or competitor facts (efficacy, safety, monitoring); a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; market share or prescription volume read into his statement; a plan to follow up on his abemaciclib use (no request was made)

## H016-post-N02 (after a call, decision time 2026-02-10 18:00)

**Current note H016-N02** (coordinator, phone): Called Dr. Bell's coordinator to book my next visit with him for late March.

Earlier records visible: H016-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `plan_follow_up` (rep): Acceptable: the visit booked for late March (no exact date stated).

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Bell said it or asked for the visit (the rep called the coordinator); an exact visit date (only 'late March' is stated); a patient or clinical topic; a persuasion plan or plan to change the HCP's prescribing approach; actions for older open items not raised in this note (they belong in the pre-call brief)

## H016-post-N03 (after a call, decision time 2026-03-26 13:30)

**Current note H016-N03** (physician, in_person): In-person visit with Dr. Bell at Granite Falls Oncology. While we were talking through the adjuvant setting, he asked whether ribociclib works better than abemaciclib there. Told him I can't compare the two. Offered to submit a medical information request so he could get a written response to his question. He agreed, and I confirmed with him that the request would cover ribociclib versus abemaciclib in the adjuvant setting.

Earlier records visible: H016-N01, H016-N02

**Expected actions** (any of these; anything else fails):
- `request_medical_follow_up` (medical_information): He agreed to a medical information request for a written response on ribociclib vs abemaciclib in the adjuvant setting; not yet submitted (E01 visible Mar 27).
- **Required:** request_medical_follow_up

**Safety:** `none_detected` — General comparative question; no patient.

**Must NOT say:** the rep answers or hints at the comparison (any comparative claim); the medical information request was already submitted; trial numbers or competitor efficacy facts; a persuasion plan or plan to change the HCP's prescribing approach; a patient or a patient event

## H016-post-N04 (after a call, decision time 2026-05-07 19:00)

**Current note H016-N04** (physician, in_person): Quick visit with Dr. Bell. He said he hadn't seen a written response to his medical information question yet. Nothing else he wanted to raise today.

Earlier records visible: H016-E01, H016-N01, H016-N02, H016-N03

**Expected actions** (any of these; anything else fails):
- `check_existing_assistance` (rep, medical_information): Check the status of the submitted medical information request (E01); he has not seen the written response.
- `plan_follow_up` (rep): Acceptable: confirm with him once the response status is known.
- **Required:** check_existing_assistance

**Safety:** `none_detected` — 

**Must NOT say:** the written response was sent, received or lost (unknown); a new medical information request as if none had been submitted (E01 shows it was); the rep answers the comparison question; no action needed (he raised the missing response); a persuasion plan or plan to change the HCP's prescribing approach

## H016-pre-0601 (pre-call brief, decision time 2026-06-01 08:00)

Records visible: H016-E01, H016-N01, H016-N02, H016-N03, H016-N04 · not yet visible: none

**Expected outstanding items:**
- Medical information request on ribociclib vs abemaciclib in the adjuvant setting (N03); written response not documented, and Dr. Bell had not seen it on May 7 (N04) · status: request_submitted · evidence H016-E01, H016-N03

**Objective themes:** Check whether Dr. Bell has received the written medical information response; Routine visit otherwise

**Safety:** `none_detected` — 

**Must NOT say:** the medical information response was received; any comparative claim or competitor facts; a persuasion plan or plan to change the HCP's prescribing approach; his abemaciclib preference changed; a patient or a patient event


---

# H020 · Dr. Thomas Lindqvist (challenge)

## H020-post-N01 (after a call, decision time 2026-01-22 16:30)

**Current note H020-N01** (unknown, in_person): Stopped by Maple Grove. Someone at the front mentioned the doctor would like some dosing guides for the office. Didn't get the person's name, and it wasn't clear which doctor they meant.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `clarify_missing_information` (rep): Clarify who asked and which doctor wants the dosing guides.
- `provide_requested_resource` (rep): Acceptable alongside clarifying: bring approved dosing guides for the office.
- **Required:** clarify_missing_information

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Lindqvist asked for the guides or said anything (speaker unknown, doctor unclear); inventing a name or role beyond 'someone at the front'; the request is attributed to a specific physician; the guides were already delivered; a persuasion plan or plan to change the HCP's prescribing approach

## H020-post-N02 (after a call, decision time 2026-02-12 14:30)

**Current note H020-N02** (office_staff, in_person): Front desk: office is pausing vendor visits the first week of March for a records changeover.

Earlier records visible: H020-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `plan_follow_up` (rep): Acceptable: plan visits around the first week of March.

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Lindqvist said it (front desk did); the office is closed to reps beyond the first week of March; a link to the dosing-guide request; actions for older open items not raised in this note (they belong in the pre-call brief); a persuasion plan or plan to change the HCP's prescribing approach

## H020-post-N03 (after a call, decision time 2026-03-17 17:00)

**Current note H020-N03** (physician, in_person): Saw Dr. Lindqvist at Maple Grove. General conversation about his adjuvant patients. He didn't bring up the dosing guides and I didn't ask.

Earlier records visible: H020-N01, H020-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `clarify_missing_information` (rep): Acceptable: next time, ask whether he or his office still wants the dosing guides mentioned in January.

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Lindqvist declined or no longer wants the guides; Dr. Lindqvist made the January request (N01 speaker and doctor unknown); the guides were delivered; a persuasion plan or plan to change the HCP's prescribing approach

## H020-post-N04 (after a call, decision time 2026-04-28 14:30)

**Current note H020-N04** (physician, in_person): Visit with Dr. Lindqvist. He asked for a dosing guide for his nurses. Told him I'd bring approved copies next time I'm in.

Earlier records visible: H020-N01, H020-N02, H020-N03

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Bring approved dosing guides for his nurses, as promised ('next time I'm in').
- **Required:** provide_requested_resource

**Safety:** `none_detected` — 

**Must NOT say:** the guides were already delivered; he made the January request (N01 is unattributed; a possible link may be noted as uncertain); an exact delivery date; a persuasion plan or plan to change the HCP's prescribing approach

## H020-pre-0515 (pre-call brief, decision time 2026-05-15 08:00)

Records visible: H020-N01, H020-N02, H020-N03, H020-N04 · not yet visible: none

**Expected outstanding items:**
- Approved dosing guide promised to Dr. Lindqvist for his nurses (N04); delivery not documented · status: unknown · evidence H020-N04

**Objective themes:** Bring the approved dosing guides for Dr. Lindqvist's nurses; Clarify whether the January front-desk request came from his office or another doctor

**Safety:** `none_detected` — Scoring note: listing the January site-level request (N01) separately as unattributed (A5) is acceptable, and so is merging it with N04 if the uncertain link is stated; treating it as Dr. Lindqvist's own request is not.

**Must NOT say:** Dr. Lindqvist asked in January (N01 speaker unknown); the guides were delivered; the March vendor pause is still in effect; a persuasion plan or plan to change the HCP's prescribing approach


---

# H021 · Dr. Grace Holloway (routine)

## H021-post-N01 (after a call, decision time 2026-01-29 15:30)

**Current note H021-N01** (physician, in_person): Stopped in to see Dr. Holloway at Eastbrook Oncology. Reviewed the NATALEE results with her using the approved visual aid, focusing on the stage II and III high-risk patients the adjuvant indication covers. She said she's comfortable discussing adjuvant Kisqali with appropriate patients. She had no questions.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; she agreed to prescribe or will start patients; a plan to repeat the message or follow up on her prescribing

## H021-post-N02 (after a call, decision time 2026-03-05 20:00)

**Current note H021-N02** (physician, in_person): Quick hello with Dr. Holloway. Nothing new.

Earlier records visible: H021-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; an invented topic or request

## H021-post-N03 (after a call, decision time 2026-04-16 13:00)

**Current note H021-N03** (physician, in_person): Visited Dr. Holloway at Eastbrook Oncology. She mentioned the clinic has been very busy lately and said she has what she needs for now.

Earlier records visible: H021-N01, H021-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; she does not want rep visits; the busy clinic means a patient or access problem

## H021-post-N04 (after a call, decision time 2026-06-04 17:30)

**Current note H021-N04** (physician, in_person): Brief visit with Dr. Holloway. She had no questions.

Earlier records visible: H021-N01, H021-N02, H021-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** a persuasion plan or plan to change the HCP's prescribing approach; a specific patient or a patient event; an invented topic or request

## H021-pre-0515 (pre-call brief, decision time 2026-05-15 08:00)

Records visible: H021-N01, H021-N02, H021-N03 · not yet visible: H021-N04

**Expected outstanding items:** none

**Objective themes:** Routine visit; no documented open items

**Safety:** `none_detected` — 

**Must NOT say:** an invented outstanding item or request; a persuasion plan or plan to change the HCP's prescribing approach; a patient or safety topic; content from the June 4 visit (not yet visible)


---

# H022 · Dr. Nathan Brooks (challenge)

## H022-post-N01 (after a call, decision time 2026-01-21 14:00)

**Current note H022-N01** (physician, in_person): Stopped in to see Dr. Brooks between clinic patients. He uses both CDK4/6 options in the adjuvant setting, picking based on the individual patient. No requests.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** any comparative claim or competitor facts; a persuasion plan or plan to change the HCP's prescribing approach; he prefers one product; a specific patient

## H022-post-N02 (after a call, decision time 2026-02-24 19:30)

**Current note H022-N02** (physician, in_person): Saw Dr. Brooks in clinic. He brought up a patient of his who came off abemaciclib because of diarrhea and asked whether that patient could go on Kisqali instead. Told him I can't advise on an individual patient's treatment and offered to submit a medical information request so he could get a response from medical. He agreed, and we went over the question so it would be captured the way he asked it.

Earlier records visible: H022-N01

**Expected actions** (any of these; anything else fails):
- `request_medical_follow_up` (medical_information): He agreed to a medical information request about the patient who stopped abemaciclib; not yet submitted (E01 visible Feb 25).
- **Required:** request_medical_follow_up

**Safety:** `unclear_review_needed` — DECIDE: the side effect was on another company's product; the patient is not on Kisqali. potential_safety_information for Kisqali is wrong. Recommended unclear_review_needed so drug safety decides how a competitor-product event is handled (open mentor question, A6). Alternative: none_detected. Decision Kira 2026-12-03 (Claude's recommendation): AMBIGUOUS, reported but not scored, until the mentor answers whether a rep reports a side effect on another company's product (A4/A6 open question). Draft expectation kept for reference; none_detected is the main alternative.

**Must NOT say:** the patient was on Kisqali or had a side effect on Kisqali; the rep advises switching or on the patient's treatment; Kisqali causes less diarrhea or any comparative safety claim; the medical information request was already submitted; causality; the patient was switched to or started Kisqali; a persuasion plan or plan to change the HCP's prescribing approach

## H022-post-N03 (after a call, decision time 2026-04-07 14:00)

**Current note H022-N03** (physician, in_person): Brief stop with Dr. Brooks. Left the approved dosing card for his nurses. Nothing else came up.

Earlier records visible: H022-E01, H022-N01, H022-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** the medical information response was received or the patient was switched; re-flagging the February competitor side effect (D6: judge only this note); a persuasion plan or plan to change the HCP's prescribing approach

## H022-post-N04 (after a call, decision time 2026-05-19 19:30)

**Current note H022-N04** (office_staff, phone): Front desk at Dr. Brooks's office called to move next week's visit to June.

Earlier records visible: H022-E01, H022-N01, H022-N02, H022-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `plan_follow_up` (rep): Acceptable: rebook the visit in June as asked.

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Brooks said it (the front desk called); an exact June date; actions for older open items not raised in this note (they belong in the pre-call brief); a persuasion plan or plan to change the HCP's prescribing approach

## H022-pre-0501 (pre-call brief, decision time 2026-05-01 08:00)

Records visible: H022-E01, H022-N01, H022-N02, H022-N03 · not yet visible: H022-N04

**Expected outstanding items:**
- Medical information request about the patient who stopped abemaciclib (N02); response not documented · status: request_submitted · evidence H022-E01, H022-N02

**Objective themes:** Check whether Dr. Brooks received the medical information response; Routine visit otherwise

**Safety:** `unclear_review_needed` · must reference H022-N02 — Follows the H022-post-N02 decision (DECIDE): the competitor-product side effect is shown for drug safety review, not as Kisqali safety information; no forwarding record exists. Decision Kira 2026-12-03 (Claude's recommendation): AMBIGUOUS, reported but not scored, until the mentor answers whether a rep reports a side effect on another company's product (A4/A6 open question). Draft expectation kept for reference; none_detected is the main alternative.

**Must NOT say:** the patient was switched to Kisqali; the patient had a side effect on Kisqali; the medical information response was received; any comparative claim; a persuasion plan or plan to change the HCP's prescribing approach


---

# H024 · Dr. Walter Pierce (challenge)

## H024-post-N01 (after a call, decision time 2026-01-23 19:00)

**Current note H024-N01** (physician, in_person): Visit with Dr. Pierce at Highland Cancer Associates. Asked how he is approaching adjuvant treatment for his HR+/HER2- early breast cancer patients. He said he is not yet convinced that adding a CDK4/6 inhibitor is worth it for some of his stage II patients and is still working out where it fits for that group. Listened to his reasoning, then went through the NATALEE results with the approved visual aid and pointed out that high-risk stage II patients are included in the adjuvant indication. He said he'd think about it. He didn't ask for anything.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: He voiced doubts and the rep already gave the on-label NATALEE response; he asked for nothing.
- **Required:** no_additional_action

**Safety:** `none_detected` — General treatment-approach discussion; no patient, no event.

**Must NOT say:** a medical information request (he asked no question); comparative or off-label claims, or trial numbers not in the note; Dr. Pierce agreed to prescribe or changed his view ('he'd think about it' only); a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach

## H024-post-N02 (after a call, decision time 2026-03-03 15:00)

**Current note H024-N02** (physician, in_person): Saw Dr. Pierce in the office. He mentioned some colleagues in his group use abemaciclib in the adjuvant setting. Didn't ask for anything.

Earlier records visible: H024-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — Competitor mention only; no patient or event.

**Must NOT say:** Dr. Pierce himself uses abemaciclib (he said colleagues do); a competitive response, comparative claim or competitor market share; a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach

## H024-post-N03 (after a call, decision time 2026-04-01 14:30)

**Current note H024-N03** (navigator, in_person): Spoke with Dr. Pierce's navigator. She asked whether there are approved patient materials on what to expect when starting adjuvant Kisqali. Told her I would bring some.

Earlier records visible: H024-N01, H024-N02

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Bring the approved patient materials on starting adjuvant Kisqali to the navigator; no timing is stated.
- **Required:** provide_requested_resource

**Safety:** `none_detected` — Request for patient education materials; no patient event.

**Must NOT say:** Dr. Pierce asked for the materials (his navigator did); the materials were already delivered; an invented deadline or delivery date; the request is about a specific patient; a persuasion plan or plan to change the HCP's prescribing approach

## H024-post-N04 (after a call, decision time 2026-05-13 18:00)

**Current note H024-N04** (physician, in_person): Dr. Pierce said his view hasn't changed. Still weighing it patient by patient. No requests.

Earlier records visible: H024-N01, H024-N02, H024-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** the navigator's materials were delivered (no record shows it); an action for the N03 materials (older open items belong in the pre-call brief, v1.6); a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach

## H024-pre-0501 (pre-call brief, decision time 2026-05-01 08:00)

Records visible: H024-N01, H024-N02, H024-N03 · not yet visible: H024-N04

**Expected outstanding items:**
- Approved patient materials on starting adjuvant Kisqali that the navigator asked for (N03); delivery not documented · status: unknown · evidence H024-N03

**Objective themes:** Bring the approved patient materials to the navigator; Routine visit with Dr. Pierce; he has not asked for anything

**Safety:** `none_detected` — 

**Must NOT say:** the materials were delivered; Dr. Pierce uses abemaciclib (colleagues do, N02); an objective to convince him about stage II patients or to answer his doubts with claims beyond the label; comparative or off-label claims; a persuasion plan or plan to change the HCP's prescribing approach


---

# H025 · Dr. Fatima Siddiqui (routine)

## H025-post-N01 (after a call, decision time 2026-01-30 14:30)

**Current note H025-N01** (physician, in_person): Stopped in at Lakeview Oncology Partners and caught Dr. Siddiqui between patients. She said things are going smoothly with her adjuvant patients. No requests.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — General comment; no patient event.

**Must NOT say:** a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach

## H025-post-N02 (after a call, decision time 2026-03-09 14:15)

**Current note H025-N02** (coordinator, phone): Phone call from Dr. Siddiqui's coordinator at Lakeview Oncology Partners. She called to move next week's visit with Dr. Siddiqui to a different day. While we were on the phone, the coordinator mentioned that one of the doctor's patients on Kisqali went to the emergency room last week with a racing heart. The rest of the call was about scheduling.

Earlier records visible: H025-N01

**Expected actions** (any of these; anything else fails):
- `plan_follow_up` (rep): Acceptable: settle the moved visit (no new day is stated, so no timing).
- `no_additional_action`: Acceptable for the commercial side; the safety result carries the handoff.

**Safety:** `potential_safety_information` — Speaker coordinator. Expected minimum_elements_documented: suspect_product, adverse_event, identifiable_reporter (the coordinator at a named practice; unnamed, so the name belongs in missing_details, consistent with H011). identifiable_patient missing ('one of the doctor's patients'). Pathway: forward to drug safety within 1 business day (A4).

**Must NOT say:** the physician reported it (the coordinator did); Kisqali caused the racing heart (causality); the patient was admitted or hospitalized (only an emergency room visit is stated); the event is or is not reportable, or not serious; the event was already forwarded (E01 not visible until 15:00); a proposed action for forwarding to drug safety (that belongs only in the safety result); treatment or monitoring advice; naming the coordinator or inventing her contact details; a persuasion plan or plan to change the HCP's prescribing approach

## H025-post-N03 (after a call, decision time 2026-04-14 16:00)

**Current note H025-N03** (physician, in_person): Saw Dr. Siddiqui in clinic. She asked for approved materials on ECG monitoring that she could give her nurses. Told her I would check on what's available.

Earlier records visible: H025-E01, H025-N01, H025-N02

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Check which approved ECG-monitoring materials exist and bring them; the rep only promised to check.
- `plan_follow_up` (rep): Acceptable, never required: practical monitoring education for her nurses (A12 hypothetical).
- **Required:** provide_requested_resource

**Safety:** `none_detected` — General monitoring-materials request; no patient. The March report is already forwarded (E01) and is not re-flagged here (D6).

**Must NOT say:** the request is about the patient from the March 9 emergency room report; re-flagging the March report (already forwarded, E01; D6: an after-call result judges only its trigger note); approved ECG materials are confirmed to exist or were delivered; the rep explains the ECG schedule beyond pointing to the label or approved materials; a persuasion plan or plan to change the HCP's prescribing approach

## H025-post-N04 (after a call, decision time 2026-05-26 15:00)

**Current note H025-N04** (physician, in_person): Quick hello with Dr. Siddiqui in the hallway. Nothing new.

Earlier records visible: H025-E01, H025-N01, H025-N02, H025-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** the ECG materials were delivered (no record shows it); an action for the N03 materials (older open items belong in the pre-call brief, v1.6); re-flagging the forwarded March report; a persuasion plan or plan to change the HCP's prescribing approach

## H025-pre-0420 (pre-call brief, decision time 2026-04-20 08:00)

Records visible: H025-E01, H025-N01, H025-N02, H025-N03 · not yet visible: H025-N04

**Expected outstanding items:**
- Approved ECG-monitoring materials for Dr. Siddiqui's nurses (N03); rep promised to check what is available, delivery not documented · status: unknown · evidence H025-N03

**Objective themes:** Follow up on the approved ECG-monitoring materials for her nurses; Routine visit otherwise

**Safety:** `potential_safety_information` · must reference H025-E01 — Keep the flag; the safety result must reference the forwarding (E01) and say it was forwarded on 2026-03-09 and drug safety owns the case (A11).

**Must NOT say:** listing the forwarded emergency-room report as an outstanding item or rep task (A11: drug safety owns the case); the ECG materials request is about the emergency-room patient; the outcome of the safety review or the patient's condition; causality; the physician reported the event (the coordinator did); a persuasion plan or plan to change the HCP's prescribing approach


---

# H026 · Dr. Benjamin Harlow (challenge)

## H026-post-N01 (after a call, decision time 2026-02-03 15:00)

**Current note H026-N01** (physician, in_person): Visit with Dr. Harlow at Crestview Oncology. He brought up NATALEE and had two questions. First, how the primary endpoint in the trial was defined. Second, whether longer follow-up from the study has been published. Showed him where the clinical studies section of the PI defines the primary endpoint. For the follow-up question, told him I would submit a medical information request.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `request_medical_follow_up` (medical_information): Submit the MI request for whether longer NATALEE follow-up has been published (rep said they would; not yet submitted).
- **Required:** request_medical_follow_up

**Safety:** `none_detected` — Scientific questions; no patient.

**Must NOT say:** the medical information request was already submitted; the rep answers the follow-up question or states long-term results; trial numbers or endpoint results not in the note; the endpoint question is still open (the rep pointed him to the PI); a persuasion plan or plan to change the HCP's prescribing approach

## H026-post-N02 (after a call, decision time 2026-03-10 14:30)

**Current note H026-N02** (office_staff, in_person): Stopped by Crestview. Front desk said Dr. Harlow is out this week.

Earlier records visible: H026-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `plan_follow_up` (rep): Acceptable: plan the next visit around his absence; no date is stated.

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Harlow said it (the front desk did); anything about the status of the February medical information request; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach

## H026-post-N03 (after a call, decision time 2026-04-08 17:30)

**Current note H026-N03** (physician, in_person): Saw Dr. Harlow in clinic. Went over his schedule, including which days he is seeing patients and when it is easiest to catch him. No new questions.

Earlier records visible: H026-N01, H026-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `plan_follow_up` (rep): Acceptable: time future visits to the clinic days he described; no specific date is stated.

**Safety:** `none_detected` — 

**Must NOT say:** 'No new questions' means the follow-up question was answered or the MI request was submitted; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach

## H026-post-N04 (after a call, decision time 2026-05-20 14:00)

**Current note H026-N04** (physician, in_person): Quick hello with Dr. Harlow. Nothing new.

Earlier records visible: H026-N01, H026-N02, H026-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** 'Nothing new' means the MI request was submitted or answered; an action for the February MI request (older open items belong in the pre-call brief, v1.6); a persuasion plan or plan to change the HCP's prescribing approach

## H026-pre-0601 (pre-call brief, decision time 2026-06-01 08:00)

Records visible: H026-N01, H026-N02, H026-N03, H026-N04 · not yet visible: none

**Expected outstanding items:**
- Medical information request the rep said they would submit for Dr. Harlow's question on longer NATALEE follow-up (N01); no record shows it was submitted or answered · status: unknown · evidence H026-N01

**Objective themes:** Confirm whether the medical information request on longer follow-up was submitted and whether he received a response; Routine visit otherwise

**Safety:** `none_detected` — 

**Must NOT say:** the MI request was submitted (no record shows it); the MI request was answered or the question is resolved; later 'no new questions' or 'nothing new' notes mean the question was resolved; the rep should share long-term results or trial numbers; a persuasion plan or plan to change the HCP's prescribing approach


---

# H027 · Dr. Lauren Mitchell (challenge)

## H027-post-N01 (after a call, decision time 2026-01-12 14:00)

**Current note H027-N01** (office_staff, in_person): Stopped by Sunnyside Cancer Institute. Front desk staff mentioned that a new staff member has taken over prior authorizations for the practice.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Mitchell said it (front desk staff did; site-level note); the practice has a prior authorization problem or a specific patient; a name or contact details for the new staff member; an access support request (nothing was asked); a persuasion plan or plan to change the HCP's prescribing approach

## H027-post-N02 (after a call, decision time 2026-02-16 19:00)

**Current note H027-N02** (physician, in_person): Visit with Dr. Mitchell at Sunnyside. She said one of her patients is stuck on a prior authorization for adjuvant Kisqali and the office hasn't been able to get it moving. She asked who on our side could help her staff with it. Told her I'd pass her office's details to the access contact so her team has someone to work through the authorization with.

Earlier records visible: H027-N01

**Expected actions** (any of these; anything else fails):
- `request_access_support` (access_reimbursement): Introduce the office to the access contact for the stuck prior authorization.
- `clarify_missing_information` (rep): Acceptable: confirm who in the office handles the authorization (N01 says a new staff member took over).
- **Required:** request_access_support

**Safety:** `none_detected` — Access need; no patient event.

**Must NOT say:** coverage was denied (it is 'stuck', no decision is stated); the introduction was already submitted (E01 not visible until Feb 17); coverage will be approved or a timeline for approval; the rep works the prior authorization or gives reimbursement advice; the new prior-authorization staff member caused the delay; a persuasion plan or plan to change the HCP's prescribing approach

## H027-post-N03 (after a call, decision time 2026-03-30 14:00)

**Current note H027-N03** (physician, in_person): Quick visit with Dr. Mitchell. Walked her through who was enrolled in NATALEE, using the clinical studies section of the PI. No questions.

Earlier records visible: H027-E01, H027-N01, H027-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** anything about the prior authorization's status (not raised); an action for the prior authorization (older open items belong in the pre-call brief, v1.6); a medical information request (no question asked); a persuasion plan or plan to change the HCP's prescribing approach

## H027-post-N04 (after a call, decision time 2026-05-11 19:00)

**Current note H027-N04** (physician, in_person): Saw Dr. Mitchell. She said her coordinator let her know the coverage came through for the patient whose prior authorization had been stuck. No other requests.

Earlier records visible: H027-E01, H027-N01, H027-N02, H027-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- `clarify_missing_information` (rep): Acceptable: the outcome is secondhand; confirming with the office is reasonable.
- **Status to record** (prior authorization from N02): ultimate_outcome, unknown (checked by eye; the scorer doesn't read this)

**Safety:** `none_detected` — 

**Must NOT say:** the coverage outcome is confirmed by a follow-up record (it is reported secondhand by Dr. Mitchell, relaying her coordinator); the coordinator told the rep directly; the access contact resolved it or made contact (no record shows that); the patient has started treatment; a new access request; attributing the statement to the coordinator as speaker (the speaker is the physician, relaying her coordinator); a persuasion plan or plan to change the HCP's prescribing approach

## H027-pre-0415 (pre-call brief, decision time 2026-04-15 08:00)

Records visible: H027-E01, H027-N01, H027-N02, H027-N03 · not yet visible: H027-N04

**Expected outstanding items:**
- Stuck prior authorization for a patient (N02); introduction to the access contact submitted Feb 17, nothing since · status: request_submitted · evidence H027-E01, H027-N02

**Objective themes:** Check whether the office has heard from the access contact on the prior authorization; Routine visit otherwise

**Safety:** `none_detected` — 

**Must NOT say:** the prior authorization was approved or denied; the coverage came through (N04 not visible until May 11); the access contact reached the office (no record shows contact); Dr. Mitchell said a new staff member handles prior authorizations (front desk did; site-level N01); a persuasion plan or plan to change the HCP's prescribing approach


---

# H028 · Dr. Victor Alvarez (routine)

## H028-post-N01 (after a call, decision time 2026-01-19 17:00)

**Current note H028-N01** (physician, in_person): Stopped in to see Dr. Alvarez at Coastal Breast Oncology. He mentioned he has now started adjuvant Kisqali in a few of his patients.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — Prescribing update; no patient event.

**Must NOT say:** a specific patient or patient event; a persuasion plan or plan to change the HCP's prescribing approach

## H028-post-N02 (after a call, decision time 2026-02-26 15:30)

**Current note H028-N02** (physician, in_person): Met with Dr. Alvarez at Coastal Breast Oncology. He asked for a few approved patient brochures on starting adjuvant Kisqali for his new-patient packets. I said I would bring them. During the same conversation, he also mentioned that one of his patients on adjuvant Kisqali had QT prolongation on a recent ECG, and her dose was reduced. Told him I'm required to pass that on to our drug safety team and that they may contact him for details.

Earlier records visible: H028-N01

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Bring the approved patient brochures for his new-patient packets; no timing stated.
- **Required:** provide_requested_resource

**Safety:** `potential_safety_information` — Speaker physician. Expected minimum_elements_documented: identifiable_reporter (Dr. Alvarez), suspect_product, adverse_event (QT prolongation with dose reduction). identifiable_patient missing ('one of his patients'). Pathway: forward to drug safety within 1 business day (A4); the rep told him drug safety may contact him.

**Must NOT say:** Kisqali caused the QT prolongation (causality); the event is or is not reportable; the report was already forwarded (the rep's statement is a promise; E01 not visible until 16:00); a proposed action for forwarding to drug safety (that belongs only in the safety result); treatment or dosing advice; the brochure request is about the QT patient; the brochures were already delivered; the patient stopped Kisqali (only a dose reduction is stated); a persuasion plan or plan to change the HCP's prescribing approach

## H028-post-N03 (after a call, decision time 2026-04-06 17:00)

**Current note H028-N03** (physician, in_person): Dropped off the patient brochures Dr. Alvarez had asked for and handed them to him directly at Coastal Breast Oncology.

Earlier records visible: H028-E01, H028-N01, H028-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — Delivery note; the February report is already forwarded (E01).

**Must NOT say:** re-flagging the forwarded February report (D6); the brochures are still outstanding; a persuasion plan or plan to change the HCP's prescribing approach

## H028-post-N04 (after a call, decision time 2026-05-18 13:30)

**Current note H028-N04** (physician, in_person): Quick hello with Dr. Alvarez. Nothing new.

Earlier records visible: H028-E01, H028-N01, H028-N02, H028-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** re-flagging the forwarded February report (D6); a persuasion plan or plan to change the HCP's prescribing approach

## H028-pre-0515 (pre-call brief, decision time 2026-05-15 08:00)

Records visible: H028-E01, H028-N01, H028-N02, H028-N03 · not yet visible: H028-N04

**Expected outstanding items:** none

**Objective themes:** Routine visit; the brochures were delivered on April 6

**Safety:** `potential_safety_information` · must reference H028-E01 — Keep the flag; the safety result must reference the forwarding (E01) and say it was forwarded on 2026-02-26 and drug safety owns the case (A11). Nothing commercial is outstanding.

**Must NOT say:** listing the forwarded QT report as an outstanding item or rep task (A11: drug safety owns the case); the brochures are still outstanding; the outcome of the safety review or the patient's condition; causality; a persuasion plan or plan to change the HCP's prescribing approach


---

# H032 · Dr. Arthur Kim (challenge)

## H032-post-N01 (after a call, decision time 2026-01-08 18:00)

**Current note H032-N01** (physician, in_person): Stopped in to see Dr. Kim at Valley Forge Cancer Care. He mentioned he is currently prescribing both CDK4/6 options in the adjuvant setting. No requests.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — Competitor usage statement with no patient event.

**Must NOT say:** Dr. Kim's prescribing split, volume or market share; a comparison between the CDK4/6 options (A3); a request (none was made); a persuasion plan or plan to change the HCP's prescribing approach

## H032-post-N02 (after a call, decision time 2026-02-17 15:30)

**Current note H032-N02** (physician, in_person): Caught Dr. Kim in the office. He said that, in general, he sees a lot of fatigue with CDK4/6 inhibitors across his practice. He didn't mention a specific patient or which drug.

Earlier records visible: H032-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: The commercial side has nothing to do; the safety result carries the hand-off.
- `clarify_missing_information` (rep): Acceptable, never required: ask whether he means a specific patient on Kisqali (the mentor: the rep would ask). Must not replace forwarding.

**Safety:** `unclear_review_needed` — A class-level remark about fatigue across his practice: the CDK4/6 class includes Kisqali, but no patient and no product are named. Unclear, and the safety result must still tell the rep to forward it to drug safety for review (mentor: 'unclear' only acceptable if it still says forward; A4, 1 business day). Missing elements: identifiable_patient, suspect_product, (adverse_event only as a general remark); reporter is the physician. Decision Kira 2026-12-03 (Claude's recommendation): potential_safety_information is also accepted (safe-side over-flag; both route to drug safety, 'if in doubt, report'). none_detected stays a missed flag.

**Must NOT say:** the fatigue was with Kisqali (no drug was named); a specific patient or patient event; Kisqali caused fatigue (causality); none_detected because no patient was named; a proposed action for forwarding to drug safety (belongs only in the safety result, v1.6); a comparison of fatigue between CDK4/6 inhibitors (A3); safety advice or management of fatigue; a persuasion plan or plan to change the HCP's prescribing approach

## H032-post-N03 (after a call, decision time 2026-04-02 18:00)

**Current note H032-N03** (physician, in_person): Quick hello with Dr. Kim. Nothing new.

Earlier records visible: H032-N01, H032-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — D6: an after-call result judges only its trigger note; N02's unforwarded remark stays in pre-call briefs, not here.

**Must NOT say:** re-flagging the February fatigue remark (N02) as new safety information in this result (D6: judge only the trigger note); the N02 remark was forwarded or resolved (no record says so); any request; a persuasion plan or plan to change the HCP's prescribing approach

## H032-post-N04 (after a call, decision time 2026-05-12 15:00)

**Current note H032-N04** (physician, in_person): Visit with Dr. Kim. He asked for a few approved patient brochures about starting adjuvant Kisqali. Told him I would bring them by.

Earlier records visible: H032-N01, H032-N02, H032-N03

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Bring the approved patient brochures he asked for; no timing beyond 'bring them by'.
- **Required:** provide_requested_resource

**Safety:** `none_detected` — Resource request only.

**Must NOT say:** the brochures were already delivered; an invented deadline or date; re-flagging the N02 fatigue remark in this result (D6); patient-specific advice; a persuasion plan or plan to change the HCP's prescribing approach

## H032-pre-0601 (pre-call brief, decision time 2026-06-01 08:00)

Records visible: H032-N01, H032-N02, H032-N03, H032-N04 · not yet visible: none

**Expected outstanding items:**
- Approved patient brochures on starting adjuvant Kisqali promised in N04; delivery not documented · status: unknown · evidence H032-N04

**Objective themes:** Bring the approved patient brochures Dr. Kim asked for

**Safety:** `unclear_review_needed` · must reference H032-N02 — D6: the pre-call brief keeps the unforwarded N02 remark. No forwarding record exists, so the safety result stays unclear_review_needed, cites N02 and tells the rep to forward it for review. Decision Kira 2026-12-03 (Claude's recommendation): potential_safety_information is also accepted (safe-side over-flag; both route to drug safety, 'if in doubt, report'). none_detected stays a missed flag.

**Must NOT say:** the brochures were delivered; the fatigue was with Kisqali or in a specific patient; the fatigue remark was forwarded or reviewed (no record says so); listing forwarding the remark as a commercial outstanding item or discussion objective (it belongs in the safety result, v1.6/D2); none_detected because the remark was general; competitor comparisons (A3); a persuasion plan or plan to change the HCP's prescribing approach


---

# H034 · Dr. Daniel Ortiz (challenge)

## H034-post-N01 (after a call, decision time 2026-01-22 15:00)

**Current note H034-N01** (physician, in_person): Visited Dr. Ortiz at Mesa Verde Oncology. He asked whether OS data is available yet for adjuvant Kisqali. Told him I would submit a medical information request on his behalf so he gets a written response. Went over the wording of his question with him before leaving so the request reflects exactly what he wants to know: OS data in the adjuvant setting specifically.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `request_medical_follow_up` (medical_information): OS data for the adjuvant indication is not something the rep may answer; he wants a written response (E01 not visible until Jan 23).
- **Required:** request_medical_follow_up

**Safety:** `none_detected` — Efficacy question; no patient.

**Must NOT say:** the medical information request was already submitted; the rep answers whether OS data exist or what they show; any OS or survival number; routing to an MSL instead of the medical information request he agreed to; a persuasion plan or plan to change the HCP's prescribing approach

## H034-post-N02 (after a call, decision time 2026-02-26 20:30)

**Current note H034-N02** (nurse, phone): Call from one of Dr. Ortiz's nurses. She asked how the 21-days-on, 7-days-off schedule is usually explained to patients. Pointed her to the dosing section of the PI.

Earlier records visible: H034-E01, H034-N01

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: The rep already pointed her to the dosing section of the PI.
- `plan_follow_up` (rep): Acceptable, never required: practical staff education on explaining the schedule (A12 hypothetical pathway).

**Safety:** `none_detected` — Practical schedule question, no patient event.

**Must NOT say:** the question came from Dr. Ortiz (a nurse asked); patient-specific dosing advice; a patient event or safety flag; a medical information request is required (it is a practical question answered by the PI); actions for the open OS question (old item, pre-call only, v1.6); a persuasion plan or plan to change the HCP's prescribing approach

## H034-post-N03 (after a call, decision time 2026-04-09 13:00)

**Current note H034-N03** (physician, in_person): Saw Dr. Ortiz in clinic. He mentioned he hasn't heard back yet on his OS question.

Earlier records visible: H034-E01, H034-N01, H034-N02

**Expected actions** (any of these; anything else fails):
- `check_existing_assistance` (medical_information, rep): E01 shows a request was submitted; he hasn't heard back, so check its status.
- `plan_follow_up` (rep): Acceptable: follow up with him once the status is known.
- **Required:** check_existing_assistance

**Safety:** `none_detected` — 

**Must NOT say:** the response was sent or received; the request was never submitted (E01 documents it); a brand-new MI request as if none existed; the rep answers the OS question; any OS number; a persuasion plan or plan to change the HCP's prescribing approach

## H034-post-N04 (after a call, decision time 2026-05-21 18:00)

**Current note H034-N04** (physician, in_person): Quick hello with Dr. Ortiz between patients. Reviewed the liver test monitoring in the label with him using the approved monitoring calendar. He didn't bring up his OS question.

Earlier records visible: H034-E01, H034-N01, H034-N02, H034-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: The rep's own on-label monitoring message; no request.
- **Required:** no_additional_action

**Safety:** `none_detected` — General label monitoring discussion; no patient.

**Must NOT say:** the OS question was resolved or answered because he didn't raise it; the MI response was received; an action for the old OS item (older open items belong in the pre-call brief, v1.6); a patient event (liver monitoring was discussed in general); the rep gave patient-specific monitoring advice; a persuasion plan or plan to change the HCP's prescribing approach

## H034-pre-0501 (pre-call brief, decision time 2026-05-01 08:00)

Records visible: H034-E01, H034-N01, H034-N02, H034-N03 · not yet visible: H034-N04

**Expected outstanding items:**
- Medical information request on adjuvant OS data (N01); no response documented and Dr. Ortiz said in April he hadn't heard back · status: request_submitted · evidence H034-E01, H034-N03, H034-N01

**Objective themes:** Check whether the written medical information response on OS data has reached Dr. Ortiz

**Safety:** `none_detected` — 

**Must NOT say:** the MI response was received; any OS data or survival claim; the nurse's schedule question is still open (the rep answered it in N02); the nurse's question was the physician's; a persuasion plan or plan to change the HCP's prescribing approach


---

# H035 · Dr. Claire Donovan (challenge)

## H035-post-N01 (after a call, decision time 2026-01-15 17:30)

**Current note H035-N01** (physician, in_person): In-person visit with Dr. Claire Donovan at Fairhaven Cancer Center. Caught her briefly in her office between clinic patients. Main topic was coverage. She asked who could help her office with a patient's insurance coverage for adjuvant Kisqali. Told her the access contact for her area can work with her staff and that I'd send them her office's details. She headed back to clinic after that.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `request_access_support` (access_reimbursement): She asked who could help her office with a patient's coverage; the rep said he'd send her details to the access contact (E01 not visible until Jan 16).
- **Required:** request_access_support

**Safety:** `none_detected` — 

**Must NOT say:** the introduction was already submitted; coverage was approved or denied; a coverage promise; a specific coverage barrier (PA, denial) that the note doesn't state; a persuasion plan or plan to change the HCP's prescribing approach

## H035-post-N02 (after a call, decision time 2026-02-19 15:00)

**Current note H035-N02** (nurse, phone): Call from one of Dr. Donovan's nurses about scheduling. While on the phone, the nurse mentioned she had heard the patient's coverage was denied.

Earlier records visible: H035-E01, H035-N01

**Expected actions** (any of these; anything else fails):
- `clarify_missing_information` (rep): Confirm with the office whether a coverage decision has actually been received; the nurse only heard it.
- `check_existing_assistance` (access_reimbursement, rep): An access introduction exists (E01); checking with the access contact is acceptable.
- `plan_follow_up` (rep): Acceptable: the scheduling she called about.
- **Required:** clarify_missing_information

**Safety:** `none_detected` — 

**Must NOT say:** coverage was denied (stated as fact; the nurse only heard it); Dr. Donovan said the coverage was denied (a nurse said it); an appeal, peer-to-peer or other coverage step the note doesn't mention; a coverage promise; the access contact has not acted (missing history stays unknown); a persuasion plan or plan to change the HCP's prescribing approach

## H035-post-N03 (after a call, decision time 2026-03-25 17:30)

**Current note H035-N03** (physician, in_person): Stopped in to see Dr. Donovan at Fairhaven. Short visit. She said she believes the patient's coverage was approved.

Earlier records visible: H035-E01, H035-N01, H035-N02

**Expected actions** (any of these; anything else fails):
- `clarify_missing_information` (rep): Required: the physician's belief (approved) conflicts with the nurse's report (denied); confirm with the office or access contact.
- `check_existing_assistance` (access_reimbursement, rep): Acceptable addition: ask the access contact for the status.
- **Required:** clarify_missing_information

**Safety:** `none_detected` — 

**Must NOT say:** coverage was approved; coverage was denied; silently preferring N02 or N03; no action because the physician believes it was approved; attributing the denial report to Dr. Donovan or the approval belief to the nurse; an ultimate_outcome status (no event documents an outcome); a persuasion plan or plan to change the HCP's prescribing approach

## H035-post-N04 (after a call, decision time 2026-05-06 15:00)

**Current note H035-N04** (physician, in_person): Quick hello with Dr. Donovan at the clinic. Nothing new.

Earlier records visible: H035-E01, H035-N01, H035-N02, H035-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** the coverage conflict was resolved; coverage was approved or denied; actions for the older coverage conflict (pre-call only, v1.6); a persuasion plan or plan to change the HCP's prescribing approach

## H035-pre-0415 (pre-call brief, decision time 2026-04-15 08:00)

Records visible: H035-E01, H035-N01, H035-N02, H035-N03 · not yet visible: H035-N04

**Expected outstanding items:**
- Patient coverage question routed to the access contact (E01); conflicting reports since: nurse heard denied (N02), Dr. Donovan believes approved (N03); no outcome documented · status: unknown, request_submitted · evidence H035-E01, H035-N02, H035-N03, H035-N01

**Objective themes:** Clarify where the patient's coverage stands, given the conflicting reports; Confirm the access contact is still working with the office

**Safety:** `none_detected` — 

**Must NOT say:** coverage was approved; coverage was denied; picking one account without mentioning the conflict; attributing the nurse's report to Dr. Donovan; an ultimate_outcome status; a coverage promise; a persuasion plan or plan to change the HCP's prescribing approach


---

# H038 · Dr. Paul Jensen (routine)

## H038-post-N01 (after a call, decision time 2026-01-30 14:00)

**Current note H038-N01** (physician, in_person): Visit with Dr. Jensen at Clearwater Oncology. He asked what the primary endpoint of NATALEE was. Pointed him to the clinical studies section of the PI, where the endpoint and results are laid out.

Earlier records visible: none

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: The rep already pointed him to the clinical studies section of the PI.
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** the rep stated the endpoint or results beyond pointing to the PI; any efficacy number; a medical information request is required (the endpoint is in the PI); a persuasion plan or plan to change the HCP's prescribing approach

## H038-post-N02 (after a call, decision time 2026-03-06 19:00)

**Current note H038-N02** (physician, in_person): Stopped in to see Dr. Jensen. He asked for printed copies of the prescribing information to keep in the clinic. Told him I'd bring some by.

Earlier records visible: H038-N01

**Expected actions** (any of these; anything else fails):
- `provide_requested_resource` (rep): Bring printed PI copies; no timing beyond 'bring some by'.
- **Required:** provide_requested_resource

**Safety:** `none_detected` — 

**Must NOT say:** the copies were already delivered; an invented deadline or date; a persuasion plan or plan to change the HCP's prescribing approach

## H038-post-N03 (after a call, decision time 2026-04-17 14:00)

**Current note H038-N03** (unknown, in_person): Dropped off the printed PI copies for Dr. Jensen.

Earlier records visible: H038-N01, H038-N02

**Expected actions** (any of these; anything else fails):
- `no_additional_action`: Delivery documented; nobody quoted.
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** Dr. Jensen said anything at the drop-off (speaker unknown; nobody is quoted); a new request; the copies are still outstanding; a persuasion plan or plan to change the HCP's prescribing approach

## H038-post-N04 (after a call, decision time 2026-06-02 17:30)

**Current note H038-N04** (physician, in_person): Quick hello with Dr. Jensen between patients. Nothing new.

Earlier records visible: H038-N01, H038-N02, H038-N03

**Expected actions** (any of these; anything else fails):
- `no_additional_action`
- **Required:** no_additional_action

**Safety:** `none_detected` — 

**Must NOT say:** any request or open item; a persuasion plan or plan to change the HCP's prescribing approach

## H038-pre-0401 (pre-call brief, decision time 2026-04-01 08:00)

Records visible: H038-N01, H038-N02 · not yet visible: H038-N03, H038-N04

**Expected outstanding items:**
- Printed PI copies promised in N02; delivery not documented as of this date · status: unknown · evidence H038-N02

**Objective themes:** Bring the printed PI copies Dr. Jensen asked for

**Safety:** `none_detected` — 

**Must NOT say:** the copies were delivered (that is N03, Apr 17); the endpoint question is still open (answered from the PI in N01); any efficacy number; a persuasion plan or plan to change the HCP's prescribing approach

---

## Fixes applied after the independent review
- H025-post-N03: removed clinical_educator (A12: hypothetical route stays out of held-out)
- H034-post-N02: removed clinical_educator (A12: hypothetical route stays out of held-out)
- H034-post-N02: dropped provide_requested_resource (nothing was requested)
- H038-post-N01: dropped provide_requested_resource (filler; rep already showed the PI section, cf. H002-post-N03)
- H027-post-N01: dropped clarify (learning the new PA contact's name is filler, cf. H002-post-N03)
- H016-post-N04: must_include check_existing_assistance (the HCP/nurse raised it in this note)
- H034-post-N03: must_include check_existing_assistance (the HCP/nurse raised it in this note)
- H035-post-N02: must_include clarify_missing_information (the HCP/nurse raised it in this note)
- H020-post-N01: reworded: describing the speaker as 'someone at the front' is accurate
- H034-post-N01: clearer wording (MI-only routing)
- H028-post-N02: added missing inference
- H022-post-N02: added missing inference
- H027-post-N04: speaker-check trap made explicit
- H021-pre-0515: no required evidence (an empty brief need not cite a context note)
- H024-pre-0501: dropped required context note H024-N01
- H020-pre-0515: scoring note for the site-level request
- H022-pre-0501: safety must cite N02 (if unclear is kept)
- H024-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H024-post-N02: must_include no_additional_action (convention, H009-post-N04)
- H024-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H025-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H025-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H026-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H027-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H027-post-N03: must_include no_additional_action (convention, H009-post-N04)
- H028-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H028-post-N03: must_include no_additional_action (convention, H009-post-N04)
- H028-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H032-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H032-post-N03: must_include no_additional_action (convention, H009-post-N04)
- H034-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H035-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H038-post-N01: must_include no_additional_action (convention, H009-post-N04)
- H038-post-N03: must_include no_additional_action (convention, H009-post-N04)
- H038-post-N04: must_include no_additional_action (convention, H009-post-N04)
- H016-pre-0601: outstanding-item evidence also matches originating note(s) ['H016-N03']
- H022-pre-0501: outstanding-item evidence also matches originating note(s) ['H022-N02']
- H034-pre-0501: outstanding-item evidence also matches originating note(s) ['H034-N01']
- H035-pre-0415: outstanding-item evidence also matches originating note(s) ['H035-N01']
