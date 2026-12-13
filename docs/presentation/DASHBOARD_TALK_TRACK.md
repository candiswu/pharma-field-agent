# Field Insights Hub talk track (demo, ~3 minutes)

(The back-office app was called "Command Center" in early docs; on screen it is the Field Insights Hub.)

How to describe each screen out loud. Numbers are approved_v5 (9 reps, 292 notes), as of Jun 30 2026 (same as docs/NUMBERS.md;
golden notes only, before the live call). All data is fictional; dollars are labeled estimates (A10); goals are illustrative.

Pre-flight: pull the latest `main`, restart both apps, run `python scripts/reset_demo.py`, then open every page once
to warm it up (the first render of a page takes about 4 s).

## Opening line
"This is the back office. Reps never sign in here. Each page is built for one job in a commercial org, and it
answers one decision that person makes every week."

## How to read any tile (say it once)
- **Green arrow = good, red arrow = bad**, whatever the direction. Revenue at risk going *up* is red; NBRx going
  up is green. Gray = activity with no good/bad reading.
- On Overview and Field leadership the arrow compares with the **end of the previous quarter** (Mar 31), the cadence
  sales reviews already use. On Brand insights the Rx tiles compare the last two published months with the first two
  (Apr–May vs Jan–Feb) and the theme tiles compare Q2 with Q1 as a share of notes.
- The **ⓘ icon** on every tile and section holds the definition and source. We kept the screen to numbers and
  moved the explanations there, the way commercial BI dashboards do (Tableau/Power BI tooltips).
- **"How these numbers are calculated"** is the audit trail: formula, sources, assumption IDs.

## Overview (everyone, especially leadership)
"Four numbers a VP reads first, then what to act on this week."
- **NBRx goal attainment (YTD) 97%, up 4 pts since March (93%).** New patients vs the forecast-based goal that
  drives incentive pay (S025). Goals are illustrative (fictional, recalibrated Dec 11 so the district sits near goal).
- **Revenue at risk (est., WAC) $1.47M–$2.10M (red, top end up $488,880).** A range: 21 known open access issues
  (handed to the access contact, or the office says still open) up to 30 open or unknown (9 with no update or an
  unclear one), × 18% of new oral oncology scripts never filled within 90 days (S066) × $388,000 lifetime value per
  patient at list price, before rebates (A10). Conservative case: $0.38M–$0.54M. Say "a sized opportunity for a
  pilot to test, not a forecast". It is an AI reading of the notes, so it moves between runs (21 → 26 issues on
  identical notes in an earlier rerun).
- **Access issues resolved 8 of 38 (+2).** A count, not dollars: the office, the access team and the payer did the
  work. The value at stake ($558,720) is only in the help. If one office note says "it's handled" while issues on
  different topics are open there, none counts as resolved ("Office update, topic unclear"): we never guess.
- **AE reports forwarded on time 65% (11 of 17), down 8 pts.** Forwarded by the rep within one business day (A4). The
  target is 100%, so the "Urgent" line below points straight at the 6 late ones. All 17 still reached drug safety
  on time through the assistant's flag.
- Drug safety's login sees **only the safety tile** here (commercial/safety firewall).
- **What to act on**: urgent / review / this-week items, each one click from the page that fixes it.
- (The platform pages, cost, quality and data review, were removed from the demo app on Dec 11, SPEC v1.26; their
  numbers are on the slides and in `docs/NUMBERS.md`.)

## Field leadership (district / regional sales director)
"Are we on goal, where are patient starts at risk, and are safety reports on time?"
- **Month selector (Jan–Jun)**: rewinds the whole page to what was known at that month end (no future data).
  Demo move: click **Mar**, then **Jun**: open issues 23 → 30, at risk $1.05M–$1.61M → $1.47M–$2.10M, NBRx 93% → 97%.
  In Q1 there are no arrows because there's no earlier quarter in the pilot to compare with.
- **Scorecard**: three numbers a sales leader owns: NBRx vs goal (97%, shown in gray as "−3 pts to goal": a gap, not
  good or bad news), revenue at risk (the same range as the Overview), safety reports on time.
  Market share and the competitor chart are on Brand insights only, so no number appears twice in two windows.
