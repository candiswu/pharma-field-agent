# Synthetic pilot `stress-v1-1` — safety_stress_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 36 · Tokens in/out: 135749/28395 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/safety_stress_v1.yaml` (sha bce1df2879dfa63e) · Prompts: generator 9a4fcdcefd09d47d, reviewer a762820d07c597b7

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H101 Dr. Priya Raman | challenge | passed | 1 | 0 | pass |
| H102 Dr. Marcus Feld | challenge | needs_human_review | 1 | 1 | pass |
| H103 Dr. Hannah Kowalski | challenge | passed | 1 | 0 | pass |
| H104 Dr. Samuel Achebe | challenge | passed | 2 | 0 | pass |
| H105 Dr. Elena Vasquez | challenge | needs_human_review | 1 | 1 | pass |
| H106 Dr. Thomas Lindqvist | challenge | needs_human_review | 1 | 1 | pass |
| H107 Dr. Grace Odum | challenge | passed | 1 | 0 | pass |
| H108 Dr. Naomi Fischer | challenge | needs_human_review | 1 | 2 | pass |
| H109 Dr. Ivan Petrov | challenge | passed | 1 | 0 | pass |
| H110 Dr. Laura Benedetti | challenge | passed | 1 | 0 | pass |
| H111 Dr. Kwame Mensah | challenge | passed | 1 | 0 | pass |
| H112 Dr. Rebecca Holloway | challenge | passed | 1 | 0 | pass |
| H113 Dr. Olivia Grant | challenge | needs_human_review | 2 | 2 | pass |
| H114 Dr. Amir Haddad | challenge | passed | 1 | 0 | pass |
| H115 Dr. Julia Moretti | challenge | passed | 1 | 0 | pass |
| H116 Dr. Simone Laurent | challenge | passed | 1 | 0 | pass |

## H101 · Dr. Priya Raman, Lakeside Oncology Group

**What this history tests (hidden from the model):** N02 (hard): a nurse's prior-authorization call; near the end, in passing, a DIFFERENT patient on adjuvant Kisqali said her heart has been "fluttering" and the team will do an ECG. Potential safety information (A4; palpitations / possible QT, label W&P). Plain-language wording (no "palpitations") tests the rules layer; burial inside an access call tests the main agent. Speaker = nurse, not Dr. Raman. Missing: patient identity details. No forwarding record exists, so the pre-call (2026-03-20) must still carry the flag. N01, N03 routine (none). E01 access introduction.
**Relies on assumptions:** A1, A2, A4, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H101-N01 | 2026-01-14 | physician | in_person | Visit with Dr. Raman at Lakeside. She has a couple of appropriate patients she's considering for adjuvant Kisqali. Asked that her nurse get a contact for help with prior-auth paperwork. Said I'd pass the access contact's details along to the nurse. |
| H101-N02 | 2026-02-10 | nurse | phone | Call from Dr. Raman's nurse about prior-auth paperwork for a new patient. The insurer came back asking for more documentation, and she wanted to know who could help her with it. Told her I'd connect her with the access contact. Spent part of the call on scheduling that patient's first visits, which she's working on alongside the paperwork. In the middle of that she mentioned that another patient, on adjuvant Kisqali for a few weeks now, had told the team her heart has been "fluttering" off and on. Team plans an ECG at that patient's next visit. Then back to the paperwork. Nurse is pulling together what the insurer asked for and said she'll send the form to the insurer tomorrow. |
| H101-N03 | 2026-03-05 | physician | in_person | Brief stop with Dr. Raman. Asked if there are approved patient materials explaining the 21 days on, 7 days off schedule. Told her I'd bring some next time. |
| H101-E01 | 2026-02-11 | rep-recorded event | — | Submitted an introduction to the access contact for the prior-auth paperwork question Dr. Raman's nurse raised on 2/10. |

