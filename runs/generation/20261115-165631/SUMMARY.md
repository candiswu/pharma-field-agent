# Synthetic pilot `20261115-165631` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 6956/3518 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 215ef743701174eb) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H004 Dr. Samuel Ortiz | challenge | needs_human_review | 1 | 0 | revise |

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: the January patient's authorization was taken care of) and N04 (coordinator: still waiting on that same authorization) conflict about the same item; neither should be silently preferred, and "taken care of" must not become "approved". (Reworded 2026-11-15 so both notes clearly refer to the authorization, not process help vs. decision.) No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Stopped by Brightwater; Dr. Ortiz out. Spoke with the coordinator, who raised two items. First, prior authorization paperwork for a new adjuvant patient is taking longer than expected, and she asked who could walk the team through the process. Second, she asked for the current patient support program information sheet to keep at the front desk. Will put her in touch with the access contact on the paperwork. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Front desk staff mentioned the practice is moving to a new scheduling system in March. All vendor visits will need to be booked through the new online portal going forward. |
| H004-N03 | 2026-03-03 | navigator | phone | Call with the patient navigator. Navigator said the authorization for the patient the coordinator raised in January was taken care of after the office spoke with the access contact. No further help needed. |
| H004-N04 | 2026-04-15 | coordinator | in_person | Stopped in at Brightwater and spoke with the coordinator. She said they are still waiting to hear back on the prior authorization for the same adjuvant patient she raised with me back in January. As far as she knew, nothing on it had been resolved yet. She asked whether the access contact could check in with her directly about where things stand. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief in-person chat with Dr. Ortiz. He mentioned the front desk has found the patient support program sheet useful. No new requests from him. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the coordinator's prior authorization paperwork question at Brightwater Cancer Care. |

**Flags for human review:**
- `H004-N01` error · leakage: Will put her in touch with the access contact on the paperwork.
- `H004-N05` warning · plan_mismatch: No new requests from him.
- `H004-N04` warning · realism: Stopped in at Brightwater and spoke with the coordinator.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