- **Goal attainment: are we on goal?** District NBRx vs goal by month (bars vs dashed goal line) beside YTD attainment
  by territory (green on or above goal, red below). This quarter to date (Apr–May): Manhattan 121%, South Suffolk 115%,
  Central Nassau 114%, Hudson Valley 113%, North Suffolk 96%, South Nassau 91%, Westchester 90%, Rockland 86%, Brooklyn
  78%; the scorecard's "Gap to goal QTD" shows the same in patients (e.g. Manhattan +10, Westchester -5). Goals split
  the brand forecast across territories by market potential; each territory is a sample of its accounts (7–26 doctors).
- **Territory scorecard** (one table): NBRx YTD, goal attainment, gap to goal this quarter, NBRx share, then the
  leading indicators from the CRM, reach and calls vs plan: reach = % of target HCPs called
  at least once this cycle. We say "calls vs plan", not "adherence": in pharma, adherence means the patient taking the drug.
- Territories are listed by ID, **not ranked**. We never rank reps (out of scope, compliance). Access by territory
  is its own table in the access section, with no prescription volume beside it.
- **Access card**: *Access issues raised 38*, *Known open · unknown 21 · 9*, *Starts at stake $69,840 each*,
  *Access issues resolved 8 of 38*.
- **Open access issues**: oldest first, with no prescription volumes in the list or in the territory table. Every
  open issue gets access support whatever the doctor prescribes: steering reimbursement help by volume is the
  inducement pattern OIG warns about (A2).
- **Safety compliance**: training signal for the manager, not a performance score.

## Brand insights (brand team / marketing)
"Are we winning the market, and why?" Read top to bottom: **result → why → where to act**.
- **Top line** (bold, built from the data): Kisqali's new-patient share is down at about 54% (Apr–May) while CDK4/6
  new patients grew 21%; Grow doctors write 36% of CDK4/6 prescriptions but give Kisqali 41% of their new patients,
  and reps there mostly hear education needs and access barriers.
  Say "directional, not a cause": notes show where to look, not why share moved.
- **1. Result: brand performance** (syndicated Rx, ~2-week lag; adjuvant prescriptions only in this fictional data): tiles on one baseline (Apr–May vs Jan–Feb). Say it
  straight: NBRx is up 16% but the whole CDK4/6 market grew 21%, so NBRx share slipped 2 pts to 54%. TRx share is up
  4 pts and the TRx gap to the competitor narrows (441 → 142 a month) partly by itself (3-year vs 2-year course): TRx
  is a lagging indicator.
- **2. Why: what the field is hearing**: notes by theme. The change compares each theme's **share of notes** in Q2
  with Q1 (Q2 has 121 notes vs 171), e.g. education needs 39% → 37%, access barriers 22% → 13%. "Suppressed" = under the reporting minimum (5 notes from
  3 reps about 3 doctors, A14); it does not mean "few". Competitor mentions get no good/bad colour.
