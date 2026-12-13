# Word-for-word demo script, for practice (Mon Dec 14)

Read the plain text out loud as written. **[Bold brackets]** are clicks, not words. Change any line to
how you'd naturally say it: this is a starting point. On the day, use the notes version
(`DEMO_SCRIPT.md`), which has the same scenes in the same order plus where every number
comes from. If you change a fact or a click here, change it there too.

**Speakers:** Candis until the handoff, then Kira.

**Length (re-timed Dec 11 to fit the 20:00 talk, `docs/presentation/FINAL_OUTLINE.md`).** The
opening is about 230 words, 1½ minutes, on the problem slide (outline §1). The demo slot is 7:30:
Acts 1–3 about 6½ minutes with clicks, Kira's quarter 1 minute. To fit, the *(optional)* lines and
scenes are **off by default**, and the demo ends on a hand-off to the slides: the close is said once,
at the end of the talk (outline §8). Practise it once with a timer; if it still runs long, cut the
"why" lines you'd least miss.

Every outside fact has its source at the bottom, so you can answer "where's that from?"

---

## Opening: why we built this (Candis · 1:20, on the problem slide)

Before I show you the apps, here's the problem they solve.

Reps are supposed to write a note after every doctor visit, and most of them don't want to. In a
Deloitte survey, nearly 70% of reps said post-meeting reports add little or no value to their work.
They also know compliance reads those notes. When we first pitched this idea, our professor told us
reps are reluctant to write anything, because they know it's monitored. So the notes that do get
written are short and thin.

That matters, because the call note is often the only place the company hears what happened in the
doctor's office. A nurse mentions a side effect in passing. A patient is stuck on insurance. A
doctor asks a question and nobody follows up. When IQVIA scanned 23,000 rep call notes, they found
109 adverse events sitting in them.

So we flipped the question. What would make a rep actually want to log the call? Our answer: the
note should do the rep's follow-up work for them. Then AI agents read every note and send each piece
to the team that acts on it. That's why there are two apps. The Rep Assistant belongs to the rep.
The Field Insights Hub is for the teams behind them, and it shows trends, never anyone's notes.

Let's follow one rep through a Monday.

## Act 1: Monday morning (Candis · Rep Assistant · Apr 13)

### Sign in (0:35)

**[Sign in as rep1. The tour opens.]**

One thing up front: the doctors and notes you'll see are fictional, because real call notes are
confidential. The AI running on them is real.

This is our rep. Eighteen doctors in Westchester. There's nothing to set up, because the doctors
come from the company's call plan. **[Next]** Reps can talk or type. And there's one thing the app
won't let you skip. **[Point at the checkbox.]** If a doctor or a nurse mentions a possible side
effect, you report it within one business day. The assistant flags it too, but the rep owns it.
**[Tick it. Next. Finish.]**

**[Sidebar → Demo date → Apr 13, 2026.]** Let's start on a busy Monday in April.

### Today (1:15)

It's 8 a.m., and our rep is in the car before the first visit. Normally they'd be scrolling back
through weeks of notes, trying to remember what they promised and to whom. Instead, the assistant
has already read every note and pulled out five things.

**[Point at the Safety box.]** Safety always comes first. Last Wednesday, a nurse told our rep that a
patient's heart "feels like it's racing." The rep wrote it down but never sent a report. The
assistant flagged it the moment the note was saved, and drug safety took it in the next morning. So
instead of an alarm, the rep gets a coaching line.

**[Point at To do.]** Then the to-dos. A patient waiting on insurance always goes first. Dr.
Castellano's pharmacist says a new patient's first fill is on hold for a prior authorization. Then
the rep's promises to offices, oldest first. And last, Dr. Osei's medical question. Reps aren't
allowed to answer those, so it waits on Medical Information.

Nothing here is ranked by how much a doctor prescribes. And every item shows the exact words it came
from, who said them, and when. **[Full note on Dr. Stone's item.]** One click shows the whole note.
That's how a rep learns to trust it. **[Close it. Done on Dr. Stone's item.]** And once it's done,
it's off the list.

*(optional)* We show five things, not twenty, on purpose. Research on these tools says reps ignore
long lists of suggestions.

### Where that flag came from (0:20) *(optional, off by default)*

**[Log a call → Saved calls → Dr. Kowalski → the Apr 8 call → Show next steps.]**

