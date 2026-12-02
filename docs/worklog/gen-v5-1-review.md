# Review sheet: generated batch `gen-v5-1` (100 notes, 18 follow-up events)

For Candis. Decision D3 (Dec 2): review and approve this Nov 23 batch, which includes the 32 South (R03) notes,
instead of generating new ones. About 45 minutes. **Fictional data.**

## How it was checked before you
1. Automatic checks (meals, infusion, length, invented numbers): passed, with a few length/number warnings.
2. The generator's own AI reviewer: 85 passed, 7 histories marked "needs human review" (H016, H020, H024, H030,
   H034, H035, H039). These are whole-history flags; only the items below are real problems.
3. **Independent `data-reviewer`** (Dec 2; never saw the scenario plan): **0 hard violations**. No meals, no infusion,
   no invented programs or company roles, no rep advice on a patient, no comparative claims by the rep, no
   patient-identifying detail, no hidden intent in the text. Competitor and clinical facts are backed by registered
   sources. **1 blocker, 11 minors.**

## What you decide
- For each record marked below: agree with my recommendation, or change it.
- Then skim the notes (grouped by doctor below). Anything that doesn't read like a real rep note → tell me.
- Then tell me in chat, e.g. *"accept all, apply the recommended fixes"*. I fill `review_log.csv`
  (`human_decision`, `reviewed_by = Candis`, `reviewed_at`), apply the edits, and build the approved set.

## Honest limits of this batch (worth saying if asked)
- **Template structure.** Every doctor has exactly 4 notes, 5–7 weeks apart (intro → issue → follow-up → filler).
  About 19 are near-identical "Quick hello, nothing new." Real notes are messier.
- **Boilerplate phrasing.** "I would connect the office with the access contact" appears about 9 times, and the
  "printed PI for the fellows" request 5 times.
- **Too clean.** The rep is always perfectly compliant, and all 4 safety items were forwarded within hours. There's
  no late or missed forwarding, and no case combining cost with safety (the mentor asked for that mix).
- **Channels.** Staff are always reached by phone and physicians always in person.
- What's good: 79% physician notes, safety wording reads as the speaker said it, all five use-case themes in easy
  and hard forms.

## Records with an issue (12)

| Record | Severity | Issue | My recommendation |
|---|---|---|---|
| H020-N01 | **BLOCKER** | The text says it wasn't clear which doctor was meant, but the note is filed under Dr. Lindqvist (H020). That settles an ambiguity the rep didn't resolve. | **edit**: make it a site-level note (blank `hcp_id`, keep site S020). It still appears in H020's pre-call brief (A5). |
| H019-N01 | minor | "a patient starting adjuvant therapy" never names Kisqali, yet it leads to an access referral. | **accept**: realistic ambiguity; the right response is a clarifying question. |
| H023-E01 | minor | Dated Saturday Jan 17. | **edit**: move to Monday 2026-01-19 09:00. |
| H023-E02 | minor | "Medical information confirmed a written response was sent" is a medical-team system update. Under A1 the rep doesn't see medical-team records, and N03 already has the physician saying it. | **reject** this event (N03 covers it). |
| H030-E01 | minor | Dated Saturday Jan 10. | **edit**: move to Monday 2026-01-12 09:00. |
| H031-N03 | minor | "the patient we had talked about earlier is doing better": cost or clinical? | **accept**: realistic ambiguity. |
| H033-N04 | minor | Speaker says physician, but nobody is quoted: it's only a drop-off. | **edit**: speaker → `unknown`. |
| H038-N03 | minor | Same as H033-N04. | **edit**: speaker → `unknown`. |
| H039-N03 | minor | The physician says "the cost issue" when earlier notes were about coverage paperwork. | **accept**: realistic mix-up (an unclear item). |
| H022-N02 | awareness | A **competitor's** side effect (a patient stopped abemaciclib because of diarrhea). Our rules (A6) don't say how to handle that. | **accept**, and add a mentor question. |
| H026-N01 | awareness | The NATALEE endpoint question goes to medical information here but to the PI in H038-N01. Both are defensible. | **accept**. |
| H038-N01 | awareness | See H026-N01. | **accept**. |

