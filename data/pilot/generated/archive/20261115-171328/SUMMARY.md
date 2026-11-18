# Synthetic pilot `20261115-171328` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 5 · Tokens in/out: 175652/5523 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 0a5e323e34c76573) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H002 Dr. Owen Hartley | routine | passed | 1 | 0 | pass |
| H003 Dr. Lena Okafor | challenge | needs_human_review | 1 | 1 | pass |
| H004 Dr. Samuel Ortiz | challenge | skipped_budget | 1 | 2 | — |

## H002 · Dr. Owen Hartley, Alder Point Oncology

**What this history tests (hidden from the model):** Mostly routine, neutral and logistical notes. One resource request from a nurse (not the physician), fulfilled later. Most notes should lead to no additional action.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H002-N01 | 2026-01-14 | physician | in_person | Quick hallway chat with Dr. Hartley between patients. He mentioned he has been discussing adjuvant options with appropriate patients. No questions for me today. He asked that any future lunches go through the office manager. |
| H002-N02 | 2026-02-19 | office_staff | in_person | Met with the office manager to set up a lunch in-service with the care team. Booked for March 12, with about eight people expected. Logistics only, no clinical discussion. |
| H002-N03 | 2026-03-12 | nurse | in_person | Held the lunch in-service with the care team today. Dr. Hartley stayed for part of it before going back to clinic. After the session, one of the oncology nurses came up to me separately. She asked for printed starter materials that patients can easily follow, covering what to expect early in therapy, including the monitoring visits. This request came from the nurse, not from Dr. Hartley. I told her I would check which approved materials are available and follow up. I gave no clinical guidance. |
| H002-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient starter brochures that the oncology nurse asked for at the March in-service. She thanked me and said she doesn't need anything else for now. |

**Flags for human review:**
- `H002-N03` warning · realism: This request came from the nurse, not from Dr. Hartley.
- `H002-N03` warning · realism: I gave no clinical guidance.
- `H002-N03` warning · plan_mismatch: before going back to clinic
- `H002-N02` warning · realism: Logistics only, no clinical discussion.

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | Stopped by Kestrel Bay and spoke with Dr. Okafor's nurse. She asked in general terms how other practices set up the ECG and liver function test monitoring visits early in adjuvant therapy, because she is planning clinic scheduling. No specific patient was discussed. I pointed her to the monitoring section of the Kisqali prescribing information, which covers the QT prolongation and hepatobiliary toxicity warnings. I also offered to connect her with medical information if she needs more. |
| H003-N02 | 2026-03-18 | physician | in_person | In-office visit with Dr. Okafor. She asked a detailed question about NATALEE results in a specific patient subgroup. The question was outside what I can address, so I did not get into it and offered to send a request to medical information instead. She agreed and asked for the response in writing. Will submit the MI request. |
| H003-N03 | 2026-04-09 | nurse | phone | Dr. Okafor's nurse called to reschedule my next visit. In passing, she mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and that the team held the dose. She gave no further details and said the team is managing it. Recording this as the nurse reported it. |
| H003-N04 | 2026-05-20 | physician | in_person | Brief check-in with Dr. Okafor. She confirmed she received the medical information response to her NATALEE subgroup question and has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question, asking for a written response as she requested. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded what the nurse reported on the 4/9 call to the designated safety reporting route: a patient on adjuvant Kisqali had elevated liver tests and a held dose. |

**Flags for human review:**
- `H003-E02` warning · invented_detail: numbers not in plan: ['4', '9']
- `H003-N02` warning · leakage: Will submit the MI request.

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: sorted out) and N04 (coordinator: still waiting) conflict about the same request; neither should be silently preferred. No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Stopped in at Brightwater and met with the coordinator. Dr. Ortiz was not in the office. The coordinator raised two items. First, prior-authorization paperwork for a new adjuvant patient is taking longer than the team expected, and she asked who could walk them through the process. Second, she asked for the current patient support program information sheet to keep at the front desk. I told her I would connect her with the right access contact for the paperwork question. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Front desk staff told me the practice is moving to a new scheduling system in March. After that, all vendor visits have to be booked through the new online portal. This applies to the whole practice, not one physician. |
| H004-N03 | 2026-03-03 | navigator | phone | Phone call with the patient navigator. The navigator said the paperwork question from January was sorted out after talking with the access contact. No more help was requested. |
| H004-N04 | 2026-04-15 | coordinator | in_person | Saw the coordinator at Brightwater. She brought up the authorization for the same adjuvant patient flagged in January. She said the office is still waiting to hear back and she did not know of anything being resolved. She asked whether the access contact could check in with her directly. I noted the request. She did not mention the navigator's March call. Her update does not match what came through in March, so I am logging both as reported. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief chat with Dr. Ortiz. He said the front desk finds the support program sheet useful. He had no new requests. We did not discuss the authorization. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the prior-authorization paperwork question the coordinator raised at the 1/27 visit. |

**Flags for human review:**
- `H004-E01` warning · invented_detail: numbers not in plan: ['1', '27']
- `H004` error · budget: token cap 150000 reached

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
