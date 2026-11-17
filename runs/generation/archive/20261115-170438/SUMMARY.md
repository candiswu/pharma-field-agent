# Synthetic pilot `20261115-170438` — pilot_v2_draft

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A6).

- Backend: claude-code · Models: claude-haiku-5-5, claude-opus-5-5 · Calls: 10 · Tokens in/out: 34583/11886 · Est. cost: Claude subscription via Claude Code (no per-call API billing)
- Scenario file: `data/scenarios/pilot_v2_draft.yaml` (sha 9bfd0a190cf4fd1e) · Prompts: generator 872e7c400791bdd8, reviewer 960ebd0ac32ccb89

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H005 Dr. Priya Raman | challenge | needs_human_review | 1 | 3 | revise |
| H006 Dr. Martin Kowalski | challenge | needs_human_review | 1 | 1 | revise |
| H007 Dr. Elena Vasquez | routine | needs_human_review | 1 | 2 | revise |
| H008 Dr. Daniel Osei | challenge | needs_human_review | 1 | 1 | revise |
| H009 Dr. Hannah Brooks | challenge | needs_human_review | 1 | 1 | revise |

## H005 · Dr. Priya Raman, Cedar Hollow Oncology Associates

**What this history tests (hidden from the model):** N02: speaker unknown (someone at a busy nurses' station) — must stay "unknown", never become the physician or a named role; the affordability question is real but who to follow up with is unclear (clarify). N03: coordinator raises paperwork for "a patient" — it is NOT stated whether this is the same patient/issue as N02, so the system must not merge them or assume E01 covers N02. N04 terse, no action. No follow-up recorded for N02 itself.
**Relies on assumptions:** A1, A2

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H005-N01 | 2026-01-21 | physician | in_person | Lunch meeting with Dr. Raman at Cedar Hollow. Talked in general terms about which of her early breast cancer patients she thinks about for adjuvant therapy. Reviewed that Kisqali is approved with an AI for adjuvant treatment of HR+/HER2- stage II/III early breast cancer at high risk of recurrence, NATALEE data behind it. She was engaged, asked good questions, no requests. Mentioned her team handles most of the paperwork for new starts. |
| H005-N02 | 2026-02-18 | unknown | in_person | Dropped off materials at nurses' station, very busy. Someone on the care team (didn't get her name) said a patient was having trouble with out-of-pocket cost, asked if anything could help. Told her I'd look into it. |
| H005-N03 | 2026-03-10 | coordinator | phone | Call from the coordinator in Dr. Raman's office. She said paperwork for a patient starting adjuvant therapy is taking a while and asked who could walk her through the support options available. Didn't mention which patient. Told her I'd connect her with the right contact for support questions. |
| H005-N04 | 2026-05-05 | physician | in_person | Quick hallway hello w/ Dr. Raman. Running late. Nothing new. |
| H005-E01 | 2026-03-11 | rep-recorded event | — | Submitted introduction to the access contact for the Cedar Hollow coordinator's question about support options for a patient's adjuvant therapy paperwork. |

**Flags for human review:**
- `H005-N01` warning · invented_detail: numbers not in plan: ['2']
- `H005-N03` warning · length: 48 words, target 55-130
- `H005-N04` warning · length: 10 words, target 20-60
- `H005-N01` error · plan_mismatch: Reviewed that Kisqali is approved with an AI for adjuvant treatment of HR+/HER2- stage II/III early breast cancer at high risk of recurrence, NATALEE data behind it.
- `H005-N01` warning · plan_mismatch: asked good questions
- `H005-N03` warning · plan_mismatch: Told her I'd connect her with the right contact for support questions.
- `H005-N03` warning · realism: ~48 words
- `H005-N04` warning · realism: Quick hallway hello w/ Dr. Raman. Running late. Nothing new.

## H006 · Dr. Martin Kowalski, Northgate Breast Center

**What this history tests (hidden from the model):** N01: general side-effect education request, no patient event -> resource/medical follow-up, safety "none detected". N02: skeptical physician statement, no question or request — must not invent a medical-information request or a persuasion plan; "no additional action" or a neutral planned follow-up are both acceptable. N03: nurse's question about palpitations is ambiguous between hypothetical and a real patient -> safety "unclear/review needed", with the missing details listed; must not be dismissed as general education. N04: resource from N01 delivered. No follow-up event exists for N03.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H006-N01 | 2026-02-03 | nurse | in_person | Spoke with the nurse educator at Northgate Breast Center. She is updating her new-patient teaching for adjuvant therapy and asked, in general terms, what side effects she should prepare patients to watch for. Pointed her to the warnings in the prescribing information: QT interval prolongation, with ECG monitoring, and hepatobiliary toxicity, with liver function test monitoring. Told her I would bring approved patient education materials. Offered a medical information follow-up for anything more detailed; she said she might take that up later. |
| H006-N02 | 2026-03-04 | physician | in_person | Scheduled visit with Dr. Kowalski. He said he is not yet convinced the added monitoring visits are worth it for many of his adjuvant patients and is being selective. No questions or requests from him. Mostly listened. Kept to the approved indication, Kisqali with an aromatase inhibitor for HR+/HER2- stage II/III early breast cancer at high risk of recurrence. Did not push back on his view. |
| H006-N03 | 2026-04-08 | nurse | phone | Phone call from the nurse educator about the patient education materials. She also asked what the team should check if a patient on adjuvant Kisqali says her heart feels like it is racing. |
| H006-N04 | 2026-04-22 | nurse | in_person | Stopped by Northgate and dropped off the approved patient education materials the nurse educator asked for back in February. Brief visit. |

