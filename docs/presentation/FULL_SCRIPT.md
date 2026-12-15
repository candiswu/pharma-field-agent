# Full presentation script: slides + live demo (Mon Dec 14, J&J Tue Dec 15)

One script for the whole 20-minute talk, in the order it happens: slides 1–9, the live demo, then
slides 11–14. Read the plain text out loud. **[Bold brackets]** are clicks, not words. The slide parts
are the speaker notes from the Google Slides deck "PFNA Final Presentation (v3)". The demo part is
`DEMO_SCRIPT_WORD_FOR_WORD.md`, cut to fit (cut lines listed at the end). Clicks, logins and the reset
are in `DEMO_SCRIPT.md`. If you change a fact here, change it in the deck notes too.

## Timeline (19:45, leaves 15 s spare)

| Part | What | Time | Ends at | Speaker |
|---|---|---|---|---|
| 1 | Slides 1–9: problem, Kisqali, use cases, dollars, architecture | 6:45 | 6:45 | *(team to fill in)* |
| 2 | Slide 10: what vendors do, what we add, hand-off to the demo | 0:35 | 7:20 | *(team to fill in)* |
| 2 | Demo Acts 1–3: the rep's Monday, one call, drug safety | 4:15 | 11:35 | Candis |
| 2 | Field and brand insights: Overview, Field leadership, Brand insights, with where to point | 4:50 | 16:25 | Kira |
| 3 | Slides 11–14: cost, accuracy, safety, recommendation | 3:20 | 19:45 | *(team to fill in)*; the close is Kira's |

**Changed Dec 13 (proposed, check with Candis):** Kira now presents Overview and Field leadership as
well as Brand insights, and the slides after the demo are shorter (5:30 → 3:20). Every slide now says
the problem, the business impact and the math in plain words as you go; the sections after the talk
are backup for Q&A only. How the agents were
improved (v13 → v15, the corrected answer keys, the fatigue miss) moved into "If asked" on slides 12
and 13.

Before class: reset the demo database and open both apps (`DEMO_SCRIPT.md`, "Before you present"),
so the Hub starts at the slide numbers. Have three browser tabs ready: `rep1` (Rep Assistant),
`safety_demo` and `leader_demo` (Field Insights Hub).

---

## Part 1: slides 1–9 (6:45)

### Slide 1: Title (0:25 · ends 0:25)

Hi everyone. We're Mualla, Kira, Candis and Umnia, and this is the Pharma Field Note Assistant, PFNA. In one sentence: after every doctor visit, a pharma sales rep writes a short note, and hidden in those notes are patients stuck on insurance, possible side effects and doctors' questions. PFNA makes sure each one reaches the team that owns it, and turns all the notes together into decisions for sales leadership and the brand team.

*Transition:* Let's start with what happens after a field visit.

### Slide 2: Challenges in pharmaceutical field operations (0:45 · ends 1:10)

A sales rep visits a doctor, talks only about approved product information, and then writes a note in the company's CRM. That note might mention a request for trial data, a patient waiting on insurance approval, or a possible side effect, all in the same free-text paragraph. When IQVIA scanned 23,000 rep call notes, it found 109 possible adverse events sitting in them. Today the rep has to remember what was promised, work out who should handle each request, and track what changed by the next visit. Notes are short, because reps know they're company records, so we didn't want a solution that depends on reps writing more. We wanted the notes they already write to do more.

> **If asked:** The project addresses follow-up after a rep knows which doctor to visit; it is not a targeting or HCP-ranking model. Source: docs/BUSINESS_CASE.md; final report.

### Slide 3: Why this matters in pharma (0:30 · ends 1:40)

Each of those things has a different owner and a different cost. A patient stuck on insurance may never start treatment: that's the access team's job. A possible side effect has to reach drug safety fast, by law and by company policy. A clinical question must go to medical affairs, because reps aren't allowed to answer it. So the core job is routing: the right item to the right team, kept separate.

*Transition:* That distinction also determines what each stakeholder should see.

### Slide 4: Business impact across stakeholders (0:45 · ends 2:25)

We started from four groups, and for each one asked: what decision changes, and which number they already track moves? The rep: what to fix at the next visit, measured as open follow-ups closed. Field leadership: where to send the access team, measured as time to resolve an access issue and new patients against goal. Drug safety: is every possible side effect reported within one business day. The brand team: what education to build, where to fix access and which doctors to focus on, measured as share of new patients. And managers never see a rep's individual notes: reps are paid on these goals, so trust matters.

> **If asked:** Separate rep and back-office apps were introduced after feedback about incentive pay and rep trust. Source: docs/presentation/FINAL_OUTLINE.md; docs/deliverables/PFNA_final_report.pdf.

### Slide 5: Kisqali: launch and competitive landscape (0:50 · ends 3:15)

We chose Kisqali, a Novartis breast cancer pill. Since 2024 it's approved for early breast cancer: patients take it for up to three years after surgery, with hormone therapy, to lower the chance the cancer comes back. Doctors call this adjuvant treatment; the drug class is CDK4/6 inhibitors. Three things make it a hard product in the field. It's a long, expensive course, so insurance approval matters. It needs heart and liver monitoring, so doctors need education. And there's a competitor already used in this setting, Lilly's Verzenio. The brand is real; every doctor, note and prescription in our project is fictional, set in the first half of 2026.

> **If asked:** The brand and indication are real; all doctor, call-note and prescription data in the prototype are fictional. We do not make comparative efficacy or treatment recommendations. Project sources S001, S092; docs/BUSINESS_CASE.md.