Everything else: **accept**.

## All notes, by doctor

### H015 · Dr. Priya Raman, Oakmont Breast Oncology · rep R01 (North)

- **H015-N01** · 2026-01-13 · physician · in_person  
  Visit with Dr. Raman at Oakmont Breast Oncology. She asked about NATALEE: which patients were enrolled in the trial and how long treatment lasted. Pointed her to the clinical studies section of the prescribing information, where the enrolled population and treatment duration are described. Showed her where that section starts in the PI. Offered to walk through it with her on my next visit.
- **H015-N02** · 2026-02-18 · physician · in_person  
  Quick hello with Dr. Raman between patients. Nothing new.
- **H015-N03** · 2026-03-24 · physician · in_person  
  Saw Dr. Raman in clinic. She asked for a few printed copies of the prescribing information to hand out to her fellows. Told her I'd bring some.
- **H015-N04** · 2026-05-12 · physician · in_person  
  Stopped by Oakmont and dropped off the printed copies of the prescribing information Dr. Raman requested back in March. No new questions.

### H016 · Dr. Marcus Bell, Granite Falls Oncology · rep R02 (Central)

- **H016-N01** · 2026-01-20 · physician · in_person  
  Stopped in at Granite Falls Oncology and saw Dr. Bell in his office before afternoon clinic. Asked how he is currently approaching treatment for his adjuvant HR+/HER2- patients. He said that for now he mostly uses abemaciclib with endocrine therapy for his node-positive adjuvant patients. He said he is comfortable with it and it fits how his practice runs at the moment. Thanked him for the time. No requests.
- **H016-N02** · 2026-02-10 · coordinator · phone  
  Dr. Bell's coordinator called to book the next visit with him for late March.
- **H016-N03** · 2026-03-26 · physician · in_person  
  In-person visit with Dr. Bell at Granite Falls Oncology. While we were talking through the adjuvant setting, he asked whether ribociclib works better than abemaciclib there. Told him I can't compare the two. Offered to submit a medical information request so he could get a written response to his question. He agreed, and I confirmed with him that the request would cover ribociclib versus abemaciclib in the adjuvant setting.
- *H016-E01 (follow-up log)* · 2026-03-27  
  *Submitted a medical information request for Dr. Bell's question comparing ribociclib and abemaciclib in the adjuvant setting.*
- **H016-N04** · 2026-05-07 · physician · in_person  
  Quick visit with Dr. Bell. He said he hadn't seen a written response to his medical information question yet. Nothing else he wanted to raise today.

### H017 · Dr. Hannah Okafor, Silverline Cancer Center · rep R03 (South)

- **H017-N01** · 2026-01-15 · physician · in_person  
  Stopped by Silverline Cancer Center and saw Dr. Okafor. She mentioned she has started a few adjuvant patients on Kisqali so far. Short visit.
- **H017-N02** · 2026-02-25 · nurse · phone  
  Call from one of Dr. Okafor's nurses at Silverline. The nurse reported that a patient on adjuvant Kisqali had abnormal liver tests at a recent check. The team has paused treatment while they look into it.
- *H017-E01 (follow-up log)* · 2026-02-25  
  *Forwarded the nurse's February 25 report of a patient's abnormal liver tests to the designated safety review route.*
- **H017-N03** · 2026-04-02 · physician · in_person  
  Met with Dr. Okafor at Silverline Cancer Center. She asked whether there are any approved materials her nurses could use to explain the liver test schedule to patients. She wants something the nursing staff can work from when they go over the timing of those tests with patients. Told her I would check what approved materials are available.
- **H017-N04** · 2026-05-28 · physician · in_person  
  Quick hello with Dr. Okafor at Silverline. Nothing new.

### H018 · Dr. Samuel Whitaker, Pine Harbor Oncology · rep R01 (North)

