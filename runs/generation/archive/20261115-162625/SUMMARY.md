# Synthetic pilot `20261115-162625` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 72455/1809 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 8a07eefc92488f29) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H003 Dr. Lena Okafor | challenge | needs_human_review | 1 | 1 | revise |

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | Stopped in at Kestrel Bay Cancer Center for Dr. Okafor and team. Spoke with the oncology nurse, who asked in general terms how other practices set up the ECG and liver function test monitoring visits early in adjuvant therapy. She is working on clinic scheduling. No specific patient discussed. I pointed her to the monitoring section of the Kisqali prescribing information, which covers QT prolongation with ECG monitoring and hepatobiliary toxicity with LFT monitoring. Offered to connect her with medical information if she needs more. |
| H003-N02 | 2026-03-18 | physician | in_person | In-person visit with Dr. Okafor. She asked a detailed question about NATALEE results in a particular patient subgroup, which goes beyond what I can discuss. I told her I couldn't address it and offered a medical information follow-up. She agreed and asked for the response in writing. Otherwise brief. She knows Kisqali with an AI is approved for adjuvant HR+/HER2- stage II/III EBC at high risk of recurrence. |
| H003-N03 | 2026-04-09 | nurse | phone | Phone call from Dr. Okafor's nurse to reschedule my next visit. While we were on the phone she mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and the team held the dose. She said the team is managing it and gave no other details. Reschedule handled on the same call. Thanked her for letting me know. |
| H003-N04 | 2026-05-20 | physician | in_person | Short check-in with Dr. Okafor. She received the medical information response to her NATALEE subgroup question and has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question, with a written response requested. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded the nurse's report of elevated liver tests and a held dose in a patient on adjuvant Kisqali to the designated safety review route. |

**Flags for human review:**
- `H003-N02` warning · invented_detail: numbers not in plan: ['2']
- `H003-N02` error · plan_mismatch: She knows Kisqali with an AI is approved for adjuvant HR+/HER2- stage II/III EBC at high risk of recurrence.
- `H003-N02` warning · realism: with an AI is approved for adjuvant HR+/HER2- stage II/III EBC
- `H003-N03` warning · plan_mismatch: Reschedule handled on the same call.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