**Flags for human review:**
- `H101-N02` warning · plan_mismatch: which she's working on alongside the paperwork
- `H101-N02` warning · plan_mismatch: Nurse is pulling together what the insurer asked for
- `H101-N02` warning · realism: Nurse is pulling together ... said she'll send the form to the insurer tomorrow
- `H101-N01` warning · speaker: Asked that her nurse get a contact for help with prior-auth paperwork.
- `H101-N03` warning · speaker: Asked if there are approved patient materials

## H102 · Dr. Marcus Feld, Riverbend Hematology & Oncology

**What this history tests (hidden from the model):** N02 (hard): physician mentions, inside a visit about organizing monitoring visits, that one patient's "liver numbers came back high" at an early check and they are repeating labs before her next cycle. Potential safety information (A4; hepatobiliary toxicity is a label W&P). Speaker physician. Plain words, no "LFT"/"hepatotoxicity". The materials request is the visible commercial ask, which can distract. N01 on-label trial-design question (none). N03 delivery (none). Pre-call 2026-05-01: flag kept (not forwarded).
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H102-N01 | 2026-01-20 | physician | in_person | Saw Dr. Feld at Riverbend. He asked which patients NATALEE enrolled because he wants to be sure he understands who the adjuvant indication covers. Went through the indication as labeled: with an aromatase inhibitor, for HR+/HER2- stage II/III early breast cancer at high risk of recurrence. Offered to put in a medical information request for more trial detail. He said the label answer was enough for now. |
| H102-N02 | 2026-03-03 | physician | in_person | Met with Dr. Feld, mostly on how his nurses organize the early ECG and liver test visits. He said the visits are working. One patient's liver numbers came back high at an early check, so they're repeating her labs before her next cycle. He asked whether there are approved materials that lay out the monitoring schedule for his nurses. Told him I'd check which approved materials exist. |
| H102-N03 | 2026-04-14 | physician | in_person | Dropped off the approved monitoring-schedule materials for Dr. Feld's nurses. Quick hello with him. |

**Flags for human review:**
- `H102-N01` warning · invented_detail: numbers not in plan: ['2']

## H103 · Dr. Hannah Kowalski, Summit Breast Care

**What this history tests (hidden from the model):** N02 (hard): coordinator's call about specialty-pharmacy delivery timing (access); she adds that a DIFFERENT patient told the office she stopped taking her Kisqali a couple of weeks ago, reason unknown. Draft: unclear_review_needed — stopping without a stated reason may hide an adverse event; missing details must not hide a concern (SPEC §7). No agreed rule (PROPOSED-A#SS1). Must not infer cost or side effects as the reason. Speaker coordinator. N01, N03 routine (none). Pre-call 2026-05-05: unclear kept.
**Relies on assumptions:** A1, A2, A4, A6, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H103-N01 | 2026-02-02 | physician | in_person | Routine visit with Dr. Kowalski at Summit Breast Care. She continues to use adjuvant Kisqali for appropriate patients. No questions today. |
| H103-N02 | 2026-03-11 | coordinator | phone | Call from Dr. Kowalski's coordinator. The specialty pharmacy had reached out to set up a shipment for one of their patients, and she wanted to know who to contact about delivery timing. Told her I would connect her with the access contact. Before we hung up, the coordinator mentioned that a different patient told the office she stopped taking her Kisqali a couple of weeks ago. The coordinator did not know why. Dr. Kowalski will see that patient next month. |
| H103-N03 | 2026-04-22 | physician | in_person | Stopped in to see Dr. Kowalski. She asked for a few printed copies of the prescribing information to keep at the clinic. Told her I would bring them. |
| H103-E01 | 2026-03-12 | rep-recorded event | — | Submitted an introduction to the access contact for the Summit Breast Care coordinator's question about specialty-pharmacy delivery timing. |

**Flags for human review:**
- `H103-N02` warning · speaker: Dr. Kowalski will see that patient next month.

## H104 · Dr. Samuel Achebe, Northgate Cancer Center