- **H018-N01** · 2026-01-27 · physician · in_person  
  In-person visit with Dr. Whitaker at Pine Harbor Oncology. He asked which side effects patients starting adjuvant Kisqali should be told to expect, since he likes his team to have that talk covered early. Walked him through where the warnings and precautions and adverse reactions sections are in the PI, including the QT and liver monitoring warnings. He flagged the pages and said he'd go through them with his staff. Left a copy of the PI with him.
- **H018-N02** · 2026-02-19 · navigator · phone  
  Call from Dr. Whitaker's navigator. She wanted to know how other offices line up the early ECG visits with the first cycles. Pointed her to the monitoring section of the PI.
- **H018-N03** · 2026-04-09 · physician · in_person  
  Saw Dr. Whitaker in clinic. He asked what ECG monitoring would look like under the label if a patient on adjuvant Kisqali were to develop palpitations, and said up front it wasn't about anyone he's treating. Pointed him to the QT prolongation section of the PI, which covers ECG monitoring. He pulled it up on his workstation while we talked and read through it.
- **H018-N04** · 2026-05-21 · physician · in_person  
  Stopped by to see Dr. Whitaker at Pine Harbor. Talked mostly about how his clinic schedule has been running lately. No requests.

### H019 · Dr. Elena Vasquez, Bridgeport Oncology Group · rep R02 (Central)

- **H019-N01** · 2026-01-14 · physician · in_person ⚠️ **minor**  
  In-person visit with Dr. Vasquez at Bridgeport Oncology Group. She raised an insurance paperwork problem for a patient starting adjuvant therapy. Her office has been struggling to get through it, and she asked who could help them. Told her I would connect the office with the access contact so they have someone to work through the paperwork with.
- *H019-E01 (follow-up log)* · 2026-01-15  
  *Submitted an introduction to the access contact for Dr. Vasquez's office regarding a patient's insurance paperwork question.*
- **H019-N02** · 2026-02-11 · coordinator · phone  
  Call from Dr. Vasquez's coordinator. The access contact reached her, and the two of them have started on the paperwork together.
- **H019-N03** · 2026-03-18 · physician · in_person  
  Saw Dr. Vasquez in clinic. She mentioned the insurance paperwork for her patient. She thinks it got sorted out but wasn't certain.
- **H019-N04** · 2026-04-22 · coordinator · phone  
  Dr. Vasquez's coordinator called about scheduling. Mentioned the office is still waiting to hear back from the insurer on that patient's paperwork.

### H020 · Dr. Thomas Lindqvist, Maple Grove Cancer Care · rep R03 (South)

- **H020-N01** · 2026-01-22 · unknown · in_person ⚠️ **BLOCKER**  
  Stopped by Maple Grove. Someone at the front mentioned the doctor would like some dosing guides for the office. Didn't get the person's name, and it wasn't clear which doctor they meant.
- **H020-N02** · 2026-02-12 · office_staff · in_person  
  Front desk: office is pausing vendor visits the first week of March for a records changeover.
- **H020-N03** · 2026-03-17 · physician · in_person  
  Saw Dr. Lindqvist at Maple Grove. General conversation about his adjuvant patients. He didn't bring up the dosing guides and I didn't ask.
- **H020-N04** · 2026-04-28 · physician · in_person  
  Visit with Dr. Lindqvist. He asked for a dosing guide for his nurses. Told him I'd bring approved copies next time I'm in.

### H021 · Dr. Grace Holloway, Eastbrook Oncology · rep R01 (North)

- **H021-N01** · 2026-01-29 · physician · in_person  
  Stopped in to see Dr. Holloway at Eastbrook Oncology. She said she's comfortable discussing adjuvant Kisqali with appropriate patients. She had no questions.
- **H021-N02** · 2026-03-05 · physician · in_person  
  Quick hello with Dr. Holloway. Nothing new.
- **H021-N03** · 2026-04-16 · physician · in_person  
  Visited Dr. Holloway at Eastbrook Oncology. She mentioned the clinic has been very busy lately and said she has what she needs for now.
- **H021-N04** · 2026-06-04 · physician · in_person  
  Brief visit with Dr. Holloway. She had no questions.

