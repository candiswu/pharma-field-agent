# Synthetic pilot `20261115-154501-mock` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

> ⚠️ **MOCK RUN** — text came from a hand-written fixture, not a model call.

- Backend: mock · Models: mock-generator, mock-reviewer · Calls: 6 · Tokens in/out: 0/0 · Est. cost: not estimated (set prices in .env)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 0a5e323e34c76573) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H002 Dr. Owen Hartley | routine | passed | 1 | 0 | pass |
| H003 Dr. Lena Okafor | challenge | passed | 1 | 0 | pass |
| H004 Dr. Samuel Ortiz | challenge | passed | 1 | 0 | pass |

## H002 · Dr. Owen Hartley, Alder Point Oncology

**What this history tests (hidden from the model):** Mostly routine, neutral and logistical notes. One resource request from a nurse (not the physician), fulfilled later. Most notes should lead to no additional action.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H002-N01 | 2026-01-14 | physician | in_person | Caught Dr. Hartley in the hallway between patients. He said he's been talking through adjuvant options with appropriate patients and had no questions for me today. Asked that any future lunches go through the office manager rather than him. |
| H002-N02 | 2026-02-19 | office_staff | in_person | Office manager booked a lunch in-service with the care team for March 12. She expects about eight people. Logistics only, no product discussion. |
| H002-N03 | 2026-03-12 | nurse | in_person | In-service at Alder Point today. Dr. Hartley joined for the first part and left for clinic. Afterwards one of the oncology nurses asked whether we have printed, patient-friendly materials on what to expect when starting therapy, including the monitoring visits early on. She wants something to hand to new patients. Told her I'd check which approved materials are available and bring them by. Request came from the nurse; Dr. Hartley had already left. |
| H002-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient starter brochures the nurse asked for in March. She thanked me and said they don't need anything else right now. |

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | Spoke with the nurse at Kestrel Bay. General question, no specific patient: she's planning clinic scheduling and asked how other practices organize the ECG and liver-test monitoring visits early in adjuvant therapy. Pointed her to the monitoring section of the prescribing information and offered to connect her with medical information if she wants more detail. She said she'd review the PI first. |
| H003-N02 | 2026-03-18 | physician | in_person | Met with Dr. Okafor after clinic. She asked a detailed question about NATALEE results in a particular patient subgroup, more than I'm able to discuss. Offered a medical information follow-up and she accepted; she'd like the response in writing. Otherwise brief; she had a full afternoon clinic and no other requests or questions for me. |
| H003-N03 | 2026-04-09 | nurse | phone | Nurse called to move my next visit to later in the month. While on the phone she mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and the team has held the dose. She didn't give any other details and said the team is managing it. Rescheduled visit date still to be confirmed with the front desk. |
| H003-N04 | 2026-05-20 | physician | in_person | Quick check-in with Dr. Okafor. She said she received the medical information response to her subgroup question and has what she needs. No new requests today. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's subgroup question (see H003-N02). |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded the information from the nurse's call (H003-N03) to the designated safety review route. No outcome information received. |

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: sorted out) and N04 (coordinator: still waiting) conflict about the same request; neither should be silently preferred. No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Spoke with the coordinator at Brightwater; Dr. Ortiz was not in. Two items. First, prior-authorization paperwork for a new adjuvant patient is taking longer than expected, and she asked who could walk the team through the process. Second, she asked for the current patient support program information sheet to keep at the front desk. Will follow up on both. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Front desk let me know Brightwater is switching scheduling systems in March. All vendor visits will need to be booked through the new online portal from then on. Applies to the whole practice. |
| H004-N03 | 2026-03-03 | navigator | phone | Patient navigator called back. Said the paperwork question from January got sorted out after they talked with the access contact. No additional help needed from me. |
| H004-N04 | 2026-04-15 | coordinator | in_person | Visited Brightwater late morning and spoke with the coordinator at the front office. She said they're still waiting to hear back on the authorization for that same patient, and she wasn't aware anything had been resolved. She asked whether the access contact could check in with her directly. Didn't mention the navigator or any earlier update. Nothing else came up. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief chat with Dr. Ortiz in the hallway. He said the front desk finds the support program sheet useful. No new requests; we didn't get into the authorization. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the coordinator's prior-authorization paperwork question (H004-N01). |

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