So where did that safety flag come from? Every call keeps its record. Here's last Wednesday's note,
and what the assistant suggested that day. **[Point at the thumbs.]** The thumbs are how reps tell us
when it gets something wrong.

### My territory (0:15) *(optional, off by default)*

**[My territory.]**

And this is the rep's own scorecard. Their doctors on a map, so they can plan visits by town, and the
goal their bonus is set against. Only their own. Reps compete on incentive pay, so there's no league
table.

### The jump (0:10)

**[Sidebar → Demo date → Jun 29, 2026.]**

Now let's fast-forward to today. Monday, June 29, the last week of the quarter. Our rep is about to
walk into Dr. Feld's office.

## Act 2: one call (Candis · Rep Assistant · Jun 29)

### Visit prep (0:40)

**[Visit prep → Dr. Marcus Feld.]**

Oncologists are some of the hardest doctors for reps to see. About 65% of them limit rep access. So
when you do get five minutes, they have to count. This is thirty seconds of prep in the parking lot.

**[Point at the call plan line.]** This is the company's call plan for him, from sales operations,
not an AI ranking. Safety first. There's a report from January that drug safety already has, so it's
folded away, not a red alarm.
Then the talking points. Back in February, Dr. Feld asked how often ECGs are needed early in
treatment. The rep can't answer that, so it went to Medical, and nothing in the record shows the
answer ever arrived. That's a promise the company made to this doctor, and it's exactly the kind of
thing that gets lost. So, ask him if he got it.

*(optional)* **[Open Prescriptions, for your planning.]** His prescription data is here for planning
only. It runs about two weeks behind, like real data, and it never goes into the talking points.

### Log the call (1:50)

The visit's over. And this is the part reps hate: writing it up. So we made it twenty seconds of
talking.

**[Log a call → Dr. Marcus Feld → The doctor → In person → tap the green microphone.]**

*(Say the note at a normal pace.)*

> Saw Doctor Feld at Bayview today. He got the written answer from Medical about ECG timing. He
> said one of his patients on Kisqali had a low white blood cell count at her last blood test,
> so he's holding the dose. His coordinator said a prior authorization for a new patient was
> denied, and asked for help with the appeal. I said I'd connect her with our access contact.

**[Tap to stop. Check the words. Add record.]**

That note just went to Claude through the API, so this takes about half a minute. Three separate
checks are running. One is an independent safety check. One writes the rep's next steps, and every
quote it uses gets checked word for word against the note, so nothing made up gets through. The last
one tags topics for the teams behind the rep. On 105 test cases, with the answers written before we
ran it, it passed all automatic checks on 100. We'll come back to how we tested it later.

**[The results appear.]** *(In passing, at the gray compliance line:)* It also coaches the rep's
wording. This note is clean.

**[The red box.]** It caught the side effect. A low white blood cell count, with the dose on hold.
The rep never said "adverse event," and doctors almost never do. It also knows it was Dr. Feld who
said it.

**[Next steps.]** The appeal goes to the access and reimbursement team, because that's their job,
not the rep's. **[Thumbs up.]**

**[What was said.]** It keeps the speakers straight. The denial came from the coordinator, not the
doctor, and the rep's own promise is labelled as the rep's. And since Dr. Feld got his answer from Medical, February's open question is now closed.

**[Send to drug safety.]** Normally the rep would open a separate safety form and type all of this
again. Here it's filled in from the note, and the patient stays blank. Never a name. **[Send.]**
Report SR-0001, with a time stamp.

**[Confirm and submit.]** There's no reviewer in between. The rep confirms it and owns it, and if the
AI got something wrong, "Something's wrong" keeps it out of every report.

**[Today.]** So in the parking lot, twenty seconds of talking replaced a typed write-up and a
separate safety form, and the appeal is already marked for the access team.

## Act 3: the same minute, behind the rep (Candis · Field Insights Hub)

### Drug safety (1:00)

Now here's the part the rep never has to see. **[Switch to the safety_demo tab.]** Same system,
different login. Drug safety sees safety and nothing else: no dollars, no sales numbers.

**[Safety queue.]** Our report is already here. It's the only open card, and it has a clock on it.
**[Point at Day 0 and Day 15.]** Day 0 is today, because a rep hearing it counts as the company
knowing. If it turns out serious and unexpected, the FDA's 15-day deadline is right there. The card
also shows what's missing: a patient detail, like age or sex. Never a name. So drug safety asks. **[Asked the rep for details.]**