### Slide 6: Supporting Kisqali’s early breast cancer uptake (0:45 · ends 4:00)

Kisqali was approved for early breast cancer in September 2024, so by 2026 the job is winning uptake, and in our data it isn't won yet: Kisqali's share of new patients slipped to 54% while the market grew 21%. PFNA helps in three ways. Access: a stalled prior authorization, the insurer's pre-approval, gets to the reimbursement team instead of sitting in a note. Field execution: the rep walks into the next visit knowing what was promised, and clinical questions go to medical affairs. Brand feedback: education needs, access barriers and competitor mentions are counted across every note, not picked from a few anecdotes. The goal is getting the right team the information sooner, not pushing reps to sell harder, and we haven't shown a prescribing lift.

*Transition:* Here are a few examples of the requests we handle.

### Slide 7: Use cases: before and after a field visit (0:30 · ends 4:30)

Here's what that looks like. Before a visit, the assistant prepares the rep from past notes. After a visit, it routes each item: a pending prior authorization to the reimbursement team, a patient's rash to drug safety, as a possible signal, not a diagnosis, a request for trial data to medical affairs, and competitor comments into the brand team's totals. It suggests; people decide and send.

> **If asked:** The system only points to approved medical/legal/regulatory materials by name; it does not generate new promotional claims.

### Slide 8: Quantifying the financial opportunity (1:15 · ends 5:45)

Why does a stuck insurance approval matter so much? Start with one patient. Kisqali's list price is $15,280 for each four-week cycle. In the main trial, most patients finished the full course and some stopped early, which works out to about 25 cycles on average. So one patient who starts is worth about $388,000 at list price. About 18% of new prescriptions for oral cancer drugs are never picked up, often because of cost or insurance. So each unresolved access issue puts 18% of $388,000, about $69,840, at risk. In our fictional district of nine reps, reps raised 38 access issues by the end of June. 21 are known to be still open and 9 have no update. 21 times $69,840 is $1.47 million; 30 times is $2.10 million. It's a range because we don't guess what happened to the 9. Even at a conservative $100,000 per patient, it's $0.38 to $0.54 million. This tells leadership where to send access help first. It is not revenue PFNA created.

> **If asked — calculation:** $15,280 list price per 28-day cycle × 25.4 expected cycles ≈ $388k. Expected cycles use 62.8% × 39 plus 19.7% × 4.5; other discontinuation reasons count as zero in this lower-bound model. $388k × 18% = $69,840; ×21 = $1,466,640; ×30 = $2,095,200; ×8 = $558,720. Conservative $100k × 18% × 8 = $144,000 modeled protected. The 18% is from all approved oral cancer prescriptions in 2014–15, not a measured Kisqali-specific rate. No rebates, net-price estimates or causal effects are modeled. Sources: docs/NUMBERS.md (Dec 13), DOLLAR_MODEL.md, ASSUMPTIONS.md A10/A19; S064–S066/S094.

*Transition:* Now we'll show what sits behind those decisions.

### Slide 9: How the agents work (1:00 · ends 6:45)

So this is how our agents work. There are two parts.

**[Clicks 1–4]** First, an agent that runs offline to build our fictional CRM, because real call notes
are confidential. A research subagent looks up the drug, and we turn that into fictional field
situations. Claude writes the call notes from those. A data-checker subagent checks they're realistic,
and then we and our mentor review them. That's our approved dataset: 292 notes, 74 doctors, 9 reps,
six months.

**[Clicks 5–7]** Second, the live agent in our app. Before a visit, Opus, our biggest model, reads the
doctor's history and writes a short brief. Only the rep sees it.

**[Clicks 8–13]** After a visit, three models run. Haiku, the small fast one, checks for safety, and
any flag goes straight to drug safety. Opus writes the rep's next steps. And Sonnet, the mid-sized one,
tags topics like access or education, which reach the Hub as totals only.

> **If asked — how we know it's right:** The brief only uses what was known on that date (no future
> leakage). Every quote must appear word for word in the note, or the result is marked incomplete,
> never "nothing to do". The safety check runs on its own, with keyword rules as well as Haiku. 7,810
> automatic data checks, zero errors. Claude writes the note text; our code sets every ID and date. The
> answers we test against never reach any agent.
>
> **If asked — deeper technical detail:** The recommendation agent has pre-call and post-call modes; the synthetic-data agent is separate. Python rejects fabricated evidence quotes and preserves who spoke. Records logged after the decision time are excluded. Human review is risk-based. The prototype uses Streamlit and SQLite, not a production CRM. The system does not train itself on rep notes. Sources: docs/ARCHITECTURE.md; src/pfna/live.py, crm.py; app/rep_assistant/views/brief.py; docs/NUMBERS.md.

## Part 2: slide 10 and the live demo (9:40)

### Slide 10: Introducing Pharma Field Note Assistant, demo (0:35 · ends 7:20)

Before the demo, one thing you should know: Veeva and IQVIA already sell AI that drafts call notes and flags side effects. That tells you the industry wants this. What they don't publish is how you know it's right, or how one note reaches every team that needs it. That's the part we built. Two apps: the Rep Assistant is private to the rep. The Field Insights Hub gives drug safety, leadership and the brand team what their roles need, and never a rep's notes. Let's follow one rep through a Monday.

**[Switch to the browser: Rep Assistant tab.]**

### Act 1: Monday morning (Candis · Rep Assistant · 1:00)

