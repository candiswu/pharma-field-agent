# Synthetic pilot `gen-v7-smoke` — pilot_v7

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 2 · Tokens in/out: 10031/798 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v7.yaml` (sha bc3074eebbccb61d) · Prompts: generator 7530d4673032ae6b, reviewer facfa2cb920e68b2

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H050 Dr. Rachel Moreno | routine | passed | 1 | 0 | pass |

## H050 · Dr. Rachel Moreno, Pinecrest Oncology

**What this history tests (hidden from the model):** Prior authorization delay resolved per the office. N02 coordinator (speaker = coordinator): a new patient's first fill waits on the insurer's prior authorization -> access issue, offer access contact (E01). N03 two days later, coordinator: the insurer asked for the pathology report, office sending it (still open). N04 rep's office-level check-in: the authorization came through and the patient has the first fill -> resolved as reported by the office (A20), never credited to the access contact. N05 GROUP visit (physician and nurse), each attributed.
**Relies on assumptions:** A1, A2, A20

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H050-N01 | 2026-01-13 | physician | in_person | Saw Dr. Moreno at Pinecrest. Went through the approved NATALEE summary as it relates to her high-risk stage II and III patients. She asked for monitoring calendars for her nurses. Told her I'd bring some next time. |
| H050-N02 | 2026-02-10 | coordinator | in_person | Stopped by Pinecrest and dropped off the monitoring calendars for Dr. Moreno's nurses. While there, her coordinator told me a new patient's adjuvant Kisqali prescription has been sitting with the insurer on prior authorization for more than a week. She asked whether anyone could help the office work through it. Said I would put her in touch with our access contact. |
| H050-N03 | 2026-02-12 | coordinator | phone | Dr. Moreno's coordinator called back. The access contact reached her. Insurer has asked for the pathology report and the office is sending it over. |
| H050-N04 | 2026-03-04 | coordinator | phone | Called Dr. Moreno's coordinator to see if the office still needed anything on access. She said the prior auth came through and the patient has her first fill. |
| H050-N05 | 2026-06-09 | physician | in_person | Met with Dr. Moreno and her nurse at Pinecrest. Walked both of them through the approved dosing card, covering the 21 days on, 7 days off cycle. The nurse asked for more patient brochures for the office. Dr. Moreno asked for the approved patient material on the 3-year treatment course so she can share it with new patients. |
| H050-E01 | 2026-02-11 | rep-recorded event | — | Submitted an introduction to the access contact for the prior authorization raised by Dr. Moreno's coordinator. |

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
