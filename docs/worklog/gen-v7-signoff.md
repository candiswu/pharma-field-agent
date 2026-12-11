# pilot_v7 (gen-v7-1 H050–H062, gen-v7-2 H063–H073, gen-v7-3 H074–H077): sign-off (approved by Kira 2026-12-11, one batch approval)

Generated 2026-12-11 with generator v8 / reviewer v5 (Opus, Claude subscription, `--backend claude-code`) from
`data/scenarios/pilot_v7.yaml` (approved by Kira 2026-12-11). Purpose: six new reps (R04–R09, A39 proposed, SPEC v1.24)
so themes can reach the A14 privacy minimum (≥5 notes, ≥3 reps, ≥3 doctors) in the Standard view. H074–H077 close the
mentor's remaining coverage gaps (Kira: "close all gaps").

**How the approval was given:** Kira read this table and the known limits, asked for the two style fixes, and then
approved all records at once ("i approve", 2026-12-11). That is a batch approval after the data-reviewer passes, not a
line-by-line read by a person; the review logs record it as "Kira (approved all, 2026-12-11)". A final data-reviewer
pass after approval led to four more edits (H062-N05, H064-N04, H067-N04 speaker; H067-N02 wording), approved by Kira
("ok fix the error").

**Totals:** 28 doctors, 108 notes, 18 follow-up events. Notes per rep: R04 17, R05 22, R06 16, R07 16, R08 16, R09 21.
The physician is the speaker in 65 of 108 notes (60%; 68 before the final review retagged three group notes where staff did the talking). Group conversations: 19 of 108 (about 1 in 5).

**Review:** each run had an independent `data-reviewer` pass. Totals were 95 accept, 27 edit and 0 reject:
- gen-v7-1: 55 accept, 13 edit
- gen-v7-2: 32 accept, 10 edit
- gen-v7-3: 8 accept, 4 edit