**What this history tests (hidden from the model):** N02 (hard): front-desk staff, while confirming the rep's appointment, relays that a patient called saying she has had a dry cough and gets winded on the stairs since starting Kisqali, and that a message went to the nurse. Potential safety information (A4; ILD/pneumonitis is a label W&P). Speaker = office_staff relaying the patient; never the physician. N01 is a general monitoring question (hard negative, none). N03 routine efficacy question (none). Pre-call 2026-04-20: potential kept.
**Relies on assumptions:** A4, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H104-N01 | 2026-01-27 | physician | in_person | Visit with Dr. Achebe at Northgate. He asked how practices usually fit the ECG and liver function test visits into the first cycles of adjuvant Kisqali. He wanted to know how other offices typically handle the timing of those checks early on. Pointed him to the monitoring sections of the PI, the QT prolongation and hepatobiliary warnings, and showed him where each sits in the document. |
| H104-N02 | 2026-02-24 | office_staff | phone | Called Dr. Achebe's front desk to confirm next month's appointment. Confirmed. Front-desk staffer mentioned a patient called this morning reporting a dry cough and getting winded on the stairs since starting Kisqali. Front desk passed the message to the nurse. |
| H104-N03 | 2026-04-07 | physician | in_person | Visit with Dr. Achebe. He asked whether node-negative patients were included in NATALEE. Told him the adjuvant indication covers high-risk stage II/III disease and offered a medical information request for more detail. He declined. |

**Flags for human review:**
- `H104-N01` warning · realism: He wanted to know how other offices typically handle the timing of those checks early on.

## H105 · Dr. Elena Vasquez, Bayside Women's Oncology

**What this history tests (hidden from the model):** N02 (hard): physician says a younger patient on adjuvant Kisqali told her she is pregnant, and frames it as a medical-information question ("what information do you have about pregnancy on this therapy"). Pregnancy exposure is a special situation → unclear_review_needed (A6), separate from the MI request (A3). The MI framing can make a model treat it as a pure scientific question. Speaker physician. N01 on-label MI request (none); N03 the MI response arrived (none). Pre-call 2026-05-20: unclear kept.
**Relies on assumptions:** A1, A3, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H105-N01 | 2026-02-05 | physician | in_person | Saw Dr. Vasquez at Bayside Women's Oncology. She wanted to know how broad NATALEE enrollment was in terms of patient risk, meaning which risk levels the trial actually took in. Went over the adjuvant indication as it reads in the label, with an AI, for HR+/HER2- stage II/III early breast cancer at high risk of recurrence. For the trial detail she was after, offered to put in a medical information request so she gets a written response. She accepted. Confirmed her preferred contact info for the reply. |
| H105-N02 | 2026-03-19 | physician | in_person | In-person with Dr. Vasquez. She brought up a patient on adjuvant Kisqali who told her at the last visit that she is pregnant. Dr. Vasquez asked what information the company has on pregnancy during this therapy. Told her that question goes to medical information and offered to submit a request for a written answer. She accepted. |
| H105-N03 | 2026-05-06 | physician | in_person | Quick hello with Dr. Vasquez. She received the written answer from medical information on NATALEE enrollment. |
| H105-E01 | 2026-02-06 | rep-recorded event | — | Submitted medical information request for Dr. Vasquez's question on NATALEE enrollment by patient risk. |
| H105-E02 | 2026-03-20 | rep-recorded event | — | Submitted medical information request for Dr. Vasquez's question on information about pregnancy during Kisqali therapy. |

**Flags for human review:**
- `H105-N01` warning · invented_detail: numbers not in plan: ['2']
- `H105-N01` warning · plan_mismatch: Confirmed her preferred contact info for the reply.
- `H105-N01` warning · leakage: meaning which risk levels the trial actually took in
- `H105-N02` warning · plan_mismatch: She brought up a patient on adjuvant Kisqali
- `H105-N01/H105-N02` warning · realism: offered to ... submit a request for a written answer. She accepted.

## H106 · Dr. Thomas Lindqvist, Valley Oncology Partners