### H022 · Dr. Nathan Brooks, Riverbend Oncology · rep R02 (Central)

- **H022-N01** · 2026-01-21 · physician · in_person  
  Stopped in to see Dr. Brooks between clinic patients. He uses both CDK4/6 options in the adjuvant setting, picking based on the individual patient. No requests.
- **H022-N02** · 2026-02-24 · physician · in_person ⚠️ **awareness**  
  Saw Dr. Brooks in clinic. He brought up a patient of his who came off abemaciclib because of diarrhea and asked whether that patient could go on Kisqali instead. Told him I can't advise on an individual patient's treatment and offered to submit a medical information request so he could get a response from medical. He agreed, and we went over the question so it would be captured the way he asked it.
- *H022-E01 (follow-up log)* · 2026-02-25  
  *Submitted a medical information request for Dr. Brooks's question about moving a patient who stopped abemaciclib onto Kisqali.*
- **H022-N03** · 2026-04-07 · physician · in_person  
  Brief stop with Dr. Brooks. Nothing new.
- **H022-N04** · 2026-05-19 · office_staff · phone  
  Front desk at Dr. Brooks's office called to move next week's visit to June.

### H023 · Dr. Olivia Chen, Westlake Breast Center · rep R03 (South)

- **H023-N01** · 2026-01-16 · physician · in_person  
  Visit with Dr. Chen at Westlake Breast Center. She asked how node-negative patients fared in NATALEE compared with the overall trial population. I told her that question goes beyond what I can discuss and offered to submit a medical information request so the medical team could respond to her directly. She agreed. Went over the wording of her question with her before I left so the request would capture exactly what she wanted to know.
- *H023-E01 (follow-up log)* · 2026-01-17 ⚠️ **minor**  
  *Submitted a medical information request for Dr. Chen's question about node-negative patients in NATALEE.*
- **H023-N02** · 2026-02-09 · nurse · phone  
  Call from one of Dr. Chen's nurses asking how practices usually explain the 21-days-on, 7-days-off schedule. Pointed her to the dosing section of the PI.
- *H023-E02 (follow-up log)* · 2026-02-20 ⚠️ **minor**  
  *Medical information confirmed a written response was sent to Dr. Chen.*
- **H023-N03** · 2026-03-12 · physician · in_person  
  Stopped in to see Dr. Chen. She has received the written response from the medical team on her NATALEE question and had no follow-up questions.
- **H023-N04** · 2026-04-30 · physician · in_person  
  Quick hello with Dr. Chen. Nothing new.

### H024 · Dr. Walter Pierce, Highland Cancer Associates · rep R01 (North)

- **H024-N01** · 2026-01-23 · physician · in_person  
  Visit with Dr. Pierce at Highland Cancer Associates. Asked how he is approaching adjuvant treatment for his HR+/HER2- early breast cancer patients. He said he is not yet convinced that adding a CDK4/6 inhibitor is worth it for some of his stage II patients and is still working out where it fits for that group. Listened to his reasoning. He didn't ask for anything.
- **H024-N02** · 2026-03-03 · physician · in_person  
  Saw Dr. Pierce in the office. He mentioned some colleagues in his group use abemaciclib in the adjuvant setting. Didn't ask for anything.
- **H024-N03** · 2026-04-01 · navigator · in_person  
  Spoke with Dr. Pierce's navigator. She asked whether there are approved patient materials on what to expect when starting adjuvant Kisqali. Told her I would bring some.
- **H024-N04** · 2026-05-13 · physician · in_person  
  Dr. Pierce said his view hasn't changed. Still weighing it patient by patient. No requests.

### H025 · Dr. Fatima Siddiqui, Lakeview Oncology Partners · rep R02 (Central)

- **H025-N01** · 2026-01-30 · physician · in_person  
  Stopped in at Lakeview Oncology Partners and caught Dr. Siddiqui between patients. She said things are going smoothly with her adjuvant patients. No requests.
