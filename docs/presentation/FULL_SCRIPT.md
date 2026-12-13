# Full presentation script: slides + live demo (Mon Dec 14, J&J Tue Dec 15)

One script for the whole 20-minute talk, in the order it happens: slides 1–9, the live demo, then
slides 11–14. Read the plain text out loud. **[Bold brackets]** are clicks, not words. The slide parts
are the speaker notes from the Google Slides deck "PFNA Final Presentation (v3)". The demo part is
`DEMO_SCRIPT_WORD_FOR_WORD.md`, cut to fit (cut lines listed at the end). Clicks, logins and the reset
are in `DEMO_SCRIPT.md`. If you change a fact here, change it in the deck notes too.

## Timeline (19:45, leaves 15 s spare)

| Part | What | Time | Ends at | Speaker |
|---|---|---|---|---|
| 1 | Slides 1–9: problem, Kisqali, use cases, dollars, architecture | 7:10 | 7:10 | *(team to fill in)* |
| 2 | Slide 10: what vendors do, what we add, hand-off to the demo | 0:35 | 7:45 | *(team to fill in)* |
| 2 | Demo Acts 1–3: the rep's Monday, one call, drug safety | 4:35 | 12:20 | Candis |
| 2 | Field and brand insights: Overview, Field leadership, Brand insights | 3:50 | 16:10 | Kira |
| 3 | Slides 11–14: cost, accuracy, safety, recommendation | 3:35 | 19:45 | *(team to fill in)*; the close is Kira's |

**Changed Dec 13 (proposed, check with Candis):** Kira now presents Overview and Field leadership as
well as Brand insights, and the slides after the demo are shorter (5:30 → 3:35). Every slide now says
the problem, the business impact and the math in plain words as you go; the sections after the talk
are backup for Q&A only. How the agents were
improved (v13 → v15, the corrected answer keys, the fatigue miss) moved into "If asked" on slides 12
and 13.

Before class: reset the demo database and open both apps (`DEMO_SCRIPT.md`, "Before you present"),
so the Hub starts at the slide numbers. Have three browser tabs ready: `rep1` (Rep Assistant),
`safety_demo` and `leader_demo` (Field Insights Hub).

---

## Part 1: slides 1–9 (7:10)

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

### Slide 9: How the agents work (1:25 · ends 7:10)

**[Click 1]** Real call notes are confidential, so we built fictional ones, starting from researched field scenarios.

**[Click 2]** Claude writes the note text; our code sets every ID and date, so the timeline is exact.

**[Click 3]** 7,810 automatic checks, plus an AI reviewer and our own review: zero errors.

**[Click 4]** The result: 292 notes about 74 doctors from 9 reps over six months. Built once, offline.

**[Click 5]** Before a visit, the large model, Opus, reads the doctor's history, but only what was known on that date. For the data scientists: a hard time cutoff, so nothing from the future leaks in.

**[Click 6]** The brief is saved, and its quotes are checked again when the rep opens it.

**[Click 7]** The rep sees a private recap and the open items.

**[Click 8]** After a visit, three AI calls run in order. First, a small, fast model, Haiku, plus keyword rules screens for safety on its own.

**[Click 9]** Second, Opus writes next steps and its own safety result. Every quote must appear word for word in the note; if not, it's marked incomplete, never "nothing to do".

**[Click 10]** Third, Sonnet tags topics for the teams behind the rep.

**[Click 11]** Any safety flag goes to drug safety straight away, before the rep even confirms.

**[Click 12]** The rep confirms the record and gets a private follow-up plan.

**[Click 13]** Then the tags reach the Field Insights Hub, as totals only. The answers we test against never reach any agent.

> **If asked — deeper technical detail:** The recommendation agent has pre-call and post-call modes; the synthetic-data agent is separate. Python rejects fabricated evidence quotes and preserves who spoke. Records logged after the decision time are excluded. Human review is risk-based. The prototype uses Streamlit and SQLite, not a production CRM. The system does not train itself on rep notes. Sources: docs/ARCHITECTURE.md; src/pfna/live.py, crm.py; app/rep_assistant/views/brief.py; docs/NUMBERS.md.

## Part 2: slide 10 and the live demo (9:00)

### Slide 10: Introducing Pharma Field Note Assistant, demo (0:35 · ends 7:45)

Before the demo, one thing you should know: Veeva and IQVIA already sell AI that drafts call notes and flags side effects. That tells you the industry wants this. What they don't publish is how you know it's right, or how one note reaches every team that needs it. That's the part we built. Two apps: the Rep Assistant is private to the rep. The Field Insights Hub gives drug safety, leadership and the brand team what their roles need, and never a rep's notes. Let's follow one rep through a Monday.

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

### Act 3: the same minute, behind the rep (Candis · Safety queue · 1:05 · ends 12:20)

**[Switch to the safety_demo tab → Safety queue.]** Same system, different login. Drug safety sees
safety and nothing else. Our report is already here, with a clock on it. **[Point at Day 0 and Day
15.]** Day 0 is today, because a rep hearing it counts as the company knowing. The card shows what's
missing, a patient detail like age, so drug safety asks. **[Asked the rep for details.]**

**[Switch to the rep tab → Today.]** The rep sees the question right away. **[Send more details →
Patient: woman, 50s → Send.]** **[Back to the safety tab → Taken in.]** No email, no phone tag, and
every step has a time stamp.

That's the rep and drug safety. Kira, what does this give the people who run the business?

## Field and brand insights (Kira · 3:50 · ends 16:10)

