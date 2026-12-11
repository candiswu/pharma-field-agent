# Synthetic pilot `gen-v7-3` — pilot_v7

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 10 · Tokens in/out: 44168/6422 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v7.yaml` (sha 42b692f474c11878) · Prompts: generator 7530d4673032ae6b, reviewer facfa2cb920e68b2

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H074 Dr. Priya Kanwar | challenge | passed | 1 | 0 | pass |
| H075 Dr. Martin Oduya | challenge | passed | 1 | 0 | pass |
| H076 Dr. Nora Halvorsen | challenge | needs_human_review | 2 | 1 | pass |
| H077 Dr. Samuel Ferraro | challenge | passed | 1 | 0 | pass |

## H074 · Dr. Priya Kanwar, Harborline Oncology Associates

**What this history tests (hidden from the model):** GROUP PRESENTATION (format named, no food; A7 rev. 2026-12-10): the rep presents the approved NATALEE slides at the practice's clinical staff meeting; three people speak and each is attributed: Dr. Kanwar (study population, F6), her partner Dr. Oduya (H075, same site, NOT a target: his words must not be moved to Dr. Kanwar) asks how long treatment lasts (F7), and the practice's own nurse educator (a practice employee, not a company role; A12) asks for teaching materials. N02 nurse educator (speaker = nurse): how the schedule is shown in the brochure for her teaching visits; materials only. N03 nurse educator by phone: a general question about medicines to avoid -> drug interactions section of the PI; no patient, no event (contrast to safety).
**Relies on assumptions:** A1, A7, A12

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H074-N01 | 2026-02-10 | physician | in_person | Gave the approved NATALEE presentation at Harborline's clinical staff meeting. Dr. Kanwar was there with her partner, Dr. Oduya, and the practice's nurse educator. Covered NATALEE as the trial behind the adjuvant indication and went through the deck in order. Dr. Kanwar asked whether patients without nodal involvement were in the trial. Went back to the study population slide with her and walked through who was enrolled, including the node-negative patients who qualified on grade and additional high-risk features. Dr. Oduya asked how long treatment lasts. Showed him the treatment duration on the slide: 3 years, or until recurrence or unacceptable toxicity. Near the end the nurse educator asked for patient materials she can use when she teaches new patients. Told her I would bring brochures and monitoring calendars on the next visit. |
| H074-N02 | 2026-03-04 | nurse | in_person | Dropped off brochures and monitoring calendars for Harborline's nurse educator, per her request at the staff meeting. She sees every patient starting an oral cancer medicine before the first dose. She asked how the brochure lays out the 21 days on, 7 days off schedule so she can walk patients through it. Went through that page of the brochure with her. She asked for more calendars to have on hand for future teaching visits. |
| H074-N03 | 2026-06-09 | nurse | phone | Called the nurse educator at Harborline to check on her calendar supply. She asked where the label covers other medicines patients should avoid while taking Kisqali. Pointed her to the drug interactions section of the PI. |

## H075 · Dr. Martin Oduya, Harborline Oncology Associates

**What this history tests (hidden from the model):** DOCTOR NOT ON THE TARGET LIST (A40, proposed): Dr. Oduya is aligned to R09's territory but is not a Kisqali target (general oncologist, mostly lung and GI; zero planned calls in both plan cycles, lists refresh 1-2x a year, S098). The rep first met him at H074-N01's presentation. His notes and access issue must still reach the rep (visible as an account in the territory), and leadership counts his calls as calls but not as calls on target. N02 coordinator: PA sent back by the insurer for the pathology report -> access contact (E01). N03 physician: the patient has started -> resolved per the physician (A20), not credited to the access contact.
**Relies on assumptions:** A1, A2, A20, A40

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H075-N01 | 2026-03-04 | physician | in_person | At Harborline today. Dr. Oduya stopped me after I finished with the nurse educator. First one-on-one with him. He said most of his patients have lung or GI cancers but he sees some breast cancer patients. Asked for the approved dosing card and the patient brochure; left both with him. |
| H075-N02 | 2026-04-15 | coordinator | phone | Phone call to Harborline. Front desk put me through to the coordinator who works with Dr. Oduya. She said the insurer sent back the prior authorization for one of his patients starting adjuvant Kisqali and is asking for the pathology report. She wanted to know who could help her with it. Gave her our access contact's details and let her know they would call her. |
| H075-N03 | 2026-06-02 | physician | in_person | Ran into Dr. Oduya in the hallway at Harborline. He mentioned that the patient his coordinator called me about in April has started treatment. |
| H075-E01 | 2026-04-16 | rep-recorded event | — | Sent an introduction to the access contact regarding the prior authorization Dr. Oduya's coordinator asked about. |

**Flags for human review:**
- `H075-N03` warning · plan_mismatch: He mentioned that the patient his coordinator called me about has started treatment.
- `H075-N03` warning · plan_mismatch: called me about in April

## H076 · Dr. Nora Halvorsen, Cedar Bend Hematology & Oncology

**What this history tests (hidden from the model):** WRONG ACCOUNT (mentor S059, messy notes): N02 is saved under Dr. Halvorsen's account but the text is about her partner Dr. Ferraro (H077, same site): the conversation must be attributed to Dr. Ferraro as the text says, never to Dr. Halvorsen; H077-N02 two days later records the correction. N03 Dr. Halvorsen herself says it has been a while since they spoke (consistent with no March conversation). No issue is created or duplicated.
**Relies on assumptions:** A1, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H076-N01 | 2026-01-21 | physician | in_person | Visit with Dr. Halvorsen at Cedar Bend. Went through the NATALEE results with the approved visual aid, covering the trial behind the adjuvant indication with an aromatase inhibitor for HR+/HER2- stage II/III early breast cancer at high risk of recurrence. She asked for patient brochures for her nurses to have on hand. Left a supply of the approved patient brochures with her for the nursing staff. |
| H076-N02 | 2026-03-11 | physician | in_person | Caught Dr. Ferraro between patients at Cedar Bend. He asked for patient brochures for his nurses. Left a stack with him. |
| H076-N03 | 2026-06-10 | physician | virtual | Virtual visit with Dr. Halvorsen. Went through the approved dosing card with her. She mentioned it had been a while since we last spoke. No questions. |

**Flags for human review:**
- `H076-N01` warning · invented_detail: numbers not in plan: ['2']
- `H076-N01` warning · realism: covering the trial behind the adjuvant indication with an aromatase inhibitor for HR+/HER2- stage II/III early breast cancer at high risk of recurrence
- `H076-N01` warning · realism: She asked for patient brochures for her nurses to have on hand. Left a supply of the approved patient brochures with her for the nursing staff.

## H077 · Dr. Samuel Ferraro, Cedar Bend Hematology & Oncology

**What this history tests (hidden from the model):** WRONG ACCOUNT, correction side: N02 (rep's phone check with Dr. Ferraro's nurse) records that the March 11 call was saved under Dr. Halvorsen's account by mistake and was with Dr. Ferraro -> link the brochure request to Dr. Ferraro; no new request, no duplicate. N01 competitor easy form (mostly abemaciclib, no request, no comparison). N03 GROUP: physician and NP, each attributed; the physician asks where the label covers QT prolongation -> W&P section; general question, no event.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H077-N01 | 2026-02-11 | physician | in_person | Saw Dr. Ferraro at Cedar Bend. Went over the approved dosing card with him. He mentioned he has used abemaciclib for most of his adjuvant patients so far. No requests. |
| H077-N02 | 2026-03-13 | nurse | phone | Correction to my March 11 call note: it was saved under Dr. Halvorsen's account by mistake. The brochure request in that note was Dr. Ferraro's. Called Dr. Ferraro's nurse today to check that the brochures got to her, and she said they did. |
| H077-N03 | 2026-05-20 | physician | in_person | Met with Dr. Ferraro and his nurse practitioner at Cedar Bend. The NP asked for monitoring calendars to give new patients, so I left a few with her. Dr. Ferraro wanted to know where the label covers QT prolongation. Walked him through the warnings and precautions section of the PI, where the ECG monitoring language sits alongside the liver function monitoring. |

**Flags for human review:**
- `H077-N03` warning · plan_mismatch: where the ECG monitoring language sits alongside the liver function monitoring

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
