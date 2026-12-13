# Full presentation script: slides + live demo (Mon Dec 14, J&J Tue Dec 15)

One script for the whole 20-minute talk, in the order it happens: slides 1–9, the live demo, then
slides 11–14. Read the plain text out loud. **[Bold brackets]** are clicks, not words. The slide parts
are the speaker notes from the Google Slides deck "PFNA Final Presentation (v3)". The demo part is
`DEMO_SCRIPT_WORD_FOR_WORD.md`, cut to fit (cut lines listed at the end). Clicks, logins and the reset
are in `DEMO_SCRIPT.md`. If you change a fact here, change it in the deck notes too.

## Timeline (19:45, leaves 15 s spare)

| Part | What | Time | Ends at | Speaker |
|---|---|---|---|---|
| 1 | Slides 1–9: problem, Kisqali, use cases, dollars, architecture | 7:30 | 7:30 | *(team to fill in)* |
| 2 | Slide 10 hand-off to the demo | 0:20 | 7:50 | *(team to fill in)* |
| 2 | Demo Act 1–3: Rep Assistant, drug safety, leadership | 5:35 | 13:25 | Candis |
| 2 | Demo: the quarter (Brand insights) | 0:50 | 14:15 | Kira |
| 3 | Slides 11–14: cost, accuracy, safety, recommendation | 5:30 | 19:45 | *(team to fill in)*; the close is Kira's |

Before class: reset the demo database and open both apps (`DEMO_SCRIPT.md`, "Before you present"),
so the Hub starts at the slide numbers. Have three browser tabs ready: `rep1` (Rep Assistant),
`safety_demo` and `leader_demo` (Field Insights Hub).

---

## Part 1: slides 1–9 (7:30)

### Slide 1: Title (0:15 · ends 0:15)

Hi everyone. We're Mualla, Kira, Candis and Umnia. Our project is the Pharma Field Note Assistant, or PFNA. We wanted to see whether AI could help pharma field teams make better use of the notes they already write, without adding unnecessary work or compromising safety.

*Transition:* Let's start with what happens after a field visit.

### Slide 2: Challenges in pharmaceutical field operations (0:40 · ends 0:55)

A sales rep visits a healthcare professional, discusses approved product information and then documents the conversation in the company's CRM. The note might mention a request for trial data, a patient waiting on insurance approval, or a possible side effect. The problem is that all three can be buried in the same free-text paragraph. The rep has to remember what was promised, determine who should handle each request and keep track of what changed at the next visit. Notes are often short because they're company records, so we didn't want our solution to depend on reps writing longer notes. We wanted to make their existing documentation more useful.

> **If asked:** The project addresses follow-up after a rep knows which doctor to visit; it is not a targeting or HCP-ranking model. Source: docs/BUSINESS_CASE.md; final report.

### Slide 3: Why this matters in pharma (0:40 · ends 1:35)

In pharma, missing a follow-up is more than an administrative inconvenience. On the access side, unresolved insurance or reimbursement issues can delay a patient's treatment. On the safety side, a possible adverse event needs to reach the appropriate team quickly, even if the note is vague. Clinical or off-label questions should be handled by medical affairs rather than answered by a sales assistant. And if similar problems keep coming up across a territory, leadership and brand teams need to know where to focus their support. These are different responsibilities, so we designed the system to keep them separate.

*Transition:* That distinction also determines what each stakeholder should see.

### Slide 4: Business impact across stakeholders (0:40 · ends 2:15)

We looked at four groups and asked what decision each group actually needs to make. For the rep, it's what to prepare and what still needs to be followed up. For field leadership, it's which territories need more access support. For drug safety, it's whether potential reports are complete and forwarded on time. For the brand team, it's what education to build, where to fix access by payer region, and which doctor segments to focus on. Access is never shown by doctor segment. Importantly, the rep's individual notes and ratings are not a management dashboard. Managers see territory-level information. These are the decisions we want to improve, not outcomes we've already proven.

> **If asked:** Separate rep and back-office apps were introduced after feedback about incentive pay and rep trust. Source: docs/presentation/FINAL_OUTLINE.md; docs/deliverables/PFNA_final_report.pdf.

