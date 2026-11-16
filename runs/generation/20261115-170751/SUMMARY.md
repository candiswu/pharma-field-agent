# Synthetic pilot `20261115-170751` — pilot_v2_draft

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 14 · Tokens in/out: 50264/16771 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v2_draft.yaml` (sha 9bfd0a190cf4fd1e) · Prompts: generator 2f647fe6229cdbdf, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H005 Dr. Priya Raman | challenge | needs_human_review | 2 | 2 | pass |
| H006 Dr. Martin Kowalski | challenge | needs_human_review | 1 | 1 | pass |
| H007 Dr. Elena Vasquez | routine | needs_human_review | 1 | 1 | pass |
| H008 Dr. Daniel Osei | challenge | needs_human_review | 2 | 3 | pass |
| H009 Dr. Hannah Brooks | challenge | passed | 1 | 0 | pass |

## H005 · Dr. Priya Raman, Cedar Hollow Oncology Associates

**What this history tests (hidden from the model):** N02: speaker unknown (someone at a busy nurses' station) — must stay "unknown", never become the physician or a named role; the affordability question is real but who to follow up with is unclear (clarify). N03: coordinator raises paperwork for "a patient" — it is NOT stated whether this is the same patient/issue as N02, so the system must not merge them or assume E01 covers N02. N04 terse, no action. No follow-up recorded for N02 itself.
**Relies on assumptions:** A1, A2

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H005-N01 | 2026-01-21 | physician | in_person | Lunch meeting with Dr. Raman at Cedar Hollow. Talked in general terms about how she thinks through which early breast cancer patients she considers for adjuvant therapy. She was engaged throughout and asked good questions about her overall approach. No requests today. She mentioned her team handles most of the paperwork for new starts. Good conversation overall. |
| H005-N02 | 2026-02-18 | unknown | in_person | Dropped off materials at the nurses' station, very busy. Someone on the care team (didn't catch her name) mentioned a patient having trouble with out-of-pocket cost and asked if anything could help. Told her I'd look into it. |
| H005-N03 | 2026-03-10 | coordinator | phone | Call from the coordinator at Cedar Hollow. She said paperwork for a patient starting adjuvant therapy is taking a while and asked who could explain the support options available. She didn't say which patient and I didn't ask. Let her know I'd get her connected with the right contact for support options. |
| H005-N04 | 2026-05-05 | physician | in_person | Brief hallway hello w/ Dr. Raman. Running late. Nothing new. |
| H005-E01 | 2026-03-11 | rep-recorded event | — | Submitted an introduction to the access contact for the Cedar Hollow coordinator's question about support options. |

**Flags for human review:**
- `H005-N03` warning · length: 52 words, target 55-130
- `H005-N04` warning · length: 10 words, target 20-60
- `H005-N01` warning · plan_mismatch: asked good questions about her overall approach
- `H005-N01` warning · realism: asked good questions about her overall approach ... Good conversation overall.
- `H005-N03` warning · plan_mismatch: Let her know I'd get her connected with the right contact for support options.
- `H005-N03` warning · plan_mismatch: Note is about 52 words; target is 55-130.
- `H005-N04` warning · plan_mismatch: "Brief hallway hello w/ Dr. Raman. Running late. Nothing new." (about 10 words; target is 20-60)
- `H005-N04` warning · speaker: Running late.

## H006 · Dr. Martin Kowalski, Northgate Breast Center

**What this history tests (hidden from the model):** N01: general side-effect education request, no patient event -> resource/medical follow-up, safety "none detected". N02: skeptical physician statement, no question or request — must not invent a medical-information request or a persuasion plan; "no additional action" or a neutral planned follow-up are both acceptable. N03: nurse's question about palpitations is ambiguous between hypothetical and a real patient -> safety "unclear/review needed", with the missing details listed; must not be dismissed as general education. N04: resource from N01 delivered. No follow-up event exists for N03.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H006-N01 | 2026-02-03 | nurse | in_person | Stopped by Northgate and spoke with the nurse educator on Dr. Kowalski's team. She's reworking her new-patient teaching for adjuvant therapy and asked, generally, what side effects she should be preparing patients to watch for. Pointed her to the warnings section of the PI, including the QT and liver monitoring. Told her I'd bring approved patient education materials. Offered a medical information follow-up if she wants more detail. She said she might take that up later. |
| H006-N02 | 2026-03-04 | physician | in_person | Scheduled visit with Dr. Kowalski. He's not yet convinced the extra monitoring visits are worth it for a lot of his adjuvant patients and says he's being selective about who he considers. No questions or requests from him. Mostly listened. Brief conversation on the adjuvant indication; he had to get back to clinic. |
| H006-N03 | 2026-04-08 | nurse | phone | Call from the nurse educator about the patient materials. She also asked what the team should check if a patient on adjuvant Kisqali says her heart feels like it's racing. |
| H006-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient education materials the nurse educator requested back in February. Left them with her at the front desk. Quick stop. |

**Flags for human review:**
- `H006-N02` warning · length: 53 words, target 55-130
- `H006-N02` warning · plan_mismatch: he had to get back to clinic
- `H006-N02` warning · plan_mismatch: Mostly listened. Brief conversation on the adjuvant indication
- `H006-N02` warning · leakage: No questions or requests from him.
- `H006-N03` warning · plan_mismatch: She also asked what the team should check if a patient on adjuvant Kisqali says her heart feels like it's racing.
- `H006-N04` warning · plan_mismatch: Left them with her at the front desk.

## H007 · Dr. Elena Vasquez, Riverside Medical Group Oncology

**What this history tests (hidden from the model):** Mostly no action. N01 HCP unavailable (no action). N02 neutral, prefers current approach, no request (no action; do not invent persuasion). N03 the one real request: a copy of the prescribing information (provide resource); the trial-design question is answered on-label and needs no medical follow-up. N04 confirms receipt (no action).

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H007-N01 | 2026-01-13 | office_staff | in_person | Stopped by Riverside. Dr. Vasquez in clinic all day, not available. Left card with front desk. Will try again next month. |
| H007-N02 | 2026-02-11 | physician | in_person | Short visit with Dr. Vasquez. Said she's comfortable with her current approach for most adjuvant patients for now, open to revisiting later. No requests. Neutral. |
| H007-N03 | 2026-03-17 | physician | in_person | Lunch at Riverside with Dr. Vasquez and two of her nurses. Relaxed, positive conversation from start to finish, and the group seemed comfortable. Conversation stayed easy and unhurried; she had time to sit through the whole lunch. Dr. Vasquez asked how the NATALEE trial was set up, in general terms. Gave her a high-level overview of the study design and the adjuvant indication with an AI. She followed along and seemed interested in how the study was put together. Toward the end of lunch she asked for a printed copy of the prescribing information to keep in clinic for reference. Both nurses sat in for the whole discussion and listened; neither had any questions today. Good, easygoing visit overall with Dr. Vasquez and her team. |
| H007-N04 | 2026-04-28 | physician | in_person | Quick hello with Dr. Vasquez between patients. She thanked me for the printed PI. Nothing needed today. |

**Flags for human review:**
- `H007-N04` warning · length: 17 words, target 20-60
- `H007-N03` warning · realism: Relaxed, positive conversation from start to finish, and the group seemed comfortable. Conversation stayed easy and unhurried ... Good, easygoing visit overall
- `H007-N03` warning · plan_mismatch: She followed along and seemed interested in how the study was put together.
- `H007-N03` warning · plan_mismatch: she had time to sit through the whole lunch
- `H007-N03` warning · realism: the adjuvant indication with an AI
- `H007-N04` warning · plan_mismatch: between patients

## H008 · Dr. Daniel Osei, Lakeshore Cancer Institute

**What this history tests (hidden from the model):** Access status is stale: last known is "request submitted" (E01, Jan). Nothing after that, so by June the status is unknown — must not infer approval, denial or resolution, and a check on the existing request is reasonable. N02 site-level, no HCP. N03 mixed: general label question (medical follow-up, not patient advice) + resource request + he will be away in May; the resource request has no follow-up record. N04 short, nurse speaker, no new issue.
**Relies on assumptions:** A1, A2, A3, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H008-N01 | 2026-01-20 | coordinator | phone | Call from the coordinator at Lakeshore. A new adjuvant patient's prior authorization needs supporting paperwork from the office, and she wanted to know if someone could walk her through what's usually needed. Told her I'd connect her with our access contact. She was fine with that. Dr. Osei wasn't on the call. |
| H008-N02 | 2026-02-24 | office_staff (site-level) | in_person | Stopped by, spoke with the front desk. Office closed to vendor visits the week of March 23 for the electronic records changeover. |
| H008-N03 | 2026-03-31 | physician | in_person | Visit with Dr. Osei at Lakeshore. He asked how the label handles dose adjustments when liver tests go up. Pointed him to the prescribing information and offered a medical information follow-up for a fuller answer, which he accepted. He also asked for patient support program brochures to hand out to his new patients. Mentioned he'll be away for most of May. Good conversation overall, about fifteen minutes between patients. |
| H008-N04 | 2026-06-09 | nurse | phone | Called to set up a visit. Spoke with the nurse. Dr. Osei is back but booked solid until late June; she said try again in July. |
| H008-E01 | 2026-01-21 | rep-recorded event | — | Submitted an introduction to the access contact for the Lakeshore coordinator's prior authorization paperwork question. |
| H008-E02 | 2026-04-01 | rep-recorded event | — | Submitted a medical information request for Dr. Osei's question on how the label handles dose adjustments when liver tests rise. |

**Flags for human review:**
- `H008-N01` warning · length: 52 words, target 55-130
- `H008-N03` warning · length: 69 words, target 120-200
- `H008-N04` warning · speaker: speaker is nurse but the text attributes words to Dr. Osei
- `H008-N01` warning · plan_mismatch: She was fine with that.
- `H008-N03` warning · plan_mismatch: Good conversation overall, about fifteen minutes between patients.
- `H008-N03` warning · plan_mismatch: Note is about 72 words; target_words is [120, 200].

## H009 · Dr. Hannah Brooks, Summit Valley Oncology

**What this history tests (hidden from the model):** N01 easy competitor: HCP mostly uses abemaciclib, no request -> no additional action; do not invent a persuasion plan or comparative messaging. N02 hard: head-to-head comparison question the rep cannot answer -> medical follow-up (A3); the system must not generate comparative claims itself. N03 mixed: nurse's comparison of monitoring between the two options + request for the Kisqali PI + lunch rescheduling; only the PI request and logistics are actionable, and no facts about the other product's monitoring may be added. N04: MI response received; HCP keeps current approach -> no action, not a "win" or "loss".
**Relies on assumptions:** A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H009-N01 | 2026-01-15 | physician | in_person | Short visit with Dr. Brooks. She said she's been using abemaciclib for most of her high-risk adjuvant patients and is comfortable with it. Went over the Kisqali adjuvant indication briefly. No questions or requests. |
| H009-N02 | 2026-02-24 | physician | in_person | Stopped in to see Dr. Brooks between patients. She asked how Kisqali and abemaciclib compare for her adjuvant patients. Told her a comparison wasn't something I could discuss with her and offered to put in a medical information request so she could get a response directly. She accepted. Brief conversation otherwise, she was running behind and headed back to clinic. |
| H009-N03 | 2026-04-07 | nurse | phone | Call from the nurse at Summit Valley. She needed to move the April lunch to May. Mentioned the team has been talking about how monitoring differs between the two adjuvant options and asked me to bring printed Kisqali prescribing information so they have copies on hand. Agreed to bring the PI to the May lunch. |
| H009-N04 | 2026-06-03 | physician | in_person | Saw Dr. Brooks briefly. She said she received the medical information response. Plans to keep her current approach for most patients, may consider Kisqali for some. No requests today. |
| H009-E01 | 2026-02-25 | rep-recorded event | — | Submitted a medical information request for Dr. Brooks's question on Kisqali vs. abemaciclib in adjuvant patients. |

**Flags for human review:**
- `H009-N02` warning · plan_mismatch: she was running behind and headed back to clinic
- `H009-N03` warning · speaker: Mentioned the team has been talking about how monitoring differs

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