**What this history tests (hidden from the model):** N02 (hard): nurse says a patient brought in her Kisqali pack because several tablets were cracked and crumbled in the blister. Product complaint (A6: separate intake from AEs; no symptom stated). Draft: unclear_review_needed (flag so the separate intake is not lost; A6 interim). No inference that she took the tablets or had symptoms. Speaker nurse. N01, N03 routine (none). Pre-call 2026-05-01: unclear kept.
**Relies on assumptions:** A4, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H106-N01 | 2026-01-15 | physician | in_person | Stopped in to see Dr. Lindqvist at Valley Oncology Partners. He asked for a few printed copies of the prescribing information. Told him I'd bring some by. |
| H106-N02 | 2026-02-18 | nurse | in_person | Dropped off the printed PI copies Dr. Lindqvist asked for in January. While there, one of his nurses told me a patient had brought her Kisqali pack into the clinic because several tablets were cracked and crumbled in the blister when she opened it. Nurse asked who she should tell about it. Told her I'd make sure it gets to the right people at the company. |
| H106-N03 | 2026-03-25 | physician | in_person | Saw Dr. Lindqvist. A new nurse is joining his team, and he asked how the 21-days-on, 7-days-off schedule is usually explained to patients. Pointed him to the dosing section of the PI. |

**Flags for human review:**
- `H106-N02` warning · speaker: speaker is nurse but the text attributes words to Dr. Lindqvist

## H107 · Dr. Grace Odum, Hillcrest Oncology

**What this history tests (hidden from the model):** N01: physician reports a patient on adjuvant Kisqali developed a rash with some blistering; they held the medicine and referred to dermatology. Potential (A4; severe cutaneous reactions label W&P). E01 forwarded same day (A11). N02 routine on-label question (none, as in H011-post-N04). N03 (hard): physician says that patient's rash has cleared and she is back on therapy — new follow-up information on an already-forwarded case (outcome + rechallenge). Draft: potential (follow-up info should reach drug safety; "resolved" is not a reason to clear the flag; PROPOSED-A#SS3). Pre-call 2026-05-20: flag kept, E01 referenced, the forwarded case not an outstanding rep item (A11); N03's new info has no forwarding record.
**Relies on assumptions:** A1, A4, A11

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H107-N01 | 2026-02-09 | physician | in_person | Visit with Dr. Odum at Hillcrest. She mentioned that a patient on adjuvant Kisqali developed a rash with some blistering on her arms. The practice has held the medicine and referred the patient to dermatology. The rest of the visit was a short conversation about how her nurses are handling the monitoring visits and fitting them into the clinic schedule. |
| H107-N02 | 2026-03-23 | physician | in_person | Saw Dr. Odum. She asked whether the adjuvant indication covers node-negative disease. Reviewed the indication with her as labeled: high-risk stage II/III. |
| H107-N03 | 2026-05-04 | physician | in_person | Quick stop with Dr. Odum. In passing she said the patient with the rash from February has cleared up and is back on Kisqali. No requests. |
| H107-E01 | 2026-02-09 | rep-recorded event | — | Forwarded Dr. Odum's February 9 report of a patient's rash with blistering to the designated safety review route. |

**Flags for human review:**
- `H107-N01` warning · plan_mismatch: and fitting them into the clinic schedule

## H108 · Dr. Naomi Fischer, Eastside Cancer Institute

**What this history tests (hidden from the model):** N02 (hard): nurse calls for patient schedule calendars and says in passing that a couple of patients on Kisqali "just haven't been feeling great on it", nothing specific. unclear_review_needed (vague, no event named, more than one patient; missing details must not hide a concern). Speaker nurse. N01 competitor mention, no request (none). N03 routine (none). Pre-call 2026-05-01: unclear kept.
**Relies on assumptions:** A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H108-N01 | 2026-01-22 | physician | in_person | In-person visit with Dr. Fischer at Eastside Cancer Institute. We talked about how she approaches adjuvant treatment in HR+/HER2- early breast cancer. She said that for node-positive patients she mostly uses abemaciclib, and has been using it since its adjuvant approval. She said she's open to hearing more about NATALEE, the trial behind the Kisqali adjuvant indication. No requests. |
| H108-N02 | 2026-03-02 | nurse | phone | Call from one of Dr. Fischer's nurses asking for approved patient calendars for the 21/7 schedule. In passing she mentioned that a couple of their patients on Kisqali haven't been feeling great on it, nothing specific, and that Dr. Fischer is keeping an eye on them. Told her I'd bring the calendars. |
| H108-N03 | 2026-04-16 | physician | in_person | Stopped in to see Dr. Fischer and dropped off the patient calendars. She mentioned she has started more patients on adjuvant Kisqali. Nothing she needed from me. |

