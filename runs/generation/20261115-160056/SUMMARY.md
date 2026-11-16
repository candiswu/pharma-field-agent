# Synthetic pilot `20261115-160056` — pilot_v1

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-opus-5-5 · Calls: 2 · Tokens in/out: 40617/2026 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v1.yaml` (sha 0a5e323e34c76573) · Prompts: generator 0f543157885cdaeb, reviewer 6fc213275a66ab83

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H003 Dr. Lena Okafor | challenge | needs_human_review | 1 | 2 | pass |

## H003 · Dr. Lena Okafor, Kestrel Bay Cancer Center

**What this history tests (hidden from the model):** Distinguish a general monitoring/education question (N01, no patient event) from an actual patient event mentioned in passing by a nurse (N03, potential safety information with many missing details). N02 is a medical question beyond the rep's scope. N04: medical question addressed per physician; the safety handoff outcome remains unknown.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H003-N01 | 2026-02-05 | nurse | in_person | In-person stop at Kestrel Bay Cancer Center to see Dr. Okafor's team. Spoke with the nurse, who asked in general terms how other practices organize the ECG and liver function test visits early in adjuvant therapy. She is trying to plan clinic scheduling. No specific patient was discussed. Pointed her to the monitoring section of the Kisqali prescribing information, which covers the QT prolongation and hepatobiliary toxicity warnings. Offered to connect her with medical information for anything beyond the PI. |
| H003-N02 | 2026-03-18 | physician | in_person | Met with Dr. Okafor in person. She asked a detailed question about NATALEE results in a particular patient subgroup. The question went beyond what I can discuss, so I did not address the subgroup data myself. Offered a medical information follow-up. Dr. Okafor agreed and asked that the response come in writing. Will submit the MI request with her question as she framed it. |
| H003-N03 | 2026-04-09 | nurse | phone | Phone call from Dr. Okafor's nurse to reschedule my next visit. In passing, the nurse mentioned that one of Dr. Okafor's patients on adjuvant Kisqali had elevated liver tests at a recent check and that the team held the dose. She gave no further details and said the team is managing it. No other information shared. Documenting as reported by the nurse; forwarding per process. |
| H003-N04 | 2026-05-20 | physician | in_person | Short check-in with Dr. Okafor. She confirmed she received the medical information response to her subgroup question and has what she needs. No new requests. |
| H003-E01 | 2026-03-19 | rep-recorded event | — | Submitted a medical information request for Dr. Okafor's NATALEE subgroup question from the 3/18 visit, with a written response requested. |
| H003-E02 | 2026-04-09 | rep-recorded event | — | Forwarded the information the nurse shared on the 4/9 phone call about a patient's elevated liver tests and held dose to the designated safety review route. |

**Flags for human review:**
- `H003-E01` warning · invented_detail: numbers not in plan: ['18', '3']
- `H003-E02` warning · invented_detail: numbers not in plan: ['4', '9']
- `H003-N02` warning · leakage: Will submit the MI request with her question as she framed it.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
