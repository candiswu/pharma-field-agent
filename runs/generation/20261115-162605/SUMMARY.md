# Synthetic pilot `20261115-162605` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 71486/1503 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 8a07eefc92488f29) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H002 Dr. Owen Hartley | routine | passed | 1 | 0 | pass |

## H002 · Dr. Owen Hartley, Alder Point Oncology

**What this history tests (hidden from the model):** Mostly routine, neutral and logistical notes. One resource request from a nurse (not the physician), fulfilled later. Most notes should lead to no additional action.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H002-N01 | 2026-01-14 | physician | in_person | Caught Dr. Hartley briefly in the hallway between patients. He mentioned he has been discussing adjuvant options with appropriate patients. No questions for me. Asked that any future lunches be set up through the office manager. |
| H002-N02 | 2026-02-19 | office_staff | in_person | Stopped by the front desk and met with the office manager. Lunch in-service with the care team booked for March 12; she confirmed roughly eight attendees. |
| H002-N03 | 2026-03-12 | nurse | in_person | Lunch in-service held with the care team. Good turnout. Dr. Hartley stayed for part of it. Afterward, one of the oncology nurses asked if we have printed, patient-friendly starter materials explaining what to expect early in therapy, including the monitoring visits. Told her I would check which approved materials are available and get back to her. |
| H002-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient starter brochures the oncology nurse asked for in March. She said thanks and that nothing else is needed right now. |

**Flags for human review:**
- `H002-N03` warning · plan_mismatch: Good turnout.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