**[Sign in as rep1. The welcome window opens.]**

So this is the first time our rep signs in. Quick note: the doctors and notes are made up, because
real call notes are confidential, but the AI reading them is real. **[Next]**

There's only one thing the app won't let you skip. **[Point at the checkbox: Next stays grey until
it's ticked.]** The safety rule. If a doctor or a nurse mentions a possible side effect, you report it
within one business day. The assistant flags it too, but it's still the rep's job. **[Tick it → Next →
Start.]**

**[Today opens on Monday, June 29.]** It always opens on today. Our pilot data runs from January to
June, so we can replay any day of it. Let me take us back to a busier Monday, in April. **[Sidebar →
Demo date → ‹ ‹ → 13.]**

So: 8 a.m., our rep's in the car, and the assistant has already been through their notes.
**[Point at the Safety box, "Drug safety has it."]** Safety's always first. Last Wednesday a nurse told our rep a
patient's heart "feels like it's racing." The rep never reported it, but the assistant flagged it, and
drug safety had it the next morning.

**[Point at To do.]** Then the to-dos, and the order is simple. A patient waiting on insurance comes
first, because they can't start treatment yet. Then what the office asked for and what the rep
promised. Then answers the rep is waiting on from other teams, like Medical. Oldest first in each
group. And how much a doctor prescribes is never part of the order: patients and promises come first.

**[Scroll down to Dr. Stone's card; no need to say the name.]** Say the rep already took care of this
one. **[Tap Done.]** One tap: it moves to Closed and it's saved in the CRM, so nobody chases it again.
And it counts in the Hub's Assistant adoption numbers, as a total, never per rep.

*(Wrong card? Tap Done again: it moves back to the list.)*

**[Point at My territory in the top menu; no need to click.]** One more tab, My territory: a map of
the rep's own doctors, orange where something's still open so visits can be grouped by area, and
their new patients against their own goal, never anyone else's.

Okay, back to today: Monday, June 29, the last week of the quarter. **[Sidebar → Demo date → › › →
29.]** And our rep is about to walk into Dr. Feld's office.

### Act 2: one call (Candis · Rep Assistant · 2:10)

**[Visit prep → Dr. Marcus Feld.]**

Thirty seconds of prep in the parking lot. **[Point at the call plan line.]** This is the company's
call plan, not an AI ranking. Back in February, Dr. Feld asked how often ECGs are needed early in
treatment. That went to Medical, and nothing in the record shows the answer arrived. So: ask him if he
got it.

The visit's over, and this is the part reps hate: writing it up. So we made it twenty seconds of
talking. **[Log a call → CHECK the Doctor box says Dr. Marcus Feld (it defaults to Dr. Kowalski) → The
doctor → In person → tap the green microphone.]**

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
**[Tap thumbs up on that card.]** And if a suggestion helps, the rep says so with one tap. It's
private: leaders only ever see totals across all reps. That's how we'll know whether reps actually
find it useful.
**[What was said.]** And it keeps the speakers straight: the denial came from the coordinator, not
the doctor. February's open question is now closed.

**[Send to drug safety.]** The safety form is filled in from the note, and the patient stays blank.
Never a name. **[Send.]** **[Confirm and submit.]** The rep confirms it and owns it.

### Act 3: the same minute, behind the rep (Candis · Safety queue · 1:05 · ends 11:35)

**[Switch to the safety_demo tab → Safety queue.]** Same system, different login. Drug safety sees
safety and nothing else. Our report is already here, with a clock on it. **[Point at Day 0 and Day
15.]** Day 0 is today, because a rep hearing it counts as the company knowing. It's already a valid
report: a patient, a reporter, the drug and the event are all there. What's still missing is
follow-up, like the patient's age, so drug safety asks. **[Asked the rep for details.]**

**[Switch to the rep tab → Today.]** The rep sees the question right away. **[Send more details →
Patient: woman, 50s → Send.]** **[Back to the safety tab → Taken in.]** Taken in means drug safety
has opened a case. Whether it's serious, and whether it goes to the FDA, is decided in their own
system: we're the front door, not the safety database. No email, no phone tag, and every step has a
time stamp.

So a side effect that would have been missed or reported late in a sales conversation becomes an
on-time report, and drug safety stays in charge of every decision. That's the rep and drug safety.
Kira, what does this give the people who run the business?

> **If asked about the safety side** (what Taken in means, why details are still missing, what's
> useful in the real world): see "Backup for Q&A: the safety side in plain words" below.

## Field and brand insights (Kira · 4:50 · ends 16:25)

How to read this section: **[POINT: …]** tells you exactly where on the screen to point, *what it shows*
says which data the number comes from, and the plain text is what you say. Numbers in the text are the
ones on screen after Candis's call; if her call didn't go through, read the screen instead (fallbacks in
brackets).

### Overview: what a sales VP reads first (0:35)

**[CLICK: switch to the leader_demo tab. Left menu → Overview.]**

**[POINT: the row of four numbers at the top.]** This is the back office, and these are the four
numbers a sales VP reads first. *What it shows: the notes and prescription data up to June 30; the small
line under each number is its value at each month end, and the arrow compares with March 31.*

**[POINT: "What to act on", the first row.]** Underneath is what to act on this week. Top row:
Westchester, eleven open access issues, up to about $768,000 at risk. Eleven times $69,840, the
number from our dollar slide: 18% of a $388,000 patient. This
morning it said ten. That's Candis's call, on a VP's screen within minutes, weeks before it would show
up in prescription data. *[If it still says 10 and $698,400, the call wasn't confirmed: say "ten" and
skip "this morning".]*

### Field leadership: the district manager's Monday (1:35)

**[CLICK: left menu → Field leadership.]** This is the district sales manager's page: are we on goal,
and where are patients stuck?

**[POINT: the left chart, "District NBRx vs goal by month".]** Are we on goal? *What it shows: each
green bar is the number of new Kisqali patients in the whole district in one month, from the
prescription data; the dotted line is the monthly goal.* February dipped to 88 against a goal of 107;
April and May are back at goal. June isn't there yet, because prescription data arrives a few weeks
late, like the real thing. Add up January to May: 539 new patients against a goal of 556. 539 divided
by 556 is 97%. **[POINT: the 97% in the Scorecard above.]** That's this number.

**[POINT: the right chart, "NBRx goal attainment by territory, YTD".]** *What it shows: the same
calculation, new patients divided by goal, for each of the nine territories, year to date. The dotted
line is 100% of goal; green bars are at or above it, red bars below.* South Suffolk is highest, at 127%.
Brooklyn is lowest, at 76%.

**[POINT: the Territory scorecard table, column "Gap to goal QTD".]** This column is this quarter only,
in new patients: Manhattan is 10 above goal, Brooklyn 8 below. **[POINT: "Reach" and "Calls vs
plan".]** These two the manager can change this week; they move before prescriptions do. Territories
are listed, never ranked.

**[SCROLL to "Access: where are patient starts at risk?" POINT: the four numbers.]** Where are patients
stuck? 38 access issues raised: 21 known open, 9 with no update, 8 resolved, and $69,840 at risk on each.

**[POINT: the map. HOVER: the blue dot.]** *What it shows: one dot per town with open access issues;
the bigger the dot, the more issues.* The orange dots are the last six months. This blue one is new:
Mount Vernon, Dr. Feld's coordinator, a few minutes ago. That's where the access team goes this week.

**[POINT: the "Access by territory" table, the Westchester row.]** Westchester: 14 issues raised, 11
open or unknown, 11 times $69,840 is up to $768,240 at risk. *[Before the call: 10 and $698,400.]* And
notice what's missing from this table: prescription numbers. Offering help based on how much a doctor
prescribes is what regulators call an inducement.

### Brand insights: the brand team's quarter (2:35)

**[CLICK: left menu → Brand insights.]** Now I'm the brand team, with four questions: are we winning
new patients, what education do we build, where do we fix access, and which doctors? The page answers
them top to bottom.

**[POINT: the left tile, "NBRx (new patients / month)", 116.]** *What it shows: the prescription data.*
Kisqali averaged 116 new patients a month in April and May, up 16% on January and February.
**[POINT: the right tile, "NBRx share", 54%.]** Share means Kisqali's new patients divided by all new
CDK4/6 patients. It's down two points, to 54%, because we grew 16% and the market grew 21%.
Prescription data tells us what happened. It can't tell us why.

**[POINT: the four tiles under "What the field is hearing".]** The notes can. *What it shows: every
note the topic agent read, 292 plus Candis's call, counted by what it raises.* **[POINT: "Access
barriers", 53 notes.]** In the first quarter, 37 of 171 notes raised an access problem, 22%. In the
second quarter, 16 of 121, 13%. That's the "down 8 points", and it's green because fewer is better.
**[POINT: "Education needs", 112 notes.]** Education stayed high: about four in ten notes in both
quarters.

**[POINT: the bar chart "Most common topics".]** *What it shows: each bar is the number of notes on one
topic, January to June.* The top two are education: patient materials, 39 notes, and the monitoring
schedule, 29, that's the ECG and liver tests. Third is prior authorization, 21. So the first thing to
build, through medical-legal-regulatory review, is a monitoring-schedule guide.

**[POINT: "Access and education by payer region", the two numbers on the left.]** Where do we fix
access? Thirty-one insurance problems unresolved, up to about $2.2 million at risk. Same math as the
dollar slide. *[Before the call: 30 and $2.10 million.]* **[POINT: the bar chart on the right.]** *What
it shows: the district's three payer regions, three reps each. The orange bar is the share of that
region's notes raising an access problem; the green bar, education.* North: 23% of notes raise access,
against 16% and 15% in the other two. So access help starts in the North. Education is high everywhere,
36 to 41%. **[POINT: the grey line under the chart.]** Competitor mentions aren't drawn by region:
fewer than 5 notes from 3 reps about 3 doctors, so we hide them. Nothing on this page can point to one
rep or one doctor.

**[POINT: the "HCP segmentation" table.]** And which doctors? This is the segment card from class. Each
doctor gets two numbers from the prescription data. Potential: the doctors writing the top half of all
CDK4/6 prescriptions are high potential. And Kisqali's share of that doctor's new patients: 60% or more
is Kisqali-first. **[POINT: across the column headings.]** Each row: the segment's play, what moves a
doctor out of it, how many doctors, their share of all CDK4/6 prescriptions, Kisqali's share of their
new patients, and how often their notes ask for education. **[POINT: the Grow row.]** Grow: 22 doctors writing
36% of the market, but Kisqali gets only 41% of their new patients.

**[POINT: the arrow line under the table, "Grow doctors (22)".]** And here's what the notes add. In the
first quarter, 16 of the Grow doctors' 36 notes asked for education, 44%. In the second, 14 of 23, 61%.
Across all doctors it stayed flat. Small numbers, so it's directional, but it says where the education
goes first.

One honest note: our data is fictional, so these patterns were built into the scenarios. What we're
showing is what this page would tell a real brand team. So, three decisions for the brand team: build the monitoring guide, start access help in the North, and
point education at the Grow doctors. All from notes reps were already writing. Is it worth running?
**[CLICK: switch to the slides, slide 11.]**


---

## Part 3: back to the slides, 11–14 (3:20)

### Slide 11: What would it cost to run? (0:15 · ends 16:40)

Cost: 8 to 12 cents a visit in AI calls, so under $1,200 a month for 10,000 visits. The real costs are CRM integration, security and human review.

> **If asked:** $0.037 per brief (held-out run, API-equivalent; median 6.4 s); $0.04–0.08 measured per
> live note (docs/BUDGET.md). 100 reps × 5 visits × 20 days = 10,000 visits; × ($0.037 + $0.04–0.08) =
> $770–1,170 a month. Excludes hosting, integration, security, reviewer labor and support.

### Slide 12: Does the AI improve on keyword rules? (0:55 · ends 17:35)

Is it right? For the data scientists: we wrote the expected answers before running anything and froze them. We split by doctor, not by note, so no test doctor's history was seen during tuning: 25 doctors for development, 21 held out. A case passes only if every check passes: the right action, the right team, real quotes, the right speaker and the right safety call. On the held-out set, our official first run passed 100 of 105 cases, 95%, with a confidence interval of 89 to 98%. Keyword rules passed 61. The gap is biggest on open items, whether a problem is still open at the next visit: 21 of 21 against 11. And the topic tagger behind the brand page scored 94% precision and recall on a blind sample we labeled.

> **If asked — how we got there:** the first held-out run (v13) passed 100/105. Four failures were
> mistakes in our own answer key: corrected, logged in eval/answers/CHANGELOG.md, frozen again. The
> next prompt (v15) was tuned on development only and scored 102/105 on the corrected keys (the table
> on the slide); the three failures left are action choices, not missed safety signals. Dev 126/126.
> Held-out keyword safety rules were written after seeing the data (A24), which favours the rules.
> Speaker preserved 84/84; required evidence 105/105. Theme agent: 94% precision and recall on 28
> clear-cut notes labeled blind (draft labels). Small synthetic test, not proof of production
> performance.

### Slide 13: What happens when the AI misses something? (0:50 · ends 18:25)

And safety? On the held-out tests, the system caught all 16 safety cases. With only 8 distinct events behind them, the true catch rate could be as low as 63%, which is why there are two independent checks. It over-flags on purpose, 64% precision, because a false alarm costs a reviewer a minute and a missed side effect can't be undone. In the pilot, reps themselves sent 11 of 17 possible side effects on time. Through the assistant's flag, all 17 reached drug safety on time. And if processing fails, the note goes to drug safety marked incomplete, never as "no concern".

> **If asked — the miss we found:** in v13 the pre-call brief missed a vague "a lot of fatigue with
> CDK4/6 inhibitors"; the independent screen caught it, and v15 now catches it itself. That's why
> there are two separate safety checks. 16/16 is not proof of perfect recall: tests were enriched with
> safety cases (16 of 105, against about 1% of real notes, A35). Who checks a record: a person reviews
> it only when the AI run failed, the two safety checks disagree, the speaker is unclear or the rep
> flags it (A36, narrowed Dec 11); every safety flag goes to drug safety regardless. One business day
> is our company-policy assumption A4.

### Slide 14: Recommendation: test PFNA in the field (1:20 · ends 19:45)

We don't recommend rolling this out yet. We recommend a two-quarter pilot: PFNA territories against matched territories that keep today's workflow. The main measure is time from an access issue to the patient's first fill; new-patient prescriptions in both groups come second, along with safety reports on time and whether reps use it. Before expanding: no missed safety signal in the audit, no drop in tested accuracy, and sign-off from compliance, drug safety and medical. Our limits: fictional data, one brand, 105 test cases, list-price estimates, and the data is partly circular, since one model family wrote the notes and is graded on them. Only real notes remove that.

**(Kira, the close.)** One conversation. By the time our rep reached the car, drug safety had the
report, the access team had the appeal, leadership had it on the map, and brand had it in the
quarter's story. A two-quarter pilot tells us how many more patients it gets to therapy. Thank you.

> **If asked — market positioning:** Veeva and IQVIA already provide field AI, and Aktana provides
> next-best-action tools. PFNA complements existing targeting and CRM systems by tracking open items
> across visits with checkable evidence; we don't claim competitors lack these features (S047–S051,
> S087).

> **If asked — readiness:** the demo uses SQLite, synthetic notes and simulated workflows. A real
> pilot needs approved CRM integration, access controls and safety routing. No production readiness
> or causal prescription impact is demonstrated. Gates: config/eval_gate.yaml.

---

## Hard questions to expect, and how to answer (professor and mentor view)

Said as you'd say them. Sources: the final report (§4–6) and `docs/NUMBERS.md`.

1. **"Did the AI find these brand patterns, or did you put them in the data?"** Partly put in, on
   purpose: fictional data can only show the pipeline works, that it reads, counts and protects privacy
   correctly. North's access rate and the Grow trend were built into the scenarios. Whether real notes
   show them is what the pilot tests. The blind 40-note check (94%) shows the counting is accurate, not
   that the findings are real.
2. **"How much of the $2.1 million does PFNA actually recover?"** We don't know, and we don't claim it.
   It sizes the problem at list price. The patient hub and reimbursement team already fix many cases.
   The pilot measures our effect: time from access issue to first fill, against matched territories.
   Break-even: extra patient starts × net revenue per start × margin must exceed program cost.
3. **"105 cases written by your own team: is that a real test?"** It's a controlled test, not
   production accuracy. Answers were frozen before the first run, and that run is the official score,
   100/105 (interval 89–98%, wider because cases cluster by doctor). 16 of the 21 test doctors had been
   in earlier test runs, and safety cases were enriched. The pilot gates are there for exactly this.
4. **"At 64% precision, who reviews all the false alarms?"** At the real rate of about 1% of notes,
   expect roughly 10 real and 80–100 false flags per 1,000 notes. That's deliberate: a false alarm costs
   minutes, a missed side effect can't be undone. Drug safety must staff for it, and a real system needs
   formal validation under the company's safety procedures.
5. **"Why not just buy Veeva's agent?"** You might. Our contribution is the way of proving it works:
   answers written first, word-for-word quote checks, open items tracked across months, and one note
   routed to four teams with privacy rules. A company could require this testing from any vendor.
6. **"Will reps actually use it?"** Untested with real reps. The rep's side is built to save their
   time (twenty seconds of talking replaces a write-up and a safety form), and adoption is a pilot
   measure on Field leadership: calls logged, suggestions rated helpful and next steps done. The Done from
   Act 1 and the thumbs up from Act 2 show there, as totals across reps. If reps don't use it, nothing else works.
7. **"Isn't a territory table just a rep's scorecard?"** Each territory has one rep, so yes, as it is
   today in every pharma company: goal attainment by territory drives incentive pay. What's new, the
   notes, managers never see.
8. **"Real prescription data has no diagnosis."** Right: early and advanced breast cancer would mix.
   A real adjuvant team adds claims-based estimates. And real access outcomes live in the patient hub
   behind HIPAA, so the pilot would use hub-reported time to first fill, totaled by territory, never
   linked to a note.

---

## Backup for Q&A: how PFNA differs from what exists today (the short version is said on slide 10)

**Say it first, before someone else does:** the big vendors already sell parts of this, which proves the
need. Veeva's Vault CRM agents (from Dec 2025) turn dictation into a draft call report and flag
compliance issues in notes (S047–S049). IQVIA's Field Force Agent and Next Best Action do call prep and
suggestions (S050, S087). IQVIA Vigilance Detect flags adverse events in CRM notes, with people
checking (S068). Aktana, now part of PharmaForceIQ, does next-best-action suggestions (S051).

**What we add, which the vendor material we found doesn't show:**

| | What vendors show | What PFNA shows |
|---|---|---|
| Proof | Marketing claims | A test with answers written first, doctors held out, a keyword baseline, and our failures published (100/105 official) |
| Evidence | A summary of the call | Every quote checked word for word against the note, and who said it kept (coordinator ≠ doctor); failures become "incomplete", never "no action" |
| Follow-through | The last call | An open item followed across months until a record shows it closed (21/21 vs 11/21 for keyword rules) |
| Safety | AE detection (IQVIA) | Two independent checks, plus a round trip with the rep, Day 0 and Day 15 on the card, and the rep's own on-time record kept apart from the safety net |
| Who uses it | The rep | The same note feeds the rep, drug safety, field leadership and the brand team, each seeing only what their role allows |

**One line:** "Veeva and IQVIA proved the industry wants this. We built the part nobody shows: how you
know it's right, and how field conversations become brand decisions." (`docs/BUSINESS_CASE.md`)

**Be honest about:** we haven't seen inside the vendors' products, only their public material. We don't
claim they lack these features, only that they don't show them.

---

## Backup for Q&A: the safety side in plain words

**What "Taken in" means.** Drug safety has received the report and opened a case. It does not mean
Kisqali has a new safety problem: one report is one data point, and spotting a real new risk is a
separate, later analysis across many cases. Everything after Taken in happens in drug safety's own
validated case system, on purpose: PFNA is the front door, not the safety database. In a real company
that system:

1. logs the case and checks it's valid and not a duplicate;
2. decides whether it's serious (death, life-threatening, hospital stay, disability, or otherwise
   medically important);
3. checks whether the side effect is already on the label;
4. sends serious and unexpected cases to the FDA within 15 days (the Day 15 on the card; 21 CFR
   314.80, S013); everything else goes into the regular periodic safety reports;
5. adds the follow-up details to the same case as they arrive.

Tonight's case: a low white blood cell count is a known, labelled side effect of Kisqali (label, S011),
and holding a dose usually doesn't make it "serious", so it most likely goes into the periodic report,
not a 15-day alert. Drug safety decides that, not the app.

**Why the card still lists missing details.** A report is valid with four things: an identifiable
patient (no name needed), an identifiable reporter, the drug and the event (ICH E2D, S015). Dr. Feld's
has all four, so the grey "Missing" row is empty. "All missing details" is what the AI noticed the note
doesn't say: age, lab values, when it started, dose and start date, other medicines, the outcome. Those
are follow-up details. First reports from the field usually don't have them, and drug safety usually
gets them from the doctor's office. The list comes from the original note, so it doesn't shrink after
the rep sends more.

> Say: "Everything a valid report needs is already here. These are what drug safety follows up on,
> which is normal: first reports rarely have them."

**The real-world problem.**

- Doctors rarely say "adverse event." They say "her counts dropped, so I'm holding the dose." Reps are
  trained to spot this, but on a busy day it gets missed or reported late.
- The company's clock starts when the rep hears it (Day 0), so one forgotten note makes the whole
  company late.
- Today this is often caught after the fact: drug safety teams scan notes and calls with text-mining
  tools and check them against the cases already reported (S123). IQVIA sells such a tool for rep call
  notes and reports finding 109 side effects in about 23,000 notes (S068, a vendor claim). PFNA
  catches it while the note is being written.

**How to describe each safety feature: the problem it fixes, and for whom.**

| Feature | What to say |
|---|---|
| Two independent safety checks on every note | "It catches a side effect even when nobody says 'side effect', at the moment the note is written instead of in an audit weeks later." |
| The flag goes straight to drug safety | "A safety net: if the rep forgets, drug safety still gets it within the day. The rep still owns the report." |
| Day 0 and the deadline on every card | "Drug safety sees the real clock, from when the rep heard it, so they know what to handle first." |
| Report filled in from the rep's own words, never a patient name | "Reporting takes the rep seconds, not a separate form, so it actually gets done, and patient privacy is built in." |
| Asked the rep for details → Send more details | "Follow-up questions are a tracked conversation with timestamps, not email and phone tag, which is also the record an inspector asks for." |
| A failed check counts as incomplete, never as no concern | "When the AI fails, it fails safe: the note still goes to drug safety." |
| Safety kept apart from sales | "Drug safety never sees sales numbers, and a side effect is never treated as a sales to-do." |

**One sentence for the whole safety side:**

> "It turns side effects that would be missed or reported late in a sales conversation into on-time
> reports, with a timestamp on every step, while drug safety stays in charge of every decision."

**What to admit if asked (it makes the rest more believable).**

- It's not a safety database: it doesn't decide seriousness or cause. People in drug safety do.
- It over-flags on purpose, at 64% precision: about a third of flags turn out not to be side effects.
  A false alarm costs a reviewer a minute; a missed side effect can't be undone.
- Our numbers come from the fictional pilot data we built: reps sent 11 of 17 possible side effects
  on time, and with the flag all 17 reached drug safety on time. That shows how the system behaves,
  not proof from real reps.
- A real rollout needs formal validation under the company's safety procedures, and a test with real
  reps.

## Backup for Q&A: the math behind every number (the key steps are said on the slides and in the demo)

Every number is computed by the apps' own code (`app/command_center/cc_data.py`, `src/pfna/segments.py`)
and listed in `docs/NUMBERS.md`. All data is fictional. Dollars are estimates at list price.

### 1. Dollars (slide 8, Overview, Field leadership, Brand insights)

| Step | Formula | Our numbers |
|---|---|---|
| Price per 4-week cycle | Novartis list price (WAC) | $15,280 (S094) |
| Expected cycles per patient | 62.8% finish all 39 cycles + 19.7% stop early after about 4.5 | 0.628 × 39 + 0.197 × 4.5 = 24.5 + 0.9 = **25.4 cycles** (NATALEE, S064, S065) |
| Lifetime value (LTV) per patient | cycles × price | 25.4 × $15,280 ≈ **$388,000** (a lower bound: other early stops count as zero) |
| At risk per open access issue | 18% of new oral cancer prescriptions are never filled × LTV | 0.18 × $388,000 = **$69,840** (S066; applying it per issue is our assumption, A19) |
| Revenue at risk, low end | known-open issues × $69,840 | 21 × $69,840 = **$1,466,640 ≈ $1.47M** |
| Revenue at risk, high end | (known open + unknown) × $69,840 | 30 × $69,840 = **$2,095,200 ≈ $2.10M** |
| After the live call | one more known-open issue | 22 and 31 → **$1.54M–$2.17M** |
| Value at stake in resolved issues | resolved × $69,840 (not caused by us) | 8 × $69,840 = **$558,720** |
| Conservative case | $100,000 per patient × 18% = $18,000 per issue | 21–30 → **$0.38M–$0.54M**; 8 resolved → $144,000 |

*Why a range:* "known open" means handed to the access team or the office says it's still open (21).
"Unknown" means nothing logged since (9). We don't guess which way those went. 38 raised = 21 + 9 + 8.

### 2. Goals and prescriptions (Overview, Field leadership, Brand insights)

- **NBRx** = new-to-brand prescriptions: new patients starting Kisqali. **TRx** = all prescriptions.
- **Goal attainment** = actual new patients ÷ goal, summed over months whose data is published (Rx data
  arrives about 2 weeks late). District year to date: 539.4 ÷ 556 = **97%**. At Mar 31: 199.8 ÷ 214 =
  **93%**, so the arrow says +4 points. Goals are fictional.
- **Territory, year to date** (the red and green bar chart on Field leadership): same formula per
  territory, Jan–May. South Suffolk 127% highest, Brooklyn 76% lowest, Manhattan 97% (red, just below).
- **Territory, this quarter** (the "Gap to goal QTD" column, in new patients): Manhattan +10 (121%),
  Brooklyn −8 (78%). Don't mix the two: the chart is year to date, the column is this quarter.
- **NBRx growth**: average per month in Apr–May vs Jan–Feb. Kisqali 116 a month, **+16%**. All CDK4/6
  new patients **+21%**.
- **Share of new patients** = Kisqali new patients ÷ all CDK4/6 new patients: **54%** in Apr–May, 2 points
  lower than Jan–Feb. That's the 16% vs 21% gap: we grew slower than the market. Across Jan–May it's
  **55%** (different months, both correct).
- **Month picker**: every number is recomputed with only what was known at that month end. Mar → Jun:
  open or unknown access issues 23 → 30, revenue at risk $1.05M–$1.61M → $1.47M–$2.10M.

### 3. What the field is hearing (Brand insights)

- **Theme share** = notes with that theme ÷ all notes read that quarter. Q1 has 171 notes, Q2 has 121.
  Access barriers 37 of 171 = **22%** → 16 of 121 = **13%** (the tile's "−8 pts": 21.6 − 13.2,
  rounded). Education 67 of 171 = **39%** → 45 of 121 = **37%**. The arrow is the change in points.
- **Topics** = notes per topic, Jan–Jun: patient materials 39, monitoring schedule 29, prior
  authorization 21. Catch-all "other" topics and every safety mention are left out.
- **By payer region** = theme notes ÷ the region's notes. North access **23%** vs 15–16% elsewhere
  (North's lead is built into the fictional payer rules, so it's not a field discovery: say so if asked).

### 4. Privacy rule (why some numbers are hidden)

- A number shows only if it rests on **at least 5 notes from at least 3 reps about at least 3 doctors**
  (A14, our policy, modeled on small-cell rules like CMS's).
- If exactly one cell in a group would be hidden, a second is hidden too, so nobody can work it out by
  subtraction (A18). That's why North objections are blank even though they'd pass on their own.
- Territories are never shown on the brand page: each territory has one rep, so it would expose that rep.

### 5. Doctor segments (Brand insights)

- **Potential**: doctors are sorted by CDK4/6 volume. Those writing the top 50% of all volume are
  **high**, the next 30% **medium**, the last 20% **low** (like prescription deciles; cut points are ours,
  A38).
- **Adoption** = Kisqali's share of the doctor's new CDK4/6 patients: **60% or more = Kisqali-first**.
  Fewer than 5 new patients = too early to judge.
- **Segment**: high + Kisqali-first = **Defend**; high + not = **Grow**; medium + Kisqali-first =
  **Maintain**; medium + not = **Develop**; low = **Light touch**.
- **"Moves when"** is just the cut point: a Grow doctor who reaches 60% Kisqali becomes Defend at the
  next build (twice a year).
- **% of market** = the segment's CDK4/6 volume ÷ all volume. Grow **36%**.
- **Kisqali share** = the segment's Kisqali new patients ÷ its CDK4/6 new patients. Grow **41%**, Defend 74%.
- **% notes: education** = the segment's notes asking for education ÷ its notes, a rate so big segments
  don't win by size. Grow, Q1 → Q2: 16 of 36 = **44%** → 14 of 23 = **61%**. Small numbers, so directional.

### 6. Safety (slide 13, Safety queue, Field leadership)

- **Rep on time** = possible side effects the rep forwarded within one business day ÷ all possible side
  effects: 11 ÷ 17 = **65%**. After the live call: 12 ÷ 18.
- **Reached drug safety on time** counts the earlier of the rep's report and the assistant's flag: **17 of 17**.
- **Taken in by drug safety, 44** = 17 possible side effects + 27 unclear notes sent for review.
- **Recall** = safety cases caught ÷ all safety cases = 16 ÷ 16 = **100%** (held-out test; 8 distinct
  events, so the true value could be as low as 63%).
- **Precision** = real safety cases ÷ everything flagged = **64%**: about one flag in three is a false alarm.

### 7. Accuracy (slide 12, report)

- **A case passes** only if every automatic check passes: right action, right team, quotes real,
  speaker kept, safety right. 100 ÷ 105 = **95.2%** (95% interval 89–98%). Keyword rules: 61 ÷ 105 = 58.1%.
- **Open items right before a visit**: 21 ÷ 21 vs 11 ÷ 21.
- **Theme agent** (if asked): precision = tags that were right ÷ tags given = 17 ÷ 18 = **94%**; recall =
  themes found ÷ themes really there = 17 ÷ 18 = **94%** (28 clear-cut notes labeled blind; labels are drafts).

### 8. Cost (slide 11)

- Per visit: one brief ($0.037) + one live note ($0.04–$0.08) = about $0.08–$0.12.
- 100 reps × 5 visits × 20 days = 10,000 visits × $0.077–$0.117 = **$770–$1,170 a month** in model calls only.

---

## What was cut from the demo to fit 20 minutes

Say these only if you are ahead of time. All are in `DEMO_SCRIPT_WORD_FOR_WORD.md`.

- The demo's own opening (Deloitte 70%, IQVIA 109 adverse events): slides 2–3 cover the problem.
- Act 1: "Eighteen doctors in Westchester", the Dr. Castellano and Dr. Osei details, the Full note click
  on Dr. Stone.
- Act 2: "About 65% of oncologists limit rep access"; the prescriptions panel; "100 of 105 test cases"
  (slide 12 covers it); the compliance line. (The thumbs up is back in Act 2 since Dec 14, Candis.)
- Act 3: the "six of seventeen" safety-net line (slide 13 covers it); the dollars explanation on the
  Overview (slide 8 already did it); assistant adoption on Field leadership.
- Slides 11–14 were shortened on Dec 13; the full earlier wording is in the deck's speaker notes.
- Slide 9's clicks were shortened, and Act 1's to-do details (Dr. Castellano's pharmacist, Dr. Osei's
  medical question) cut, to make room for the Field Insights Hub walkthrough.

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