### Slide 5: Kisqali: launch and competitive landscape (0:55 · ends 3:10)

We chose Kisqali, Novartis's oral CDK4/6 inhibitor. It was originally launched for advanced breast cancer in 2017, and the indication expanded to high-risk HR-positive, HER2-negative early breast cancer in 2024. Our fictional field data is set in the first half of 2026, so we're looking at the continued execution of that indication expansion rather than simulating the initial launch day. In the adjuvant setting, the treatment can last up to three years alongside endocrine therapy. That makes access and continuity especially important. There are also heart and liver monitoring requirements, new clinical education needs and competition from Verzenio, or abemaciclib. Together, these make Kisqali a useful setting for testing whether a field-note assistant can support the different teams involved.

> **If asked:** The brand and indication are real; all doctor, call-note and prescription data in the prototype are fictional. We do not make comparative efficacy or treatment recommendations. Project sources S001, S092; docs/BUSINESS_CASE.md.

### Slide 6: Supporting Kisqali’s early breast cancer uptake (0:55 · ends 4:05)

Kisqali was approved for early breast cancer in September 2024, so by 2026 the job is winning uptake, and our data shows it isn't won yet: Kisqali's share of new patients slipped to 54% while the market grew 21%. We see three ways PFNA could help. First, patient access: if a prior authorization remains unresolved, the rep can identify it and hand it off to the reimbursement team, while leadership can prioritize support by territory. Second, field execution: the rep comes to the next visit with the previous conversation and outstanding requests already organized. Clinical questions go to medical affairs. Third, brand feedback: recurring barriers, education needs and competitor mentions can be surfaced in aggregate. The point is to give the right team useful information earlier, not to push reps to prescribe more. We'd eventually measure new-patient prescriptions, access resolution time and whether reps actually adopt the tool. We haven't demonstrated a prescribing lift.

*Transition:* Here are a few examples of the requests we handle.

### Slide 7: Use cases: before and after a field visit (0:35 · ends 4:40)

Before a visit, PFNA helps the rep prepare using previous notes. After a visit, it helps identify what needs to happen next. A pending prior authorization belongs with access and reimbursement; a rash is a potential safety signal for drug safety, not a diagnosis; a request for trial evidence belongs with medical affairs. Competitor mentions can contribute to aggregated brand insights. These are suggested actions and simulated workflows, not automatic emails, referrals or new medical advice. We'll show how this works with one note in the demo.

> **If asked:** The system only points to approved medical/legal/regulatory materials by name; it does not generate new promotional claims.

### Slide 8: Quantifying the financial opportunity (1:15 · ends 5:55)

To put the access problem into financial terms, our team estimated the list-price value of an adjuvant Kisqali treatment course at about $388,000 per starting patient. We then applied an 18% historical abandonment assumption for oral oncology prescriptions. That gives us about $69,840 in modeled value at risk per unresolved access issue. In the approved fictional data, reps raised 38 access issues by the end of June: 21 are known to be still open and 9 have no update, giving $1.47 million to $2.10 million at risk. Eight issues the offices report as resolved represent about $559,000 in modeled value at stake. We count each issue once, even when it comes up in multiple visits. If we use a much more conservative treatment value of $100,000, the open issues still represent $0.38 million to $0.54 million at risk. This is a way for leadership to prioritize access support, not revenue PFNA has generated or recovered.

> **If asked — calculation:** $15,280 list price per 28-day cycle × 25.4 expected cycles ≈ $388k. Expected cycles use 62.8% × 39 plus 19.7% × 4.5; other discontinuation reasons count as zero in this lower-bound model. $388k × 18% = $69,840; ×21 = $1,466,640; ×30 = $2,095,200; ×8 = $558,720. Conservative $100k × 18% × 8 = $144,000 modeled protected. The 18% is from all approved oral cancer prescriptions in 2014–15, not a measured Kisqali-specific rate. No rebates, net-price estimates or causal effects are modeled. Sources: docs/NUMBERS.md (Dec 13), DOLLAR_MODEL.md, ASSUMPTIONS.md A10/A19; S064–S066/S094.

