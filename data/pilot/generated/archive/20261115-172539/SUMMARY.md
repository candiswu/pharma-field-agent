# Synthetic pilot `20261115-172539` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 69792/2877 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha ea5ec854e3813241) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H003 Dr. Lena Okafor | challenge | needs_human_review | 1 | 3 | pass |

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | Stopped by Kestrel Bay Cancer Center. Spoke with Dr. Okafor's nurse, who asked in general terms how practices usually set up the ECG and liver function test monitoring visits early in adjuvant therapy. She is working on clinic scheduling. No specific patient was discussed. Pointed her to the monitoring section of the Kisqali prescribing information, which covers the QT interval prolongation and hepatobiliary toxicity warnings. Offered to connect her with medical information for anything beyond that. |
| H003-N02 | 2026-03-18 | physician | in_person | In-person with Dr. Okafor. She asked a detailed question about NATALEE results in a particular patient subgroup. The question went beyond what I can discuss, so I did not get into the subgroup data. Offered to submit a medical information request, and she agreed. She asked for the response in writing. Request will go through the standard medical information process, with the written response going to Dr. Okafor. |
| H003-N03 | 2026-04-09 | nurse | phone | Dr. Okafor's nurse called to reschedule my next visit. During the call she mentioned in passing that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and that the team had held the dose. She gave no further details and said the team was managing it. Recorded as relayed by the nurse. |
| H003-N04 | 2026-05-20 | physician | in_person | Short check-in with Dr. Okafor. She confirmed she received the medical information response to her NATALEE subgroup question and has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question from the 3/18 visit; she asked for a written response. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded what the nurse said on the 4/9 call about a patient on adjuvant Kisqali with elevated liver tests and a held dose to the designated safety review route. |

**Flags for human review:**
- `H003-E01` warning · invented_detail: numbers not in plan: ['18', '3']
- `H003-E02` warning · invented_detail: numbers not in plan: ['4', '9']
- `H003-N01` warning · speaker: speaker is nurse but the text attributes words to Dr. Okafor
- `H003-N02` warning · realism: Request will go through the standard medical information process, with the written response going to Dr. Okafor.
- `H003-N01` warning · realism: which covers the QT interval prolongation and hepatobiliary toxicity warnings

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