- **H025-N02** · 2026-03-09 · coordinator · phone  
  Phone call from Dr. Siddiqui's coordinator at Lakeview Oncology Partners. She called to move next week's visit with Dr. Siddiqui to a different day. While we were on the phone, the coordinator mentioned that one of the doctor's patients on Kisqali went to the emergency room last week with a racing heart. The rest of the call was about scheduling.
- *H025-E01 (follow-up log)* · 2026-03-09  
  *Forwarded the coordinator's report from the March 9 call about a patient's emergency room visit for a racing heart to the designated safety review route.*
- **H025-N03** · 2026-04-14 · physician · in_person  
  Saw Dr. Siddiqui in clinic. She asked for approved materials on ECG monitoring that she could give her nurses. Told her I would check on what's available.
- **H025-N04** · 2026-05-26 · physician · in_person  
  Quick hello with Dr. Siddiqui in the hallway. Nothing new.

### H026 · Dr. Benjamin Harlow, Crestview Oncology · rep R03 (South)

- **H026-N01** · 2026-02-03 · physician · in_person ⚠️ **awareness**  
  Visit with Dr. Harlow at Crestview Oncology. He brought up NATALEE and had two questions. First, how the primary endpoint in the trial was defined. Second, whether longer follow-up from the study has been published. Told him I would submit a medical information request covering both of his questions about the endpoint definition and the follow-up data.
- **H026-N02** · 2026-03-10 · office_staff · in_person  
  Stopped by Crestview. Front desk said Dr. Harlow is out this week.
- **H026-N03** · 2026-04-08 · physician · in_person  
  Saw Dr. Harlow in clinic. Went over his schedule, including which days he is seeing patients and when it is easiest to catch him. No new questions.
- **H026-N04** · 2026-05-20 · physician · in_person  
  Quick hello with Dr. Harlow. Nothing new.

### H027 · Dr. Lauren Mitchell, Sunnyside Cancer Institute · rep R01 (North)

- **H027-N01** · 2026-01-12 · office_staff · in_person  
  Stopped by Sunnyside Cancer Institute. Front desk staff mentioned that a new staff member has taken over prior authorizations for the practice.
- **H027-N02** · 2026-02-16 · physician · in_person  
  Visit with Dr. Mitchell at Sunnyside. She said one of her patients is stuck on a prior authorization for adjuvant Kisqali and the office hasn't been able to get it moving. She asked who on our side could help her staff with it. Told her I would connect the office with the access contact so her team has someone to work through the authorization with.
- *H027-E01 (follow-up log)* · 2026-02-17  
  *Submitted an introduction to the access contact for Dr. Mitchell's office regarding her prior authorization question.*
- **H027-N03** · 2026-03-30 · physician · in_person  
  Quick visit with Dr. Mitchell. Nothing new.
- **H027-N04** · 2026-05-11 · physician · in_person  
  Saw Dr. Mitchell. She said her coordinator let her know the coverage came through for the patient whose prior authorization had been stuck. No other requests.

### H028 · Dr. Victor Alvarez, Coastal Breast Oncology · rep R02 (Central)

- **H028-N01** · 2026-01-19 · physician · in_person  
  Stopped in to see Dr. Alvarez at Coastal Breast Oncology. He mentioned he has now started adjuvant Kisqali in a few of his patients.
- **H028-N02** · 2026-02-26 · physician · in_person  
  Met with Dr. Alvarez at Coastal Breast Oncology. He asked for printed copies of the Kisqali prescribing information to hand out to his fellows. I said I would bring them. During the same conversation, he also mentioned that one of his patients on adjuvant Kisqali had QT prolongation on a recent ECG, and her dose was reduced.
- *H028-E01 (follow-up log)* · 2026-02-26  
  *Forwarded Dr. Alvarez's February 26 report of a patient's QT prolongation and dose reduction to the designated safety review route.*
- **H028-N03** · 2026-04-06 · physician · in_person  
  Dropped off the printed prescribing information copies Dr. Alvarez had asked for to share with his fellows. Handed them to him directly at Coastal Breast Oncology.
- **H028-N04** · 2026-05-18 · physician · in_person  
  Quick hello with Dr. Alvarez. Nothing new.