*Transition:* Now we'll show what sits behind those decisions.

### Slide 9: How the agents work (1:35 · ends 7:30)

**[Click 1]** Scenario design: Because real CRM notes are confidential, we first built fictional field scenarios based on the team's research.

**[Click 2]** Data generation: Python sets the structured fields, including IDs and dates. Claude writes the note prose.

**[Click 3]** Data checks: Automated checks, an AI reviewer and human review check the data. The approved dataset passed 7,810 automated checks with zero errors and two documented warnings.

**[Click 4]** Approved dataset: That gives us 292 fictional notes across 74 doctors and 9 reps. This is an offline development step, not something that runs every time a rep uses the app.

**[Click 5]** Pre-call: At runtime, Python orchestrates the system with a SQLite demo CRM. Opus uses only the doctor's history available at the decision time.

**[Click 6]** Saved brief: The current Visit Prep interface loads a previously generated brief and rechecks its evidence.

**[Click 7]** Rep Assistant: The rep sees a private recap, open items and talking points.

**[Click 8]** Haiku + rules: When a new note is submitted, a separate safety screen checks it using label-based keywords and Haiku.

**[Click 9]** Opus: The recommendation agent extracts evidence, suggests next steps and produces its own safety result.

**[Click 10]** Sonnet: The third call suggests structured field tags.

**[Click 11]** Drug safety: The combined safety result sends possible signals or incomplete processing to our simulated queue before rep confirmation.

**[Click 12]** Rep Assistant: The rep confirms the record and gets private next steps.

**[Click 13]** Field Insights Hub: After confirmation, tags are accepted or sent for review. Leadership sees aggregates. Both workflows check source evidence; the answer keys are kept separate from the agents.

> **If asked — deeper technical detail:** The recommendation agent has pre-call and post-call modes; the synthetic-data agent is separate. Python rejects fabricated evidence quotes and preserves who spoke. Records logged after the decision time are excluded. Human review is risk-based. The prototype uses Streamlit and SQLite, not a production CRM. The system does not train itself on rep notes. Sources: docs/ARCHITECTURE.md; src/pfna/live.py, crm.py; app/rep_assistant/views/brief.py; docs/NUMBERS.md.

## Part 2: slide 10 and the live demo (6:45)

### Slide 10: Introducing Pharma Field Note Assistant (demo) (0:20 · ends 7:50)

We built two separate applications, because reps and management need different information. The Rep
Assistant is private to the rep. The Field Insights Hub gives leadership, drug safety and the brand
team what their roles need, and never a rep's notes. Let's follow one rep through a Monday.

**[Switch to the browser: Rep Assistant tab.]**

### Act 1: Monday morning (Candis · Rep Assistant · 1:20)

**[Sign in as rep1. The tour opens.]**

The doctors and notes you'll see are fictional, because real call notes are confidential. The AI
running on them is real. **[Next]** And there's one thing the app won't let you skip. **[Point at the
checkbox.]** If a doctor or a nurse mentions a possible side effect, you report it within one business
day. The assistant flags it too, but the rep owns it. **[Tick it. Next. Finish.]**

**[Sidebar → Demo date → Apr 13, 2026.]** A busy Monday in April. It's 8 a.m., our rep is in the car,
and the assistant has already read every note and pulled out five things.

**[Point at the Safety box.]** Safety always comes first. Last Wednesday, a nurse said a patient's heart
"feels like it's racing." The rep never sent a report. The assistant flagged it the moment the note was
saved, and drug safety took it in the next morning.

**[Point at To do.]** Then the to-dos. A patient waiting on insurance always goes first, then the rep's
promises to offices, oldest first. A medical question waits on Medical Information, because reps
aren't allowed to answer it. Nothing here is ranked by how much a doctor prescribes, and every item
shows the exact words it came from.

**[Sidebar → Demo date → Jun 29, 2026.]** Now fast-forward to Monday, June 29, the last week of the
quarter. Our rep is about to walk into Dr. Feld's office.

### Act 2: one call (Candis · Rep Assistant · 2:10)