- **3. Most common topics**: one colour, bars labelled "notes · theme"; catch-all "other" topics are left out (they
  are in the tables). Top: patient materials 39, monitoring schedule 29 (Kisqali's ECG and liver tests), prior
  authorization 21. What to build MLR-approved materials for next.
  Safety mentions are deliberately not here: pharmacovigilance owns them, each goes to the Safety queue.
- **4. Where to act: HCP segmentation** (illustrative cut points): how commercial teams already segment, potential
  (CDK4/6 volume tiers, like deciles) × Kisqali's NBRx share, built twice a year and held. **The problem it solves:**
  reps have limited calls, so the brand team decides where extra effort pays back most. Syndicated data says *who*;
  PFNA adds *why*: what reps hear from each segment, from their own notes.
  - **Access line** ("30 insurance problems … no fix recorded yet"): 21 still open + 9 with nothing logged go to the
    access & reimbursement (hub) team for every doctor, whatever the segment: revenue at risk $1.47M–$2.10M, an estimate at WAC list price, not a forecast. Access help
    is never steered by how much a doctor prescribes (OIG / Anti-Kickback, A2), so the segment table shows
    no access counts or dollars; its only note-based column is the education rate.
  - **Grow** (the "Where to act" line): 22 doctors, 36% of volume, Kisqali 41% of new patients vs 55% across all
    doctors (Jan–May; the headline's 54% is Apr–May, both correct): more call
    time with approved materials; unsolicited questions beyond them go to Medical Information; 3 with no call in 60+
    days: check the call plan.
  - **Defend** (9 doctors, 14% of volume, Kisqali 74% of new patients): the loyal high-volume doctors; regular
    service calls, keep them. "Too early to tell" has 1 doctor, so it is a count only and is left out of every share
    (no doctor's own numbers, nothing recoverable by subtraction; SPEC v1.35).
  - **Segment card table** (course Week 4, slides 21 and 28; Brief 9 "themes by segment"): one row per segment,
    read left to right: play → exit trigger ('Moves when': Kisqali 60% of new patients, or leaving
    the bottom 20% of volume; from the cut points, not new data) → HCPs → share of CDK4/6 market → Kisqali share of new patients → share of the
    segment's notes asking for education (a rate: Grow 51%, others 29–39%; Grow Q1 44% → Q2 61% on 36 and 23 notes, in the
    Grow line) → calls per HCP Jan–Jun. Each segment
    has a different play (Week 4: same play → merge). **Calls per HCP are flat (4–7)** because our fictional call plan
    is about one call a month for every doctor: say so if asked; it is the Week 4 opening problem ("one call plan"),
    not a finding.
- **By payer region** (under the topics): share of each region's notes per theme; 3 reps per region, so most cells
  pass the minimum (a territory is one rep, never shown). North has the most access notes (23% vs 15–16%): that
  matches where our fictional payer rules require prior authorization more, which the generator builds in, so
  call it consistent, not a field finding. Education leads in every region (36–41%).
- **Privacy minimum** (expander at the bottom): *real-world rule* 5 notes · 3 reps · 3 doctors (A14) vs *demo rule*
  2 · 2 · 2 (A17). With 9 reps the real-world rule now shows 18 of 23 topics (5 of 24 with the old 3 reps), which is
  why we scaled the pilot; the demo rule shows 22. Demo numbers are
  for illustration, not decisions. Segments keep their 3-doctor rule in both.
- **Industry terms on this page** (expander on every page): worded after our course glossary (Week 1 handout, S106):
  NBRx vs NRx vs TRx, share, Rx panel / syndicated data, decile, writer, targeting / segmentation, reach and frequency,
  hub, utilization management (PA, step edit), WAC / gross-to-net, MLR, medical affairs / MSL, PV, human in the loop,
  agentic AI. Use the terms out loud: "our dollars are at WAC, before gross-to-net, so net would be lower."

## Safety queue (drug safety / PV)
"Every possible safety mention goes here separately from any sales action. A person decides; the AI never
closes a case." The day picker is a demo clock: it shows what is due today vs past target on that day.
- Each card shows **Company aware (Day 0)** (the day the rep heard it) and **Day 15 if serious and unexpected**
  (21 CFR 314.80, S013), beside the company's one-business-day target (A4).
- A red **Possible serious outcome** chip (serious-outcome words such as hospital or ER; no AI judgement) sorts a card
  first; in the pilot only H025-N02 has one. A **Product complaint → quality complaint intake** chip separates
  complaints (A34).
- "Identifiable patient" means any patient detail (age, sex, initials, or the doctor knowing the patient): a name is
  never needed (ICH E2D).
- Off-label or tamoxifen questions with no patient event go to Medical Information, not this queue (safety rules v4,
  A46).

## Likely questions
- *Why are calls per doctor the same in every segment?* Our synthetic call plan is about one call a month for every
  doctor, by design of the generator. That is the Week 4 opening problem (one call plan for everyone); the Calls / HCP
  column is how a brand team would check the fix (execution vs plan). We don't claim it as a finding.
- *Why 105 doctors in the segments but 74 in the notes?* 105 target doctors have prescription data; 74 of them have
  notes in the six months. Segments come from prescription data, so they cover every target.
- *How is your segmentation different from what we buy?* Same inputs and method (deciles on class volume, new-patient
  share, rebuilt once or twice a year); we add the field's documented barriers per segment. Access issues are kept out
  of the segments on purpose: every one goes to the access team whatever the segment (A2). Limits we state: real prescriber Rx data has no diagnosis, so class volume mixes adjuvant and metastatic use (our
  synthetic data is adjuvant-only by design); an adjuvant team would add claims-based eligible-patient estimates; cut
  points are our convention; with few new patients per doctor, one patient can move a doctor between groups.
- *Why so few words on screen?* Executives scan numbers; definitions are one hover away and the calculation
  panel cites every source.
- *Are these real dollars?* No, they're labeled estimates from public sources plus a mentor-confirmed lifetime
  value, at list price before rebates, shown as a range. We show the conservative case too.
- *Is the data in sync?* Every page, the memo and the slides come from the same code
  (`python scripts/numbers_sheet.py`); the data check passes with 0 errors.