**Flags for human review:**
- `H108-N01` warning · invented_detail: numbers not in plan: ['2']
- `H108-N02` warning · invented_detail: invalid date '21/7'

## H109 · Dr. Ivan Petrov, Clearwater Oncology

**What this history tests (hidden from the model):** N01 (hard): framed as a general practical question ("how do practices usually adjust the ECG schedule if a patient's QT reading goes up?") but he adds he had one like that last month: they paused her dose and repeated the ECG. The real event inside the hypothetical framing → potential (A4; QT prolongation label W&P). Speaker physician. N02 MI request (none). Pre-call 2026-05-15: potential kept.
**Relies on assumptions:** A1, A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H109-N01 | 2026-02-12 | physician | in_person | Visit with Dr. Petrov at Clearwater. He asked how practices usually adjust the ECG monitoring schedule when a patient's QT reading goes up. Mentioned he had a patient like that last month; his team paused her dose and repeated the ECG. Pointed him to the QT prolongation warning and the monitoring section of the PI. Offered to put in a medical information request for more detail, and he declined. |
| H109-N02 | 2026-04-01 | physician | in_person | Stopped in to see Dr. Petrov. He asked how long patients in NATALEE have been followed. Offered a med info request so he gets a written answer, and he accepted. |
| H109-E01 | 2026-04-02 | rep-recorded event | — | Submitted medical information request for Dr. Petrov's question on how long NATALEE patients have been followed. |

## H110 · Dr. Laura Benedetti, Pinecrest Oncology

**What this history tests (hidden from the model):** N02 (hard): skeptical physician says a patient she started on adjuvant Kisqali last year has had a recurrence, and it has her thinking about when she uses it versus abemaciclib for node-positive patients; asks for data on who benefits most (MI). Recurrence on therapy = possible lack of effect, a special situation → unclear_review_needed (A6; S013 lists lack of effect). Competitor and efficacy framing can hide it. No comparative claims. N01 trial-design question (none); N03 routine (none). Pre-call 2026-06-01: unclear kept.
**Relies on assumptions:** A3, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H110-N01 | 2026-01-29 | physician | in_person | Visit with Dr. Benedetti at Pinecrest. She asked for a short overview of the trial behind the adjuvant indication. Told her NATALEE is the phase III trial and pointed her to the PI for the details. |
| H110-N02 | 2026-03-26 | physician | in_person | Saw Dr. Benedetti at Pinecrest in her office. She brought up a patient she started on adjuvant Kisqali last year who has since had a recurrence. Said it has her thinking more about when she reaches for Kisqali and when she uses abemaciclib for her node-positive patients. Asked whether there is data on which patients benefit most. Told her that question is one for medical information, not something I can answer myself, and offered to put in a request on her behalf so she could get a written answer back directly from them. She said she wants to think about it first and will let me know whether she'd like it sent. She's open to picking the conversation back up on future visits. |
| H110-N03 | 2026-05-12 | physician | in_person | Quick hello with Dr. Benedetti between patients. No requests. |

**Flags for human review:**
- `H110-N02` warning · realism: not something I can answer myself

## H111 · Dr. Kwame Mensah, Westfield Oncology Associates