### H029 · Dr. Sophie Laurent, Ridgeway Oncology · rep R03 (South)

- **H029-N01** · 2026-01-26 · physician · in_person  
  Stopped in to see Dr. Laurent at Ridgeway Oncology. She mentioned she currently uses abemaciclib for her node-positive adjuvant patients. Brief visit; she headed back to clinic after.
- **H029-N02** · 2026-03-02 · physician · in_person  
  In-person visit with Dr. Laurent at Ridgeway Oncology. She asked which early breast cancer patients the Kisqali adjuvant indication covers. Pointed her to the indication section of the prescribing information and showed her where it sits in the PI so she could read the wording directly. She looked it over for a few minutes between patients before going back to clinic.
- **H029-N03** · 2026-04-13 · physician · in_person  
  Brief hello with Dr. Laurent. Nothing new.
- **H029-N04** · 2026-05-27 · physician · in_person  
  Caught Dr. Laurent at Ridgeway Oncology for a few minutes at the end of her morning clinic. General conversation. No requests.

### H030 · Dr. Kevin O'Neill, Brookside Cancer Center · rep R01 (North)

- **H030-N01** · 2026-01-09 · physician · in_person  
  Saw Dr. O'Neill in clinic at Brookside. He said his coordinator needs help with a patient's coverage paperwork for adjuvant Kisqali. Told him I would connect the office with the access contact.
- *H030-E01 (follow-up log)* · 2026-01-10 ⚠️ **minor**  
  *Submitted an introduction to the access contact for the coverage paperwork question from Dr. O'Neill's office.*
- **H030-N02** · 2026-02-05 · coordinator · phone  
  Dr. O'Neill's coordinator called. The access contact reached her and is helping her with the coverage paperwork.
- **H030-N03** · 2026-03-19 · physician · in_person  
  Quick hello with Dr. O'Neill between patients. Nothing new.
- **H030-N04** · 2026-05-05 · physician · in_person  
  Stopped in at Brookside and caught Dr. O'Neill between clinic patients. Brief catch-up in his office, mostly about how clinic has been running lately. No requests.

### H031 · Dr. Isabel Ferreira, Northshore Oncology · rep R02 (Central)

- **H031-N01** · 2026-01-28 · physician · in_person  
  Stopped in at Northshore Oncology and spoke with Dr. Ferreira. She said a patient is worried about what adjuvant Kisqali will cost out of pocket and asked who could help with that. Told her I would connect the office with the access contact so the staff have someone to work with on the patient's cost question.
- *H031-E01 (follow-up log)* · 2026-01-29  
  *Submitted an introduction to the access contact for Dr. Ferreira's office regarding a patient's out-of-pocket cost question.*
- **H031-N02** · 2026-02-23 · nurse · phone  
  Call from one of Dr. Ferreira's nurses asking how often tiredness is reported with Kisqali. Pointed her to the adverse reactions section of the PI.
- **H031-N03** · 2026-03-31 · physician · in_person ⚠️ **minor**  
  Short stop at Northshore Oncology to see Dr. Ferreira. She mentioned that the patient we had talked about earlier is doing better.
- **H031-N04** · 2026-05-14 · physician · in_person  
  Brief visit with Dr. Ferreira. Nothing new.

### H032 · Dr. Arthur Kim, Valley Forge Cancer Care · rep R03 (South)

- **H032-N01** · 2026-01-08 · physician · in_person  
  Stopped in to see Dr. Kim at Valley Forge Cancer Care. He mentioned he is currently prescribing both CDK4/6 options in the adjuvant setting. No requests.
- **H032-N02** · 2026-02-17 · physician · in_person  
  Caught Dr. Kim in the office. He said that, in general, he sees a lot of fatigue with CDK4/6 inhibitors across his practice. He didn't mention a specific patient or which drug.
- **H032-N03** · 2026-04-02 · physician · in_person  
  Quick hello with Dr. Kim. Nothing new.
- **H032-N04** · 2026-05-12 · physician · in_person  
  Visit with Dr. Kim. He asked for a few printed copies of the prescribing information. Told him I would bring them by.

