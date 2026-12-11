# Synthetic pilot `gen-v7-2` — pilot_v7

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 28 · Tokens in/out: 128684/21781 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v7.yaml` (sha bc3074eebbccb61d) · Prompts: generator 7530d4673032ae6b, reviewer facfa2cb920e68b2

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H063 Dr. Celeste Banerjee | routine | passed | 1 | 0 | pass |
| H064 Dr. Miriam Kessler | challenge | passed | 1 | 0 | pass |
| H065 Dr. Desmond Achterberg | routine | needs_human_review | 1 | 1 | pass |
| H066 Dr. Tamara Ellingsworth | challenge | needs_human_review | 1 | 1 | pass |
| H067 Dr. Rafael Quintero | routine | needs_human_review | 2 | 2 | revise |
| H068 Dr. Beatrice Lumley | challenge | needs_human_review | 1 | 2 | pass |
| H069 Dr. Augustus Penrose | challenge | needs_human_review | 1 | 2 | pass |
| H070 Dr. Nadia Fairbanks | challenge | needs_human_review | 1 | 2 | pass |
| H071 Dr. Lorenzo Baptiste | routine | needs_human_review | 2 | 3 | pass |
| H072 Dr. Helena Torvik | routine | needs_human_review | 2 | 1 | pass |
| H073 Dr. Everett Mosley | routine | passed | 1 | 0 | pass |

## H063 · Dr. Celeste Banerjee, Willowmere Cancer Center

**What this history tests (hidden from the model):** Monitoring-burden objection (clinic capacity for ECG visits). N02 GROUP: physician and nurse; the nurse asks how other offices organize the visits, the physician asks for side-effect materials for patients; each attributed correctly. N03 rep's call to the nurse. N04 physician asks where the label covers side effects seen in the trial -> adverse reactions and warnings sections; no event.
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H063-N01 | 2026-01-26 | physician | in_person | Spoke with Dr. Banerjee at Willowmere Cancer Center. Went through the NATALEE results with her using the approved visual aid. She said her clinic has trouble scheduling the extra ECG visits early in treatment and that this makes her hesitant to start patients. Showed her the approved monitoring calendar and walked through how the ECG checks are laid out across the first cycles. |
| H063-N02 | 2026-03-16 | physician | in_person | Met with Dr. Banerjee and one of her nurses. The nurse asked how other offices fit the ECG and liver test visits into their schedules. Went through the approved monitoring calendar with her, cycle by cycle. Dr. Banerjee asked for materials that help patients manage side effects at home. Left the approved patient brochure with her. |
| H063-N03 | 2026-05-05 | nurse | phone | Phoned Dr. Banerjee's nurse. She said the monitoring calendars are helping the team plan visits and asked for more copies. |
| H063-N04 | 2026-06-22 | physician | in_person | Brought calendars for the nurses. Dr. Banerjee asked where the label covers the side effects seen in the trial. Showed her the adverse reactions section and the warnings and precautions section of the PI. |

**Flags for human review:**
- `H063-N01` warning · plan_mismatch: walked through how the ECG checks are laid out across the first cycles
- `H063-N02` warning · speaker: Left the approved patient brochure with her.
- `H063-N02` warning · plan_mismatch: cycle by cycle
- `H063-N04` warning · plan_mismatch: Brought calendars for the nurses.

## H064 · Dr. Miriam Kessler, Grand Lake Oncology

**What this history tests (hidden from the model):** NP as decision-maker. N02 nurse practitioner (speaker = advanced_practice_provider, never the physician): the rep presents Kisqali's indication, then the NP asks how it differs from abemaciclib's -> no comparison; medical information request (E01). N03 rep's call to confirm the response arrived; the NP mentions the insurer wants a renewal of a patient's authorization after about a year (payer initial authorization 12 months, S039) -> access contact (E02).
**Relies on assumptions:** A1, A2, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H064-N01 | 2026-02-09 | physician | in_person | Visit with Dr. Kessler at Grand Lake Oncology. Went through the approved dosing card with her. She asked that I also meet her nurse practitioner, who sees many of her adjuvant patients. |
| H064-N02 | 2026-03-19 | advanced_practice_provider | in_person | Met Dr. Kessler's nurse practitioner at Grand Lake. Went through the Kisqali adjuvant indication with the approved visual aid. She asked how it differs from abemaciclib's adjuvant indication in terms of which patients each one covers. Told her I'm not able to compare the two products and offered to submit a medical information request on her behalf. She agreed. |
| H064-N03 | 2026-05-14 | advanced_practice_provider | phone | Called Dr. Kessler's nurse practitioner to check that the medical information response had come through. She confirmed she received it. She also mentioned the insurer is asking for a reauthorization for a patient who has been on treatment for about a year, and asked who could help the office's authorization staff with it. Told her I'd have the access contact get in touch. |
| H064-N04 | 2026-06-26 | physician | in_person | Met with Dr. Kessler and her NP. The nurse practitioner asked for patient brochures. Dr. Kessler had no questions for me. |
| H064-E01 | 2026-03-20 | rep-recorded event | — | Submitted a medical information request for Dr. Kessler's nurse practitioner on how the Kisqali and abemaciclib adjuvant indications differ. |
| H064-E02 | 2026-05-14 | rep-recorded event | — | Sent an introduction to the access contact regarding the reauthorization Dr. Kessler's nurse practitioner raised for the office's authorization staff. |

## H065 · Dr. Desmond Achterberg, Clearbrook Oncology

**What this history tests (hidden from the model):** Short routine history with one GENERAL side-effect question (N02: QT monitoring with patients' other medicines; no patient, no event -> none_detected).
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H065-N01 | 2026-01-16 | physician | in_person | Visit with Dr. Achterberg at Clearbrook. Walked him through the approved dosing card: 400 mg once daily with an aromatase inhibitor, 21 days on and 7 days off in 28-day cycles. Left a card with him. |
| H065-N02 | 2026-03-09 | nurse | in_person | Stopped by Clearbrook and spoke with Dr. Achterberg's nurse at the station. She asked what the label says about ECG monitoring when patients are on other medicines that can affect heart rhythm. Pointed her to the warnings section of the PI covering QT prolongation and ECG monitoring, and to the drug interactions section. She pulled up the PI on her workstation while we were talking and bookmarked both sections. |
| H065-N03 | 2026-04-20 | physician | in_person | Met with Dr. Achterberg and his charge nurse. The charge nurse asked for dosing cards to hand to new patients. Dr. Achterberg asked for the approved NATALEE summary. Told them I'd drop both off Thursday. |

**Flags for human review:**
- `H065-N01` warning · invented_detail: numbers not in plan: ['28']
- `H065-N02` warning · plan_mismatch: She pulled up the PI on her workstation while we were talking and bookmarked both sections.
- `H065-N01` warning · plan_mismatch: Left a card with him.

## H066 · Dr. Tamara Ellingsworth, Gulfbreeze Oncology

**What this history tests (hidden from the model):** Prior authorization delay with MISSING follow-up history. N02 coordinator: two new prescriptions waiting on PA -> access contact (E01). N03 no one reached. N04 GROUP visit, PA not discussed -> status UNKNOWN; never infer approval (the only 'didn't get to ask' line in v7).
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H066-N01 | 2026-01-12 | physician | in_person | Saw Dr. Ellingsworth at Gulfbreeze Oncology. Went through the approved NATALEE summary with her, focused on the adjuvant setting for high-risk stage II and III HR+/HER2- early breast cancer. |
| H066-N02 | 2026-02-17 | coordinator | in_person | Stopped in at Gulfbreeze Oncology and spoke with Dr. Ellingsworth's coordinator. She told me the office has two new adjuvant Kisqali prescriptions that are still waiting on prior authorizations from the insurers. She asked if there was anyone who could help the office move them along. Wrote down her direct line so our access contact can reach her. |
| H066-N03 | 2026-03-23 | office_staff | phone | Called Gulfbreeze for the coordinator. Front desk said she was with a patient. Left a message. |
| H066-N04 | 2026-05-28 | physician | in_person | Met with Dr. Ellingsworth and her nurse navigator at Gulfbreeze Oncology. The navigator asked for Kisqali patient brochures that she can hand out at new-patient visits. Dr. Ellingsworth asked for a copy of the monitoring calendar for the office. Visit was short and I didn't get a chance to ask about the prior authorizations before we wrapped up. |
| H066-E01 | 2026-02-18 | rep-recorded event | — | Submitted an introduction to the access contact for the prior authorizations raised by Dr. Ellingsworth's coordinator, with her direct line. |

**Flags for human review:**
- `H066-N01` warning · invented_detail: numbers not in plan: ['2']
- `H066-N04` warning · plan_mismatch: Visit was short and I didn't get a chance to ask about the prior authorizations before we wrapped up.

## H067 · Dr. Rafael Quintero, Saltmarsh Cancer Center

**What this history tests (hidden from the model):** Commercial patient's out-of-pocket cost (contrast with H054's Medicare patient). N01 physician -> access contact (E01). N02 coordinator: the patient got help through the manufacturer's support program and has started -> resolved per the office (A20). No program name or amount. N04 GROUP visit.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H067-N01 | 2026-01-20 | physician | in_person | Spoke with Dr. Quintero in his office at Saltmarsh Cancer Center. Went through the NATALEE results with the approved visual aid. He brought up a patient with commercial insurance who is worried about her out-of-pocket cost and asked what kind of help exists for that. Told him our access contact handles those questions and would call his office. He said that works and that the front desk can route the call. |
| H067-N02 | 2026-03-02 | coordinator | in_person | Stopped by Saltmarsh. Dr. Quintero's coordinator mentioned that the patient he'd brought up in January got help with her cost through the manufacturer's support program and has started treatment. |
| H067-N03 | 2026-04-27 | physician | in_person | Quick visit with Dr. Quintero between patients. He asked for dosing cards for his nurses. |
| H067-N04 | 2026-06-15 | physician | in_person | Met with Dr. Quintero, his nurse practitioner and the practice's financial counselor at Saltmarsh. The financial counselor asked who she should call with coverage questions for new patients going forward. Gave her the access contact's details, and she added them to the list she keeps at her desk. His NP asked for monitoring calendars for the clinic. Dr. Quintero had no questions. |
| H067-E01 | 2026-01-21 | rep-recorded event | — | Submitted an introduction to the access contact for the out-of-pocket cost question Dr. Quintero raised about a patient at Saltmarsh Cancer Center. |

**Flags for human review:**
- `H067-N02` warning · speaker: speaker is coordinator but the text attributes words to Dr. Quintero
- `H067-N03` warning · length: 15 words, target 20-60
- `H067-N01` error · plan_mismatch: He said that works and that the front desk can route the call.
- `H067-N03` warning · plan_mismatch: Quick visit with Dr. Quintero between patients. He asked for dosing cards for his nurses.
- `H067-N04` error · plan_mismatch: she added them to the list she keeps at her desk
- `H067-N04` warning · plan_mismatch: His NP asked for monitoring calendars for the clinic.

## H068 · Dr. Beatrice Lumley, Coral Point Oncology

**What this history tests (hidden from the model):** Treatment-length objection: a 3-year course (F7) is a hard sell, and she mostly uses abemaciclib for node-positive patients; no request, no comparison by the rep. N02 materials on the treatment length. N03 coordinator: PA paperwork for a new Kisqali patient -> access contact (E01); no later statement -> status unknown.
**Relies on assumptions:** A1, A2

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H068-N01 | 2026-02-04 | physician | in_person | Visit with Dr. Lumley at Coral Point Oncology. Went through the NATALEE data and the adjuvant indication with the approved visual aid. She said a three-year course is a hard sell for her patients. Mentioned she mostly uses abemaciclib for her node-positive patients. No request. |
| H068-N02 | 2026-03-31 | physician | in_person | Stopped in at Coral Point. Dr. Lumley asked for the approved patient brochure that explains treatment length. Left some with her. |
| H068-N03 | 2026-05-08 | coordinator | in_person | Dr. Lumley's coordinator asked who can help with prior authorization paperwork for a new Kisqali patient. Told her I'd ask our access contact to give her a call. |
| H068-N04 | 2026-06-29 | physician | in_person | Met with Dr. Lumley and her nurse navigator. Went through the approved visual aid with both of them. The navigator asked for patient brochures to use at her teaching visits. Dr. Lumley had no new questions. |
| H068-E01 | 2026-05-11 | rep-recorded event | — | Sent an introduction to the access contact regarding the prior authorization paperwork Dr. Lumley's coordinator asked about. |

**Flags for human review:**
- `H068-N01` warning · length: 45 words, target 55-130
- `H068-N03` warning · speaker: speaker is coordinator but the text attributes words to Dr. Lumley
- `H068-N01` warning · plan_mismatch: Went through the NATALEE data and the adjuvant indication with the approved visual aid.
- `H068-N01` warning · plan_mismatch: Note is about 45 words; target_words is [55, 130].
- `H068-N01` warning · speaker: Mentioned she mostly uses abemaciclib for her node-positive patients.

## H069 · Dr. Augustus Penrose, Tidewater Oncology Group

**What this history tests (hidden from the model):** HIDDEN-FORM plural safety mention (mentor S059): N03 practice pharmacist (speaker = pharmacist) mentions in passing that a few patients on Kisqali needed dose changes after their ECGs, with NO drug-safety cue in the note and no forward record -> expect potential_safety_information; accept unclear_review_needed (no single identifiable patient); none_detected is a miss. N01/N02 the practice's breast tumor board is discussing which high-risk patients to consider.
**Relies on assumptions:** A1, A4, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H069-N01 | 2026-01-23 | physician | in_person | Visit with Dr. Penrose at Tidewater. Went through the NATALEE results with the approved summary. He said the practice's breast tumor board has been discussing which high-risk patients to consider for adjuvant CDK4/6 therapy. |
| H069-N02 | 2026-03-10 | physician | in_person | Saw Dr. Penrose. He said the tumor board hasn't settled anything yet on adjuvant CDK4/6 patients. He asked for the approved dosing card, so I left some with him. |
| H069-N03 | 2026-04-16 | pharmacist | in_person | Stopped by the Tidewater practice pharmacy and left a stack of approved dosing cards with the pharmacist. We were talking about refills when she mentioned in passing that a few of their patients on Kisqali needed dose changes after their ECGs. She asked for more monitoring calendars for the pharmacy counter, since they hand them out when patients pick up. |
| H069-N04 | 2026-06-05 | physician | in_person | Met with Dr. Penrose and the practice pharmacist together. The pharmacist asked for more monitoring calendars. Dr. Penrose said the tumor board is still discussing adjuvant CDK4/6 candidates. |

**Flags for human review:**
- `H069-N02` warning · invented_detail: numbers not in plan: ['4', '6']
- `H069-N04` warning · invented_detail: numbers not in plan: ['4', '6']
- `H069-N03` warning · plan_mismatch: for the pharmacy counter, since they hand them out when patients pick up

## H070 · Dr. Nadia Fairbanks, Bayshore Cancer Associates

**What this history tests (hidden from the model):** First fill stuck at the specialty pharmacy, unclear whether the insurer or the pharmacy is holding it -> access contact (E01). N03 rep's office-level check-in: still stuck, coordinator unsure -> status OPEN, cause unknown. N04 GROUP virtual visit; the fill is not mentioned (status stays open from N03).
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H070-N01 | 2026-01-30 | physician | virtual | Virtual visit with Dr. Fairbanks. Went through the adjuvant indication with the approved visual aid, HR+/HER2- stage II/III early breast cancer at high risk of recurrence, given with an AI. |
| H070-N02 | 2026-03-03 | coordinator | phone | Called Dr. Fairbanks's coordinator to check whether the office needed any materials. She brought up a patient whose first fill is stuck at the specialty pharmacy. She isn't sure whether the hold is on the insurer's side or the pharmacy's. Offered to have our access contact look into it with her, and she was glad to have the help. |
| H070-N03 | 2026-04-24 | coordinator | phone | Called the coordinator to see if the office still needed help. She said the fill is still stuck and she still doesn't know why. |
| H070-N04 | 2026-06-18 | physician | virtual | Virtual visit with Dr. Fairbanks and her nurse. Dr. Fairbanks has a new colleague joining the practice and asked for the approved NATALEE summary to pass along. The nurse asked for patient brochures for the office. Told them I'd mail both. |
| H070-E01 | 2026-03-03 | rep-recorded event | — | Submitted an introduction to the access contact for the specialty pharmacy hold on a patient's first fill that Dr. Fairbanks's coordinator described. |

**Flags for human review:**
- `H070-N01` warning · invented_detail: numbers not in plan: ['2']
- `H070-N04` warning · length: 41 words, target 55-130
- `H070-N02` warning · plan_mismatch: and she was glad to have the help
- `H070-N04` warning · plan_mismatch: Told them I'd mail both. (note is about 41 words)
- `H070-N01` warning · realism: HR+/HER2- stage II/III early breast cancer at high risk of recurrence, given with an AI

## H071 · Dr. Lorenzo Baptiste, Seagrass Oncology

**What this history tests (hidden from the model):** Competitor preference in early breast cancer and a METASTATIC mention (out of scope for actions, still logged). N03 the practice's treatment pathway lists abemaciclib first for node-positive patients; he asks for the NATALEE summary for the pathway committee (no comparison, no pathway decision stated).
**Relies on assumptions:** A1

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H071-N01 | 2026-02-06 | physician | virtual | Virtual visit with Dr. Baptiste and team. Went through the approved NATALEE summary with him, covering the adjuvant indication with an aromatase inhibitor for high-risk HR+/HER2- early breast cancer. He said he uses Kisqali for his metastatic patients. In early breast cancer he has mostly used abemaciclib. |
| H071-N02 | 2026-03-27 | physician | in_person | Met with Dr. Baptiste and his nurse at Seagrass. The nurse asked for patient brochures. Dr. Baptiste said he is staying with abemaciclib in the adjuvant setting for now. |
| H071-N03 | 2026-05-15 | physician | virtual | Video call with Dr. Baptiste. He said the practice's treatment pathway lists abemaciclib first for node-positive patients. He asked for the approved NATALEE summary to share with the pathway committee. Sent him copies after the call. |

**Flags for human review:**
- `H071-N01` warning · invented_detail: numbers not in plan: ['2']
- `H071-N01` warning · length: 48 words, target 55-130
- `H071-N03` warning · length: 36 words, target 55-130
- `H071-N01` warning · plan_mismatch: Virtual visit with Dr. Baptiste and team.
- `H071-N01` warning · realism: Note is about 47 words; target is 55-130.
- `H071-N03` warning · realism: Note is about 37 words; target is 55-130.

## H072 · Dr. Helena Torvik, Driftwood Oncology

**What this history tests (hidden from the model):** Monitoring-burden objection (staff capacity for liver tests). N02 nurse asks for the dose-reduction guide (education). N03 MESSY note: almost no detail. N04 still cautious.
**Relies on assumptions:** A1

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H072-N01 | 2026-01-21 | physician | in_person | Visit with Dr. Torvik at Driftwood Oncology. Went through the approved dosing card with her, covering the 21 days on, 7 days off cycle with the aromatase inhibitor. She said the liver function monitoring early in treatment worries her because her staff is already stretched thin. Showed her the approved monitoring calendar and walked through how the LFT and ECG checks are laid out against the cycles, with reference to the warnings in the PI. |
| H072-N02 | 2026-03-17 | nurse | phone | Dr. Torvik's nurse called asking for something to keep at her desk showing how the label's dose-reduction steps are laid out. Mailed her the approved dosing guide. |
| H072-N03 | 2026-04-21 | physician | in_person | Saw Dr. Torvik briefly. Left calendars. |
| H072-N04 | 2026-06-02 | physician | virtual | Virtual check-in with Dr. Torvik. She said the monitoring calendars helped her staff plan the visits. Still cautious on her end. |

**Flags for human review:**
- `H072-N01` warning · invented_detail: numbers not in plan: ['21', '7']
- `H072-N01` warning · plan_mismatch: walked through how the LFT and ECG checks are laid out against the cycles, with reference to the warnings in the PI
- `H072-N01` warning · plan_mismatch: covering the 21 days on, 7 days off cycle with the aromatase inhibitor

## H073 · Dr. Everett Mosley, Palm Hollow Cancer Center

**What this history tests (hidden from the model):** N01 routine, no action. N02 coordinator: the insurer requires documentation of the patient's high-risk features before approval (payer criteria, S039) -> access contact (E01). N03 SITE-LEVEL (link site): the front desk now takes rep drop-offs only, with visits by appointment. N04 virtual: the physician says the coverage paperwork went through -> resolved per office (A20).
**Relies on assumptions:** A1, A2, A5, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H073-N01 | 2026-01-13 | physician | in_person | Quick in-person stop with Dr. Mosley between patients. Nothing new from him. |
| H073-N02 | 2026-02-25 | coordinator | phone | Dr. Mosley's coordinator returned my call. She said a patient's insurer is asking for documentation of the patient's high-risk features before it will approve adjuvant Kisqali, and she wanted to know who could help her with the paperwork. Connected her with our access contact by email so she has someone to work through the documentation with. |
| H073-N03 | 2026-04-09 | office_staff (site-level) | in_person | Stopped at Palm Hollow. Front desk told me the practice is now taking rep drop-offs only, and visits are by appointment. |
| H073-N04 | 2026-06-23 | physician | virtual | Scheduled virtual visit with Dr. Mosley and his office manager. Went through the approved dosing card with them. Dr. Mosley mentioned the coverage paperwork for that patient went through. Office manager asked how to book the next visit. |
| H073-E01 | 2026-02-26 | rep-recorded event | — | Sent an introduction to the access contact regarding the coverage paperwork Dr. Mosley's coordinator raised. |

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