### Overview (0:25)

**[Switch to the leader_demo tab → Overview → What to act on.]** Leaders see counts, never a rep's
note. Look at the top: Westchester has eleven open access issues. This morning
it had ten. That's Candis's call, on a VP's screen the same day, weeks before it would show up in
prescription data.

### Field leadership: the district manager's Monday (1:00)

**[Field leadership.]** Two questions a district manager asks every week: are we on goal, and where are
patients stuck?

**[Month picker → Mar.]** The whole page rewinds to any month end. At the end of March, 23 insurance
problems were unresolved. **[Month picker → Jun.]** By June, 30, and 31 with today's call. That's why
revenue at risk went up: about $70,000 for each one.

**[Goal attainment.]** On goal? So far this year the district has 539 new patients against a goal of
556: 97%. This quarter
Manhattan, Central Nassau, Hudson Valley and South Suffolk are over goal. Brooklyn is lowest, at 78%.
Territories are listed, never ranked: reps are paid on these goals, so a league table would kill trust.

**[Open access issues → hover the blue dot.]** Where are patients stuck? Here's Mount Vernon, a new
blue dot: Dr. Feld's coordinator, a few minutes ago. That's where the access team goes this week. You
won't see prescription numbers next to access issues: offering help based on how much a doctor
prescribes is what regulators call an inducement.

### Brand insights: the brand team's quarter (2:25)

**[Brand insights.]** Now I'm the brand team. Every quarter we ask four things: are we winning new
patients, what education do we build, where do we fix access, and which doctors do we focus on?

**[Top line and tiles.]** Are we winning? Kisqali's new patients grew 16%, but the CDK4/6 market grew
21%, so our share of new patients slipped two points, to 54%. We're growing, just slower than the
market. Prescription data tells us that. It can't tell us why.

**[What the field is hearing.]** The notes can. The assistant read all 292 pilot notes, plus Candis's
call. Of all notes in the first quarter, 22% raised an access problem;
in the second quarter, 13%. Education requests stayed high, about four in ten notes. **[Most common topics.]** And they're specific: patient
materials, then the monitoring schedule, the ECG and liver tests, then prior authorizations. So the
first thing to build, through medical-legal-regulatory review, is a monitoring-schedule guide.

**[Access and education by payer region.]** Where do we fix access? Thirty-one insurance problems have
no fix logged, counting Candis's call, up to about 2.2 million dollars at risk. **[Read the tile first:
31 and $1.54M–$2.17M after the confirmed call; 30 and $1.47M–$2.10M if it didn't go through.]** The
North region has the most access notes, 23% against 15 to 16% elsewhere, so that's where the access
team starts. Where a region has too few notes, like competitor mentions, we hide the number, so
nothing can be traced back to one rep or one doctor.

**[HCP segmentation.]** And which doctors? This is the segment card from class, built from two
numbers. Potential: how many CDK4/6 prescriptions a doctor writes; the doctors writing the top half of
all of them are high potential. And adoption: Kisqali's share of that doctor's new patients, where 60%
or more is Kisqali-first. Each segment has its own play, and the "Moves
when" column says what moves a doctor to a different segment. The 9 Defend doctors already give
Kisqali 74% of their new patients: protect that. The 45 light-touch doctors are 20% of the market:
materials, not visits. **[Point at the Grow line.]** And the 22 Grow doctors write 36% of the market,
but Kisqali gets only 41% of their new patients. Here's what the notes add: across all doctors,
education requests stayed flat, but in Grow they went from 44% to 61% of notes this quarter. So the
education we build goes to the Grow doctors first.

Three decisions for the brand team: build the monitoring guide, start access help in the North, and
point education at the Grow doctors. All from notes reps were already writing. Is it worth running?
**[Switch to the slides: slide 11.]**

---

## Part 3: back to the slides, 11–14 (3:35)

### Slide 11: What would it cost to run? (0:30 · ends 16:40)

What would it cost? About four cents for a visit brief and four to eight cents to process a note, so 8 to 12 cents a visit. A hundred reps making five visits a day is 10,000 visits a month: under $1,200 in AI costs. The real costs are CRM integration, security and human review, not the model.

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
- **Territory this quarter (Apr–May)**: same formula per territory: Manhattan 121%, Brooklyn 78%.
- **NBRx growth**: average per month in Apr–May vs Jan–Feb. Kisqali 116 a month, **+16%**. All CDK4/6
  new patients **+21%**.
- **Share of new patients** = Kisqali new patients ÷ all CDK4/6 new patients: **54%** in Apr–May, 2 points
  lower than Jan–Feb. That's the 16% vs 21% gap: we grew slower than the market. Across Jan–May it's
  **55%** (different months, both correct).
- **Month picker**: every number is recomputed with only what was known at that month end. Mar → Jun:
  open or unknown access issues 23 → 30, revenue at risk $1.05M–$1.61M → $1.47M–$2.10M.

### 3. What the field is hearing (Brand insights)

- **Theme share** = notes with that theme ÷ all notes read that quarter. Q1 has 171 notes, Q2 has 121.
  Access barriers **22% → 13%**, education **39% → 37%**. The arrow is the change in points.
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
  (slide 12 covers it); the compliance line; thumbs up.
- Act 3: the "six of seventeen" safety-net line (slide 13 covers it); the dollars explanation on the
  Overview (slide 8 already did it); assistant adoption on Field leadership.
- Slides 11–14 were shortened on Dec 13; the full earlier wording is in the deck's speaker notes.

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