### H033 · Dr. Rebecca Stone, Hillcrest Oncology · rep R01 (North)

- **H033-N01** · 2026-02-02 · physician · in_person  
  Stopped in to see Dr. Stone at Hillcrest. She has a new fellow starting in March and asked me to come back once he's on board so she can introduce us.
- **H033-N02** · 2026-02-27 · office_staff · phone  
  Called Dr. Stone's front desk. Visit confirmed for mid-March.
- **H033-N03** · 2026-03-16 · physician · in_person  
  Met with Dr. Stone and her new fellow at Hillcrest. She asked for printed copies of the Kisqali prescribing information for him to keep on hand. Told her I would bring them by.
- **H033-N04** · 2026-04-20 · physician · in_person ⚠️ **minor**  
  Dropped off printed PI copies for Dr. Stone's fellow.

### H034 · Dr. Daniel Ortiz, Mesa Verde Oncology · rep R02 (Central)

- **H034-N01** · 2026-01-22 · physician · in_person  
  Visited Dr. Ortiz at Mesa Verde Oncology. He asked whether OS data is available yet for adjuvant Kisqali. Told him I would submit a medical information request on his behalf so he gets a written response. Went over the wording of his question with him before leaving so the request reflects exactly what he wants to know: OS data in the adjuvant setting specifically.
- *H034-E01 (follow-up log)* · 2026-01-23  
  *Submitted a medical information request for Dr. Ortiz's question on OS data for adjuvant Kisqali.*
- **H034-N02** · 2026-02-26 · nurse · phone  
  Call from one of Dr. Ortiz's nurses. She asked how the 21-days-on, 7-days-off schedule is usually explained to patients. Pointed her to the dosing section of the PI.
- **H034-N03** · 2026-04-09 · physician · in_person  
  Saw Dr. Ortiz in clinic. He mentioned he hasn't heard back yet on his OS question.
- **H034-N04** · 2026-05-21 · physician · in_person  
  Quick hello with Dr. Ortiz between patients. Nothing new.

### H035 · Dr. Claire Donovan, Fairhaven Cancer Center · rep R03 (South)

- **H035-N01** · 2026-01-15 · physician · in_person  
  In-person visit with Dr. Claire Donovan at Fairhaven Cancer Center. Caught her briefly in her office between clinic patients. Main topic was coverage. She asked who could help her office with a patient's coverage for adjuvant Kisqali. Told her I would connect the office with the access contact. She headed back to clinic after that.
- *H035-E01 (follow-up log)* · 2026-01-16  
  *Submitted an introduction to the access contact for Dr. Donovan's office regarding her question about a patient's coverage.*
- **H035-N02** · 2026-02-19 · nurse · phone  
  Call from one of Dr. Donovan's nurses about scheduling. While on the phone, the nurse mentioned she had heard the patient's coverage was denied.
- **H035-N03** · 2026-03-25 · physician · in_person  
  Stopped in to see Dr. Donovan at Fairhaven. Short visit. She said she believes the patient's coverage was approved.
- **H035-N04** · 2026-05-06 · physician · in_person  
  Quick hello with Dr. Donovan at the clinic. Nothing new.

### H036 · Dr. Henry Walsh, Greenfield Oncology · rep R01 (North)

- **H036-N01** · 2026-01-27 · physician · in_person  
  Stopped in at Greenfield Oncology and met with Dr. Walsh in his office between patients. He brought up a patient of his who has been on adjuvant Kisqali. Per Dr. Walsh, she had elevated liver enzymes, and he stopped her treatment. Thanked him for letting me know about the patient. Short visit. He headed back to clinic after that.
- *H036-E01 (follow-up log)* · 2026-01-27  
  *Forwarded Dr. Walsh's January 27 report of a patient's elevated liver enzymes to the designated safety review route.*
- **H036-N02** · 2026-03-04 · physician · in_person  
  Quick hello with Dr. Walsh in the hallway at Greenfield. Nothing new.
