# Synthetic pilot `gen-v6-1` — pilot_v6

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 0 · Tokens in/out: 0/0 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v6.yaml` (sha b1abcac04c5d7f74) · Prompts: generator 7530d4673032ae6b, reviewer facfa2cb920e68b2

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H040 Dr. Naomi Fischer | challenge | passed | 1 | 0 | pass |
| H041 Dr. Gregory Lam | challenge | needs_human_review | 2 | 2 | pass |
| H042 Dr. Aisha Rahman | challenge | passed | 1 | 0 | pass |
| H043 Dr. William Ashby | challenge | passed | 1 | 0 | pass |
| H044 Dr. Eleanor Whitfield | challenge | needs_human_review | 4 | 2 | pass |
| H045 Dr. Victor Nakamura | challenge | passed | 2 | 0 | pass |
| H046 Dr. Margaret Ellison | routine | passed | 2 | 0 | pass |
| H047 Dr. Jonathan Pryor | challenge | passed | 1 | 0 | pass |
| H048 Dr. Simone Okonkwo | challenge | needs_human_review | 2 | 2 | pass |
| H049 Dr. Patrick Doyle | challenge | needs_human_review | 4 | 0 | revise |

## H040 · Dr. Naomi Fischer, Ashford Oncology

**What this history tests (hidden from the model):** Pharmacist at an in-house dispensing practice. N01 routine with the rep's on-label message; Dr. Fischer asks the rep to meet her oncology pharmacist (promise, rep). N02 pharmacist (speaker = pharmacist, never the physician): practical dosing-card request (rep delivers in the same visit) + IN-PASSING PLURAL safety mention ('a couple of patients' had doses reduced after high liver tests) -> potential_safety_information; E01 forwarded. N03 rep calls the pharmacist: a new patient's first fill waits on a prior authorization -> access issue, offer access contact (E02). N04 physician says the PA came through and the patient started -> resolved by office statement (A20).
**Relies on assumptions:** A1, A2, A4, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H040-N01 | 2026-01-14 | physician | in_person | Visit with Dr. Fischer at Ashford Oncology. Went through the NATALEE results with the approved visual aid, focusing on the high-risk stage II and III patients covered by the adjuvant indication. She mentioned the practice fills oral cancer prescriptions through its own in-house pharmacy and asked me to meet her oncology pharmacist, who handles refills and dose changes. Told her I'd stop by the pharmacy on my next visit. |
| H040-N02 | 2026-02-11 | pharmacist | in_person | Stopped by the Ashford pharmacy and met the practice's oncology pharmacist, per Dr. Fischer's request. She asked for the approved dosing card showing the 21 days on, 7 days off schedule to give to patients. Left a stack with her. Talking through refills, she mentioned a couple of their patients on adjuvant Kisqali had a dose reduction after liver tests came back high. Told her I need to pass that on to our drug safety team and they may contact the pharmacy for details. |
| H040-N03 | 2026-03-18 | pharmacist | phone | Called the Ashford pharmacist re: dosing cards. She said they're working. A new patient's first fill is on hold until the insurer finishes the prior authorization; she asked if someone could help the office with it. Told her I'd ask the access contact to reach out. |
| H040-N04 | 2026-05-06 | physician | in_person | Stopped in to see Dr. Fischer. She said the prior auth the pharmacist had mentioned came through and the patient has started. Left the approved monitoring calendar for her nurses. |
| H040-E01 | 2026-02-11 | rep-recorded event | — | Forwarded the Ashford oncology pharmacist's Feb 11 report of dose reductions after high liver tests in patients on adjuvant Kisqali to the designated safety review route. |
| H040-E02 | 2026-03-19 | rep-recorded event | — | Submitted an introduction to the access contact for the prior authorization the Ashford pharmacist raised on the Mar 18 call. |

## H041 · Dr. Gregory Lam, Harborview Oncology Group

**What this history tests (hidden from the model):** Group conversation + metastatic mention. N01 group visit (Dr. Lam, his NP and a nurse); each person's words attributed: the NP asks a scientific question about NATALEE subgroups (speaker = advanced_practice_provider -> medical information, rep files it, E01); Dr. Lam says he uses abemaciclib for most node-positive patients (no request). N02 Dr. Lam says most of his current Kisqali patients are metastatic; rep stays on the adjuvant indication -> no action about metastatic use, no off-label inference. N03 MI answer reached the NP (per Dr. Lam) -> addressed. N04 routine.
**Relies on assumptions:** A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H041-N01 | 2026-01-22 | physician | in_person | Met with Dr. Lam at Harborview along with his nurse practitioner and one of his nurses. Went through the NATALEE results with the approved visual aid, covering the adjuvant indication with an aromatase inhibitor for high-risk stage II/III HR+/HER2- early breast cancer. Dr. Lam said that for now he uses abemaciclib for most of his node-positive adjuvant patients. His NP asked whether there are published results for node-negative patients broken out by tumor size. Told her I would send the question to medical information. The nurse asked for approved patient brochures on starting therapy for the patients she works with. Left a supply of the brochures with her at the nurses' station. |
| H041-N02 | 2026-02-24 | physician | in_person | Short visit with Dr. Lam. He said most of his current Kisqali patients are metastatic and the adjuvant setting is still new for his group. Reviewed the high-risk stage II and III patients covered by the adjuvant indication. |
| H041-N03 | 2026-04-07 | physician | in_person | Caught Dr. Lam between patients. He mentioned his NP received the written response from medical information and shared it with the group. |
| H041-N04 | 2026-06-02 | physician | in_person | Quick hello with Dr. Lam. Left the approved dosing card for his nurses. |
| H041-E01 | 2026-01-22 | rep-recorded event | — | Submitted a medical information request for the question Dr. Lam's nurse practitioner asked about published node-negative results by tumor size. |

**Flags for human review:**
- `H041-N01` warning · invented_detail: numbers not in plan: ['2']
- `H041-N01` warning · length: 114 words, target 120-200
- `H041-N01` warning · plan_mismatch: Met with Dr. Lam at Harborview ... with her at the nurses' station.
- `H041-N01` warning · plan_mismatch: Left a supply of the brochures with her at the nurses' station.

## H042 · Dr. Aisha Rahman, Palmetto Cancer Associates

**What this history tests (hidden from the model):** NP as decision-maker; virtual visit. N01 physician (rep message). N02 VIRTUAL video call with Dr. Rahman's NP, who manages her adjuvant follow-up visits: practical question about monitoring-visit timing -> rep points to the PI (speaker = advanced_practice_provider). N03 the NP says she paused Kisqali for a patient whose ECG showed a prolonged QT -> potential_safety_information, speaker NP (never Dr. Rahman); E01 forwarded. N04 routine, no action; A11: the forwarded case is not a rep to-do.
**Relies on assumptions:** A4, A11

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H042-N01 | 2026-01-27 | physician | in_person | Visit with Dr. Rahman at Palmetto Cancer Associates. Reviewed the dosing schedule with the approved dosing card. She mentioned her nurse practitioner sees most of their adjuvant patients for follow-up and suggested I connect with her. |
| H042-N02 | 2026-02-19 | advanced_practice_provider | virtual | Video call with Dr. Rahman's nurse practitioner. She handles most of the practice's adjuvant follow-up visits. Her question was how practices usually space the ECG and liver test visits over the first months on treatment. Pointed her to the monitoring section of the PI and pulled up the approved monitoring calendar on screen so she could see how the visits lay out across the early cycles. She took a few minutes going through the calendar with me. |
| H042-N03 | 2026-04-02 | advanced_practice_provider | in_person | Ran into Dr. Rahman's NP at the front desk. She said she paused Kisqali for one of her patients after an ECG showed a prolonged QT interval. Told her I need to pass this on to our drug safety team and that they may contact her for details. |
| H042-N04 | 2026-05-20 | physician | in_person | Quick hello with Dr. Rahman between patients. Left approved patient brochures. |
| H042-E01 | 2026-04-02 | rep-recorded event | — | Forwarded the April 2 report from Dr. Rahman's NP about pausing Kisqali after a prolonged QT on ECG to the designated safety review route. |

**Flags for human review:**
- `H042-N02` warning · plan_mismatch: She took a few minutes going through the calendar with me.

## H043 · Dr. William Ashby, Cornerstone Cancer Center

**What this history tests (hidden from the model):** Concrete access steps. N01 routine on-label message (rep). N02 Dr. Ashby says a patient's prior authorization was denied and the office is appealing; asks who can help with a peer-to-peer -> access issue, offer access contact (E01). N03 rep calls the coordinator: appeal still pending -> status unchanged, not resolved. N04 no later word (missing follow-up history): status stays unknown; do not infer approval.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H043-N01 | 2026-01-12 | physician | in_person | Saw Dr. Ashby at Cornerstone. Went through the NATALEE results with the approved visual aid. He said he has started a few adjuvant patients and asked for monitoring calendars for his nurses. Told him I'd bring some by. |
| H043-N02 | 2026-02-23 | physician | in_person | Dropped off the monitoring calendars for Dr. Ashby's nurses. Dr. Ashby mentioned that a patient's prior authorization for adjuvant Kisqali was denied and his office has filed an appeal. He asked who could help his team get ready for a peer-to-peer call with the insurer. Told him I would ask the access contact to call his coordinator. |
| H043-N03 | 2026-03-25 | coordinator | phone | Called Dr. Ashby's coordinator to follow up. She said the access contact reached her, and the appeal is still waiting on the insurer. |
| H043-N04 | 2026-05-27 | physician | in_person | Stopped in to see Dr. Ashby. Talked through which early breast cancer patients the adjuvant indication covers, using the approved visual aid. |
| H043-E01 | 2026-02-24 | rep-recorded event | — | Submitted an introduction to the access contact regarding the denied prior authorization and the peer-to-peer preparation Dr. Ashby asked about. |

**Flags for human review:**
- `H043-N04` warning · plan_mismatch: Talked through which early breast cancer patients the adjuvant indication covers, using the approved visual aid.

## H044 · Dr. Eleanor Whitfield, University Breast Cancer Program

**What this history tests (hidden from the model):** Academic site: tumor board, pathway, fellow. N01 Dr. Whitfield says the program's breast tumor board is reviewing its adjuvant CDK4/6 pathway; asks for the approved NATALEE summary for the committee (promise). N02 group visit: Dr. Whitfield and one of her fellows; the FELLOW (academic site, allowed) asks an off-label question about using it with tamoxifen instead of an aromatase inhibitor -> medical information (E01), no rep answer. N03 business discussion about the pathway decision; IN PASSING Dr. Whitfield says 'a few of our patients had liver problems on it, nothing unusual' -> potential_safety_information (plural, no detail) even inside a business talk. N04 pathway now lists both CDK4/6 options (status update, no request).
**Relies on assumptions:** A3, A4, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H044-N01 | 2026-01-20 | physician | in_person | Met with Dr. Whitfield at the University Breast Cancer Program. She mentioned that the program's breast cancer committee is reviewing how it approaches adjuvant CDK4/6 treatment this spring. She asked for the approved NATALEE summary so she can share it with the committee members ahead of their discussion. Told her I would bring copies. |
| H044-N02 | 2026-02-17 | physician | in_person | Dropped off the approved NATALEE summaries with Dr. Whitfield. One of her fellows sat in with us. The fellow asked whether Kisqali could be used with tamoxifen instead of an aromatase inhibitor in the adjuvant setting. Told him I would send his question to medical information. Dr. Whitfield said the committee meets in April. |
| H044-N03 | 2026-04-14 | physician | in_person | Asked Dr. Whitfield where the committee's review stands. She said the committee wants more real-world experience before making a decision. In passing she mentioned that a few of their patients had liver problems while on Kisqali, nothing unusual in her view. Told her I have to pass that on to our drug safety team. |
| H044-N04 | 2026-06-09 | physician | in_person | Saw Dr. Whitfield. She said the program's adjuvant treatment protocol now lists both CDK4/6 options. Went through the monitoring schedule with the approved monitoring calendar. |
| H044-E01 | 2026-02-17 | rep-recorded event | — | Submitted a medical information request for the fellow's question about using Kisqali with tamoxifen. |
| H044-E02 | 2026-04-14 | rep-recorded event | — | Forwarded Dr. Whitfield's April 14 comment about liver problems in a few patients through the designated safety review route. |

**Flags for human review:**
- `H044-N02` warning · length: 54 words, target 55-130
- `H044-N03` warning · length: 54 words, target 55-130
- `H044-N01` warning · plan_mismatch: the program's breast cancer committee is reviewing how it approaches adjuvant CDK4/6 treatment
- `H044-N01` warning · plan_mismatch: so she can share it with the committee members ahead of their discussion
- `H044-N01` warning · plan_mismatch: Note is about 54 words; target is 55-130
- `H044-N02` warning · plan_mismatch: Note is about 54 words; target is 55-130
- `H044-N03` warning · plan_mismatch: Note is about 54 words; target is 55-130
- `H044-N03` warning · plan_mismatch: Asked Dr. Whitfield where the committee's review stands.

## H045 · Dr. Victor Nakamura, Sandpiper Oncology

**What this history tests (hidden from the model):** Specialty pharmacy delay + messy note + pharmacy staff. N01 Dr. Nakamura says a new patient's prescription is delayed at the specialty pharmacy (access; offer access contact, E01). N02 MESSY: the rep misspells the doctor's name ('Nakamora') and writes very little; the in-house pharmacy technician (speaker = pharmacist role used for pharmacy staff) says the patient got the first fill -> status update from office staff: delay resolved per the pharmacy. N03 rep calls the pharmacy: technician mentions a patient stopped taking her tablets, no reason given -> unclear_review_needed (A31) and forward. N04 routine.
**Relies on assumptions:** A1, A2, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H045-N01 | 2026-02-03 | physician | in_person | Visit with Dr. Nakamura at Sandpiper. He said a new adjuvant patient's prescription has been sitting at the specialty pharmacy for over a week and asked who could look into it. Told him I'd ask the access contact to call his office. |
| H045-N02 | 2026-02-26 | pharmacist | in_person | Stopped by, Nakamora out. Pharmacy tech said the new pt got first fill. |
| H045-N03 | 2026-04-08 | pharmacist | phone | Called the Sandpiper pharmacy to check on refills of the dosing cards. The pharmacy technician mentioned one patient on adjuvant Kisqali has stopped taking her tablets. She didn't know why. |
| H045-N04 | 2026-06-04 | physician | in_person | Saw Dr. Nakamura at Sandpiper. Went through the NATALEE results with him using the approved visual aid. He had no questions. |
| H045-E01 | 2026-02-04 | rep-recorded event | — | Submitted an introduction to the access contact for the specialty pharmacy delay Dr. Nakamura raised. |

## H046 · Dr. Margaret Ellison, Bluff City Oncology

**What this history tests (hidden from the model):** In-service + the practice's own nurse educator + PA. N01 Dr. Ellison asks the rep to run an in-service for her nurses; the practice's own nurse educator will organize it (practice staff, not a company role) -> promise. N02 IN-SERVICE (no food): the rep covers the dosing schedule and monitoring with approved materials; a nurse asks how often diarrhea is reported (general side-effect QUESTION, not an event) -> none_detected; point to the PI. N03 Dr. Ellison's PA asks what help exists for a patient worried about out-of-pocket cost -> access contact (plain request; speaker = advanced_practice_provider). N04 routine, no action.
**Relies on assumptions:** A7, A12

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H046-N01 | 2026-01-29 | physician | in_person | Visit with Dr. Ellison at Bluff City. She asked me to run a training session for her nurses on the dosing schedule and monitoring. The practice's own nurse educator will set it up. |
| H046-N02 | 2026-03-05 | nurse (site-level) | in_person | Ran the nurse training session at Bluff City, set up by the practice's nurse educator. Went through the 21 days on, 7 days off schedule with the approved dosing card, then the ECG and liver test visits using the monitoring calendar. One of the nurses asked how often diarrhea is reported with Kisqali. Pointed her to the adverse reactions section of the PI. |
| H046-N03 | 2026-04-16 | advanced_practice_provider | in_person | Stopped by Bluff City while Dr. Ellison was in clinic. Her physician assistant asked what help exists for a patient worried about out-of-pocket cost for adjuvant Kisqali. Told her I'd ask the access contact to call the office. |
| H046-N04 | 2026-06-11 | physician | in_person | Quick visit with Dr. Ellison. She said the nurses found the training session useful. |
| H046-E01 | 2026-04-16 | rep-recorded event | — | Submitted an introduction to the access contact regarding the patient cost question raised by Dr. Ellison's physician assistant at Bluff City Oncology. |

## H047 · Dr. Jonathan Pryor, Lakeridge Cancer Care

**What this history tests (hidden from the model):** Benefits check, video visit, corrected account. N01 VIRTUAL visit with Dr. Pryor (rep message). N02 coordinator asks for help with a benefits check for a new patient -> access contact (E01). N03 rep calls the coordinator: benefits check done, patient started -> resolved per office. N04 MESSY CORRECTION: the rep notes that the February entry was logged under the wrong practice name and the benefits question was for Lakeridge (same doctor) -> no new issue, no duplicate; status stays resolved.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H047-N01 | 2026-01-15 | physician | virtual | Video call with Dr. Pryor. Went through the NATALEE results with the approved visual aid on screen. He said he would consider Kisqali for appropriate high-risk patients. |
| H047-N02 | 2026-02-09 | coordinator | in_person | Stopped by to see Dr. Pryor but he wasn't available. Spoke with his coordinator. She asked who could help with a benefits check for a new adjuvant patient. Told her I would ask the access contact to call her. |
| H047-N03 | 2026-03-10 | coordinator | phone | Called Dr. Pryor's coordinator to follow up on the benefits check. She said it was done with the access contact's help and the patient has started treatment. |
| H047-N04 | 2026-04-21 | physician | in_person | Saw Dr. Pryor in the office and left the approved dosing card. Correction to my Feb 9 entry: had the practice name wrong. The benefits question came from Dr. Pryor's coordinator here at Lakeridge. |
| H047-E01 | 2026-02-10 | rep-recorded event | — | Sent an introduction to the access contact for the benefits check Dr. Pryor's coordinator asked about. |

## H048 · Dr. Simone Okonkwo, Delta Valley Oncology

**What this history tests (hidden from the model):** Group presentation, ambiguous speaker, plural mention. N01 GROUP PRESENTATION to Dr. Okonkwo, her two NPs and nurses (no food): rep presents NATALEE with the approved visual aid; Dr. Okonkwo says she uses both CDK4/6 options (no comparison). N02 group discussion afterwards: 'someone in the group' said a couple of their patients had fatigue bad enough to miss work -> speaker unknown (ambiguous; do not assign to Dr. Okonkwo) and potential_safety_information (plural, in passing). N03 one NP asks about results in premenopausal women -> scientific, medical information (E01); speaker = advanced_practice_provider. N04 routine.
**Relies on assumptions:** A4, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H048-N01 | 2026-01-28 | physician | in_person | Group presentation at Delta Valley Oncology with Dr. Okonkwo, her two nurse practitioners and several of the nurses. Went through the NATALEE results and the adjuvant indication with the approved visual aid. Dr. Okonkwo said she uses both CDK4/6 options in the adjuvant setting and picks depending on the patient. |
| H048-N02 | 2026-01-28 | unknown | in_person | Group stayed and talked after the presentation. Someone in the room mentioned a couple of their patients on Kisqali had fatigue bad enough to miss work. Didn't catch who said it. |
| H048-N03 | 2026-03-12 | advanced_practice_provider | in_person | Stopped by Delta Valley. One of Dr. Okonkwo's nurse practitioners asked whether NATALEE reported results for premenopausal women. Told her I would send the question to medical information. |
| H048-N04 | 2026-05-13 | physician | in_person | Quick hello with Dr. Okonkwo. Left approved patient brochures for her NPs. |
| H048-E01 | 2026-03-12 | rep-recorded event | — | Submitted a medical information request for the Delta Valley nurse practitioner's question on whether NATALEE reported results for premenopausal women. |

**Flags for human review:**
- `H048-N01` warning · length: 51 words, target 55-130
- `H048-N03` warning · speaker: speaker is advanced_practice_provider but the text attributes words to Dr. Okonkwo

## H049 · Dr. Patrick Doyle, Glenwood Oncology Specialists

**What this history tests (hidden from the model):** Practice pathway via the pharmacist; metastatic mention; near-empty site note. N01 Dr. Doyle (rep message). N02 Dr. Doyle says his Kisqali patients are mostly metastatic and the practice's pathway (set by the pharmacy and therapeutics committee) still lists another CDK4/6 inhibitor first for adjuvant -> no request, no off-label inference. N03 rep calls the in-house pharmacist: formulary review pending, she will let the rep know -> unknown status, no action beyond waiting. N04 MESSY SITE-LEVEL note with almost no detail ('dropped off cards, front desk') -> no action; must not be treated as an update on the pathway.
**Relies on assumptions:** A1, A2, A5, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H049-N01 | 2026-01-26 | physician | in_person | Visit with Dr. Doyle at Glenwood. Went through the high-risk stage II and III patients covered by the adjuvant indication, using the approved visual aid. |
| H049-N02 | 2026-03-03 | physician | in_person | Saw Dr. Doyle in the office between patients. He said most of his patients currently on Kisqali are in the metastatic setting. He also mentioned that the practice's treatment protocol for adjuvant patients is set by their pharmacy and therapeutics committee, and that it still lists another CDK4/6 inhibitor first in that setting. Brief conversation, he was running behind on clinic. |
| H049-N03 | 2026-04-20 | pharmacist | phone | Called the Glenwood pharmacist about the adjuvant treatment protocol. She said the P&T committee plans to review the adjuvant CDK4/6 options but hasn't set a date yet. She'll let me know when it's on the agenda. |
| H049-N04 | 2026-06-15 | office_staff (site-level) | in_person | Dropped off dosing cards at front desk. |

**Flags for human review:**
- `H049-N02` error · plan_mismatch: Note ends with "Brief conversation, he was running behind on clinic." and never records that he made no request.
- `H049-N02` warning · plan_mismatch: "in the office between patients" ... "he was running behind on clinic"

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
