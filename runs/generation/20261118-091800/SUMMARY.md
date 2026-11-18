# Synthetic pilot `20261118-091800` — pilot_v3

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 4 · Tokens in/out: 15771/3780 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v3.yaml` (sha c854f023e2bc37ff) · Prompts: generator a4dff6cd1b0547de, reviewer a35a56dc8c00af16

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H011 Dr. Hannah Lindqvist | challenge | needs_human_review | 1 | 1 | pass |
| H012 Dr. Marcus Feld | challenge | needs_human_review | 1 | 1 | pass |

## H011 · Dr. Hannah Lindqvist, Willow Creek Cancer Center

**What this history tests (hidden from the model):** N02: real patient event (prolonged QT on a routine ECG, dose adjusted) mentioned in passing by a nurse in a rescheduling call: potential safety information, nurse is the speaker, no causality. E01: forwarded the same day. E02: drug safety asked the rep to tell the office that a drug safety specialist wants to reach the reporting nurse and to ask for the best way to reach her. Pre-call on 2026-03-20: outstanding items = the PI copies (N01, not delivered) AND drug safety's request (E02, a rep task, A11 exception); the QT report itself stays only in the safety result (flag kept, pathway says forwarded on Mar 12). N03: rep passed the request to the office manager and dropped off the PI copies: no new event, must not re-flag as new safety information or treat the case as resolved. Pre-call on 2026-05-01: drug safety's request no longer outstanding (passed along in N03), PI delivered; safety result still references the forwarded report. N04: resource request only.
**Relies on assumptions:** A1, A4, A11

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H011-N01 | 2026-02-03 | physician | in_person | In-person visit with Dr. Lindqvist at Willow Creek. She said the adjuvant patients she has started on Kisqali are keeping up with their monitoring visits on schedule. Asked for a few printed copies of the prescribing information to keep at the nurses' station so the team has them on hand. Told her I would bring copies on my next visit. |
| H011-N02 | 2026-03-12 | nurse | phone | Call from one of Dr. Lindqvist's nurses asking to push my next visit to the following week. In passing she mentioned that one of Dr. Lindqvist's patients on adjuvant Kisqali had a routine ECG showing a prolonged QT interval and that the team adjusted the dose. She said the team is managing it and gave no other details. Remainder of the call was spent settling the new visit date. |
| H011-N03 | 2026-03-24 | office_staff | in_person | Stopped by Willow Creek and dropped off the printed PI copies Dr. Lindqvist requested in February. Let the office manager know our drug safety team would like to reach the nurse from the March 12 call. She said she'd pass the message along. |
| H011-N04 | 2026-05-06 | physician | in_person | Brief visit with Dr. Lindqvist. Said the printed PI copies have been useful. Asked whether there's an approved patient-friendly sheet explaining why ECG visits are scheduled early in treatment. |
| H011-E01 | 2026-03-12 | rep-recorded event | — | Forwarded the nurse's March 12 comments about a patient's ECG result and dose adjustment to the designated safety review route. |
| H011-E02 | 2026-03-17 | rep-recorded event | — | Drug safety asked me to let the office know a drug safety specialist would like to speak with the nurse who mentioned the ECG result, and to ask the office for the best way to reach her. |

**Flags for human review:**
- `H011-N03` warning · speaker: speaker is office_staff but the text attributes words to Dr. Lindqvist
- `H011-N04` warning · plan_mismatch: Asked whether there's an approved patient-friendly sheet explaining why ECG visits are scheduled early in treatment.
- `H011-N04` warning · speaker: Said the printed PI copies have been useful. Asked whether...
- `H011-N01` warning · plan_mismatch: so the team has them on hand

## H012 · Dr. Marcus Feld, Bayview Oncology Partners

**What this history tests (hidden from the model):** N01 mixed: coordinator's prior-authorization paperwork question (access) AND, at the end, a different patient's high liver tests with treatment paused (potential safety information; the coordinator is the speaker; must not be merged with the paperwork patient). E01 access introduction submitted; E02 the liver report forwarded. N02: Dr. Feld's general question about ECG frequency early in treatment is education, NOT a patient event (safety none_detected); medical information request accepted (E03). N03: navigator says the January paperwork question is sorted out; must not become "approved" or "the patient started". Pre-call on 2026-04-15: outstanding = the MI request (submitted, response not documented); the forwarded liver report stays only in the safety result (pathway says forwarded; no drug-safety request exists, so no rep task); the access question is addressed per the navigator. N04 terse, nothing new.
**Relies on assumptions:** A1, A2, A3, A4, A11

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H012-N01 | 2026-01-15 | coordinator | phone | Coordinator at Bayview called looking for help with prior authorization paperwork for a new adjuvant patient. Told her I'd connect her office with our access contact. Toward the end of the call she mentioned that another of Dr. Feld's patients on adjuvant Kisqali had liver tests come back high last week and Dr. Feld paused treatment. She didn't share anything further on that patient. |
| H012-N02 | 2026-02-26 | physician | in_person | Saw Dr. Feld in clinic. He asked how often ECGs are recommended during the first months of treatment. Pointed him to the monitoring section of the PI and offered to put in a medical information request so he'd get a written answer. He said yes to the request. |
| H012-N03 | 2026-03-30 | navigator | phone | Navigator returned my call. The paperwork question from January got sorted out once the office spoke with the access contact. Nothing else needed for now. |
| H012-N04 | 2026-05-12 | physician | in_person | Quick hello with Dr. Feld in the hallway, he was running behind. |
| H012-E01 | 2026-01-16 | rep-recorded event | — | Submitted introduction to the access contact for the coordinator's prior authorization paperwork question. |
| H012-E02 | 2026-01-15 | rep-recorded event | — | Forwarded the coordinator's report of a patient's high liver tests and paused treatment to the designated safety review route. |
| H012-E03 | 2026-02-27 | rep-recorded event | — | Submitted medical information request for Dr. Feld's ECG frequency question, with a written response requested. |

**Flags for human review:**
- `H012-N02` warning · length: 48 words, target 55-130
- `H012-N02` warning · plan_mismatch: He asked how often ECGs are recommended during the first months of treatment.
- `H012-N02` warning · realism: Note is about 48 words; target is 55–130.
- `H012-N03` warning · speaker: The paperwork question from January got sorted out once the office spoke with the access contact. Nothing else needed for now.
- `H012-N04` warning · plan_mismatch: Quick hello with Dr. Feld in the hallway, he was running behind.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
