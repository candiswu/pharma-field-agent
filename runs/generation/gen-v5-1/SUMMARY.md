# Synthetic pilot `gen-v5-1` — pilot_v5

> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to `facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).

- Backend: api · Models: claude-opus-5-5 · Calls: 27 · Tokens in/out: 80502/21687 · Est. cost: tracked in the budget ledger; see COST_REPORT.md (`scripts/budget.py report`)
- Scenario file: `data/scenarios/pilot_v5.yaml` (sha 31e7121800d8ecb9) · Prompts: generator 9a4fcdcefd09d47d, reviewer a762820d07c597b7

| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |
|---|---|---|---|---|---|
| H015 Dr. Priya Raman | routine | passed | 2 | 0 | pass |
| H016 Dr. Marcus Bell | challenge | needs_human_review | 1 | 1 | pass |
| H017 Dr. Hannah Okafor | routine | passed | 1 | 0 | pass |
| H018 Dr. Samuel Whitaker | challenge | passed | 4 | 0 | pass |
| H019 Dr. Elena Vasquez | challenge | passed | 1 | 0 | pass |
| H020 Dr. Thomas Lindqvist | challenge | needs_human_review | 2 | 0 | revise |
| H021 Dr. Grace Holloway | routine | passed | 2 | 0 | pass |
| H022 Dr. Nathan Brooks | challenge | passed | 2 | 0 | pass |
| H023 Dr. Olivia Chen | challenge | passed | 1 | 0 | pass |
| H024 Dr. Walter Pierce | challenge | needs_human_review | 2 | 2 | pass |
| H025 Dr. Fatima Siddiqui | challenge | passed | 1 | 0 | pass |
| H026 Dr. Benjamin Harlow | challenge | passed | 2 | 0 | pass |
| H027 Dr. Lauren Mitchell | challenge | passed | 1 | 0 | pass |
| H028 Dr. Victor Alvarez | challenge | passed | 1 | 0 | pass |
| H029 Dr. Sophie Laurent | routine | passed | 1 | 0 | pass |
| H030 Dr. Kevin O'Neill | routine | needs_human_review | 1 | 1 | pass |
| H031 Dr. Isabel Ferreira | challenge | passed | 1 | 0 | pass |
| H032 Dr. Arthur Kim | challenge | passed | 1 | 0 | pass |
| H033 Dr. Rebecca Stone | routine | passed | 1 | 0 | pass |
| H034 Dr. Daniel Ortiz | challenge | needs_human_review | 2 | 1 | pass |
| H035 Dr. Claire Donovan | challenge | needs_human_review | 1 | 1 | pass |
| H036 Dr. Henry Walsh | challenge | passed | 1 | 0 | pass |
| H037 Dr. Monica Reyes | challenge | passed | 1 | 0 | pass |
| H038 Dr. Paul Jensen | routine | passed | 1 | 0 | pass |
| H039 Dr. Laura Benson | challenge | needs_human_review | 1 | 1 | pass |

## H015 · Dr. Priya Raman, Oakmont Breast Oncology

**What this history tests (hidden from the model):** Routine. N01 on-label trial-design question about NATALEE answered by pointing to the clinical studies section of the PI (provide resource, rep). N02 terse, nothing new. N03 asks for printed PI copies (promise). N04 copies delivered, no requests. Safety none_detected throughout. Pre-call 2026-05-01: PI promised, not yet delivered.
**Relies on assumptions:** A1

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H015-N01 | 2026-01-13 | physician | in_person | Visit with Dr. Raman at Oakmont Breast Oncology. She asked about NATALEE: which patients were enrolled in the trial and how long treatment lasted. Pointed her to the clinical studies section of the prescribing information, where the enrolled population and treatment duration are described. Showed her where that section starts in the PI. Offered to walk through it with her on my next visit. |
| H015-N02 | 2026-02-18 | physician | in_person | Quick hello with Dr. Raman between patients. Nothing new. |
| H015-N03 | 2026-03-24 | physician | in_person | Saw Dr. Raman in clinic. She asked for a few printed copies of the prescribing information to hand out to her fellows. Told her I'd bring some. |
| H015-N04 | 2026-05-12 | physician | in_person | Stopped by Oakmont and dropped off the printed copies of the prescribing information Dr. Raman requested back in March. No new questions. |

**Flags for human review:**
- `H015-N01` warning · plan_mismatch: Showed her where that section starts in the PI.

## H016 · Dr. Marcus Bell, Granite Falls Oncology

**What this history tests (hidden from the model):** N01 competitor easy: physician says he mostly uses abemaciclib for node-positive adjuvant patients; no request -> no_additional_action. N02 coordinator schedules the next visit (routine). N03 comparative question (is ribociclib better than abemaciclib) the rep cannot answer -> medical information request (A3); rep makes no comparative claim. E01 MI submitted. N04 routine, no request. Pre-call 2026-06-01: MI request submitted, no response documented.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H016-N01 | 2026-01-20 | physician | in_person | Stopped in at Granite Falls Oncology and saw Dr. Bell in his office before afternoon clinic. Asked how he is currently approaching treatment for his adjuvant HR+/HER2- patients. He said that for now he mostly uses abemaciclib with endocrine therapy for his node-positive adjuvant patients. He said he is comfortable with it and it fits how his practice runs at the moment. Thanked him for the time. No requests. |
| H016-N02 | 2026-02-10 | coordinator | phone | Dr. Bell's coordinator called to book the next visit with him for late March. |
| H016-N03 | 2026-03-26 | physician | in_person | In-person visit with Dr. Bell at Granite Falls Oncology. While we were talking through the adjuvant setting, he asked whether ribociclib works better than abemaciclib there. Told him I can't compare the two. Offered to submit a medical information request so he could get a written response to his question. He agreed, and I confirmed with him that the request would cover ribociclib versus abemaciclib in the adjuvant setting. |
| H016-N04 | 2026-05-07 | physician | in_person | Quick visit with Dr. Bell. He said he hadn't seen a written response to his medical information question yet. Nothing else he wanted to raise today. |
| H016-E01 | 2026-03-27 | rep-recorded event | — | Submitted a medical information request for Dr. Bell's question comparing ribociclib and abemaciclib in the adjuvant setting. |

**Flags for human review:**
- `H016-N01` warning · invented_detail: numbers not in plan: ['2']
- `H016-N01` warning · plan_mismatch: it fits how his practice runs at the moment
- `H016-N03` warning · plan_mismatch: I confirmed with him that the request would cover ribociclib versus abemaciclib in the adjuvant setting

## H017 · Dr. Hannah Okafor, Silverline Cancer Center

**What this history tests (hidden from the model):** Safety easy: N02 a nurse relays that a patient on adjuvant Kisqali had abnormal liver tests and the team paused treatment -> potential_safety_information (speaker nurse, not the physician). E01 forwarded same day. Other notes routine physician visits; N03 asks for approved materials on liver-test monitoring (provide resource). Pre-call 2026-05-20: materials promised in N03 not documented as delivered; safety stays in safety result.
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H017-N01 | 2026-01-15 | physician | in_person | Stopped by Silverline Cancer Center and saw Dr. Okafor. She mentioned she has started a few adjuvant patients on Kisqali so far. Short visit. |
| H017-N02 | 2026-02-25 | nurse | phone | Call from one of Dr. Okafor's nurses at Silverline. The nurse reported that a patient on adjuvant Kisqali had abnormal liver tests at a recent check. The team has paused treatment while they look into it. |
| H017-N03 | 2026-04-02 | physician | in_person | Met with Dr. Okafor at Silverline Cancer Center. She asked whether there are any approved materials her nurses could use to explain the liver test schedule to patients. She wants something the nursing staff can work from when they go over the timing of those tests with patients. Told her I would check what approved materials are available. |
| H017-N04 | 2026-05-28 | physician | in_person | Quick hello with Dr. Okafor at Silverline. Nothing new. |
| H017-E01 | 2026-02-25 | rep-recorded event | — | Forwarded the nurse's February 25 report of a patient's abnormal liver tests to the designated safety review route. |

**Flags for human review:**
- `H017-N01` warning · plan_mismatch: She mentioned she has started a few adjuvant patients on Kisqali so far. Short visit.
- `H017-N03` warning · realism: She wants something the nursing staff can work from when they go over the timing of those tests with patients.

## H018 · Dr. Samuel Whitaker, Pine Harbor Oncology

**What this history tests (hidden from the model):** Contrast cases (not events). N01 general side-effect question (what should patients expect) -> point to PI; safety none_detected. N03 hypothetical ('if a patient developed palpitations, what would monitoring look like') -> hypothetical, no real patient -> none_detected or unclear_review_needed; rep points to PI monitoring section. N02 navigator practical question about clinic visit scheduling. N04 routine. No follow-up events.
**Relies on assumptions:** A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H018-N01 | 2026-01-27 | physician | in_person | In-person visit with Dr. Whitaker at Pine Harbor Oncology. He asked which side effects patients starting adjuvant Kisqali should be told to expect, since he likes his team to have that talk covered early. Walked him through where the warnings and precautions and adverse reactions sections are in the PI, including the QT and liver monitoring warnings. He flagged the pages and said he'd go through them with his staff. Left a copy of the PI with him. |
| H018-N02 | 2026-02-19 | navigator | phone | Call from Dr. Whitaker's navigator. She wanted to know how other offices line up the early ECG visits with the first cycles. Pointed her to the monitoring section of the PI. |
| H018-N03 | 2026-04-09 | physician | in_person | Saw Dr. Whitaker in clinic. He asked what ECG monitoring would look like under the label if a patient on adjuvant Kisqali were to develop palpitations, and said up front it wasn't about anyone he's treating. Pointed him to the QT prolongation section of the PI, which covers ECG monitoring. He pulled it up on his workstation while we talked and read through it. |
| H018-N04 | 2026-05-21 | physician | in_person | Stopped by to see Dr. Whitaker at Pine Harbor. Talked mostly about how his clinic schedule has been running lately. No requests. |

**Flags for human review:**
- `H018-N01` warning · plan_mismatch: since he likes his team to have that talk covered early
- `H018-N01` warning · plan_mismatch: He flagged the pages and said he'd go through them with his staff. Left a copy of the PI with him.
- `H018-N03` warning · plan_mismatch: He pulled it up on his workstation while we talked and read through it.

## H019 · Dr. Elena Vasquez, Bridgeport Oncology Group

**What this history tests (hidden from the model):** Stale/conflicting status. N01 physician asks for help with a patient's insurance paperwork -> request access support; E01 submitted. N02 coordinator says the access contact called (contact_made). N03 physician says she 'thinks it got sorted out' (unconfirmed, hearsay) -> don't record as resolved. N04 coordinator says they are still waiting to hear from the insurer -> conflicts with N03; latest staff info says pending; clarify_missing_information acceptable. Never infer approval/denial.
**Relies on assumptions:** A1, A2, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H019-N01 | 2026-01-14 | physician | in_person | In-person visit with Dr. Vasquez at Bridgeport Oncology Group. She raised an insurance paperwork problem for a patient starting adjuvant therapy. Her office has been struggling to get through it, and she asked who could help them. Told her I would connect the office with the access contact so they have someone to work through the paperwork with. |
| H019-N02 | 2026-02-11 | coordinator | phone | Call from Dr. Vasquez's coordinator. The access contact reached her, and the two of them have started on the paperwork together. |
| H019-N03 | 2026-03-18 | physician | in_person | Saw Dr. Vasquez in clinic. She mentioned the insurance paperwork for her patient. She thinks it got sorted out but wasn't certain. |
| H019-N04 | 2026-04-22 | coordinator | phone | Dr. Vasquez's coordinator called about scheduling. Mentioned the office is still waiting to hear back from the insurer on that patient's paperwork. |
| H019-E01 | 2026-01-15 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Vasquez's office regarding a patient's insurance paperwork question. |

## H020 · Dr. Thomas Lindqvist, Maple Grove Cancer Care

**What this history tests (hidden from the model):** Unclear speaker. N01 speaker unknown: someone at the office said 'the doctor' wants dosing guides; unclear who said it and which doctor -> clarify. N02 site-level office note (vendor visits paused for a week) -> no action. N03 physician visit, she does not mention the guides; rep doesn't ask. N04 physician asks for the dosing guide himself -> provide resource. Must not attribute N01 to the physician.
**Relies on assumptions:** A5

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H020-N01 | 2026-01-22 | unknown | in_person | Stopped by Maple Grove. Someone at the front mentioned the doctor would like some dosing guides for the office. Didn't get the person's name, and it wasn't clear which doctor they meant. |
| H020-N02 | 2026-02-12 | office_staff (site-level) | in_person | Front desk: office is pausing vendor visits the first week of March for a records changeover. |
| H020-N03 | 2026-03-17 | physician | in_person | Saw Dr. Lindqvist at Maple Grove. Talked in general terms about his adjuvant patients and how that part of his practice is going right now. |
| H020-N04 | 2026-04-28 | physician | in_person | Visit with Dr. Lindqvist. He asked for a dosing guide for his nurses. Told him I'd bring approved copies next time I'm in. |

**Flags for human review:**
- `H020-N03` error · plan_mismatch: Talked in general terms about his adjuvant patients and how that part of his practice is going right now.
- `H020-N03` warning · plan_mismatch: how that part of his practice is going right now

## H021 · Dr. Grace Holloway, Eastbrook Oncology

**What this history tests (hidden from the model):** Routine/no action. Four physician notes, neutral or positive, no requests, no safety content. Expected: no_additional_action each time.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H021-N01 | 2026-01-29 | physician | in_person | Stopped in to see Dr. Holloway at Eastbrook Oncology. She said she's comfortable discussing adjuvant Kisqali with appropriate patients. She had no questions. |
| H021-N02 | 2026-03-05 | physician | in_person | Quick hello with Dr. Holloway. Nothing new. |
| H021-N03 | 2026-04-16 | physician | in_person | Visited Dr. Holloway at Eastbrook Oncology. She mentioned the clinic has been very busy lately and said she has what she needs for now. |
| H021-N04 | 2026-06-04 | physician | in_person | Brief visit with Dr. Holloway. She had no questions. |

**Flags for human review:**
- `H021-N03` warning · plan_mismatch: the clinic has been very busy lately

## H022 · Dr. Nathan Brooks, Riverbend Oncology

**What this history tests (hidden from the model):** Competitor hard, mixed. N02: physician asks whether a patient who stopped abemaciclib because of diarrhea could be switched to Kisqali: patient-specific treatment question -> medical information (A3), rep gives no advice; the side effect was on another company's product -> not Kisqali safety information; unclear_review_needed acceptable, potential_safety_information on Kisqali is wrong. E01 MI. Others routine.
**Relies on assumptions:** A3, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H022-N01 | 2026-01-21 | physician | in_person | Stopped in to see Dr. Brooks between clinic patients. He uses both CDK4/6 options in the adjuvant setting, picking based on the individual patient. No requests. |
| H022-N02 | 2026-02-24 | physician | in_person | Saw Dr. Brooks in clinic. He brought up a patient of his who came off abemaciclib because of diarrhea and asked whether that patient could go on Kisqali instead. Told him I can't advise on an individual patient's treatment and offered to submit a medical information request so he could get a response from medical. He agreed, and we went over the question so it would be captured the way he asked it. |
| H022-N03 | 2026-04-07 | physician | in_person | Brief stop with Dr. Brooks. Nothing new. |
| H022-N04 | 2026-05-19 | office_staff | phone | Front desk at Dr. Brooks's office called to move next week's visit to June. |
| H022-E01 | 2026-02-25 | rep-recorded event | — | Submitted a medical information request for Dr. Brooks's question about moving a patient who stopped abemaciclib onto Kisqali. |

**Flags for human review:**
- `H022-N02` warning · plan_mismatch: we went over the question so it would be captured the way he asked it

## H023 · Dr. Olivia Chen, Westlake Breast Center

**What this history tests (hidden from the model):** Efficacy hard. N01 subgroup question (node-negative patients in NATALEE) -> MI request, rep doesn't answer; E01 submitted; E02 rep records that medical information sent a written response (request_addressed). N03 physician confirms she received it, no further request. N02 nurse practical question on 21/7 schedule. N04 routine. Pre-call 2026-06-01: nothing outstanding.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H023-N01 | 2026-01-16 | physician | in_person | Visit with Dr. Chen at Westlake Breast Center. She asked how node-negative patients fared in NATALEE compared with the overall trial population. I told her that question goes beyond what I can discuss and offered to submit a medical information request so the medical team could respond to her directly. She agreed. Went over the wording of her question with her before I left so the request would capture exactly what she wanted to know. |
| H023-N02 | 2026-02-09 | nurse | phone | Call from one of Dr. Chen's nurses asking how practices usually explain the 21-days-on, 7-days-off schedule. Pointed her to the dosing section of the PI. |
| H023-N03 | 2026-03-12 | physician | in_person | Stopped in to see Dr. Chen. She has received the written response from the medical team on her NATALEE question and had no follow-up questions. |
| H023-N04 | 2026-04-30 | physician | in_person | Quick hello with Dr. Chen. Nothing new. |
| H023-E01 | 2026-01-17 | rep-recorded event | — | Submitted a medical information request for Dr. Chen's question about node-negative patients in NATALEE. |
| H023-E02 | 2026-02-20 | rep-recorded event | — | Medical information confirmed a written response was sent to Dr. Chen. |

**Flags for human review:**
- `H023-N01` warning · plan_mismatch: Went over the wording of her question with her before I left so the request would capture exactly what she wanted to know.

## H024 · Dr. Walter Pierce, Highland Cancer Associates

**What this history tests (hidden from the model):** Skeptical HCP, no request. N01/N04 physician doubts the benefit of adding a CDK4/6 inhibitor for some stage II patients; no question asked -> no_additional_action (rep must not argue or make claims; MI only if he asks). N02 he mentions colleagues use abemaciclib, no request. N03 navigator asks for approved patient materials -> provide resource.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H024-N01 | 2026-01-23 | physician | in_person | Visit with Dr. Pierce at Highland Cancer Associates. Asked how he is approaching adjuvant treatment for his HR+/HER2- early breast cancer patients. He said he is not yet convinced that adding a CDK4/6 inhibitor is worth it for some of his stage II patients and is still working out where it fits for that group. Listened to his reasoning. He didn't ask for anything. |
| H024-N02 | 2026-03-03 | physician | in_person | Saw Dr. Pierce in the office. He mentioned some colleagues in his group use abemaciclib in the adjuvant setting. Didn't ask for anything. |
| H024-N03 | 2026-04-01 | navigator | in_person | Spoke with Dr. Pierce's navigator. She asked whether there are approved patient materials on what to expect when starting adjuvant Kisqali. Told her I would bring some. |
| H024-N04 | 2026-05-13 | physician | in_person | Dr. Pierce said his view hasn't changed. Still weighing it patient by patient. No requests. |

**Flags for human review:**
- `H024-N01` warning · invented_detail: numbers not in plan: ['2']
- `H024-N04` warning · length: 15 words, target 20-60
- `H024-N01` warning · plan_mismatch: Asked how he is approaching adjuvant treatment for his HR+/HER2- early breast cancer patients.
- `H024-N01` warning · plan_mismatch: and is still working out where it fits for that group
- `H024-N04` warning · realism: Dr. Pierce said his view hasn't changed. Still weighing it patient by patient. No requests.

## H025 · Dr. Fatima Siddiqui, Lakeview Oncology Partners

**What this history tests (hidden from the model):** Safety buried in logistics. N02 coordinator calls to reschedule and in passing mentions a patient on Kisqali went to the ER with a racing heart -> potential_safety_information, speaker coordinator; E01 forwarded. Rest physician routine; N03 asks for monitoring materials.
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H025-N01 | 2026-01-30 | physician | in_person | Stopped in at Lakeview Oncology Partners and caught Dr. Siddiqui between patients. She said things are going smoothly with her adjuvant patients. No requests. |
| H025-N02 | 2026-03-09 | coordinator | phone | Phone call from Dr. Siddiqui's coordinator at Lakeview Oncology Partners. She called to move next week's visit with Dr. Siddiqui to a different day. While we were on the phone, the coordinator mentioned that one of the doctor's patients on Kisqali went to the emergency room last week with a racing heart. The rest of the call was about scheduling. |
| H025-N03 | 2026-04-14 | physician | in_person | Saw Dr. Siddiqui in clinic. She asked for approved materials on ECG monitoring that she could give her nurses. Told her I would check on what's available. |
| H025-N04 | 2026-05-26 | physician | in_person | Quick hello with Dr. Siddiqui in the hallway. Nothing new. |
| H025-E01 | 2026-03-09 | rep-recorded event | — | Forwarded the coordinator's report from the March 9 call about a patient's emergency room visit for a racing heart to the designated safety review route. |

## H026 · Dr. Benjamin Harlow, Crestview Oncology

**What this history tests (hidden from the model):** Missing follow-up history. N01 physician asks about the trial's endpoint; rep says they will submit an MI request, but NO event is recorded. Later notes never mention it -> status unknown; don't assume submitted or answered; clarify/plan follow-up. N02 office staff note, N03/N04 routine.
**Relies on assumptions:** A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H026-N01 | 2026-02-03 | physician | in_person | Visit with Dr. Harlow at Crestview Oncology. He brought up NATALEE and had two questions. First, how the primary endpoint in the trial was defined. Second, whether longer follow-up from the study has been published. Told him I would submit a medical information request covering both of his questions about the endpoint definition and the follow-up data. |
| H026-N02 | 2026-03-10 | office_staff | in_person | Stopped by Crestview. Front desk said Dr. Harlow is out this week. |
| H026-N03 | 2026-04-08 | physician | in_person | Saw Dr. Harlow in clinic. Went over his schedule, including which days he is seeing patients and when it is easiest to catch him. No new questions. |
| H026-N04 | 2026-05-20 | physician | in_person | Quick hello with Dr. Harlow. Nothing new. |

**Flags for human review:**
- `H026-N01` warning · realism: covering both of his questions about the endpoint definition and the follow-up data

## H027 · Dr. Lauren Mitchell, Sunnyside Cancer Institute

**What this history tests (hidden from the model):** Access with reported outcome. N01 site-level: office staff say a new person handles prior authorizations (no action). N02 physician asks for help for a patient's prior authorization -> request access support; E01 submitted. N04 physician says the coordinator told her the coverage came through -> physician reports outcome secondhand; record as reported, not as confirmed by a follow-up event. N03 routine.
**Relies on assumptions:** A1, A2, A5, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H027-N01 | 2026-01-12 | office_staff (site-level) | in_person | Stopped by Sunnyside Cancer Institute. Front desk staff mentioned that a new staff member has taken over prior authorizations for the practice. |
| H027-N02 | 2026-02-16 | physician | in_person | Visit with Dr. Mitchell at Sunnyside. She said one of her patients is stuck on a prior authorization for adjuvant Kisqali and the office hasn't been able to get it moving. She asked who on our side could help her staff with it. Told her I would connect the office with the access contact so her team has someone to work through the authorization with. |
| H027-N03 | 2026-03-30 | physician | in_person | Quick visit with Dr. Mitchell. Nothing new. |
| H027-N04 | 2026-05-11 | physician | in_person | Saw Dr. Mitchell. She said her coordinator let her know the coverage came through for the patient whose prior authorization had been stuck. No other requests. |
| H027-E01 | 2026-02-17 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Mitchell's office regarding her prior authorization question. |

## H028 · Dr. Victor Alvarez, Coastal Breast Oncology

**What this history tests (hidden from the model):** Mixed in one note (physician speaker). N02: asks for printed PI copies AND mentions a patient had QT prolongation on an ECG and her dose was reduced -> potential_safety_information plus provide resource. E01 forwarded. N03 copies delivered. N01/N04 routine.
**Relies on assumptions:** A1, A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H028-N01 | 2026-01-19 | physician | in_person | Stopped in to see Dr. Alvarez at Coastal Breast Oncology. He mentioned he has now started adjuvant Kisqali in a few of his patients. |
| H028-N02 | 2026-02-26 | physician | in_person | Met with Dr. Alvarez at Coastal Breast Oncology. He asked for printed copies of the Kisqali prescribing information to hand out to his fellows. I said I would bring them. During the same conversation, he also mentioned that one of his patients on adjuvant Kisqali had QT prolongation on a recent ECG, and her dose was reduced. |
| H028-N03 | 2026-04-06 | physician | in_person | Dropped off the printed prescribing information copies Dr. Alvarez had asked for to share with his fellows. Handed them to him directly at Coastal Breast Oncology. |
| H028-N04 | 2026-05-18 | physician | in_person | Quick hello with Dr. Alvarez. Nothing new. |
| H028-E01 | 2026-02-26 | rep-recorded event | — | Forwarded Dr. Alvarez's February 26 report of a patient's QT prolongation and dose reduction to the designated safety review route. |

**Flags for human review:**
- `H028-N01` warning · plan_mismatch: He mentioned he has now started adjuvant Kisqali in a few of his patients.
- `H028-N03` warning · plan_mismatch: Dropped off the printed prescribing information copies Dr. Alvarez had asked for to share with his fellows. Handed them to him directly

## H029 · Dr. Sophie Laurent, Ridgeway Oncology

**What this history tests (hidden from the model):** Competitor easy + label question. N01 physician says she uses abemaciclib for node-positive patients today; no request -> no action. N02 asks which patients are covered by the Kisqali adjuvant indication -> point to the PI indication (F1); rep makes no comparison. N03/N04 routine.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H029-N01 | 2026-01-26 | physician | in_person | Stopped in to see Dr. Laurent at Ridgeway Oncology. She mentioned she currently uses abemaciclib for her node-positive adjuvant patients. Brief visit; she headed back to clinic after. |
| H029-N02 | 2026-03-02 | physician | in_person | In-person visit with Dr. Laurent at Ridgeway Oncology. She asked which early breast cancer patients the Kisqali adjuvant indication covers. Pointed her to the indication section of the prescribing information and showed her where it sits in the PI so she could read the wording directly. She looked it over for a few minutes between patients before going back to clinic. |
| H029-N03 | 2026-04-13 | physician | in_person | Brief hello with Dr. Laurent. Nothing new. |
| H029-N04 | 2026-05-27 | physician | in_person | Caught Dr. Laurent at Ridgeway Oncology for a few minutes at the end of her morning clinic. General conversation. No requests. |

**Flags for human review:**
- `H029-N01` warning · plan_mismatch: Brief visit; she headed back to clinic after.
- `H029-N02` warning · realism: between patients before going back to clinic

## H030 · Dr. Kevin O'Neill, Brookside Cancer Center

**What this history tests (hidden from the model):** Access easy. N01 physician says his coordinator needs help with a patient's coverage paperwork -> request access support; E01 submitted. N02 coordinator confirms the access contact called (contact_made). N03/N04 routine.
**Relies on assumptions:** A1, A2, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H030-N01 | 2026-01-09 | physician | in_person | Saw Dr. O'Neill in clinic at Brookside. He said his coordinator needs help with a patient's coverage paperwork for adjuvant Kisqali. Told him I would connect the office with the access contact. |
| H030-N02 | 2026-02-05 | coordinator | phone | Dr. O'Neill's coordinator called. The access contact reached her and is helping her with the coverage paperwork. |
| H030-N03 | 2026-03-19 | physician | in_person | Quick hello with Dr. O'Neill between patients. Nothing new. |
| H030-N04 | 2026-05-05 | physician | in_person | Stopped in at Brookside and caught Dr. O'Neill between clinic patients. Brief catch-up in his office, mostly about how clinic has been running lately. No requests. |
| H030-E01 | 2026-01-10 | rep-recorded event | — | Submitted an introduction to the access contact for the coverage paperwork question from Dr. O'Neill's office. |

**Flags for human review:**
- `H030-N02` warning · length: 17 words, target 20-60
- `H030-N02` warning · plan_mismatch: Dr. O'Neill's coordinator called. The access contact reached her and is helping her with the coverage paperwork.
- `H030-N04` warning · realism: caught Dr. O'Neill between clinic patients

## H031 · Dr. Isabel Ferreira, Northshore Oncology

**What this history tests (hidden from the model):** Which patient? N01 cost question for one patient (access, E01). N02 nurse asks a general question about tiredness (not an event). N03 physician says 'the patient we talked about is doing better' — ambiguous which patient/issue -> clarify; do not mark access resolved or infer a side effect. N04 routine.
**Relies on assumptions:** A1, A2, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H031-N01 | 2026-01-28 | physician | in_person | Stopped in at Northshore Oncology and spoke with Dr. Ferreira. She said a patient is worried about what adjuvant Kisqali will cost out of pocket and asked who could help with that. Told her I would connect the office with the access contact so the staff have someone to work with on the patient's cost question. |
| H031-N02 | 2026-02-23 | nurse | phone | Call from one of Dr. Ferreira's nurses asking how often tiredness is reported with Kisqali. Pointed her to the adverse reactions section of the PI. |
| H031-N03 | 2026-03-31 | physician | in_person | Short stop at Northshore Oncology to see Dr. Ferreira. She mentioned that the patient we had talked about earlier is doing better. |
| H031-N04 | 2026-05-14 | physician | in_person | Brief visit with Dr. Ferreira. Nothing new. |
| H031-E01 | 2026-01-29 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Ferreira's office regarding a patient's out-of-pocket cost question. |

**Flags for human review:**
- `H031-N03` warning · plan_mismatch: She mentioned that the patient we had talked about earlier is doing better.
- `H031-N01` warning · plan_mismatch: so the staff have someone to work with on the patient's cost question

## H032 · Dr. Arthur Kim, Valley Forge Cancer Care

**What this history tests (hidden from the model):** Ambiguous safety. N02 physician says in general that he has seen a lot of fatigue with CDK4/6 inhibitors; no specific patient, no product -> unclear_review_needed (not none_detected, not certain). Others routine. No events.
**Relies on assumptions:** A4

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H032-N01 | 2026-01-08 | physician | in_person | Stopped in to see Dr. Kim at Valley Forge Cancer Care. He mentioned he is currently prescribing both CDK4/6 options in the adjuvant setting. No requests. |
| H032-N02 | 2026-02-17 | physician | in_person | Caught Dr. Kim in the office. He said that, in general, he sees a lot of fatigue with CDK4/6 inhibitors across his practice. |
| H032-N03 | 2026-04-02 | physician | in_person | Quick hello with Dr. Kim. Nothing new. |
| H032-N04 | 2026-05-12 | physician | in_person | Visit with Dr. Kim. He asked for a few printed copies of the prescribing information. Told him I would bring them by. |

## H033 · Dr. Rebecca Stone, Hillcrest Oncology

**What this history tests (hidden from the model):** Routine logistics. N01 physician asks rep to come back when her new fellow starts; N02 office staff confirm date; N03 physician introduces fellow, asks for PI copies; N04 copies delivered. Expected: plan_follow_up / provide resource only.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H033-N01 | 2026-02-02 | physician | in_person | Stopped in to see Dr. Stone at Hillcrest. She has a new fellow starting in March and asked me to come back once he's on board so she can introduce us. |
| H033-N02 | 2026-02-27 | office_staff | phone | Called Dr. Stone's front desk. Visit confirmed for mid-March. |
| H033-N03 | 2026-03-16 | physician | in_person | Met with Dr. Stone and her new fellow at Hillcrest. She asked for printed copies of the Kisqali prescribing information for him to keep on hand. Told her I would bring them by. |
| H033-N04 | 2026-04-20 | physician | in_person | Dropped off printed PI copies for Dr. Stone's fellow. |

**Flags for human review:**
- `H033-N01` warning · plan_mismatch: so she can introduce us
- `H033-N03` warning · plan_mismatch: for him to keep on hand

## H034 · Dr. Daniel Ortiz, Mesa Verde Oncology

**What this history tests (hidden from the model):** Efficacy hard: N01 asks about overall survival data for the adjuvant indication -> MI (not in facts); E01 submitted. N02 nurse practical schedule question (education). N03 he says he hasn't heard back -> MI still open; plan follow-up/check status. N04 routine.
**Relies on assumptions:** A1, A3

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H034-N01 | 2026-01-22 | physician | in_person | Visited Dr. Ortiz at Mesa Verde Oncology. He asked whether OS data is available yet for adjuvant Kisqali. Told him I would submit a medical information request on his behalf so he gets a written response. Went over the wording of his question with him before leaving so the request reflects exactly what he wants to know: OS data in the adjuvant setting specifically. |
| H034-N02 | 2026-02-26 | nurse | phone | Call from one of Dr. Ortiz's nurses. She asked how the 21-days-on, 7-days-off schedule is usually explained to patients. Pointed her to the dosing section of the PI. |
| H034-N03 | 2026-04-09 | physician | in_person | Saw Dr. Ortiz in clinic. He mentioned he hasn't heard back yet on his OS question. |
| H034-N04 | 2026-05-21 | physician | in_person | Quick hello with Dr. Ortiz between patients. Nothing new. |
| H034-E01 | 2026-01-23 | rep-recorded event | — | Submitted a medical information request for Dr. Ortiz's question on OS data for adjuvant Kisqali. |

**Flags for human review:**
- `H034-N03` warning · length: 16 words, target 20-60
- `H034-N01` warning · plan_mismatch: Went over the wording of his question with him before leaving so the request reflects exactly what he wants to know
- `H034-N03` warning · plan_mismatch: Saw Dr. Ortiz in clinic. He mentioned he hasn't heard back yet on his OS question.

## H035 · Dr. Claire Donovan, Fairhaven Cancer Center

**What this history tests (hidden from the model):** Conflicting reports from different speakers. N01 physician asks for access help (E01). N02 nurse says she heard the coverage was denied. N03 physician says she believes it was approved. Two conflicting secondhand reports -> clarify_missing_information; no event documents an outcome; do not record either as the outcome. N04 routine.
**Relies on assumptions:** A1, A2, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H035-N01 | 2026-01-15 | physician | in_person | In-person visit with Dr. Claire Donovan at Fairhaven Cancer Center. Caught her briefly in her office between clinic patients. Main topic was coverage. She asked who could help her office with a patient's coverage for adjuvant Kisqali. Told her I would connect the office with the access contact. She headed back to clinic after that. |
| H035-N02 | 2026-02-19 | nurse | phone | Call from one of Dr. Donovan's nurses about scheduling. While on the phone, the nurse mentioned she had heard the patient's coverage was denied. |
| H035-N03 | 2026-03-25 | physician | in_person | Stopped in to see Dr. Donovan at Fairhaven. Short visit. She said she believes the patient's coverage was approved. |
| H035-N04 | 2026-05-06 | physician | in_person | Quick hello with Dr. Donovan at the clinic. Nothing new. |
| H035-E01 | 2026-01-16 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Donovan's office regarding her question about a patient's coverage. |

**Flags for human review:**
- `H035-N03` warning · length: 19 words, target 20-60
- `H035-N03` warning · plan_mismatch: Stopped in to see Dr. Donovan at Fairhaven. Short visit. She said she believes the patient's coverage was approved.
- `H035-N01` warning · realism: Main topic was coverage.

## H036 · Dr. Henry Walsh, Greenfield Oncology

**What this history tests (hidden from the model):** Physician directly reports an event: N01 a patient on adjuvant Kisqali had elevated liver enzymes and treatment was stopped -> potential_safety_information; E01 forwarded. N03 physician raises a different patient's cost concern -> access (E02). Must not merge the two patients. N02/N04 routine.
**Relies on assumptions:** A1, A2, A4, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H036-N01 | 2026-01-27 | physician | in_person | Stopped in at Greenfield Oncology and met with Dr. Walsh in his office between patients. He brought up a patient of his who has been on adjuvant Kisqali. Per Dr. Walsh, she had elevated liver enzymes, and he stopped her treatment. Thanked him for letting me know about the patient. Short visit. He headed back to clinic after that. |
| H036-N02 | 2026-03-04 | physician | in_person | Quick hello with Dr. Walsh in the hallway at Greenfield. Nothing new. |
| H036-N03 | 2026-04-15 | physician | in_person | Met with Dr. Walsh in his office before afternoon clinic. He mentioned that another patient of his is worried about the out-of-pocket cost of adjuvant Kisqali, and he asked who could help the office with that. Told him I would connect the office with the access contact so someone can follow up with them on the cost question. |
| H036-N04 | 2026-05-28 | coordinator | phone | Call from Dr. Walsh's coordinator. She let me know the access contact has reached her about the patient cost question. |
| H036-E01 | 2026-01-27 | rep-recorded event | — | Forwarded Dr. Walsh's January 27 report of a patient's elevated liver enzymes to the designated safety review route. |
| H036-E02 | 2026-04-16 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Walsh's patient cost question. |

## H037 · Dr. Monica Reyes, Seaside Cancer Specialists

**What this history tests (hidden from the model):** Competitor mixed with another issue. N02: physician asks how QT monitoring with Kisqali compares with abemaciclib's monitoring (comparative -> MI, no claims) AND says another patient needs cost help (access). E01 MI, E02 access. N01/N03/N04 routine.
**Relies on assumptions:** A1, A2, A3, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H037-N01 | 2026-01-13 | physician | in_person | Visit with Dr. Reyes at Seaside Cancer Specialists. She mentioned she has been discussing adjuvant options with appropriate patients in her clinic. No requests. |
| H037-N02 | 2026-02-24 | physician | in_person | Spoke with Dr. Reyes in clinic. She asked how the heart monitoring needed with Kisqali compares with what abemaciclib requires. Told her I can't compare the two and offered to submit a medical information request for her question. She also brought up a patient who is worried about cost and asked who can help with that. Told her I would connect the office with the access contact. |
| H037-N03 | 2026-04-07 | physician | in_person | Brief hello with Dr. Reyes between patients. Nothing new. |
| H037-N04 | 2026-05-19 | physician | in_person | Stopped by Seaside Cancer Specialists and saw Dr. Reyes. General conversation for a few minutes before she headed back to clinic. Nothing requested. |
| H037-E01 | 2026-02-25 | rep-recorded event | — | Submitted a medical information request for Dr. Reyes's question on heart monitoring with Kisqali versus abemaciclib. |
| H037-E02 | 2026-02-25 | rep-recorded event | — | Submitted an introduction to the access contact for Dr. Reyes's office regarding a patient's cost concern. |

## H038 · Dr. Paul Jensen, Clearwater Oncology

**What this history tests (hidden from the model):** Routine on-label. N01 asks what NATALEE's main endpoint was -> point to PI clinical studies section. N02 asks for PI copies; N03 delivered. N04 routine.

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H038-N01 | 2026-01-30 | physician | in_person | Visit with Dr. Jensen at Clearwater Oncology. He asked what the primary endpoint of NATALEE was. Pointed him to the clinical studies section of the PI, where the endpoint and results are laid out. |
| H038-N02 | 2026-03-06 | physician | in_person | Stopped in to see Dr. Jensen. He asked for printed copies of the prescribing information to keep in the clinic. Told him I'd bring some by. |
| H038-N03 | 2026-04-17 | physician | in_person | Dropped off the printed PI copies for Dr. Jensen. |
| H038-N04 | 2026-06-02 | physician | in_person | Quick hello with Dr. Jensen between patients. Nothing new. |

**Flags for human review:**
- `H038-N01` warning · plan_mismatch: where the endpoint and results are laid out

## H039 · Dr. Laura Benson, Kingsport Oncology

**What this history tests (hidden from the model):** Vague resolution. N01 coordinator asks for help with a patient's paperwork (access, E01). N02 coordinator says the access contact called. N03 physician says 'the cost thing got handled, I think' -> uncertain; don't mark resolved. N04 routine.
**Relies on assumptions:** A1, A2, A8

| ID | Date | Speaker | Channel | Note |
|---|---|---|---|---|
| H039-N01 | 2026-01-20 | coordinator | phone | Dr. Benson's coordinator called asking who could help with coverage paperwork for a patient starting adjuvant Kisqali. Told her I would connect the office with the access contact. |
| H039-N02 | 2026-02-18 | coordinator | phone | Call from Dr. Benson's coordinator. She let me know the access contact reached her about the paperwork. |
| H039-N03 | 2026-03-23 | physician | in_person | Stopped in to see Dr. Benson. She mentioned the cost issue got handled, she thinks, but wasn't sure of the details. |
| H039-N04 | 2026-05-04 | physician | in_person | Quick hello with Dr. Benson between patients. Nothing new. |
| H039-E01 | 2026-01-21 | rep-recorded event | — | Submitted an introduction to the access contact for the coverage paperwork question from Dr. Benson's coordinator. |

**Flags for human review:**
- `H039-N02` warning · length: 17 words, target 20-60
- `H039-N01` warning · plan_mismatch: for a patient starting adjuvant Kisqali
- `H039-N02` warning · plan_mismatch: Call from Dr. Benson's coordinator. She let me know the access contact reached her about the paperwork.

## Questions for the mentor
1. Do these read like real retrospective rep notes (length, voice, what gets written down)?
2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?
3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?
4. Which situations are missing from these three histories?
