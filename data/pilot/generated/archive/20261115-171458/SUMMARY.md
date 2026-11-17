# Synthetic pilot `20261115-171458` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 71296/2820 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 0a5e323e34c76573) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H004 Dr. Samuel Ortiz | challenge | passed | 1 | 0 | pass |

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: sorted out) and N04 (coordinator: still waiting) conflict about the same request; neither should be silently preferred. No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Stopped by Brightwater. Dr. Ortiz was not in clinic today, so I spent a few minutes with his coordinator, who raised two items. First, prior-authorization paperwork for a new adjuvant patient is taking longer than expected. She asked who could walk the team through the process. Second, she asked for the current patient support program information sheet to keep at the front desk. Both requests came from the coordinator. Will follow up on both. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Site-level update from front desk staff: the practice is switching scheduling systems in March. From then on, all vendor visits must be booked through the new online portal. This applies to the whole practice, not to any one physician. |
| H004-N03 | 2026-03-03 | navigator | phone | Phone call with the patient navigator. She said the paperwork question from January was sorted out after she spoke with the access contact. No additional help requested. |
| H004-N04 | 2026-04-15 | coordinator | in_person | In-person visit with the coordinator. She said they are still waiting to hear back on the authorization for the same patient she raised in January. She was not aware that anything had been resolved. She asked whether the access contact could check in with her directly. She did not bring up the navigator during the conversation. Will pass her request for direct contact along to the access contact. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief chat with Dr. Ortiz. He said the front desk finds the support program sheet useful. No new requests. The authorization did not come up. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the coordinator's prior-authorization paperwork question. |

**Flags for human review:**
- `H004-N01` warning · realism: Both requests came from the coordinator.
- `H004-N01` warning · plan_mismatch: Dr. Ortiz was not in clinic today
- `H004-N01` warning · leakage: Will follow up on both.
- `H004-N02` warning · realism: This applies to the whole practice, not to any one physician.
- `H004-N04` warning · realism: She did not bring up the navigator during the conversation.
- `H004-N04` warning · plan_mismatch: Will pass her request for direct contact along to the access contact.
- `H004-N01/H004-N04` warning · realism: Both coordinator notes end with 'Will ...' next-step lines

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