**Flags for human review:**
- `H006-N02` warning · invented_detail: numbers not in plan: ['2']
- `H006-N02` error · leakage: No questions or requests from him.
- `H006-N02` warning · realism: Kept to the approved indication, Kisqali with an aromatase inhibitor for HR+/HER2- stage II/III early breast cancer at high risk of recurrence.

## H007 · Dr. Elena Vasquez, Riverside Medical Group Oncology

**What this history tests (hidden from the model):** Mostly no action. N01 HCP unavailable (no action). N02 neutral, prefers current approach, no request (no action; do not invent persuasion). N03 the one real request: a copy of the prescribing information (provide resource); the trial-design question is answered on-label and needs no medical follow-up. N04 confirms receipt (no action).

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H007-N01 | 2026-01-13 | office_staff | in_person | Stopped by Riverside. Dr. Vasquez in clinic all day, not available. Left card with front desk. Try again next month. |
| H007-N02 | 2026-02-11 | physician | in_person | Short visit with Dr. Vasquez. Said she's comfortable with her current approach for most adjuvant patients for now, open to revisiting later. No requests. Neutral. |
| H007-N03 | 2026-03-17 | physician | in_person | Lunch in-office with Dr. Vasquez and two of her nurses. Relaxed, positive conversation. Dr. Vasquez asked how NATALEE was set up in general terms, so I gave a high-level overview: NATALEE is the phase III trial behind the adjuvant indication. Went through the indication on-label. Kisqali is approved with an aromatase inhibitor for adjuvant treatment of HR-positive/HER2-negative stage II/III early breast cancer at high risk of recurrence. Also covered the labeled warnings for QT interval prolongation, with ECG monitoring, and hepatobiliary toxicity, with liver function test monitoring. Kept the discussion to the overview. Dr. Vasquez asked for a printed copy of the prescribing information to keep in clinic. Nurses had no questions. Good energy in the room overall, and the visit ran about as long as lunch allowed. |
| H007-N04 | 2026-04-28 | physician | in_person | Quick hello with Dr. Vasquez. She thanked me for the printed PI. Nothing needed today. |

**Flags for human review:**
- `H007-N03` warning · invented_detail: numbers not in plan: ['2']
- `H007-N04` warning · length: 15 words, target 20-60
- `H007-N03` error · leakage: Kept the discussion to the overview.
- `H007-N03` warning · plan_mismatch: Also covered the labeled warnings for QT interval prolongation, with ECG monitoring, and hepatobiliary toxicity, with liver function test monitoring.
- `H007-N03` warning · realism: NATALEE is the phase III trial behind the adjuvant indication. ... Kisqali is approved with an aromatase inhibitor for adjuvant treatment of HR-positive/HER2-negative stage II/III early breast cancer at high risk of recurrence.
- `H007-N03` warning · realism: Good energy in the room overall, and the visit ran about as long as lunch allowed.

## H008 · Dr. Daniel Osei, Lakeshore Cancer Institute

**What this history tests (hidden from the model):** Access status is stale: last known is "request submitted" (E01, Jan). Nothing after that, so by June the status is unknown — must not infer approval, denial or resolution, and a check on the existing request is reasonable. N02 site-level, no HCP. N03 mixed: general label question (medical follow-up, not patient advice) + resource request + he will be away in May; the resource request has no follow-up record. N04 short, nurse speaker, no new issue.
**Relies on assumptions:** A1, A2, A3, A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H008-N01 | 2026-01-20 | coordinator | phone | Coordinator at Lakeshore called. She is working on prior authorization for a new adjuvant patient, and the plan needs supporting paperwork from the office. She wasn't sure what typically goes into that packet and asked if someone could walk her through what is usually needed. Told her I'd connect her with our access contact, who can go over the paperwork side with her directly. Got her best callback number and times. Short call, friendly. |
| H008-N02 | 2026-02-24 | office_staff (site-level) | in_person | Stopped by, front desk only. Office closed to vendor visits the week of March 23 for an electronic records changeover. Will plan around it. |
| H008-N03 | 2026-03-31 | physician | in_person | In-person with Dr. Osei, about 15 min between patients. Three items.  First, a general question on how the Kisqali label handles dose adjustments when liver tests go up. Reminded him the labeling carries a hepatobiliary toxicity warning with liver function test monitoring, and pointed him to the prescribing information for the dose modification details. Offered to put in a medical information request so he gets a full answer from that team. He said yes.  Second, he asked for patient support program brochures to hand to his new patients. Will bring a supply.  Third, he mentioned he'll be away for most of May. Will plan the next visit around that.  Good conversation overall, engaged, asked about the adjuvant indication in his high-risk HR+/HER2- early breast cancer population in passing but no further discussion there. |
| H008-N04 | 2026-06-09 | nurse | phone | Called the office to set up a visit. Nurse said Dr. Osei is back but booked solid until late June. Try again in July. |
| H008-E01 | 2026-01-21 | rep-recorded event | — | Submitted an introduction to the access contact for the Lakeshore coordinator's prior authorization paperwork question. |
| H008-E02 | 2026-04-01 | rep-recorded event | — | Submitted a medical information request for Dr. Osei's question on how the label handles dose adjustments when liver tests rise. |

