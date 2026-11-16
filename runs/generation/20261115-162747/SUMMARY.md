# Synthetic pilot `20261115-162747` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 2 · Tokens in/out: 72403/2651 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 8a07eefc92488f29) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H003 Dr. Lena Okafor | challenge | passed | 1 | 0 | pass |

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | Stopped by Kestrel Bay and spoke with Dr. Okafor's nurse. She asked in general terms how other practices organize the ECG and liver function test visits early in adjuvant therapy, since she is trying to plan clinic scheduling around them. No specific patient came up. I pointed her to the monitoring section of the Kisqali prescribing information, which covers QT prolongation with ECG monitoring and hepatobiliary toxicity with LFT monitoring. I offered to connect her with medical information if she wants more detail. |
| H003-N02 | 2026-03-18 | physician | in_person | Met with Dr. Okafor at Kestrel Bay. She asked a detailed question about NATALEE results in a particular patient subgroup. That's beyond what I can discuss, so I offered to put in a medical information request so she gets a response from the medical team. She agreed and asked for the response in writing. Otherwise a brief visit. |
| H003-N03 | 2026-04-09 | nurse | phone | Dr. Okafor's nurse called to reschedule my next visit to Kestrel Bay. In passing, she mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and that the team held the dose. She gave no further details and said the team is managing it. The rest of the call was about finding a new visit time. |
| H003-N04 | 2026-05-20 | physician | in_person | Quick check-in with Dr. Okafor. She got the medical information response to her NATALEE subgroup question and has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question, with a written response requested. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded what Dr. Okafor's nurse said on today's call about a patient's elevated liver tests and held dose to the designated safety review route. |

**Flags for human review:**
- `H003-N02` warning · plan_mismatch: Otherwise a brief visit.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