**[Visit prep → Dr. Marcus Feld.]**

Thirty seconds of prep in the parking lot. **[Point at the call plan line.]** This is the company's
call plan, not an AI ranking. Back in February, Dr. Feld asked how often ECGs are needed early in
treatment. That went to Medical, and nothing in the record shows the answer arrived. So: ask him if he
got it.

The visit's over, and this is the part reps hate: writing it up. So we made it twenty seconds of
talking. **[Log a call → Dr. Marcus Feld → The doctor → In person → tap the green microphone.]**

*(Say the note at a normal pace.)*

> Saw Doctor Feld at Bayview today. He got the written answer from Medical about ECG timing. He
> said one of his patients on Kisqali had a low white blood cell count at her last blood test,
> so he's holding the dose. His coordinator said a prior authorization for a new patient was
> denied, and asked for help with the appeal. I said I'd connect her with our access contact.

**[Tap to stop. Check the words. Add record.]**

Three separate checks are running: an independent safety check, the rep's next steps, where every
quote is checked word for word against the note, and topic tags for the teams behind the rep.

**[The red box.]** It caught the side effect: a low white blood cell count, with the dose on hold. The
rep never said "adverse event," and doctors almost never do.

**[Next steps.]** The appeal goes to the access team, because that's their job, not the rep's.
**[What was said.]** And it keeps the speakers straight: the denial came from the coordinator, not
the doctor. February's open question is now closed.

**[Send to drug safety.]** The safety form is filled in from the note, and the patient stays blank.
Never a name. **[Send.]** **[Confirm and submit.]** The rep confirms it and owns it.

### Act 3: the same minute, behind the rep (Candis · Field Insights Hub · 2:05)

**[Switch to the safety_demo tab → Safety queue.]** Same system, different login. Drug safety sees
safety and nothing else. Our report is already here, with a clock on it. **[Point at Day 0 and Day
15.]** Day 0 is today, because a rep hearing it counts as the company knowing. The card shows what's
missing, a patient detail like age, so drug safety asks. **[Asked the rep for details.]**

**[Switch to the rep tab → Today.]** The rep sees the question right away. **[Send more details →
Patient: woman, 50s → Send.]** **[Back to the safety tab → Taken in.]** No email, no phone tag, and
every step has a time stamp.

**[Switch to the leader_demo tab → Overview → What to act on.]** Now the people who run the business.
Counts only, never a rep's note. Westchester has eleven open access issues. This morning it had ten.
That's our call, on a VP's screen the same day, weeks before it would show up in prescription data.

**[Field leadership → Open access issues → hover the blue dot.]** Here's Mount Vernon, a new blue dot:
Dr. Feld's coordinator, a few minutes ago. That's where the access team goes this week. You won't see
prescription numbers next to access issues: offering help based on how much a doctor prescribes is
what regulators call an inducement.

That's this week. Kira, what about the quarter?

### The quarter (Kira · Brand insights · 0:50 · ends 14:15)

**[Brand insights.]** I'm the brand team now, and every quarter we ask: are we winning new patients,
and what do we fix? Kisqali's share of new patients slipped to 54%, while the market grew 21%. We're
growing, just slower than the market.

**[What the field is hearing.]** Why? The assistant read all 292 pilot notes, plus the call Candis just
logged. Doctors keep asking for education: patient materials and the monitoring schedule most of all.

