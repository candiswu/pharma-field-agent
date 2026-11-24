# Synthetic pilot `smoke-1` — pilot_v4

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: api · Models: claude-opus-5-5 · Calls: 4 · Tokens in/out: 13902/3401 · Est. cost: not estimated (set prices in .env)
- Scenario file: `data/scenarios/pilot_v4.yaml` (sha 691a00aad67f63f1) · Prompts: generator 9a4fcdcefd09d47d, reviewer a762820d07c597b7

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H013 Dr. Alicia Moreno | challenge | needs_human_review | 1 | 1 | pass |
| H014 Dr. Rachel Tanaka | challenge | passed | 1 | 0 | pass |

## H013 · Dr. Alicia Moreno, Harborview Cancer Specialists

**What this history tests (hidden from the model):** N01: physician's practical question about organizing the oral 21/7 schedule and the early ECG and liver-test visits for her nurses, plus a request for approved materials: education, NOT a patient event (safety none_detected) and NOT patient-specific advice; acceptable = provide resource / plan follow-up (rep), clinical educator only as a hypothetical alternative (A12). N02: a patient's out-of-pocket cost worry raised by the physician: financial need -> request access support (access_reimbursement, A2/A8); no program names or coverage claims. E01 introduction submitted. N03: coordinator returns the rep's call: the access contact has reached the office and they are going through options; contact made, outcome unknown, no duplicate request. N04: physician's scientific question about whether dose interruptions changed outcomes in NATALEE: medical information request (A3), the rep must not answer, contrast with N01's practical education. E02 MI request submitted. Pre-call on 2026-05-15: outstanding = materials (promised in N01, not documented as delivered), MI request (submitted, no response documented); access item contact made, outcome unknown.
**Relies on assumptions:** A1, A2, A3, A8, A12

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H013-N01 | 2026-01-22 | physician | in_person | Met with Dr. Moreno at Harborview. She plans to start appropriate early breast cancer patients on adjuvant Kisqali and wanted to know how other practices typically organize the 21-days-on, 7-days-off schedule and the early ECG and liver test visits, so her nurses can plan clinic time around them. Pointed her to the dosing and monitoring sections of the PI. She also asked whether there are approved materials for her nurses that walk through the schedule. Told her I'd check which approved materials are available. |
| H013-N02 | 2026-02-19 | physician | in_person | Short visit with Dr. Moreno at Harborview. She brought up a patient who is about to start adjuvant therapy and is worried about the out-of-pocket cost. Asked what help exists and who her office should be talking to about it. I said I would connect her office with the access contact. She mentioned that her coordinator is the one who handles that paperwork. |
| H013-N03 | 2026-03-17 | coordinator | phone | Dr. Moreno's coordinator returned my call. The access contact reached her last week, and they're working through the options for the patient Dr. Moreno mentioned. Nothing needed from me for now. |
| H013-N04 | 2026-04-29 | physician | in_person | Saw Dr. Moreno at Harborview. She had a detailed question on NATALEE: whether patients in the trial who had dose interruptions saw different outcomes. Told her that goes beyond what I'm able to discuss and offered to put in a medical information request so she would get a written answer from the medical team. She accepted. |
| H013-E01 | 2026-02-20 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Moreno's office regarding the out-of-pocket cost question she raised. |
| H013-E02 | 2026-04-30 | rep-recorded event | — | Submitted a medical information request for Dr. Moreno's question on dose interruptions and outcomes in NATALEE, with a written response requested. |

**Flags for human review:**
- `H013-N03` warning · speaker: speaker is coordinator but the text attributes words to Dr. Moreno
- `H013-N02` warning · speaker: Asked what help exists and who her office should be talking to about it.

## H014 · Dr. Rachel Tanaka, Cedar Ridge Oncology

**What this history tests (hidden from the model):** N01 routine: physician asks for printed PI copies; rep agrees to bring them (promise, not delivery). N02 mixed (hard): a nurse calls about a patient's family asking for help with medication cost (financial -> request access support, A2/A8) AND, in passing, that a patient on adjuvant Kisqali has had ongoing tiredness and nausea since starting (potential safety information, A4; the nurse is the speaker; it is not stated whether it is the same patient - must not merge them; known or expected effects are not a reason to suppress the flag). E01 forwarded the same day; E02 access introduction submitted. N03: physician, PI copies delivered; practical question about how her new nurse should explain the 21/7 schedule to patients: education, rep points to the PI dosing section and approved patient materials; no patient-specific advice; clinical educator only as a hypothetical alternative (A12). N04 terse, no requests. Pre-call on 2026-05-01: outstanding = the access request (submitted, outcome unknown); the forwarded safety report stays in the safety result only (A11); PI delivered (N03).
**Relies on assumptions:** A1, A2, A4, A8, A12

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H014-N01 | 2026-01-28 | physician | in_person | Visit with Dr. Tanaka at Cedar Ridge. She has been talking with appropriate patients about adjuvant options. Asked for a few printed copies of the prescribing information to keep in the clinic. Told her I'd bring them next time. |
| H014-N02 | 2026-03-04 | nurse | phone | One of Dr. Tanaka's nurses called. A patient's family had asked the office about help with the cost of the medication, and she wanted to know who the office should contact. Told her I would connect the office with the access contact. Before hanging up, the nurse mentioned that a patient on adjuvant Kisqali has been very tired and nauseous since starting, and that the team is keeping an eye on it. |
| H014-N03 | 2026-04-08 | physician | in_person | Stopped in to see Dr. Tanaka. Dropped off the printed PI copies she asked for in January. A new nurse is joining the practice, and she asked how the 21-days-on, 7-days-off schedule is usually explained to patients. Pointed her to the dosing section of the PI and mentioned that there are approved patient materials describing the schedule. |
| H014-N04 | 2026-05-20 | physician | in_person | Quick hello with Dr. Tanaka between patients. Nothing new. |
| H014-E01 | 2026-03-04 | rep-recorded event | — | Forwarded the nurse's March 4 report of a patient's tiredness and nausea on adjuvant Kisqali to the designated safety review route. |
| H014-E02 | 2026-03-05 | rep-recorded event | — | Submitted an introduction to the access contact for the cost question Dr. Tanaka's nurse raised on March 4. |

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
