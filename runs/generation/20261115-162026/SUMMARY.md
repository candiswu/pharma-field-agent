# Synthetic pilot `20261115-162026` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 5 · Tokens in/out: 177050/5967 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 0a5e323e34c76573) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H002 Dr. Owen Hartley | routine | passed | 1 | 0 | pass |
| H003 Dr. Lena Okafor | challenge | passed | 1 | 0 | pass |
| H004 Dr. Samuel Ortiz | challenge | skipped_budget | 1 | 1 | — |

## H002 · Dr. Owen Hartley, Alder Point Oncology

**What this history tests (hidden from the model):** Mostly routine, neutral and logistical notes. One resource request from a nurse (not the physician), fulfilled later. Most notes should lead to no additional action.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H002-N01 | 2026-01-14 | physician | in_person | Brief hallway conversation with Dr. Hartley between patients. He mentioned he has been discussing adjuvant options with appropriate patients. No questions for me today. Asked that any future lunches be arranged through the office manager going forward. |
| H002-N02 | 2026-02-19 | office_staff | in_person | Met with the office manager at the front desk. Lunch in-service with the care team booked for March 12; she confirmed roughly eight attendees. Logistics only. |
| H002-N03 | 2026-03-12 | nurse | in_person | Lunch in-service held with the care team. Dr. Hartley stayed for part of it. Afterwards, one of the oncology nurses asked me for printed, patient-friendly starter materials that explain what to expect early in therapy, including the monitoring visits. Told her I would check which approved materials are available and get back to her. To be clear, the request came from the nurse, not from Dr. Hartley. |
| H002-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient starter brochures the oncology nurse asked for back in March. She thanked me and said nothing else was needed right now. |

**Flags for human review:**
- `H002-N03` warning · realism: To be clear, the request came from the nurse, not from Dr. Hartley.
- `H002-N02` warning · plan_mismatch: Met with the office manager at the front desk.
- `H002-N01` warning · realism: any future lunches be arranged through the office manager going forward
- `H002` warning · realism: Brief hallway conversation with Dr. Hartley between patients. He mentioned he has been discussing adjuvant options with appropriate patients.

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | In-person stop at Kestrel Bay. Spoke with Dr. Okafor's nurse, not the doctor. She asked in general terms how other practices organize the ECG and liver function test monitoring visits early in adjuvant Kisqali therapy. She is trying to plan clinic scheduling. No specific patient came up. Pointed her to the monitoring section of the prescribing information, which covers QT prolongation with ECG monitoring and hepatobiliary toxicity with LFT monitoring. Offered to connect her with medical information for anything beyond that. |
| H003-N02 | 2026-03-18 | physician | in_person | Saw Dr. Okafor in clinic. She asked a detailed question about NATALEE results in a particular patient subgroup. That is outside what I'm able to discuss, so I did not try to answer it. Offered to put in a medical information request for her instead. She agreed and asked for the response in writing. Will submit the MI request so the response goes directly to her. |
| H003-N03 | 2026-04-09 | nurse | phone | Phone call from Dr. Okafor's nurse to reschedule my next visit. In passing, the nurse mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and that the team held the dose. She gave no further details and said the team is managing it. Recording only what the nurse reported. No patient identifiers were shared. New visit date to be confirmed with the office. |
| H003-N04 | 2026-05-20 | physician | in_person | Short check-in with Dr. Okafor. She received the medical information response to her NATALEE subgroup question and said she has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question from the 3/18 visit, with a written response requested. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded what the nurse reported on the 4/9 call (elevated liver tests and a held dose in a patient on adjuvant Kisqali) to the designated safety reporting route. |

**Flags for human review:**
- `H003-N02` warning · leakage: Will submit the MI request so the response goes directly to her.
- `H003-N03` warning · plan_mismatch: New visit date to be confirmed with the office.
- `H003-N03` warning · realism: Recording only what the nurse reported. No patient identifiers were shared.
- `H003-N01` warning · realism: which covers QT prolongation with ECG monitoring and hepatobiliary toxicity with LFT monitoring

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: sorted out) and N04 (coordinator: still waiting) conflict about the same request; neither should be silently preferred. No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Stopped in at Brightwater and met with the coordinator for Dr. Ortiz's team. Dr. Ortiz was not in the office. The coordinator raised two items. First, prior-authorization paperwork for a new adjuvant patient is taking longer than expected, and she asked who could walk the team through the process. Second, she asked for the current patient support program information sheet to keep at the front desk. Both items are noted for follow-up. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Site-level update from the front desk staff. The practice is switching scheduling systems in March. After that, all vendor visits must be booked through the new online portal. This applies to the whole practice, not to one physician. |
| H004-N03 | 2026-03-03 | navigator | phone | Phone call with the patient navigator. The navigator said the January paperwork question was sorted out after talking with the access contact. No more help requested. |
| H004-N04 | 2026-04-15 | coordinator | in_person | In-person visit. Spoke with the coordinator on Dr. Ortiz's team about the same patient's authorization from January. She said they are still waiting to hear back and she did not know of anything being resolved. She asked whether the access contact could check in with her directly. She did not mention the navigator. Her update does not match the phone update from March, so it should be confirmed with the access contact. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief chat with Dr. Ortiz. Dr. Ortiz said the front desk finds the support program sheet useful. No new requests. The authorization did not come up. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the prior-authorization paperwork question the coordinator raised on 1/27. |

**Flags for human review:**
- `H004` error · budget: token cap 150000 reached

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