**[Access and education by payer region.]** Where do we fix access? Thirty-one insurance problems have
no fix logged, counting the one Candis just logged, up to about 2.2 million dollars at risk, and the
North region has the most. **[Read the tile first. Expected after Candis's confirmed call: 31 and
$1.54M–$2.17M. If the call didn't go through it shows 30 and $1.47M–$2.10M: say "Thirty… up to 2.1
million" and skip "counting the one Candis just logged".]** These go to the access team for every
doctor, never by segment.

**[HCP segmentation.]** And where do we focus? The 22 Grow doctors write 36% of the market, but Kisqali
gets only 41% of their new patients, and their requests for education went from 44% to 61% of their
notes this quarter. That's where the approved materials go next.

So what would this cost to run? **[Switch to the slides: slide 11.]**

---

## Part 3: back to the slides, 11–14 (5:30)

### Slide 11: What would it cost to run? (0:55 · ends 15:10)

The average API-equivalent cost for a recommendation in our held-out run was about 3.7 cents, with a median response time of 6.4 seconds. A complete live post-call note is more expensive because it involves the three model calls we showed, measured at four to eight cents and about 15 to 20 seconds. The synthetic-data generation is not a recurring cost per visit. For scale, imagine 100 reps doing five visits a day over 20 workdays. That's 10,000 visits per month. If each visit has one pre-call recommendation and one post-call workflow, the model calls would be roughly $770 to $1,170 per month. That's not a full deployment budget, but it suggests model usage itself may not be the main cost driver.

> **If asked:** $0.037 is the held-out API-equivalent average across recommendation cases, including both modes; we use it as a proxy for the pre-call cost in the illustration. $0.04–0.08 (measured) comes from config/budget.yaml and docs/BUDGET.md. 10,000 × ($0.037 + $0.04–0.05) = $770–1,170. Excludes hosting, integration, security, reviewer labor and support. The $5 total paid API allocation and $1 live-demo phase cap were prototype constraints, not production cost. Source: docs/NUMBERS.md; BUDGET.md; app/README.md.

### Slide 12: Does the AI improve on keyword rules? (1:40 · ends 16:50)

We wanted to know whether the AI actually adds value compared with a simpler keyword-rule system. Before running the evaluation, we wrote answer keys and split the data by doctor, not by individual note. We used 25 doctors for development and held out the histories of 21 other doctors. The baseline and our recommendation agent were evaluated against the same cases and answer keys.

On the held-out set, 102 of 105 cases passed every check, compared with 61 of 105 for keyword rules. This isn't generic classification accuracy; it means a case satisfied all of its evaluation checks. The difference is especially clear for open items. A keyword system can recognize a prior authorization in a note, but it may not understand that coverage was approved at a later visit. PFNA got the open-item status right in all 21 pre-call cases, compared with 11 for the baseline.

We also want to be transparent about how we got there. Our first held-out run, version 13, passed 100 of 105. Four of those failures turned out to be mistakes in our own answer key. We documented the corrections, froze it again, tuned the next prompt on development only and ran version 15 on held-out once. The remaining three failures were action choices rather than missed safety signals.

> **If asked:** v15 dev: 126/126. Remaining held-out errors: promised material logged as general follow-up, unnecessary follow-up, missed clarification of conflicting coverage. The held-out keyword safety rules include post-hoc additions (A24), favoring the baseline. The final report also reports speaker integrity 84/84 and required evidence 105/105. This is a small synthetic evaluation, not proof of production performance. Sources: docs/NUMBERS.md; eval/answers/CHANGELOG.md; docs/presentation/FINAL_OUTLINE.md; PFNA_final_report.pdf.

### Slide 13: What happens when the AI misses something? (1:20 · ends 18:10)

One of the most important things we found was a failure in our earlier version. The note included a vague reference to a lot of fatigue with CDK4/6 inhibitors. The main agent missed it in a pre-call brief, but the second safety screen caught it. Version 15 now catches that example itself, but that's why we don't rely on one model alone. Across the held-out tests, the combined system detected all 16 positive safety cases. Precision was 64%, so some flagged items were false alarms. That's a trade-off we made in favor of review rather than overlooking a possible signal. We also measured forwarding separately: reps themselves forwarded 11 of 17 possible adverse events within one business day, and through the assistant's flag all 17 reached drug safety on time. Detection alone doesn't guarantee timely reporting by the rep, which is why the flag matters.

If processing fails, we mark it incomplete and route it to review and the simulated safety queue. Safety flags, uncertain records, access changes, conflicting tags and rep-flagged items get human review, along with a random 10% audit. Other eligible records can be automatically accepted after rep confirmation. That limits review workload while keeping safety and rep privacy separate from commercial decisions.

> **If asked:** 16/16 is not proof of perfect recall; positives were deliberately enriched. The mentor estimates roughly 1% of real notes have safety signals (A35); real-world precision and review burden may differ. One business day is project company-policy assumption A4 (mentor: companies often use 1–3 business days), not a universal regulator deadline. No real reports were sent. Managers see territory totals, not individual notes or rankings. Sources: docs/NUMBERS.md; ASSUMPTIONS.md A4/A26/A35/A36; PFNA_final_report.pdf; src/pfna/crm.py.

### Slide 14: Recommendation: test PFNA in the field (1:35 · ends 19:45)

Our recommendation is not to roll this out immediately. We would run a controlled pilot for two quarters, comparing territories using PFNA with matched territories that continue their existing workflow. We would track how long it takes from the first mention of an access issue to therapy start, changes in new-patient prescriptions in both groups, whether safety reports are forwarded within the company target, and rep adoption and time saved. Looking at the change in both groups helps us separate the possible effect of PFNA from wider changes in the brand's performance.

Before expanding, we would agree on the safety and evaluation gates and involve compliance, drug safety and medical from day one. The project gate allows no decline in tested safety recall and at most a five-percentage-point decline in overall case pass rate. We would also want no missed safety signals in the pilot audit. The limits are important: our data is fictional, it covers one brand, we only tested 105 held-out cases, and the financial model uses list-price assumptions. We've shown that the assistant can organize information and identify issues in a controlled setting. The next question is whether it helps more patients actually start treatment sooner. That's what the pilot should establish. Thank you.

> **If asked — market positioning:** Veeva and IQVIA already provide field AI, and Aktana provides next-best-action tools. PFNA is designed to complement existing targeting and CRM systems by tracking open items across visits with checkable evidence; we do not claim competitors lack these features. Source: project FINAL_OUTLINE.md; PFNA_final_report.pdf; S047–S051/S087.

> **If asked — readiness:** the demo uses SQLite, synthetic notes and simulated workflows. A real pilot would require approved CRM integration, access controls and safety routing. No production readiness or causal prescription impact is demonstrated. Gate thresholds: config/eval_gate.yaml; pilot: docs/presentation/FINAL_OUTLINE.md; PFNA_final_report.pdf.

### The close (Kira, last lines of slide 14)

If you want a stronger last line than "Thank you", use this one, which ties back to the demo:
*"One conversation. By the time our rep reached the car, drug safety had the report, the access team
had the appeal, leadership had it on the map, and brand had it in the quarter's story. Every quote
checkable, every side effect routed. A two-quarter pilot tells us how many more patients it gets to
therapy. Thank you."*

---

## What was cut from the demo to fit 20 minutes

Say these only if you are ahead of time. All are in `DEMO_SCRIPT_WORD_FOR_WORD.md`.

- The demo's own opening (Deloitte 70%, IQVIA 109 adverse events): slides 2–3 cover the problem.
- Act 1: "Eighteen doctors in Westchester", the Dr. Castellano and Dr. Osei details, the Full note click
  on Dr. Stone.
- Act 2: "About 65% of oncologists limit rep access"; the prescriptions panel; "100 of 105 test cases"
  (slide 12 covers it); the compliance line; thumbs up.
- Act 3: the "six of seventeen" safety-net line (slide 13 covers it); the dollars explanation on the
  Overview (slide 8 already did it); goal attainment (97%, Brooklyn 78%); assistant adoption.

## If the numbers on screen differ from the slides

The slides are the frozen pilot data. The Hub is live, so after Candis confirms the call it shows one
more open access issue (31, about $1.54M–$2.17M at risk) and one more possible side effect (18; reps'
own record 12 of 18, all 18 reached drug safety on time). If asked: "That's the call we just logged:
a note written a minute ago is already in leadership's and drug safety's numbers."

If the AI call fails: show the Incomplete state and the safety queue, then Log a call → Saved calls for
a saved result. Don't troubleshoot on stage.

## Sources and Q&A

Every fact's source and the "Ready if asked" answers are at the bottom of
`DEMO_SCRIPT_WORD_FOR_WORD.md` and in `DASHBOARD_TALK_TRACK.md`. Dollar, accuracy and safety numbers
match `docs/NUMBERS.md` (Dec 13).