**[Switch to the rep tab → Today.]** The rep sees the question right away. **[Send more details →
Patient: woman, 50s → Send.]** An age range, never a name.

**[Back to the safety tab.]** The card shows the rep answered. **[Taken in.]** No email, no phone tag,
and every step has a time stamp.

**[Open Taken in by drug safety.]** And this is why the safety net matters. In our pilot data, reps
never forwarded six of the seventeen side-effect mentions. The assistant caught all six, and every
one reached drug safety on time. We still count the rep's own record honestly, twelve of eighteen,
but nothing gets lost.

### Overview (0:45)

**[Switch to the leader_demo tab. Overview.]**

Now the people who run the business. New patients against goal, revenue at risk, access issues
resolved, and whether safety reports are on time. Counts only. Leaders never see a case or a rep's
note.

**[Open How these numbers are calculated.]** So where do the dollars come from? A patient who starts
Kisqali after surgery is worth about $388,000 at list price over the course of treatment. About 18%
of new oral cancer prescriptions are never picked up, often because of cost and insurance. So every
open access issue puts about $70,000 at risk. **[Point at the range.]** It's a range because 21
issues are known to be open and the rest have no update, and we don't guess. It's a sized
opportunity for a pilot to test, not a forecast.

**[What to act on.]** Now look at the top. Westchester has eleven open access issues. This morning it
had ten. That's our call, on a VP's screen the same day, weeks before it would show up in prescription
data. **[Westchester → Open.]**

### Field leadership (1:00)

This is the district manager's Monday. *(optional)* **[Month picker: Mar, then back to Jun.]** Any
month-end, one click.

**[Goal attainment.]** First, are we on goal? The district is close, at 97%. This quarter Manhattan,
Central Nassau, Hudson Valley and South Suffolk are over goal. Brooklyn is lowest, at 78%.

**[Open access issues.]** Then the question that changes this week's plan: where are patients stuck
on insurance? **[Hover the blue dot.]** Here's Mount Vernon, a new blue dot. That's Dr. Feld's
coordinator, a few minutes ago, and it's where the access team goes this week. You won't see
prescription numbers next to access issues. Offering help based on how much a doctor prescribes is
what regulators call an inducement.

**[Assistant adoption.]** And last, is anyone actually using this? One call logged, one suggestion
rated helpful, one to-do done. That's this demo. Leaders can see whether reps use it, but never who
wrote what. That's the deal that makes reps willing to write.

That's this week. Kira, what about the quarter?

## Kira: the quarter (Kira · Brand insights · 1:00)

Thanks. This part only works because reps actually write. **[Brand insights.]** I'm the brand team now,
and every quarter we ask: are we winning new patients, and what do we fix?

One line answers the first question. Kisqali's share of new patients slipped to 54%, while the market
grew 21%. We're growing, just slower than the market.

Why? Instead of a few stories from the field, the assistant read all 292 pilot notes, plus the call Candis just logged. **[What the field is
hearing.]** Doctors keep asking for education: patient materials and the monitoring schedule most of
all. That tells us what education to build.

**[Access and education by payer region.]** Where do we fix access? Thirty-one insurance problems have
no fix logged, counting the one Candis just logged, up to about 2.2 million dollars at risk, and the
North region has the most. **[Read the tile first. Expected after Candis's confirmed call: 31 and
$1.54M–$2.17M. If the call wasn't confirmed or the AI run failed, it still shows 30 and $1.47M–$2.10M:
say "Thirty… up to 2.1 million" and skip "counting the one Candis just logged".]** These go to the
access team for every doctor, never by segment. That's the law.

**[HCP segmentation.]** And where do we focus? This is the segment card we learned in class. The 22
Grow doctors write 36% of the market, but Kisqali gets only 41% of their new patients, and their
requests for education went from 44% to 61% of their notes this quarter. That's where the approved
materials go next.

So what is all of this worth? **[Switch to the slides.]** Back to the slides.

## The close is not here

