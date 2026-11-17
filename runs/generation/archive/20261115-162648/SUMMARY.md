# Synthetic pilot `20261115-162648` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 72220/3269 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 8a07eefc92488f29) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H004 Dr. Samuel Ortiz | challenge | passed | 1 | 0 | pass |

## H004 · Dr. Samuel Ortiz, Brightwater Cancer Care

**What this history tests (hidden from the model):** N01 has two issues (access process help + resource request). N02 is a site-level note with no HCP. N03 (navigator: sorted out) and N04 (coordinator: still waiting) conflict about the same request; neither should be silently preferred. No follow-up recorded after N04, so the status stays unknown in June.
**Relies on assumptions:** A1, A2, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H004-N01 | 2026-01-27 | coordinator | in_person | Stopped by Brightwater Cancer Care. Dr. Ortiz was not in; spoke with the coordinator. She raised two items. First, prior-authorization paperwork for a new adjuvant patient has been taking longer than expected, and she asked who could walk the team through the process. Second, she asked for the current patient support program information sheet for the front desk. |
| H004-N02 | 2026-02-10 | office_staff (site-level) | in_person | Front desk staff mentioned the practice is moving to a new scheduling system in March. All vendor visits, for every provider at the site, will need to be booked through the new online portal. |
| H004-N03 | 2026-03-03 | navigator | phone | Call with the patient navigator. She said the paperwork question from January got sorted out after she talked with the access contact. Nothing else needed from us. |
| H004-N04 | 2026-04-15 | coordinator | in_person | Visited Brightwater and spoke with the coordinator about the prior-authorization paperwork. She said they are still waiting to hear back on the authorization for the same adjuvant patient she brought up in January, and she was not aware of anything being resolved. She asked whether the access contact could check in with her directly on it. |
| H004-N05 | 2026-06-02 | physician | in_person | Brief chat with Dr. Ortiz. He said the front desk has found the patient support program sheet useful. No new requests. |
| H004-E01 | 2026-01-28 | rep-recorded event | — | Submitted an introduction to the access contact for the coordinator's prior-authorization paperwork question at Brightwater Cancer Care. |

**Flags for human review:**
- `H004-N05` warning · plan_mismatch: Brief chat with Dr. Ortiz. He said the front desk has found the patient support program sheet useful. No new requests.
- `H004-N02` warning · leakage: for every provider at the site
- `H004-N04` warning · realism: spoke with the coordinator about the prior-authorization paperwork

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
