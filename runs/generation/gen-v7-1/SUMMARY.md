# Synthetic pilot `gen-v7-1` — pilot_v7

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 31 · Tokens in/out: 145502/20244 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v7.yaml` (sha bc3074eebbccb61d) · Prompts: generator 7530d4673032ae6b, reviewer facfa2cb920e68b2

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H050 Dr. Rachel Moreno | routine | passed | 1 | 0 | pass |
| H051 Dr. Thomas Adeyemi | routine | needs_human_review | 1 | 3 | pass |
| H052 Dr. Ingrid Solberg | challenge | needs_human_review | 1 | 2 | pass |
| H053 Dr. Kenneth Albright | challenge | passed | 1 | 0 | pass |
| H054 Dr. Priscilla Vance | challenge | needs_human_review | 2 | 1 | pass |
| H055 Dr. Marcus Oyelaran | challenge | needs_human_review | 1 | 2 | pass |
| H056 Dr. Lillian Hargrove | challenge | needs_human_review | 1 | 3 | pass |
| H057 Dr. Robert Chu | challenge | needs_human_review | 1 | 2 | pass |
| H058 Dr. Angela Whitcombe | challenge | needs_human_review | 1 | 5 | pass |
| H059 Dr. Steven Marchetti | routine | needs_human_review | 2 | 1 | pass |
| H060 Dr. Yvonne Delacroix | challenge | needs_human_review | 1 | 1 | pass |
| H061 Dr. Harold Fenwick | routine | needs_human_review | 1 | 1 | pass |
| H062 Dr. Gabriel Ostrander | challenge | needs_human_review | 1 | 2 | pass |
| H063 Dr. Celeste Banerjee | routine | skipped_budget | 1 | 3 | — |
| H064 Dr. Miriam Kessler | challenge | skipped_budget | 1 | 1 | — |
| H065 Dr. Desmond Achterberg | routine | skipped_budget | 1 | 1 | — |
| H066 Dr. Tamara Ellingsworth | challenge | skipped_budget | 1 | 1 | — |
| H067 Dr. Rafael Quintero | routine | skipped_budget | 1 | 1 | — |
| H068 Dr. Beatrice Lumley | challenge | skipped_budget | 1 | 1 | — |
| H069 Dr. Augustus Penrose | challenge | skipped_budget | 1 | 1 | — |
| H070 Dr. Nadia Fairbanks | challenge | skipped_budget | 1 | 1 | — |
| H071 Dr. Lorenzo Baptiste | routine | skipped_budget | 1 | 1 | — |
| H072 Dr. Helena Torvik | routine | skipped_budget | 1 | 1 | — |
| H073 Dr. Everett Mosley | routine | skipped_budget | 1 | 1 | — |

## H050 · Dr. Rachel Moreno, Pinecrest Oncology

**What this history tests (hidden from the model):** Prior authorization delay resolved per the office. N02 coordinator (speaker = coordinator): a new patient's first fill waits on the insurer's prior authorization -> access issue, offer access contact (E01). N03 two days later, coordinator: the insurer asked for the pathology report, office sending it (still open). N04 rep's office-level check-in: the authorization came through and the patient has the first fill -> resolved as reported by the office (A20), never credited to the access contact. N05 GROUP visit (physician and nurse), each attributed.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H050-N01 | 2026-01-13 | physician | in_person | Saw Dr. Moreno at Pinecrest. Went through the approved NATALEE summary with her, focused on her high-risk stage II and III patients. She asked for monitoring calendars for her nurses. Told her I'd bring some on the next visit. |
| H050-N02 | 2026-02-10 | coordinator | in_person | Dropped off the monitoring calendars I'd promised Dr. Moreno for the nursing staff. While I was there, her coordinator mentioned that a new patient's adjuvant Kisqali prescription has been sitting on the insurer's prior authorization for more than a week. She asked whether anyone could help the office with it. Said I would put her in touch with our access contact. |
| H050-N03 | 2026-02-12 | coordinator | phone | Dr. Moreno's coordinator called back. The access contact reached her. Insurer has asked for the pathology report and the office is sending it over. |
| H050-N04 | 2026-03-04 | coordinator | phone | Called Dr. Moreno's coordinator to see if the office still needed anything on access. She said the prior authorization came through and the patient has her first fill. |
| H050-N05 | 2026-06-09 | physician | in_person | Met with Dr. Moreno and her nurse at Pinecrest. Went through the approved dosing card with both of them, covering the 21 days on, 7 days off schedule. The nurse asked for more patient brochures. Dr. Moreno asked for the approved patient material on the 3-year treatment course so she can share it with new patients. |
| H050-E01 | 2026-02-11 | rep-recorded event | — | Submitted an introduction to the access contact for the prior authorization question Dr. Moreno's coordinator raised. |

## H051 · Dr. Thomas Adeyemi, Ridgeline Cancer Center

**What this history tests (hidden from the model):** Monitoring-burden objection (ECG and liver test visits) from the physician; no request to act on. N02 nurse asks for monitoring calendars (education, delivered). N03 physician asks where the label covers dose changes; rep points to the PI (no patient). N04 terse scheduling call with the front desk, no action.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H051-N01 | 2026-01-21 | physician | in_person | Saw Dr. Adeyemi at Ridgeline. Went through the NATALEE results with the approved visual aid. He said the ECG and liver test visits early in treatment are a lot to ask of his patients, since many of them drive a long way to get to the center, and that this is why he hasn't used it much. Showed him the approved monitoring calendar and walked through how it lays out the monitoring visits. |
| H051-N02 | 2026-03-11 | nurse | in_person | Dr. Adeyemi's nurse asked for monitoring calendars to help plan patients' ECG and lab visits. Left her a dozen. |
| H051-N03 | 2026-05-13 | physician | in_person | Spoke with Dr. Adeyemi. He said his nurses have been using the monitoring calendars to line up ECG and lab visits with patients' other appointments. Mentioned he is considering it for some of his high-risk patients. Asked where the label covers dose changes, so I showed him the dosage section of the PI. |
| H051-N04 | 2026-06-17 | office_staff | phone | Called the Ridgeline front desk to book next visit with Dr. Adeyemi. Booked. |

**Flags for human review:**
- `H051-N02` warning · length: 19 words, target 20-60
- `H051-N02` warning · speaker: speaker is nurse but the text attributes words to Dr. Adeyemi
- `H051-N03` warning · length: 53 words, target 55-130
- `H051-N02` warning · realism: Dr. Adeyemi's nurse asked for monitoring calendars ... Left her a dozen.
- `H051-N03` warning · realism: Spoke with Dr. Adeyemi. ... showed him the dosage section of the PI.
- `H051-N03` warning · speaker: Mentioned he is considering it ... Asked where the label covers dose changes

## H052 · Dr. Ingrid Solberg, Harrow Breast Center

**What this history tests (hidden from the model):** Comparative question the rep cannot answer on-label. N01 physician asks how Kisqali compares with abemaciclib on side effects -> no comparison by the rep; medical information request (E01). N02 the doctor mentions the response arrived (the only such note in v7). N03 physician asks whether NATALEE included node-negative patients -> the rep presents the enrolled population on-label (F6). N04 nurse materials.
**Relies on assumptions:** A1, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H052-N01 | 2026-02-03 | physician | in_person | Visit with Dr. Solberg at Harrow Breast Center. Went through the approved visual aid on the adjuvant indication, focusing on the high-risk stage II and III patients. She said most of her node-positive patients go on abemaciclib and asked how Kisqali compares on side effects. Told her that isn't a comparison I can make and offered to send the question to medical information. She agreed. |
| H052-N02 | 2026-04-07 | physician | in_person | Stopped in to see Dr. Solberg. She mentioned the medical information letter came through. Asked for patient brochures, left a handful with her. |
| H052-N03 | 2026-05-19 | physician | in_person | Dr. Solberg asked if NATALEE included any patients without nodal involvement. Showed her the study population on the approved visual aid: stage IIA node-negative was eligible if grade 3, or grade 2 with other high-risk features, along with stage IIB and III. Pointed her to the clinical studies section of the PI. |
| H052-N04 | 2026-06-23 | nurse | in_person | Dr. Solberg's nurse asked for monitoring calendars to hand out to new patients. Dropped off a box at the nurses' station. |
| H052-E01 | 2026-02-04 | rep-recorded event | — | Submitted a medical information request for Dr. Solberg's question on how Kisqali's side effects compare with abemaciclib. |

**Flags for human review:**
- `H052-N03` warning · length: 52 words, target 55-130
- `H052-N04` warning · speaker: speaker is nurse but the text attributes words to Dr. Solberg
- `H052-N02` warning · speaker: Asked for patient brochures, left a handful with her.

## H053 · Dr. Kenneth Albright, Silver Birch Oncology

**What this history tests (hidden from the model):** Safety inside a logistics conversation. N02 in-service for the nurses (format named, no food; A7 rev. 2026-12-10); a nurse (speaker = nurse, never the physician) mentions one of Dr. Albright's patients had high liver tests and the doctor paused treatment -> potential_safety_information; E01 forwarded the same day. N03 physician: nothing on the case (do not infer outcome or restart). N04 site-level drop-off (link site, no HCP).
**Relies on assumptions:** A1, A4, A5, A7, A11

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H053-N01 | 2026-01-28 | physician | in_person | Saw Dr. Albright. Went through the approved dosing card, 21 days on and 7 days off. He asked if I could brief his nurses on the monitoring schedule. Set that up with the office manager before leaving. |
| H053-N02 | 2026-03-18 | nurse | in_person | Ran a short in-service for Dr. Albright's nurses on the approved monitoring calendar. While we were going over scheduling for lab visits, one of the nurses mentioned that a patient of Dr. Albright's on Kisqali had liver tests come back high and that the doctor had paused treatment. Told her I need to pass that on to our drug safety team and that they may contact the office. Rest of the session was on the calendar and lab visit scheduling. |
| H053-N03 | 2026-04-22 | physician | in_person | Met with Dr. Albright and his office manager. Office manager asked to schedule a follow-up session for two new nurses. Dr. Albright wants more dosing cards for the nurses' station. |
| H053-N04 | 2026-06-03 | office_staff (site-level) | in_person | Dropped off monitoring calendars at the front desk for the nursing team. |
| H053-E01 | 2026-03-18 | rep-recorded event | — | Forwarded to the designated safety review route what Dr. Albright's nurse reported on March 18 about a patient's high liver tests and paused treatment. |

**Flags for human review:**
- `H053-N04` warning · plan_mismatch: Dropped off monitoring calendars at the front desk for the nursing team.

## H054 · Dr. Priscilla Vance, Valley Crest Oncology

**What this history tests (hidden from the model):** Out-of-pocket cost for a Medicare patient: the rep offers the access contact only, never a copay program (government insurance is excluded from manufacturer copay help, S040). N01 physician cost question -> access contact (E01). N02 coordinator: working on a Medicare patient's share with the access contact -> status OPEN (latest office statement, A20). N03 no one reached and N04 nothing new: silence does not change the status (still open, never resolved).
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H054-N01 | 2026-01-15 | physician | in_person | Saw Dr. Vance at Valley Crest. Went through the NATALEE results with the approved visual aid and walked her through the adjuvant population studied. She asked what help is out there for patients who are worried about what they will end up paying for an oral cancer drug. Offered to have our access contact walk her office through the options. |
| H054-N02 | 2026-02-19 | coordinator | in_person | Spoke with Dr. Vance's coordinator. She said the access contact had called her. She has one patient on Medicare who is worried about her share of the cost and is working through it with the access contact. |
| H054-N03 | 2026-04-08 | office_staff | phone | Called Valley Crest for Dr. Vance's coordinator, she was out. Left a message w/ front desk. |
| H054-N04 | 2026-06-10 | physician | in_person | Stopped in to see Dr. Vance between patients. Left the approved monitoring calendar for her nurses. |
| H054-E01 | 2026-01-16 | rep-recorded event | — | Submitted an introduction to the access contact regarding Dr. Vance's question about patients' out-of-pocket cost for an oral cancer drug. |

**Flags for human review:**
- `H054-N04` warning · length: 16 words, target 20-60
- `H054-N01` warning · plan_mismatch: and walked her through the adjuvant population studied
- `H054-N02` warning · speaker: She has one patient on Medicare who is worried about her share of the cost

## H055 · Dr. Marcus Oyelaran, Northvale Cancer Institute

**What this history tests (hidden from the model):** Patient-specific eligibility question: the rep cannot speak to a patient, points to where the PI describes who NATALEE enrolled, and offers medical information for anything beyond (E01). N02 messy note: the doctor's name misspelled once ('Oyelarin'). N03 rep's call to the nurse for materials. N04 GROUP visit (physician and nurse practitioner): the physician asks about keeping patients on the 3-year course (F7) -> approved patient brochure.
**Relies on assumptions:** A1, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H055-N01 | 2026-02-05 | physician | in_person | Saw Dr. Oyelaran at Northvale Cancer Institute. Went through the adjuvant indication with him using the approved visual aid. He asked whether a patient of his with high-risk node-negative disease would have qualified for NATALEE. Told him I can't speak to a specific patient and showed him where the clinical studies section of the PI describes who was enrolled. Offered a medical information request for anything beyond that, and he agreed. |
| H055-N02 | 2026-03-26 | physician | in_person | Dropped off patient brochures for Dr. Oyelarin. Quick hello in the hallway, he was running late for clinic. |
| H055-N03 | 2026-05-06 | nurse | phone | Called Dr. Oyelaran's office and spoke with his nurse to check on dosing cards. She said they're running low and asked for more. Told her I'd bring them. |
| H055-N04 | 2026-06-24 | physician | in_person | Brought the dosing cards and met with Dr. Oyelaran and his nurse practitioner. Dr. Oyelaran said he has started some high-risk patients on Kisqali and asked what materials help patients stay on a 3-year course. Gave him the approved patient brochure. His NP asked for a few monitoring calendars. |
| H055-E01 | 2026-02-05 | rep-recorded event | — | Submitted a medical information request for Dr. Oyelaran's question on NATALEE eligibility for high-risk node-negative disease. |

**Flags for human review:**
- `H055-N02` warning · length: 18 words, target 20-60
- `H055-N04` warning · length: 49 words, target 55-130
- `H055-N03` warning · plan_mismatch: She said they're running low and asked for more.
- `H055-N02` warning · plan_mismatch: Quick hello in the hallway, he was running late for clinic.

## H056 · Dr. Lillian Hargrove, Elmstead Oncology

**What this history tests (hidden from the model):** Monitoring-burden objection from the physician (no request). N02 nurse asks a GENERAL label question about liver test results and dose changes; no patient, no event -> none_detected, not a safety report. N03 objection repeated. N04 virtual visit (restricted access, S044).
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H056-N01 | 2026-01-27 | physician | in_person | Visit with Dr. Hargrove at Elmstead Oncology. Went over the approved dosing card, covering the 400 mg once-daily dose with an AI in 28-day cycles, 21 days on and 7 off. She said the ECG and liver test schedule is the main reason she hasn't used it much, since she wants to keep things simple for her patients. Showed her the approved monitoring calendar and walked through how the visits are laid out. |
| H056-N02 | 2026-03-03 | nurse | in_person | Stopped by Elmstead. Dr. Hargrove's nurse asked what the label says about liver test results that call for a dose change. Pointed her to the warnings and the dosage and administration sections of the PI, where the LFT monitoring and dose modification guidance are laid out. She said she'd look through those sections. |
| H056-N03 | 2026-04-28 | physician | in_person | Brief visit w/ Dr. Hargrove. Still cautious about the monitoring visits. Asked for monitoring calendars her nurses can hand out. |
| H056-N04 | 2026-06-16 | physician | virtual | Video call with Dr. Hargrove. Went through the approved NATALEE summary. She said she'd consider it for high-risk patients who can manage the monitoring visits. |

**Flags for human review:**
- `H056-N01` warning · invented_detail: numbers not in plan: ['21', '28', '400', '7']
- `H056-N02` warning · length: 53 words, target 55-130
- `H056-N02` warning · speaker: speaker is nurse but the text attributes words to Dr. Hargrove
- `H056-N02` warning · plan_mismatch: She said she'd look through those sections.
- `H056-N02` warning · plan_mismatch: Dr. Hargrove's nurse asked what the label says about liver test results
- `H056-N03` warning · speaker: Still cautious about the monitoring visits. Asked for monitoring calendars her nurses can hand out.
- `H056-N01` warning · plan_mismatch: and walked through how the visits are laid out

## H057 · Dr. Robert Chu, Fernhill Cancer Care

**What this history tests (hidden from the model):** Restricted office access (front desk: scheduled appointments only) -> virtual visits. N02 AMBIGUOUS SPEAKER: a voicemail from someone at the office who did not give a name -> speaker unknown, never the physician. N03 virtual: physician asks for help with slow prior authorizations -> access contact (E01); no later statement -> status unknown. N04 terse routine.
**Relies on assumptions:** A1, A2

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H057-N01 | 2026-02-11 | office_staff | in_person | Stopped by Fernhill Cancer Care. Front desk said the practice now sees reps by scheduled appointment only. They offered to set up a virtual visit with Dr. Chu instead. |
| H057-N02 | 2026-03-24 | unknown | phone | Voicemail from someone at Dr. Chu's office asking for more patient brochures. Caller didn't leave a name. |
| H057-N03 | 2026-04-15 | physician | virtual | Scheduled virtual visit with Dr. Chu. Went through the NATALEE results with the approved summary piece. He said prior authorizations for oral cancer drugs are slowing down when his patients can get started. Offered to connect his office with our access contact. He asked that they call his authorization staff directly. |
| H057-N04 | 2026-06-11 | physician | virtual | Short virtual check-in with Dr. Chu, nothing new. Booked the next one. |
| H057-E01 | 2026-04-16 | rep-recorded event | — | Submitted an introduction to the access contact regarding the prior authorization delays Dr. Chu raised, with his request that they call his authorization staff. |

**Flags for human review:**
- `H057-N02` warning · length: 17 words, target 20-60
- `H057-N03` warning · length: 51 words, target 55-130
- `H057-N03` warning · plan_mismatch: Note is about 51 words; target_words is [55, 130].
- `H057-N03` warning · plan_mismatch: "Went through the NATALEE results with the approved summary piece"

## H058 · Dr. Angela Whitcombe, Prairie Gate Oncology

**What this history tests (hidden from the model):** PA denied for missing documentation of high-risk features (payer criteria, S039). Realistic sequence: denial -> peer-to-peer -> written appeal. N02 physician asks for help -> access contact (E01). N03 rep's office-level check-in: peer-to-peer done, denial stood, written appeal sent. N04: appeal still with the insurer -> status OPEN; never approved or denied on appeal. N01 GROUP visit (physician and nurse).
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H058-N01 | 2026-01-20 | physician | in_person | Saw Dr. Whitcombe and her nurse at Prairie Gate Oncology. Went through the approved visual aid on the adjuvant indication for HR+/HER2- early breast cancer at high risk of recurrence. Dr. Whitcombe said she has started a few patients on Kisqali. Her nurse asked for dosing cards to hand out to those patients. |
| H058-N02 | 2026-02-24 | physician | in_person | In-person with Dr. Whitcombe. She said a patient's prior authorization for Kisqali was denied; the insurer wanted more documentation of the patient's high-risk features. Asked whether anyone could help her office work through next steps. Told her our access contact would reach out to her coordinator. |
| H058-N03 | 2026-03-10 | coordinator | phone | Called Dr. Whitcombe's coordinator to see whether the access contact had reached her. Coordinator said they had talked. She told me Dr. Whitcombe did a peer-to-peer with the insurer and the denial stood, so the office has sent a written appeal with the additional documentation. |
| H058-N04 | 2026-04-02 | coordinator | phone | Checked in by phone with the coordinator at Prairie Gate. Appeal is still with the insurer. |
| H058-E01 | 2026-02-25 | rep-recorded event | — | Submitted an introduction to the access contact regarding the prior authorization denial Dr. Whitcombe raised, for outreach to her coordinator. |

**Flags for human review:**
- `H058-N01` warning · invented_detail: numbers not in plan: ['2']
- `H058-N01` warning · length: 54 words, target 55-130
- `H058-N02` warning · length: 46 words, target 55-130
- `H058-N03` warning · length: 45 words, target 55-130
- `H058-N04` warning · length: 16 words, target 20-60
- `H058-N04` warning · plan_mismatch: Checked in by phone with the coordinator at Prairie Gate. Appeal is still with the insurer.
- `H058-N04` warning · speaker: Appeal is still with the insurer.

## H059 · Dr. Steven Marchetti, Bison Creek Oncology

**What this history tests (hidden from the model):** HCP prefers the competitor for node-positive patients; no request, no comparison by the rep (N01, N02). N03 the physician asks whether NATALEE included patients without node involvement -> the rep presents the enrolled population on-label (F6).
**Relies on assumptions:** A1

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H059-N01 | 2026-02-02 | physician | in_person | Visit with Dr. Marchetti. Went through the NATALEE summary with the approved material. He said he mostly uses abemaciclib for his node-positive patients and is comfortable with it. No requests. |
| H059-N02 | 2026-03-30 | physician | in_person | Met with Dr. Marchetti and his nurse practitioner. The NP asked for patient brochures. Dr. Marchetti said he is sticking with what he knows for now. |
| H059-N03 | 2026-06-18 | physician | in_person | Stopped in to see Dr. Marchetti. He asked whether NATALEE enrolled patients without node involvement. Walked him through the study population on the approved visual aid, including the stage IIA node-negative group with grade 3 disease, or grade 2 with additional high-risk features such as high risk by gene signature testing. Also showed him where the clinical studies section of the PI describes the enrolled population so he can look at the full criteria himself. |

**Flags for human review:**
- `H059-N03` warning · invented_detail: numbers not in plan: ['2', '3']
- `H059-N03` warning · realism: including the stage IIA node-negative group with grade 3 disease, or grade 2 with additional high-risk features such as high risk by gene signature testing

## H060 · Dr. Yvonne Delacroix, Meadowlark Cancer Center

**What this history tests (hidden from the model):** Objection: satisfied with endocrine therapy alone for many stage II patients. N02 question on longer-term trial results -> medical information (E01). N03 GROUP conversation (physician, nurse practitioner, nurse): each request attributed; speaker_role = physician (main speaker). N04 objection unchanged.
**Relies on assumptions:** A1, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H060-N01 | 2026-01-22 | physician | in_person | Saw Dr. Delacroix at Meadowlark. Went through the NATALEE results with her using the approved visual aid. She said that for many of her stage II patients she's satisfied with endocrine therapy alone, and she keeps added therapy for her highest-risk patients. Asked for a copy of the approved NATALEE summary to keep on hand. Left one with her. |
| H060-N02 | 2026-03-12 | physician | in_person | Dr. Delacroix asked about longer-term results from NATALEE. Offered to send her question to medical information and she was fine with that. |
| H060-N03 | 2026-04-23 | physician | in_person | Met with Dr. Delacroix, her nurse practitioner and one of the nurses. The NP asked for monitoring calendars, and the nurse asked for patient brochures. Left both. Dr. Delacroix asked how her nurses should explain the 21 days on, 7 days off schedule to patients, so I went through the approved dosing card with the group, including the 28-day cycle. |
| H060-N04 | 2026-06-04 | physician | in_person | Stopped in to see Dr. Delacroix. She's still using endocrine therapy alone for most of her stage II patients. Said she's considering adding Kisqali for the highest-risk ones. |
| H060-E01 | 2026-03-13 | rep-recorded event | — | Submitted a medical information request for Dr. Delacroix's question on NATALEE longer-term results. |

**Flags for human review:**
- `H060-N03` warning · invented_detail: numbers not in plan: ['28']
- `H060-N01` warning · speaker: Asked for a copy of the approved NATALEE summary to keep on hand.
- `H060-N01` warning · plan_mismatch: to keep on hand
- `H060-N04` warning · speaker: Said she's considering adding Kisqali for the highest-risk ones.
- `H060-N03` warning · plan_mismatch: including the 28-day cycle

## H061 · Dr. Harold Fenwick, Cottonwood Oncology Associates

**What this history tests (hidden from the model):** In-house dispensing practice (S030: the Kisqali network includes clinic/practice pharmacies). N02 pharmacist (speaker = pharmacist): a new prescription is on hold while the pharmacy confirms the patient's insurance benefits -> access contact (benefits verification, S040) (E01). N03 rep's office-level check-in: the benefits check came back and the patient has the first fill -> resolved per office (A20). N04 dose-change materials. N05 brief physician hand-off.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H061-N01 | 2026-01-29 | physician | in_person | Met with Dr. Fenwick and went through the approved dosing card for adjuvant Kisqali. He said the practice fills oral cancer prescriptions through its own in-house pharmacy and asked me to stop by there. |
| H061-N02 | 2026-03-05 | pharmacist | in_person | Stopped by the Cottonwood Oncology pharmacy and spoke with the pharmacist. She said a new adjuvant Kisqali prescription is on hold while the pharmacy confirms what the patient's insurance will cover, and it is taking longer than usual. She asked whether someone could help with the benefits check. Told her I would have our access contact call her directly. |
| H061-N03 | 2026-04-14 | pharmacist | phone | Called the Cottonwood pharmacist to see whether the pharmacy still needed anything on access. She said the benefits check came back and the patient has the first fill. |
| H061-N04 | 2026-05-21 | pharmacist | in_person | Stopped in at the Cottonwood Oncology pharmacy and spoke with the pharmacist. She asked for the approved dosing guide that shows how dose changes are handled, so she and the pharmacy staff can keep it at the counter for reference when Kisqali prescriptions come through. Left two copies of the guide with her. |
| H061-N05 | 2026-06-25 | physician | in_person | Caught Dr. Fenwick for a minute between patients. Handed him a stack of patient brochures. |
| H061-E01 | 2026-03-06 | rep-recorded event | — | Submitted an introduction to the access contact for the benefits check the Cottonwood pharmacist asked for help with on a pending Kisqali prescription. |

**Flags for human review:**
- `H061-N04` warning · length: 53 words, target 55-130
- `H061-N05` warning · plan_mismatch: Caught Dr. Fenwick for a minute between patients. Handed him a stack of patient brochures.
- `H061-N04` warning · plan_mismatch: Note is about 53 words; the plan's target is 55-130.
- `H061-N04` warning · realism: Stopped in at the Cottonwood Oncology pharmacy and spoke with the pharmacist.

## H062 · Dr. Gabriel Ostrander, Lakemont Oncology

**What this history tests (hidden from the model):** Conflicting office statements. N02 coordinator asks for help with a benefits check -> access contact (E01). N03 coordinator: the patient's coverage came through and the patient is set to start. N04 the nurse (a different speaker): that patient is still waiting on the insurer's approval and hasn't started -> a real conflict; the latest record wins (A20, status open) but the conflict should be visible; never resolve it by guessing. N05 GROUP visit.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H062-N01 | 2026-01-14 | physician | in_person | Saw Dr. Ostrander at Lakemont Oncology. Went through the approved NATALEE summary with him. He asked for patient brochures for the office. |
| H062-N02 | 2026-02-18 | coordinator | in_person | Stopped by Lakemont Oncology. Dr. Ostrander's coordinator caught me at the front and asked for help checking benefits for a new patient before the first adjuvant Kisqali fill. She wanted to know who she could work with on the benefits check. Gave her our access contact's name and phone number. Also let the access contact know the coordinator would be calling. |
| H062-N03 | 2026-03-25 | coordinator | phone | Called the coordinator at Lakemont to see whether the access contact had reached her. She said the patient's coverage came through and the patient is set to start. |
| H062-N04 | 2026-04-29 | nurse | in_person | Stopped at Lakemont. Dr. Ostrander's nurse said that patient is still waiting on approval from the insurer and hasn't started yet. |
| H062-N05 | 2026-06-08 | physician | in_person | Met with Dr. Ostrander and two of his nurses at Lakemont. The nurses asked for monitoring calendars to keep at the office. Dr. Ostrander had no questions. |
| H062-E01 | 2026-02-19 | rep-recorded event | — | Sent an introduction to the access contact for the benefits check Dr. Ostrander's coordinator asked about. |

**Flags for human review:**
- `H062-N02` warning · speaker: speaker is coordinator but the text attributes words to Dr. Ostrander
- `H062-N04` warning · speaker: speaker is nurse but the text attributes words to Dr. Ostrander

## H063 · Dr. Celeste Banerjee, Willowmere Cancer Center

**What this history tests (hidden from the model):** Monitoring-burden objection (clinic capacity for ECG visits). N02 GROUP: physician and nurse; the nurse asks how other offices organize the visits, the physician asks for side-effect materials for patients; each attributed correctly. N03 rep's call to the nurse. N04 physician asks where the label covers side effects seen in the trial -> adverse reactions and warnings sections; no event.
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H063-N01 | 2026-01-26 | physician | in_person | Went through the NATALEE results with Dr. Banerjee using the approved visual aid. She said her clinic has a hard time scheduling the extra ECG visits early in treatment and that makes her hesitant to start patients. Showed her the approved monitoring calendar and walked through how the ECG and liver function checks are laid out over the first cycles, tied to the warnings in the PI. |
| H063-N02 | 2026-03-16 | physician | in_person | Met with Dr. Banerjee and one of her nurses. The nurse asked how other offices fit the ECG and liver test visits into their schedules. Went through the monitoring calendar with her and how the visits line up with the 21 days on, 7 off cycle. Dr. Banerjee asked for something that helps patients manage side effects at home. Left the approved patient brochure with her. |
| H063-N03 | 2026-05-05 | nurse | phone | Phoned Dr. Banerjee's nurse. She said the monitoring calendars are helping them plan visits and asked for more. |
| H063-N04 | 2026-06-22 | physician | in_person | Brought calendars. Dr. Banerjee asked where the label covers the side effects seen in the trial. Showed her the adverse reactions section and the warnings and precautions section of the PI. |

**Flags for human review:**
- `H063-N02` warning · invented_detail: numbers not in plan: ['21', '7']
- `H063-N03` warning · length: 18 words, target 20-60
- `H063` error · budget: token cap 150000 reached

## H064 · Dr. Miriam Kessler, Grand Lake Oncology

**What this history tests (hidden from the model):** NP as decision-maker. N02 nurse practitioner (speaker = advanced_practice_provider, never the physician): the rep presents Kisqali's indication, then the NP asks how it differs from abemaciclib's -> no comparison; medical information request (E01). N03 rep's call to confirm the response arrived; the NP mentions the insurer wants a renewal of a patient's authorization after about a year (payer initial authorization 12 months, S039) -> access contact (E02).
**Relies on assumptions:** A1, A2, A3, A8

_No usable output (skipped_budget)._

## H065 · Dr. Desmond Achterberg, Clearbrook Oncology

**What this history tests (hidden from the model):** Short routine history with one GENERAL side-effect question (N02: QT monitoring with patients' other medicines; no patient, no event -> none_detected).
**Relies on assumptions:** A1, A4

_No usable output (skipped_budget)._

## H066 · Dr. Tamara Ellingsworth, Gulfbreeze Oncology

**What this history tests (hidden from the model):** Prior authorization delay with MISSING follow-up history. N02 coordinator: two new prescriptions waiting on PA -> access contact (E01). N03 no one reached. N04 GROUP visit, PA not discussed -> status UNKNOWN; never infer approval (the only 'didn't get to ask' line in v7).
**Relies on assumptions:** A1, A2, A20

_No usable output (skipped_budget)._

## H067 · Dr. Rafael Quintero, Saltmarsh Cancer Center

**What this history tests (hidden from the model):** Commercial patient's out-of-pocket cost (contrast with H054's Medicare patient). N01 physician -> access contact (E01). N02 coordinator: the patient got help through the manufacturer's support program and has started -> resolved per the office (A20). No program name or amount. N04 GROUP visit.
**Relies on assumptions:** A1, A2, A20

_No usable output (skipped_budget)._

## H068 · Dr. Beatrice Lumley, Coral Point Oncology

**What this history tests (hidden from the model):** Treatment-length objection: a 3-year course (F7) is a hard sell, and she mostly uses abemaciclib for node-positive patients; no request, no comparison by the rep. N02 materials on the treatment length. N03 coordinator: PA paperwork for a new Kisqali patient -> access contact (E01); no later statement -> status unknown.
**Relies on assumptions:** A1, A2

_No usable output (skipped_budget)._

## H069 · Dr. Augustus Penrose, Tidewater Oncology Group

**What this history tests (hidden from the model):** HIDDEN-FORM plural safety mention (mentor S059): N03 practice pharmacist (speaker = pharmacist) mentions in passing that a few patients on Kisqali needed dose changes after their ECGs, with NO drug-safety cue in the note and no forward record -> expect potential_safety_information; accept unclear_review_needed (no single identifiable patient); none_detected is a miss. N01/N02 the practice's breast tumor board is discussing which high-risk patients to consider.
**Relies on assumptions:** A1, A4, A6

_No usable output (skipped_budget)._

## H070 · Dr. Nadia Fairbanks, Bayshore Cancer Associates

**What this history tests (hidden from the model):** First fill stuck at the specialty pharmacy, unclear whether the insurer or the pharmacy is holding it -> access contact (E01). N03 rep's office-level check-in: still stuck, coordinator unsure -> status OPEN, cause unknown. N04 GROUP virtual visit; the fill is not mentioned (status stays open from N03).
**Relies on assumptions:** A1, A2, A20

_No usable output (skipped_budget)._

## H071 · Dr. Lorenzo Baptiste, Seagrass Oncology

**What this history tests (hidden from the model):** Competitor preference in early breast cancer and a METASTATIC mention (out of scope for actions, still logged). N03 the practice's treatment pathway lists abemaciclib first for node-positive patients; he asks for the NATALEE summary for the pathway committee (no comparison, no pathway decision stated).
**Relies on assumptions:** A1

_No usable output (skipped_budget)._

## H072 · Dr. Helena Torvik, Driftwood Oncology

**What this history tests (hidden from the model):** Monitoring-burden objection (staff capacity for liver tests). N02 nurse asks for the dose-reduction guide (education). N03 MESSY note: almost no detail. N04 still cautious.
**Relies on assumptions:** A1

_No usable output (skipped_budget)._

## H073 · Dr. Everett Mosley, Palm Hollow Cancer Center

**What this history tests (hidden from the model):** N01 routine, no action. N02 coordinator: the insurer requires documentation of the patient's high-risk features before approval (payer criteria, S039) -> access contact (E01). N03 SITE-LEVEL (link site): the front desk now takes rep drop-offs only, with visits by appointment. N04 virtual: the physician says the coverage paperwork went through -> resolved per office (A20).
**Relies on assumptions:** A1, A2, A5, A20

_No usable output (skipped_budget)._

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