The demo hands off to the impact slide. Kira says the close once, at the very end of the talk
(`docs/presentation/FINAL_OUTLINE.md` §8): *"One conversation. By the time our rep reached the car,
drug safety had the report, the access team had the appeal, leadership had it on the map, and brand
had it in the quarter's story. Four cents a note, every quote checkable, every side effect routed. A
two-quarter pilot tells us how many more patients it gets to therapy."*

---

## Where each fact comes from

All sources are in `research/source_register.csv`. Pilot numbers (doctors, notes, issues, the
dollars on screen) come from the fictional pilot data and the apps' own code (`docs/NUMBERS.md`).

| What you say | Source |
|---|---|
| Nearly 70% of reps say post-meeting reports add little or no value | Deloitte survey, 2026 (S088) |
| Compliance reads call notes, so reps keep them short | Bloomberg Law, 2017: notes are discoverable records and many companies use drop-downs (S021); our professor's feedback, Nov 2026 |
| IQVIA scanned 23,000 call notes and found 109 adverse events | IQVIA Vigilance Detect (S068). It's the vendor's own claim, so say "IQVIA reports" if pressed |
| Doctors rarely say "adverse event" | Relativity, 2026 (S019) |
| Report within one business day | Our industry mentor, Dec 4 (S060); our rule A4 |
| The FDA's 15-day clock starts at first receipt, from any source, rep contacts included | 21 CFR 314.80 (S013) |
| About 65% of oncologists limit rep access | ZS data via Pharmaceutical Commerce (S044) |
| Reps ignore long lists of suggestions | IQVIA (S115) |
| $388,000 per patient | Novartis list price of $15,280 a cycle (S094) × about 25 cycles (NATALEE, S064, S065); `docs/DOLLAR_MODEL.md` |
| 18% of new oral cancer prescriptions are never picked up | Doshi et al., JCO 2018 (S066) |
| 100 of 105 test cases | First held-out run, answers frozen beforehand; "passed all automatic checks" (`docs/NUMBERS.md`) |
| Day 0 and the 15-day deadline for serious, unexpected events | 21 CFR 314.80 (S013) |
| District at 97% of goal; Brooklyn lowest at 78% this quarter | Fictional, illustrative goals (`docs/NUMBERS.md`; Field leadership goal table, Apr–May) |
| Help based on prescribing volume = inducement | OIG guidance (S075); our rule A2 |
| Share of new patients 54%, market +21%; 292 notes; education leads | Fictional Rx data `brand_v5` and the theme agent's tags (`docs/NUMBERS.md`) |
| 31 insurance problems after the live call (30 before), up to about $2.2M ($2.1M before); North region most (23% of notes) | Brand insights access tiles and payer-region chart; regions = A39; North's lead is built into the fictional payer rules |
| Grow: 22 doctors, 36% of market, Kisqali 41%; education asks 44% → 61% | Brand insights segment table (course Week 4 card); A38 cut points; 36 and 23 notes, directional |
| Theme agent 94% precision and recall (if asked) | 40 random notes labeled blind, 28 clear-cut (`scripts/score_themes.py`; draft labels) |

## Ready if asked

- **"Why don't the Hub's numbers match the slides?"** (Kira or Candis) The slides are the six months of
  pilot data, frozen before the demo. The Hub is live: the call Candis just logged added one open
  access issue, which is about $70,000 more at risk, and one more possible side effect for drug safety.
  That's the point: a note written a minute ago is already in leadership's and drug safety's numbers.
  (Expected after the call: 31 open or unknown access issues, $1.54M–$2.17M; 18 possible adverse
  events, rep's own record 12 of 18, all 18 reached drug safety on time. Reset before class so the Hub
  starts at the slide numbers.)
- **"Isn't anyone already doing this?"** Yes, and that's a good sign. Veeva added a voice agent in
  late 2025 that turns dictation into a draft call report the rep reviews (S047, S048), and IQVIA has
  a field force agent (S087). What we add is what happens after the note: following an open promise
  across months until it's actually closed, routing safety the same day with a round trip to the
  rep, and connecting that same note to leadership's map and the brand's quarter, without anyone
  reading a rep's notes.
- **"Why would reps trust it?"** Every item shows the words it came from, the rep confirms before
  anything is saved, and BCG's research on field tools says reps adopt what helps their own work
  first (S117). That's why the rep's side came first.
- **"How often do prior authorizations get in the way?"** In one study of 1,022 new oral cancer
  prescriptions, 72% needed one (S041).