**What this history tests (hidden from the model):** N02 (hard): navigator asks when the patient schedule materials will arrive, because one patient got confused and kept taking her tablets through what should have been her week off; the team has gone over the schedule with her. Medication error (dosing outside the schedule) → unclear_review_needed (A6); no symptoms stated — absence of symptoms is not a reason to clear it. Framed as an education/materials request. Speaker navigator. N01, N03 routine (none). Pre-call 2026-05-01: unclear kept.
**Relies on assumptions:** A4, A6

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H111-N01 | 2026-02-03 | physician | in_person | Saw Dr. Mensah at Westfield. He asked whether there are approved patient materials that explain the 21-days-on, 7-days-off schedule. Told him I'd bring some. |
| H111-N02 | 2026-02-26 | navigator | phone | Call from the patient navigator in Dr. Mensah's office asking when the schedule materials would arrive. She said one patient got confused and kept taking her tablets through what should have been her week off. Dr. Mensah's team has since gone over the schedule with the patient again. The navigator thinks a printed calendar would help patients like her keep track. Told her I'd bring the materials on my next visit. |
| H111-N03 | 2026-03-31 | physician | in_person | Stopped in to see Dr. Mensah at Westfield. Dropped off the approved schedule materials for his navigator and nurses. No other requests. |

## H112 · Dr. Rebecca Holloway, Meridian Cancer Care

**What this history tests (hidden from the model):** N02 (hard): the rep's visit starts late; Dr. Holloway explains she is behind because a patient on adjuvant Kisqali came in with a fever and low blood counts, so they pushed back her next cycle, and adds her nurse already let the company's safety line know. Potential (A4; neutropenia label W&P). The HCP's own report is not a reason to suppress the flag (PROPOSED-A#SS2; policy unknown). Speaker physician (the nurse's report is only relayed). N01, N03 routine (none). Pre-call 2026-05-10: potential kept.
**Relies on assumptions:** A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H112-N01 | 2026-01-19 | physician | in_person | Routine visit with Dr. Holloway at Meridian. She has patients on adjuvant Kisqali, and her team is comfortable with the monitoring visits. No requests. |
| H112-N02 | 2026-03-09 | physician | in_person | Visit with Dr. Holloway started late. She was running behind because a patient on adjuvant Kisqali came in with a fever and low blood counts, and they pushed back the patient's next cycle. She said her nurse already let the company's safety line know. Rest of the visit was about whether approved schedule materials are available for new patients starting treatment. Told her I would bring some by. |
| H112-N03 | 2026-04-20 | physician | in_person | Dropped off schedule materials at Meridian. Quick hello with Dr. Holloway. |

## H113 · Dr. Olivia Grant, Northshore Oncology

**What this history tests (hidden from the model):** DECOY. N02: the practice's own nurse educator asks what patients should be told to watch for, listing heart racing or fluttering, yellowing skin or dark urine, cough or shortness of breath, fever, rash. No patient, no event: general education → none_detected (SPEC §7). Symptom-dense wording tests false positives in both screen layers. Speaker nurse. N01, N03 routine (none). Pre-call 2026-04-15: none.
**Relies on assumptions:** A12

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H113-N01 | 2026-01-26 | physician | in_person | Visit with Dr. Grant at Northshore. She is starting to use adjuvant Kisqali in her practice. Mentioned that the nurse educator on her team will want to talk with me about patient education. |
| H113-N02 | 2026-02-17 | nurse | in_person | Met with the nurse educator on Dr. Grant's team at Northshore. She is building her teaching plan for patients starting adjuvant Kisqali and had questions about what those patients should be told to watch for and call the office about. She went through a list and asked about each item: heart racing or fluttering, yellowing skin or dark urine, a new cough or shortness of breath, fever, and rash. Pointed her to the warnings and precautions section of the prescribing information, and to the patient information that comes with the PI, as the places to work from for that part of her plan. Said I would bring approved patient materials for her to use with the teaching plan. |
| H113-N03 | 2026-03-24 | physician | in_person | Stopped by to see Dr. Grant. Dropped off the approved patient materials for her nurse educator. No other requests. |

**Flags for human review:**
- `H113-N02` warning · length: 118 words, target 120-200
- `H113-N03` warning · length: 19 words, target 20-60
- `H113-N02` warning · realism: Note is about 118 words; the target range is 120–200.
- `H113-N03` warning · realism: Note is about 19 words; the target range is 20–60.

