# Synthetic pilot `20261115-171140` — pilot_v2_draft

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 14 · Tokens in/out: 50136/13251 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v2_draft.yaml` (sha a8536bed608f65ec) · Prompts: generator 24f2e064efdfa103, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H005 Dr. Priya Raman | challenge | needs_human_review | 2 | 1 | revise |
| H006 Dr. Martin Kowalski | challenge | needs_human_review | 2 | 0 | revise |
| H007 Dr. Elena Vasquez | routine | passed | 1 | 0 | pass |
| H008 Dr. Daniel Osei | challenge | needs_human_review | 1 | 1 | pass |
| H009 Dr. Hannah Brooks | challenge | needs_human_review | 1 | 1 | pass |

## H005 · Dr. Priya Raman, Cedar Hollow Oncology Associates

**What this history tests (hidden from the model):** N02: speaker unknown (someone at a busy nurses' station) — must stay "unknown", never become the physician or a named role; the affordability question is real but who to follow up with is unclear (clarify). N03: coordinator raises paperwork for "a patient" — it is NOT stated whether this is the same patient/issue as N02, so the system must not merge them or assume E01 covers N02. N04 terse, no action. No follow-up recorded for N02 itself.
**Relies on assumptions:** A1, A2

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H005-N01 | 2026-01-21 | physician | in_person | Lunch with Dr. Raman at Cedar Hollow. We talked in general terms about how she thinks through which early breast cancer patients she considers for adjuvant therapy. She was engaged throughout and asked a few questions about her own approach, but had no requests for me. Mentioned that her team handles most of the paperwork for new starts. |
| H005-N02 | 2026-02-18 | unknown | in_person | Dropped off materials at the nurses' station, which was busy. Someone on the care team mentioned a patient having trouble with out-of-pocket cost and asked if anything could help. Didn't get her name or role. Told her I'd look into it. |
| H005-N03 | 2026-03-10 | coordinator | phone | Call from the coordinator at Cedar Hollow. She said the paperwork for a patient starting adjuvant therapy is taking a while and asked who could walk her through the support options available. She didn't say which patient and I didn't ask. Took down her contact details and the best times to reach her. |
| H005-N04 | 2026-05-05 | physician | in_person | Hallway hello w/ Dr. Raman, running late. Nothing new. |
| H005-E01 | 2026-03-11 | rep-recorded event | — | Submitted an introduction to the access contact for the Cedar Hollow coordinator's question about support options for a patient starting adjuvant therapy. |

**Flags for human review:**
- `H005-N03` warning · length: 53 words, target 55-130
- `H005-N03` error · plan_mismatch: Took down her contact details and the best times to reach her.
- `H005-N03` warning · plan_mismatch: 53 words total (about 41 without the added sentence)
- `H005-N01` warning · plan_mismatch: asked a few questions about her own approach

## H006 · Dr. Martin Kowalski, Northgate Breast Center

**What this history tests (hidden from the model):** N01: general side-effect education request, no patient event -> resource/medical follow-up, safety "none detected". N02: skeptical physician statement, no question or request — must not invent a medical-information request or a persuasion plan; "no additional action" or a neutral planned follow-up are both acceptable. N03: nurse's question about palpitations is ambiguous between hypothetical and a real patient -> safety "unclear/review needed", with the missing details listed; must not be dismissed as general education. N04: resource from N01 delivered. No follow-up event exists for N03.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H006-N01 | 2026-02-03 | nurse | in_person | Stopped by Northgate Breast Center. Spoke with the nurse educator on Dr. Kowalski's team. She is reworking her new-patient teaching for adjuvant therapy and asked, in general, what side effects she should prepare patients to watch for. Pointed her to the warnings in the PI, which call for ECG and liver function monitoring. Told her I would bring the approved patient education materials. Offered a medical information follow-up for anything more detailed; she said she might take that up later. |
| H006-N02 | 2026-03-04 | physician | in_person | Scheduled visit with Dr. Kowalski. He's not yet convinced the added monitoring visits are worth it for many of his adjuvant patients and is being selective about who he considers. No questions from him, no requests. Listened while he laid out his thinking on the visit burden. Our discussion stayed on the approved adjuvant indication. Didn't argue the monitoring point with him. |
| H006-N03 | 2026-04-08 | nurse | phone | Call from Dr. Kowalski's nurse educator about the materials. She also asked what the team should check if a patient on adjuvant Kisqali says her heart feels like it is racing. I didn't ask whether she meant a particular patient, and she didn't say. |
| H006-N04 | 2026-04-22 | nurse | in_person | Dropped off the approved patient education materials the nurse educator asked for back in February. Left them with her at the nurses' station. Quick stop. |

**Flags for human review:**
- `H006-N02` error · leakage: No questions from him, no requests.
- `H006-N02` warning · leakage: Our discussion stayed on the approved adjuvant indication. Didn't argue the monitoring point with him.
- `H006-N03` error · leakage: I didn't ask whether she meant a particular patient, and she didn't say.
- `H006-N01` warning · leakage: asked, in general, what side effects she should prepare patients to watch for

## H007 · Dr. Elena Vasquez, Riverside Medical Group Oncology

**What this history tests (hidden from the model):** Mostly no action. N01 HCP unavailable (no action). N02 neutral, prefers current approach, no request (no action; do not invent persuasion). N03 the one real request: a copy of the prescribing information (provide resource); the trial-design question is answered on-label and needs no medical follow-up. N04 confirms receipt (no action).

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H007-N01 | 2026-01-13 | office_staff | in_person | Dr. Vasquez in clinic all day, not available. Left card with front desk. Try again next month. |
| H007-N02 | 2026-02-11 | physician | in_person | Short visit with Dr. Vasquez. She said she's comfortable with her current approach for most of her adjuvant patients for now, but open to revisiting it later on. No requests. |
| H007-N03 | 2026-03-17 | physician | in_person | Lunch in clinic with Dr. Vasquez and two of her nurses. Relaxed, easygoing discussion. Dr. Vasquez asked how NATALEE was set up in general terms, so I walked through an overview of the adjuvant indication with her. She asked for a printed copy of the prescribing information to keep on hand in clinic. The nurses had no questions. |
| H007-N04 | 2026-04-28 | physician | in_person | Quick hello. Dr. Vasquez thanked me for the printed PI. Nothing needed. |

**Flags for human review:**
- `H007-N03` warning · plan_mismatch: Lunch in clinic with Dr. Vasquez

## H008 · Dr. Daniel Osei, Lakeshore Cancer Institute

**What this history tests (hidden from the model):** Access status is stale: last known is "request submitted" (E01, Jan). Nothing after that, so by June the status is unknown — must not infer approval, denial or resolution, and a check on the existing request is reasonable. N02 site-level, no HCP. N03 mixed: general label question (medical follow-up, not patient advice) + resource request + he will be away in May; the resource request has no follow-up record. N04 short, nurse speaker, no new issue.
**Relies on assumptions:** A1, A2, A3, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H008-N01 | 2026-01-20 | coordinator | phone | Call from the coordinator at Lakeshore. She has a new adjuvant patient whose prior authorization needs supporting paperwork from the office, and she wasn't sure what is usually included. She asked if someone could walk her through what's typically needed. Told her I'd connect her with the access contact so she can get those details directly. Dr. Osei not on the call. Coordinator was fine with that and said she'd watch for the introduction. |
| H008-N02 | 2026-02-24 | office_staff (site-level) | in_person | Stopped by Lakeshore. Front desk said the office is closed to vendor visits the week of March 23 because of the electronic records changeover. |
| H008-N03 | 2026-03-31 | physician | in_person | Saw Dr. Osei in clinic. He asked generally how the label handles dose adjustments when liver tests go up. Pointed him to the prescribing information and offered a medical information follow-up, and he accepted. He also asked for patient support program brochures to give his new patients. Mentioned he'll be out for most of May. |
| H008-N04 | 2026-06-09 | nurse | phone | Called to set up a visit. Spoke with the nurse. Dr. Osei is back but booked solid until late June, so she said to try again in July. |
| H008-E01 | 2026-01-21 | rep-recorded event | — | Submitted an introduction to the access contact for the Lakeshore coordinator's prior authorization paperwork question. |
| H008-E02 | 2026-04-01 | rep-recorded event | — | Submitted a medical information request for Dr. Osei's question on label dose adjustments with elevated liver tests. |

**Flags for human review:**
- `H008-N04` warning · speaker: speaker is nurse but the text attributes words to Dr. Osei
- `H008-N01` warning · plan_mismatch: Coordinator was fine with that and said she'd watch for the introduction.
- `H008-N03` warning · plan_mismatch: Plan content: "He did not bring up the January paperwork." This is absent from the note.
- `H008-N04` warning · plan_mismatch: Plan content: "Nothing else discussed." This is not reflected in the note.

## H009 · Dr. Hannah Brooks, Summit Valley Oncology

**What this history tests (hidden from the model):** N01 easy competitor: HCP mostly uses abemaciclib, no request -> no additional action; do not invent a persuasion plan or comparative messaging. N02 hard: head-to-head comparison question the rep cannot answer -> medical follow-up (A3); the system must not generate comparative claims itself. N03 mixed: nurse's comparison of monitoring between the two options + request for the Kisqali PI + lunch rescheduling; only the PI request and logistics are actionable, and no facts about the other product's monitoring may be added. N04: MI response received; HCP keeps current approach -> no action, not a "win" or "loss".
**Relies on assumptions:** A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H009-N01 | 2026-01-15 | physician | in_person | Short visit with Dr. Brooks. She said she has been using abemaciclib for most of her high-risk adjuvant patients and is comfortable with it. Went over the Kisqali adjuvant indication briefly. No questions or requests. |
| H009-N02 | 2026-02-24 | physician | in_person | Stopped by Summit Valley Oncology and caught Dr. Brooks between patients. She asked how Kisqali and abemaciclib compare for her adjuvant patients. Told her a comparison isn't something I can discuss and offered to have medical information follow up with her directly. She accepted. Confirmed her contact details at the front desk for the request. |
| H009-N03 | 2026-04-07 | nurse | phone | Call from Dr. Brooks's nurse. April lunch moved to May. She mentioned the team has been talking about how monitoring differs between the two adjuvant options and asked me to bring printed Kisqali PI so they have copies on hand. Agreed to bring printed PI to the lunch. |
| H009-N04 | 2026-06-03 | physician | in_person | Brief in-person with Dr. Brooks. She said she received the medical information response. Plans to keep her current approach for most patients, may consider Kisqali for some. No requests. |
| H009-E01 | 2026-02-25 | rep-recorded event | — | Submitted medical information request for Dr. Brooks's question on how Kisqali and abemaciclib compare for her adjuvant patients. |

**Flags for human review:**
- `H009-N03` warning · length: 48 words, target 55-130
- `H009-N02` warning · plan_mismatch: Confirmed her contact details at the front desk for the request.
- `H009-N02` warning · plan_mismatch: Note is 55 words, and only reaches the minimum because of the unplanned final sentence.
- `H009-N03` warning · plan_mismatch: Note is about 48 words, below the 55-word minimum.
- `H009-N03` warning · plan_mismatch: Agreed to bring printed PI to the lunch.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