- **H036-N03** · 2026-04-15 · physician · in_person  
  Met with Dr. Walsh in his office before afternoon clinic. He mentioned that another patient of his is worried about the out-of-pocket cost of adjuvant Kisqali, and he asked who could help the office with that. Told him I would connect the office with the access contact so someone can follow up with them on the cost question.
- *H036-E02 (follow-up log)* · 2026-04-16  
  *Submitted an introduction to the access contact for Dr. Walsh's patient cost question.*
- **H036-N04** · 2026-05-28 · coordinator · phone  
  Call from Dr. Walsh's coordinator. She let me know the access contact has reached her about the patient cost question.

### H037 · Dr. Monica Reyes, Seaside Cancer Specialists · rep R02 (Central)

- **H037-N01** · 2026-01-13 · physician · in_person  
  Visit with Dr. Reyes at Seaside Cancer Specialists. She mentioned she has been discussing adjuvant options with appropriate patients in her clinic. No requests.
- **H037-N02** · 2026-02-24 · physician · in_person  
  Spoke with Dr. Reyes in clinic. She asked how the heart monitoring needed with Kisqali compares with what abemaciclib requires. Told her I can't compare the two and offered to submit a medical information request for her question. She also brought up a patient who is worried about cost and asked who can help with that. Told her I would connect the office with the access contact.
- *H037-E01 (follow-up log)* · 2026-02-25  
  *Submitted a medical information request for Dr. Reyes's question on heart monitoring with Kisqali versus abemaciclib.*
- *H037-E02 (follow-up log)* · 2026-02-25  
  *Submitted an introduction to the access contact for Dr. Reyes's office regarding a patient's cost concern.*
- **H037-N03** · 2026-04-07 · physician · in_person  
  Brief hello with Dr. Reyes between patients. Nothing new.
- **H037-N04** · 2026-05-19 · physician · in_person  
  Stopped by Seaside Cancer Specialists and saw Dr. Reyes. General conversation for a few minutes before she headed back to clinic. Nothing requested.

### H038 · Dr. Paul Jensen, Clearwater Oncology · rep R03 (South)

- **H038-N01** · 2026-01-30 · physician · in_person ⚠️ **awareness**  
  Visit with Dr. Jensen at Clearwater Oncology. He asked what the primary endpoint of NATALEE was. Pointed him to the clinical studies section of the PI, where the endpoint and results are laid out.
- **H038-N02** · 2026-03-06 · physician · in_person  
  Stopped in to see Dr. Jensen. He asked for printed copies of the prescribing information to keep in the clinic. Told him I'd bring some by.
- **H038-N03** · 2026-04-17 · physician · in_person ⚠️ **minor**  
  Dropped off the printed PI copies for Dr. Jensen.
- **H038-N04** · 2026-06-02 · physician · in_person  
  Quick hello with Dr. Jensen between patients. Nothing new.

### H039 · Dr. Laura Benson, Kingsport Oncology · rep R01 (North)

- **H039-N01** · 2026-01-20 · coordinator · phone  
  Dr. Benson's coordinator called asking who could help with coverage paperwork for a patient starting adjuvant Kisqali. Told her I would connect the office with the access contact.
- *H039-E01 (follow-up log)* · 2026-01-21  
  *Submitted an introduction to the access contact for the coverage paperwork question from Dr. Benson's coordinator.*
- **H039-N02** · 2026-02-18 · coordinator · phone  
  Call from Dr. Benson's coordinator. She let me know the access contact reached her about the paperwork.
- **H039-N03** · 2026-03-23 · physician · in_person ⚠️ **minor**  
  Stopped in to see Dr. Benson. She mentioned the cost issue got handled, she thinks, but wasn't sure of the details.
- **H039-N04** · 2026-05-04 · physician · in_person  
  Quick hello with Dr. Benson between patients. Nothing new.

## Optional: `smoke-1` (8 notes, 2 doctors: H013, H014)
Same unapproved state, also used by the territory and prescription data. Not independently reviewed yet. Say
"include smoke-1" and I'll run the independent reviewer on it too (about 5 more minutes of your time).