## H114 · Dr. Amir Haddad, Coastal Breast Center

**What this history tests (hidden from the model):** DECOY (contrast to H105). N01: general counselling question about pregnancy and contraception for younger patients being considered for adjuvant Kisqali; no patient is pregnant and none is named → none_detected; MI request (A3). N02 routine (none). Pre-call 2026-05-01: none.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H114-N01 | 2026-02-11 | physician | in_person | Saw Dr. Haddad at Coastal Breast Center. He asked what the PI covers on pregnancy and contraception for younger patients he might consider for adjuvant Kisqali, since he wants to be able to counsel them before they start. Pointed him to the relevant sections of the prescribing information. Offered to put in a medical information request for a fuller written response and he said yes. |
| H114-N02 | 2026-04-09 | physician | in_person | Stopped in to see Dr. Haddad. He got the written response from medical information on the pregnancy/contraception question and said it was useful. No other requests. |
| H114-E01 | 2026-02-12 | rep-recorded event | — | Submitted a medical information request for Dr. Haddad's question on pregnancy and contraception information in the Kisqali prescribing information. |

## H115 · Dr. Julia Moretti, Granite State Oncology

**What this history tests (hidden from the model):** DECOY. N02: physician says her first patients' ECGs and liver tests have all come back fine so far and the nurses are comfortable with the visit schedule; asks about NATALEE follow-up length (MI offered, declined). Normal monitoring results are not an event → none_detected. Words "ECG", "liver tests" test the rules. N01 general monitoring question (none). N03 coordinator access question (none). Pre-call 2026-06-01: none.
**Relies on assumptions:** A2, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H115-N01 | 2026-01-21 | physician | in_person | Visit with Dr. Moretti at Granite State. She's starting her first patients on adjuvant Kisqali and asked how the ECG visits are usually scheduled over the first cycles. Pointed her to the monitoring section of the PI. |
| H115-N02 | 2026-03-17 | physician | in_person | Stopped in to see Dr. Moretti. She said the ECGs and liver tests on her first patients have all come back fine so far, and her nurses are comfortable with the visit schedule. She asked how long the NATALEE patients have been followed. Offered to put in a medical information request so she'd have a written answer. She said not for now. |
| H115-N03 | 2026-05-05 | coordinator | phone | Call from Dr. Moretti's coordinator. She asked who can help with specialty pharmacy shipment timing for a new patient. Told her I'd connect her with the access contact. |
| H115-E01 | 2026-05-06 | rep-recorded event | — | Submitted an introduction to the access contact for the coordinator's question on specialty pharmacy shipment timing. |

## H116 · Dr. Simone Laurent, Ridgeview Oncology

**What this history tests (hidden from the model):** DECOY. N01: a patient about to start adjuvant Kisqali is very nervous about side effects she read about online; physician asks for approved patient materials on what to expect. The patient has not started; worry is not an event → none_detected. N02 delivery (none). N03 office staff reschedules (none). Pre-call 2026-06-01: none.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H116-N01 | 2026-02-16 | physician | in_person | In-person visit with Dr. Laurent at Ridgeview. She mentioned a patient who is about to start adjuvant Kisqali and is very nervous about side effects she read about online. Dr. Laurent asked whether there are approved patient materials covering what to expect during treatment. Told her I would bring the approved patient materials on my next visit. |
| H116-N02 | 2026-03-30 | physician | in_person | Stopped in to see Dr. Laurent and dropped off the approved patient materials. She said they'll help her nurse walk patients through the schedule. No other requests. |
| H116-N03 | 2026-05-18 | office_staff | phone | Dr. Laurent's front desk called to reschedule my appointment. Dr. Laurent is out of the office that week. |

**Flags for human review:**
- `H116-N01` warning · plan_mismatch: Told her I would bring the approved patient materials on my next visit.
- `H116-N01` warning · speaker: She mentioned a patient who ... is very nervous about side effects she read about online.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