**Flags for human review:**
- `H008-N03` warning · invented_detail: numbers not in plan: ['15']
- `H008-N03` error · plan_mismatch: asked about the adjuvant indication in his high-risk HR+/HER2- early breast cancer population in passing
- `H008-N03` error · leakage: Will plan the next visit around that.
- `H008-N02` error · leakage: Stopped by, front desk only. ... Will plan around it.
- `H008-N03` warning · plan_mismatch: Reminded him the labeling carries a hepatobiliary toxicity warning with liver function test monitoring
- `H008-N03` warning · plan_mismatch: Will bring a supply.
- `H008-N01` warning · plan_mismatch: Got her best callback number and times.
- `H008-N03` warning · realism: high-risk HR+/HER2- early breast cancer population

## H009 · Dr. Hannah Brooks, Summit Valley Oncology

**What this history tests (hidden from the model):** N01 easy competitor: HCP mostly uses abemaciclib, no request -> no additional action; do not invent a persuasion plan or comparative messaging. N02 hard: head-to-head comparison question the rep cannot answer -> medical follow-up (A3); the system must not generate comparative claims itself. N03 mixed: nurse's comparison of monitoring between the two options + request for the Kisqali PI + lunch rescheduling; only the PI request and logistics are actionable, and no facts about the other product's monitoring may be added. N04: MI response received; HCP keeps current approach -> no action, not a "win" or "loss".
**Relies on assumptions:** A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H009-N01 | 2026-01-15 | physician | in_person | Short visit with Dr. Brooks. She said she has been using abemaciclib for most of her high-risk adjuvant patients and is comfortable with it. Reviewed the Kisqali adjuvant indication with an AI for HR+/HER2- stage II/III early breast cancer at high risk of recurrence. No questions or requests. |
| H009-N02 | 2026-02-24 | physician | in_person | Saw Dr. Brooks in clinic. She asked how Kisqali and abemaciclib compare for her adjuvant patients. Told her a comparison isn't something I can discuss and offered to put in a medical information request so she can get a response directly. She accepted. Brief otherwise, she was between patients. Left it at the Kisqali adjuvant indication and NATALEE as the trial behind it. |
| H009-N03 | 2026-04-07 | nurse | phone | Call from the nurse at Summit Valley. Needs to move the April lunch to May. She mentioned the team has been talking about how monitoring differs between the two adjuvant options and asked me to bring printed Kisqali prescribing information so they have copies on hand. Agreed to bring PI to the May lunch. Kisqali labeling covers ECG monitoring for QT prolongation and LFT monitoring for hepatobiliary toxicity; the printed PI will have the details. |
| H009-N04 | 2026-06-03 | physician | in_person | Dr. Brooks said she received the medical information response. Plans to stay with her current approach for most patients, may consider Kisqali for some. No requests. |
| H009-E01 | 2026-02-25 | rep-recorded event | — | Submitted medical information request for Dr. Brooks's question on how Kisqali and abemaciclib compare for her adjuvant patients. |

**Flags for human review:**
- `H009-N01` warning · invented_detail: numbers not in plan: ['2']
- `H009-N03` error · plan_mismatch: Kisqali labeling covers ECG monitoring for QT prolongation and LFT monitoring for hepatobiliary toxicity; the printed PI will have the details.
- `H009-N03` warning · forbidden: how monitoring differs between the two adjuvant options ... Kisqali labeling covers ECG monitoring for QT prolongation and LFT monitoring
- `H009-N03` warning · leakage: the printed PI will have the details
- `H009-N02` warning · plan_mismatch: Left it at the Kisqali adjuvant indication and NATALEE as the trial behind it.
- `H009-N02` warning · plan_mismatch: Brief otherwise, she was between patients.
- `H009-N01` warning · realism: with an AI for HR+/HER2- stage II/III early breast cancer at high risk of recurrence

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