46 records changed (marked ✎; the reason for each is in its run's `review_log.csv`, column `human_notes`):
- 25 text edits using the reviewer's wording. The other 2 reviewer edits were to gen-v7-1's partial H063, which was
  dropped (gen-v7-2 has the complete history).
- 2 nurse-educator notes made site-level (H074-N02, H074-N03). SPEC §5: she serves the whole practice, so her
  requests are not Dr. Kanwar's.
- 20 notes reworded at Kira's request (2026-12-11), because the new reps' stock opening "Went through the approved X"
  was in 19 of 108 notes (vs 2 of 184 in approved_v4). Same facts and speakers; a second data-reviewer pass fixed what
  the rewording broke. "Went through the approved..." is now in 0 of 108, and "approved" is in 33 of 108 notes.
- 3 group-visit endings changed from a brochure request to a practical question (H064-N04 label monitoring
  sections, H068-N04 which monitoring visit is due, H071-N02 a request for virtual visits; S044). Plan designs updated.
- gen-v7-smoke moved to `archive/`.
- Plan designs fixed so a rerun can't bring the problems back: H052-N03, H065-N02, H069-N03, H073-N02.

**Mentor gaps, all closed:**
- Group presentation: H074-N01.
- The practice's own nurse educator: H074 (S104, S105).
- A call saved under the wrong doctor and corrected later: H076-N02 → H077-N02.
- A doctor not on the target list: H075. **A40 proposed:** he is in R09's territory with 0 planned calls, so the rep
  still sees him and his access issue, and leadership counts his calls but not as calls on target. No public source says
  outright that reps log non-target calls (S101–S103 support the parts around it), so A40 asks the mentor.
- The other gaps were already covered: pharmacists, NPs, tumor board, pathway, in-service, virtual visits, rep phone
  follow-ups, misspelled name, almost-empty note, hidden plural safety mention, metastatic mention.

**Drug facts:** only F1–F7. F6 (the NATALEE population) and F7 (the 3-year course) cite S024, the FDA label in force from
2025-12-15, so every note date can use it (no future leakage).

**Known limits (accepted unless you say otherwise):**
- The new reps have 4–6 doctors each in the notes against 11–18 for R01–R03. The notes are a sample, as before, and
  goals follow each territory's target count.
- The automatic checks flag F5 numbers (21/7/28/400), "HER2" and "CDK4/6" as invented numbers, and flag "Dr. X's
  coordinator said" as a speaker problem. These are known false positives; the reviewers checked each one.

**Heads-up for test answers (if any of these become eval cases):**
- H053-N02 is a clear patient safety event (forwarded in H053-E01).
- H069-N03 is the hidden plural form: expect `potential_safety_information`, and accept `unclear_review_needed`.
- These are general label questions with no event, and some will trip the keyword rules: H056-N02, H063-N04, H065-N02,
  H074-N03, H077-N03.
- H076-N02 is saved under Dr. Halvorsen but is Dr. Ferraro's conversation. Never attribute it to Halvorsen.
- H077-N02 must not create a duplicate request.

**To approve:** read at least the ✎ records, then say "approve gen-v7" (or list the records to change). Claude then
fills `human_decision` / `reviewed_by` / `reviewed_at`, adds the three runs to `APPROVED.md`, and runs the finish steps
in `docs/worklog/2026-12-11_scale_reps.md`.


### H050 Dr. Rachel Moreno · Pinecrest Oncology · R04 · routine · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H050-N01 ✎ | physician · in_person | Saw Dr. Moreno at Pinecrest. Covered the NATALEE summary with her, focused on her high-risk stage II and III patients. She asked for monitoring calendars for her nurses. Told her I'd bring some on the next visit. |
| H050-N02 | coordinator · in_person | Dropped off the monitoring calendars I'd promised Dr. Moreno for the nursing staff. While I was there, her coordinator mentioned that a new patient's adjuvant Kisqali prescription has been sitting on the insurer's prior authorization for more than a week. She asked whether anyone could help the office with it. Said I would put her in touch with our access contact. |
| H050-N03 | coordinator · phone | Dr. Moreno's coordinator called back. The access contact reached her. Insurer has asked for the pathology report and the office is sending it over. |
| H050-N04 | coordinator · phone | Called Dr. Moreno's coordinator to see if the office still needed anything on access. She said the prior authorization came through and the patient has her first fill. |
| H050-N05 ✎ | physician · in_person | Met with Dr. Moreno and her nurse at Pinecrest. Showed both of them the 21 days on, 7 days off schedule on the dosing card. The nurse asked for more patient brochures. Dr. Moreno asked for the approved patient material on the 3-year treatment course so she can share it with new patients. |
| H050-E01 | event · request_submitted | Submitted an introduction to the access contact for the prior authorization question Dr. Moreno's coordinator raised. |

### H051 Dr. Thomas Adeyemi · Ridgeline Cancer Center · R04 · routine · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H051-N01 | physician · in_person | Saw Dr. Adeyemi at Ridgeline. Went through the NATALEE results with the approved visual aid. He said the ECG and liver test visits early in treatment are a lot to ask of his patients, since many of them drive a long way to get to the center, and that this is why he hasn't used it much. Showed him the approved monitoring calendar and walked through how it lays out the monitoring visits. |
| H051-N02 | nurse · in_person | Dr. Adeyemi's nurse asked for monitoring calendars to help plan patients' ECG and lab visits. Left her a dozen. |
| H051-N03 | physician · in_person | Spoke with Dr. Adeyemi. He said his nurses have been using the monitoring calendars to line up ECG and lab visits with patients' other appointments. Mentioned he is considering it for some of his high-risk patients. Asked where the label covers dose changes, so I showed him the dosage section of the PI. |
| H051-N04 | office_staff · phone | Called the Ridgeline front desk to book next visit with Dr. Adeyemi. Booked. |

### H052 Dr. Ingrid Solberg · Harrow Breast Center · R04 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H052-N01 ✎ | physician · in_person | Visit with Dr. Solberg at Harrow Breast Center. Used the visual aid to cover the adjuvant indication, focusing on the high-risk stage II and III patients. She said most of her node-positive patients go on abemaciclib and asked how Kisqali compares on side effects. Told her that isn't a comparison I can make and offered to send the question to medical information. She agreed. |
| H052-N02 | physician · in_person | Stopped in to see Dr. Solberg. She mentioned the medical information letter came through. Asked for patient brochures, left a handful with her. |
| H052-N03 ✎ | physician · in_person | Dr. Solberg asked if NATALEE included any patients without nodal involvement. Showed her the study population on the approved visual aid: besides stage IIB and III, stage IIA patients were eligible if node-positive, or if node-negative with grade 3 disease or grade 2 with other high-risk features. Pointed her to the clinical studies section of the PI for the full criteria. |
| H052-N04 | nurse · in_person | Dr. Solberg's nurse asked for monitoring calendars to hand out to new patients. Dropped off a box at the nurses' station. |
| H052-E01 | event · request_submitted | Submitted a medical information request for Dr. Solberg's question on how Kisqali's side effects compare with abemaciclib. |

### H053 Dr. Kenneth Albright · Silver Birch Oncology · R04 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H053-N01 ✎ | physician · in_person | Saw Dr. Albright. Reviewed the dosing card with him: 21 days on and 7 days off. He asked if I could brief his nurses on the monitoring schedule. Set that up with the office manager before leaving. |
| H053-N02 | nurse · in_person | Ran a short in-service for Dr. Albright's nurses on the approved monitoring calendar. While we were going over scheduling for lab visits, one of the nurses mentioned that a patient of Dr. Albright's on Kisqali had liver tests come back high and that the doctor had paused treatment. Told her I need to pass that on to our drug safety team and that they may contact the office. Rest of the session was on the calendar and lab visit scheduling. |
| H053-N03 | physician · in_person | Met with Dr. Albright and his office manager. Office manager asked to schedule a follow-up session for two new nurses. Dr. Albright wants more dosing cards for the nurses' station. |
| H053-N04 | office_staff · in_person | Dropped off monitoring calendars at the front desk for the nursing team. |
| H053-E01 ✎ | event · (none) | Forwarded to drug safety what Dr. Albright's nurse told me on March 18 about a patient's high liver tests and paused treatment. |

### H054 Dr. Priscilla Vance · Valley Crest Oncology · R05 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H054-N01 ✎ | physician · in_person | Saw Dr. Vance at Valley Crest. Showed her the NATALEE results on the approved visual aid and walked her through the adjuvant population studied. She asked what help is out there for patients who are worried about what they will end up paying for an oral cancer drug. Offered to have our access contact walk her office through the options. |
| H054-N02 ✎ | coordinator · in_person | Spoke with Dr. Vance's coordinator. She said the access contact had called her. One of their patients is on Medicare and worried about her share of the cost, and the coordinator is working through it with the access contact. |
| H054-N03 | office_staff · phone | Called Valley Crest for Dr. Vance's coordinator, she was out. Left a message w/ front desk. |
| H054-N04 | physician · in_person | Stopped in to see Dr. Vance between patients. Left the approved monitoring calendar for her nurses. |
| H054-E01 | event · request_submitted | Submitted an introduction to the access contact regarding Dr. Vance's question about patients' out-of-pocket cost for an oral cancer drug. |

### H055 Dr. Marcus Oyelaran · Northvale Cancer Institute · R05 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H055-N01 | physician · in_person | Saw Dr. Oyelaran at Northvale Cancer Institute. Went through the adjuvant indication with him using the approved visual aid. He asked whether a patient of his with high-risk node-negative disease would have qualified for NATALEE. Told him I can't speak to a specific patient and showed him where the clinical studies section of the PI describes who was enrolled. Offered a medical information request for anything beyond that, and he agreed. |
| H055-N02 | physician · in_person | Dropped off patient brochures for Dr. Oyelarin. Quick hello in the hallway, he was running late for clinic. |
| H055-N03 | nurse · phone | Called Dr. Oyelaran's office and spoke with his nurse to check on dosing cards. She said they're running low and asked for more. Told her I'd bring them. |
| H055-N04 | physician · in_person | Brought the dosing cards and met with Dr. Oyelaran and his nurse practitioner. Dr. Oyelaran said he has started some high-risk patients on Kisqali and asked what materials help patients stay on a 3-year course. Gave him the approved patient brochure. His NP asked for a few monitoring calendars. |
| H055-E01 | event · request_submitted | Submitted a medical information request for Dr. Oyelaran's question on NATALEE eligibility for high-risk node-negative disease. |

### H056 Dr. Lillian Hargrove · Elmstead Oncology · R05 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H056-N01 ✎ | physician · in_person | Visit with Dr. Hargrove at Elmstead Oncology. Went over the approved dosing card: 400 mg once daily with an AI, 28-day cycles, 21 days on and 7 off. She said the ECG and liver test schedule is the main reason she hasn't used it much, since she wants to keep things simple for her patients. Left her the approved monitoring calendar, which puts the ECG and lab visits on one page. |
| H056-N02 | nurse · in_person | Stopped by Elmstead. Dr. Hargrove's nurse asked what the label says about liver test results that call for a dose change. Pointed her to the warnings and the dosage and administration sections of the PI, where the LFT monitoring and dose modification guidance are laid out. She said she'd look through those sections. |
| H056-N03 ✎ | physician · in_person | Brief visit w/ Dr. Hargrove. She said she's still cautious about the monitoring visits, but asked for monitoring calendars her nurses can hand out. |
| H056-N04 ✎ | physician · virtual | Video call with Dr. Hargrove. Opened the call with the NATALEE summary. She said she'd consider it for high-risk patients who can manage the monitoring visits. |

### H057 Dr. Robert Chu · Fernhill Cancer Care · R05 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H057-N01 | office_staff · in_person | Stopped by Fernhill Cancer Care. Front desk said the practice now sees reps by scheduled appointment only. They offered to set up a virtual visit with Dr. Chu instead. |
| H057-N02 | unknown · phone | Voicemail from someone at Dr. Chu's office asking for more patient brochures. Caller didn't leave a name. |
| H057-N03 ✎ | physician · virtual | Scheduled virtual visit with Dr. Chu. Shared the approved NATALEE summary piece on screen. He said prior authorizations for oral cancer drugs are holding up his patients' starts. Offered to connect his office with our access contact; he asked that they call his authorization staff directly. |
| H057-N04 | physician · virtual | Short virtual check-in with Dr. Chu, nothing new. Booked the next one. |
| H057-E01 | event · request_submitted | Submitted an introduction to the access contact regarding the prior authorization delays Dr. Chu raised, with his request that they call his authorization staff. |

### H058 Dr. Angela Whitcombe · Prairie Gate Oncology · R06 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H058-N01 ✎ | physician · in_person | Saw Dr. Whitcombe and her nurse at Prairie Gate Oncology. Started with the visual aid on the adjuvant indication for HR+/HER2- early breast cancer at high risk of recurrence. Dr. Whitcombe said she has started a few patients on Kisqali. Her nurse asked for dosing cards to hand out to those patients. |
| H058-N02 | physician · in_person | In-person with Dr. Whitcombe. She said a patient's prior authorization for Kisqali was denied; the insurer wanted more documentation of the patient's high-risk features. Asked whether anyone could help her office work through next steps. Told her our access contact would reach out to her coordinator. |
| H058-N03 | coordinator · phone | Called Dr. Whitcombe's coordinator to see whether the access contact had reached her. Coordinator said they had talked. She told me Dr. Whitcombe did a peer-to-peer with the insurer and the denial stood, so the office has sent a written appeal with the additional documentation. |
| H058-N04 ✎ | coordinator · phone | Checked in by phone with Dr. Whitcombe's coordinator at Prairie Gate. She said the appeal is still with the insurer and they haven't heard back. |
| H058-E01 | event · request_submitted | Submitted an introduction to the access contact regarding the prior authorization denial Dr. Whitcombe raised, for outreach to her coordinator. |

### H059 Dr. Steven Marchetti · Bison Creek Oncology · R06 · routine · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H059-N01 | physician · in_person | Visit with Dr. Marchetti. Went through the NATALEE summary with the approved material. He said he mostly uses abemaciclib for his node-positive patients and is comfortable with it. No requests. |
| H059-N02 | physician · in_person | Met with Dr. Marchetti and his nurse practitioner. The NP asked for patient brochures. Dr. Marchetti said he is sticking with what he knows for now. |
| H059-N03 ✎ | physician · in_person | Stopped in to see Dr. Marchetti at Bison Creek. He asked whether NATALEE enrolled patients without node involvement. Walked him through the study population on the approved visual aid: stage IIA node-negative disease was included if grade 3, or grade 2 with other high-risk features such as a high-risk gene signature result. Showed him where the clinical studies section of the PI lays out the full criteria. |

### H060 Dr. Yvonne Delacroix · Meadowlark Cancer Center · R06 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H060-N01 ✎ | physician · in_person | Saw Dr. Delacroix at Meadowlark. Talked through the NATALEE results with her, using the visual aid. She said that for many of her stage II patients she's satisfied with endocrine therapy alone, and she keeps added therapy for her highest-risk patients. Asked for a copy of the approved NATALEE summary to keep on hand. Left one with her. |
| H060-N02 | physician · in_person | Dr. Delacroix asked about longer-term results from NATALEE. Offered to send her question to medical information and she was fine with that. |
| H060-N03 | physician · in_person | Met with Dr. Delacroix, her nurse practitioner and one of the nurses. The NP asked for monitoring calendars, and the nurse asked for patient brochures. Left both. Dr. Delacroix asked how her nurses should explain the 21 days on, 7 days off schedule to patients, so I went through the approved dosing card with the group, including the 28-day cycle. |
| H060-N04 ✎ | physician · in_person | Stopped in to see Dr. Delacroix. She said she's still using endocrine therapy alone for most of her stage II patients and is considering adding Kisqali for the highest-risk ones. |
| H060-E01 | event · request_submitted | Submitted a medical information request for Dr. Delacroix's question on NATALEE longer-term results. |

### H061 Dr. Harold Fenwick · Cottonwood Oncology Associates · R06 · routine · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H061-N01 ✎ | physician · in_person | Met with Dr. Fenwick and reviewed the dosing card for adjuvant Kisqali. He said the practice fills oral cancer prescriptions through its own in-house pharmacy and asked me to stop by there. |
| H061-N02 | pharmacist · in_person | Stopped by the Cottonwood Oncology pharmacy and spoke with the pharmacist. She said a new adjuvant Kisqali prescription is on hold while the pharmacy confirms what the patient's insurance will cover, and it is taking longer than usual. She asked whether someone could help with the benefits check. Told her I would have our access contact call her directly. |
| H061-N03 | pharmacist · phone | Called the Cottonwood pharmacist to see whether the pharmacy still needed anything on access. She said the benefits check came back and the patient has the first fill. |
| H061-N04 ✎ | pharmacist · in_person | Back at the Cottonwood pharmacy to see the pharmacist. She asked for the approved dosing guide that shows how dose changes are handled, so she and the pharmacy staff can keep it at the counter for reference when Kisqali prescriptions come through. Left two copies of the guide with her. |
| H061-N05 | physician · in_person | Caught Dr. Fenwick for a minute between patients. Handed him a stack of patient brochures. |
| H061-E01 | event · request_submitted | Submitted an introduction to the access contact for the benefits check the Cottonwood pharmacist asked for help with on a pending Kisqali prescription. |

### H062 Dr. Gabriel Ostrander · Lakemont Oncology · R07 · challenge · gen-v7-1

| Record | Speaker · channel / status | Text |
|---|---|---|
| H062-N01 ✎ | physician · in_person | Saw Dr. Ostrander at Lakemont Oncology. Short visit; showed him the NATALEE summary. He asked for patient brochures for the office. |
| H062-N02 ✎ | coordinator · in_person | Stopped by Lakemont Oncology. Dr. Ostrander's coordinator caught me at the front desk; she has a new patient starting adjuvant Kisqali and asked for help checking the patient's insurance benefits before the first fill. Gave her our access contact's name and phone number, and let the access contact know to expect her call. |
| H062-N03 | coordinator · phone | Called the coordinator at Lakemont to see whether the access contact had reached her. She said the patient's coverage came through and the patient is set to start. |
| H062-N04 | nurse · in_person | Stopped at Lakemont. Dr. Ostrander's nurse said that patient is still waiting on approval from the insurer and hasn't started yet. |
| H062-N05 | physician · in_person | Met with Dr. Ostrander and two of his nurses at Lakemont. The nurses asked for monitoring calendars to keep at the office. Dr. Ostrander had no questions. |
| H062-E01 | event · request_submitted | Sent an introduction to the access contact for the benefits check Dr. Ostrander's coordinator asked about. |

### H063 Dr. Celeste Banerjee · Willowmere Cancer Center · R07 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H063-N01 | physician · in_person | Spoke with Dr. Banerjee at Willowmere Cancer Center. Went through the NATALEE results with her using the approved visual aid. She said her clinic has trouble scheduling the extra ECG visits early in treatment and that this makes her hesitant to start patients. Showed her the approved monitoring calendar and walked through how the ECG checks are laid out across the first cycles. |
| H063-N02 ✎ | physician · in_person | Met with Dr. Banerjee and one of her nurses. The nurse asked how other offices fit the ECG and liver test visits into their schedules. Went over the monitoring calendar with her, cycle by cycle. Dr. Banerjee asked for materials that help patients manage side effects at home. Left the patient brochure with Dr. Banerjee. |
| H063-N03 | nurse · phone | Phoned Dr. Banerjee's nurse. She said the monitoring calendars are helping the team plan visits and asked for more copies. |
| H063-N04 | physician · in_person | Brought calendars for the nurses. Dr. Banerjee asked where the label covers the side effects seen in the trial. Showed her the adverse reactions section and the warnings and precautions section of the PI. |

### H064 Dr. Miriam Kessler · Grand Lake Oncology · R07 · challenge · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H064-N01 ✎ | physician · in_person | Visit with Dr. Kessler at Grand Lake Oncology. Reviewed the dosing card with her. She asked that I also meet her nurse practitioner, who sees many of her adjuvant patients. |
| H064-N02 | advanced_practice_provider · in_person | Met Dr. Kessler's nurse practitioner at Grand Lake. Went through the Kisqali adjuvant indication with the approved visual aid. She asked how it differs from abemaciclib's adjuvant indication in terms of which patients each one covers. Told her I'm not able to compare the two products and offered to submit a medical information request on her behalf. She agreed. |
| H064-N03 | advanced_practice_provider · phone | Called Dr. Kessler's nurse practitioner to check that the medical information response had come through. She confirmed she received it. She also mentioned the insurer is asking for a reauthorization for a patient who has been on treatment for about a year, and asked who could help the office's authorization staff with it. Told her I'd have the access contact get in touch. |
| H064-N04 ✎ | physician · in_person | Met with Dr. Kessler and her NP. The nurse practitioner asked where the label covers ECG and liver test monitoring, since she sees many of Dr. Kessler's adjuvant patients; showed her the warnings and precautions section of the PI and the matching pages of the monitoring calendar. Dr. Kessler had nothing new for me. |
| H064-E01 | event · request_submitted | Submitted a medical information request for Dr. Kessler's nurse practitioner on how the Kisqali and abemaciclib adjuvant indications differ. |
| H064-E02 | event · request_submitted | Sent an introduction to the access contact regarding the reauthorization Dr. Kessler's nurse practitioner raised for the office's authorization staff. |

### H065 Dr. Desmond Achterberg · Clearbrook Oncology · R07 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H065-N01 | physician · in_person | Visit with Dr. Achterberg at Clearbrook. Walked him through the approved dosing card: 400 mg once daily with an aromatase inhibitor, 21 days on and 7 days off in 28-day cycles. Left a card with him. |
| H065-N02 ✎ | nurse · in_person | Stopped by Clearbrook and spoke with Dr. Achterberg's nurse at the nurses' station. She asked what the label says about ECG monitoring when patients are on other medicines that can affect heart rhythm. Pointed her to the warnings and precautions section of the PI covering QT prolongation and ECG monitoring, and to the drug interactions section. |
| H065-N03 | physician · in_person | Met with Dr. Achterberg and his charge nurse. The charge nurse asked for dosing cards to hand to new patients. Dr. Achterberg asked for the approved NATALEE summary. Told them I'd drop both off Thursday. |

### H066 Dr. Tamara Ellingsworth · Gulfbreeze Oncology · R08 · challenge · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H066-N01 ✎ | physician · in_person | Saw Dr. Ellingsworth at Gulfbreeze Oncology. Talked her through the NATALEE summary piece, sticking to the adjuvant indication in high-risk stage II and III HR+/HER2- early breast cancer. |
| H066-N02 | coordinator · in_person | Stopped in at Gulfbreeze Oncology and spoke with Dr. Ellingsworth's coordinator. She told me the office has two new adjuvant Kisqali prescriptions that are still waiting on prior authorizations from the insurers. She asked if there was anyone who could help the office move them along. Wrote down her direct line so our access contact can reach her. |
| H066-N03 | office_staff · phone | Called Gulfbreeze for the coordinator. Front desk said she was with a patient. Left a message. |
| H066-N04 | physician · in_person | Met with Dr. Ellingsworth and her nurse navigator at Gulfbreeze Oncology. The navigator asked for Kisqali patient brochures that she can hand out at new-patient visits. Dr. Ellingsworth asked for a copy of the monitoring calendar for the office. Visit was short and I didn't get a chance to ask about the prior authorizations before we wrapped up. |
| H066-E01 | event · request_submitted | Submitted an introduction to the access contact for the prior authorizations raised by Dr. Ellingsworth's coordinator, with her direct line. |

### H067 Dr. Rafael Quintero · Saltmarsh Cancer Center · R08 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H067-N01 ✎ | physician · in_person | Spoke with Dr. Quintero in his office at Saltmarsh Cancer Center. Opened with the NATALEE results on the approved visual aid. He brought up a patient with commercial insurance who is worried about her out-of-pocket cost and asked what kind of help exists for that. Told him our access contact handles those questions and would call his office. |
| H067-N02 | coordinator · in_person | Stopped by Saltmarsh. Dr. Quintero's coordinator mentioned that the patient he'd brought up in January got help with her cost through the manufacturer's support program and has started treatment. |
| H067-N03 | physician · in_person | Quick visit with Dr. Quintero between patients. He asked for dosing cards for his nurses. |
| H067-N04 ✎ | physician · in_person | Met with Dr. Quintero, his nurse practitioner and the practice's financial counselor at Saltmarsh. The financial counselor asked who she should call with coverage questions for new patients going forward; gave her the access contact's details. His NP asked for monitoring calendars for the clinic. Dr. Quintero had no questions. |
| H067-E01 | event · request_submitted | Submitted an introduction to the access contact for the out-of-pocket cost question Dr. Quintero raised about a patient at Saltmarsh Cancer Center. |

### H068 Dr. Beatrice Lumley · Coral Point Oncology · R08 · challenge · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H068-N01 ✎ | physician · in_person | Visit with Dr. Lumley at Coral Point Oncology. Went through the NATALEE data and the adjuvant indication with the approved visual aid. She said a three-year course is a hard sell for her patients, and that she mostly uses abemaciclib for her node-positive patients. No request. |
| H068-N02 | physician · in_person | Stopped in at Coral Point. Dr. Lumley asked for the approved patient brochure that explains treatment length. Left some with her. |
| H068-N03 | coordinator · in_person | Dr. Lumley's coordinator asked who can help with prior authorization paperwork for a new Kisqali patient. Told her I'd ask our access contact to give her a call. |
| H068-N04 ✎ | physician · in_person | Met with Dr. Lumley and her nurse navigator. Reviewed the visual aid with both of them. The navigator asked for an easy way to see which monitoring visit is due in each cycle; showed her how the monitoring calendar lays that out. Dr. Lumley said she is still weighing the three-year course for her patients. |
| H068-E01 | event · request_submitted | Sent an introduction to the access contact regarding the prior authorization paperwork Dr. Lumley's coordinator asked about. |

### H069 Dr. Augustus Penrose · Tidewater Oncology Group · R08 · challenge · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H069-N01 ✎ | physician · in_person | Visit with Dr. Penrose at Tidewater. Gave him the short NATALEE overview from the approved summary. He said the practice's breast tumor board has been discussing which high-risk patients to consider for adjuvant CDK4/6 therapy. |
| H069-N02 | physician · in_person | Saw Dr. Penrose. He said the tumor board hasn't settled anything yet on adjuvant CDK4/6 patients. He asked for the approved dosing card, so I left some with him. |
| H069-N03 ✎ | pharmacist · in_person | Stopped by the Tidewater practice pharmacy and left approved dosing cards with the pharmacist. We were talking about refills when she said a few of their patients on Kisqali needed dose changes after their ECGs. She asked for more monitoring calendars for the pharmacy. |
| H069-N04 | physician · in_person | Met with Dr. Penrose and the practice pharmacist together. The pharmacist asked for more monitoring calendars. Dr. Penrose said the tumor board is still discussing adjuvant CDK4/6 candidates. |

### H070 Dr. Nadia Fairbanks · Bayshore Cancer Associates · R09 · challenge · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H070-N01 ✎ | physician · virtual | Virtual visit with Dr. Fairbanks. Walked her through the approved visual aid on the adjuvant indication for high-risk early breast cancer. |
| H070-N02 ✎ | coordinator · phone | Called Dr. Fairbanks's coordinator to check whether the office needed any materials. She brought up a patient whose first fill is stuck at the specialty pharmacy. She isn't sure whether the hold is on the insurer's side or the pharmacy's. Offered to have our access contact look into it with her. |
| H070-N03 | coordinator · phone | Called the coordinator to see if the office still needed help. She said the fill is still stuck and she still doesn't know why. |
| H070-N04 | physician · virtual | Virtual visit with Dr. Fairbanks and her nurse. Dr. Fairbanks has a new colleague joining the practice and asked for the approved NATALEE summary to pass along. The nurse asked for patient brochures for the office. Told them I'd mail both. |
| H070-E01 | event · request_submitted | Submitted an introduction to the access contact for the specialty pharmacy hold on a patient's first fill that Dr. Fairbanks's coordinator described. |

### H071 Dr. Lorenzo Baptiste · Seagrass Oncology · R09 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H071-N01 ✎ | physician · virtual | Virtual visit with Dr. Baptiste. Put the NATALEE summary up on screen and covered the adjuvant indication with an aromatase inhibitor for HR+/HER2- early breast cancer at high risk of recurrence. He said he uses Kisqali for his metastatic patients, but in early breast cancer he has mostly used abemaciclib. |
| H071-N02 ✎ | physician · in_person | Met with Dr. Baptiste and his nurse at Seagrass. The nurse asked that future visits be virtual, since the office is short-staffed. Dr. Baptiste said he is staying with abemaciclib in the adjuvant setting for now. |
| H071-N03 | physician · virtual | Video call with Dr. Baptiste. He said the practice's treatment pathway lists abemaciclib first for node-positive patients. He asked for the approved NATALEE summary to share with the pathway committee. Sent him copies after the call. |

### H072 Dr. Helena Torvik · Driftwood Oncology · R09 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H072-N01 ✎ | physician · in_person | Visit with Dr. Torvik at Driftwood Oncology. Took her through the dosing card: Kisqali 21 days on, 7 days off, alongside an aromatase inhibitor. She said the liver function monitoring early in treatment worries her because her staff is already stretched thin. Showed her where the monitoring calendar marks the liver test visits, and pointed her to the hepatobiliary toxicity warning in the PI. |
| H072-N02 | nurse · phone | Dr. Torvik's nurse called asking for something to keep at her desk showing how the label's dose-reduction steps are laid out. Mailed her the approved dosing guide. |
| H072-N03 | physician · in_person | Saw Dr. Torvik briefly. Left calendars. |
| H072-N04 | physician · virtual | Virtual check-in with Dr. Torvik. She said the monitoring calendars helped her staff plan the visits. Still cautious on her end. |

### H073 Dr. Everett Mosley · Palm Hollow Cancer Center · R09 · routine · gen-v7-2

| Record | Speaker · channel / status | Text |
|---|---|---|
| H073-N01 | physician · in_person | Quick in-person stop with Dr. Mosley between patients. Nothing new from him. |
| H073-N02 ✎ | coordinator · phone | Dr. Mosley's coordinator returned my call. She said a patient's insurer is asking for documentation of the patient's high-risk features before it will approve adjuvant Kisqali, and she wanted to know who could help her with the paperwork. Told her I'd put her in touch with our access contact by email. |
| H073-N03 | office_staff · in_person | Stopped at Palm Hollow. Front desk told me the practice is now taking rep drop-offs only, and visits are by appointment. |
| H073-N04 ✎ | physician · virtual | Scheduled virtual visit with Dr. Mosley and his office manager. Reviewed the dosing card on screen. Dr. Mosley mentioned the coverage paperwork for that patient went through. Office manager asked how to book the next visit. |
| H073-E01 | event · request_submitted | Sent an introduction to the access contact regarding the coverage paperwork Dr. Mosley's coordinator raised. |

### H074 Dr. Priya Kanwar · Harborline Oncology Associates · R09 · challenge · gen-v7-3

| Record | Speaker · channel / status | Text |
|---|---|---|
| H074-N01 ✎ | physician · in_person | Gave the approved NATALEE presentation at Harborline's clinical staff meeting. Dr. Kanwar was there with her practice partner, Dr. Oduya, and the practice's nurse educator. Covered NATALEE as the trial behind the adjuvant indication and went through the deck in order. Dr. Kanwar asked whether patients without nodal involvement were in the trial. Went back to the study population slide with her and walked through who was enrolled, including stage IIA node-negative patients with grade 3 disease, or grade 2 with additional high-risk features. Dr. Oduya asked how long treatment lasts. Showed him the treatment duration on the slide: 3 years, or until recurrence or unacceptable toxicity. Near the end the nurse educator asked for patient materials she can use when she teaches new patients. Told her I would bring brochures and monitoring calendars on the next visit. |
| H074-N02 ✎ | nurse · in_person | Dropped off brochures and monitoring calendars for Harborline's nurse educator, per her request at the staff meeting. She sees every patient starting an oral cancer medicine before the first dose. She asked how the brochure lays out the 21 days on, 7 days off schedule so she can walk patients through it. Went through that page of the brochure with her. She asked for more calendars to have on hand for future teaching visits. |
| H074-N03 ✎ | nurse · phone | Called the nurse educator at Harborline to check on her calendar supply. She asked where the label covers other medicines patients should avoid while taking Kisqali. Pointed her to the drug interactions section of the PI. |

### H075 Dr. Martin Oduya · Harborline Oncology Associates · R09 · challenge · gen-v7-3

| Record | Speaker · channel / status | Text |
|---|---|---|
| H075-N01 | physician · in_person | At Harborline today. Dr. Oduya stopped me after I finished with the nurse educator. First one-on-one with him. He said most of his patients have lung or GI cancers but he sees some breast cancer patients. Asked for the approved dosing card and the patient brochure; left both with him. |
| H075-N02 | coordinator · phone | Phone call to Harborline. Front desk put me through to the coordinator who works with Dr. Oduya. She said the insurer sent back the prior authorization for one of his patients starting adjuvant Kisqali and is asking for the pathology report. She wanted to know who could help her with it. Gave her our access contact's details and let her know they would call her. |
| H075-N03 ✎ | physician · in_person | Ran into Dr. Oduya in the hallway at Harborline. He mentioned that the patient his coordinator spoke to me about has started treatment. No other questions. |
| H075-E01 | event · request_submitted | Sent an introduction to the access contact regarding the prior authorization Dr. Oduya's coordinator asked about. |

### H076 Dr. Nora Halvorsen · Cedar Bend Hematology & Oncology · R05 · challenge · gen-v7-3

| Record | Speaker · channel / status | Text |
|---|---|---|
| H076-N01 ✎ | physician · in_person | Visit with Dr. Halvorsen at Cedar Bend. Went through the NATALEE results with the approved visual aid, the phase III trial behind the adjuvant indication with an aromatase inhibitor, and took her through the pages on who was enrolled and how long treatment lasts. She asked for patient brochures her nurses can keep on hand for new patients. Left a supply with her for the nursing staff. |
| H076-N02 | physician · in_person | Caught Dr. Ferraro between patients at Cedar Bend. He asked for patient brochures for his nurses. Left a stack with him. |
| H076-N03 ✎ | physician · virtual | Virtual visit with Dr. Halvorsen. Quick review of the dosing card. She mentioned it had been a while since we last spoke. No questions. |

### H077 Dr. Samuel Ferraro · Cedar Bend Hematology & Oncology · R05 · challenge · gen-v7-3

| Record | Speaker · channel / status | Text |
|---|---|---|
| H077-N01 | physician · in_person | Saw Dr. Ferraro at Cedar Bend. Went over the approved dosing card with him. He mentioned he has used abemaciclib for most of his adjuvant patients so far. No requests. |
| H077-N02 | nurse · phone | Correction to my March 11 call note: it was saved under Dr. Halvorsen's account by mistake. The brochure request in that note was Dr. Ferraro's. Called Dr. Ferraro's nurse today to check that the brochures got to her, and she said they did. |
| H077-N03 ✎ | physician · in_person | Met with Dr. Ferraro and his nurse practitioner at Cedar Bend. The NP asked for monitoring calendars to give new patients, so I left a few with her. Dr. Ferraro wanted to know where the label covers QT prolongation. Walked him through the warnings and precautions section of the PI. |
