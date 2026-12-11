# Command Center talk track (demo, ~3 minutes)

How to describe each screen out loud. Numbers are approved_v4, as of Jun 30 2026 (same as docs/NUMBERS.md).
All data is fictional; dollars are labeled estimates (A10).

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
- **NBRx vs goal 77%, up 10 pts since March.** New patients vs the forecast-based goal that drives incentive
  pay (S025). Still under goal, but climbing.
- **Revenue at risk $838,080 (red, up $139,680).** 12 open access issues × 18% of new oral oncology scripts
  never filled (S066) × $388,000 lifetime value per patient (A10). Conservative case: $216,000.
- **Value protected $488,880.** 7 issues the office reports resolved × the same amount. "An estimate, not
  proof we caused it."
- **Safety on time 67% (10 of 15), down 3 pts.** Forwarded to drug safety within 24 hours / one business day
  (A4). The target is 100%, so the "Urgent" line below points straight at the 5 late ones.
- **What to act on**: urgent / review / this-week items, each one click from the page that fixes it.
- **Platform team** (collapsed): cost per brief, quality and data review are for IT / AI ops, not for business
  users, so they sit out of the way.

## Field leadership (district / regional sales director)
"Are we on goal, where are patient starts at risk, and are safety reports on time?"
- **Month selector (Jan–Jun)**: rewinds the whole page to what was known at that month end (no future data).
  Demo move: click **Mar**, then **Jun**: open issues 10 → 12, at risk $698,400 → $838,080, NBRx 67% → 77%.
  In Q1 there are no arrows because there's no earlier quarter in the pilot to compare with.
- **Scorecard**: three numbers a sales leader owns: NBRx vs goal (IC goals), revenue at risk, safety on time.
  Market share and the competitor chart are on Brand insights only, so no number appears twice in two windows.
- **Goal attainment (IC goals)**: new patients vs goal (bars vs dashed goal line), then attainment by territory.
- **Field execution: reach and calls vs plan** (leading indicators, from the CRM): reach = % of target doctors called
  at least once this cycle. We say "calls vs plan", not "adherence": in pharma, adherence means the patient taking the drug.
- **Goal gap by territory**: listed by territory, **not ranked**. We never rank reps (out of scope, compliance).
- **Open access issues**: oldest first, with no prescription volumes in the list. Every open issue gets access
  support whatever the doctor prescribes: steering reimbursement help by volume is the inducement pattern OIG warns
  about (A2).
- **Safety compliance**: training signal for the manager, not a performance score.

## Brand insights (brand team / marketing)
"Are we winning the market, and why?" Read top to bottom: **result → why → where to act**.
- **Top line** (bold, built from the data): Kisqali's NBRx share is flat at ~54% while CDK4/6 new patients grew 38%;
  Grow doctors give Kisqali 45% of new patients and reps there mostly hear education needs and access barriers.
  Say "directional, not a cause": notes show where to look, not why share moved.
- **1. Result: brand performance** (syndicated Rx, ~2-week lag): tiles on one baseline (Apr–May vs Jan–Feb). Say it
  straight: NBRx is up 38% because the whole CDK4/6 market grew; NBRx share is flat. TRx share is up 5 pts and the
  TRx gap narrows partly by itself (3-year vs 2-year course): TRx is a lagging indicator.
- **2. Why: what the field is hearing**: notes by theme. The change compares each theme's **share of notes** in Q2
  with Q1 (Q2 has 72 notes vs 112), e.g. education needs 34% → 24%. "Hidden" = under the privacy minimum (5 notes from
  3 reps about 3 doctors, A14); it does not mean "few". Competitor mentions get no good/bad colour.
- **3. Most common topics**: one colour, bars labelled "notes · theme". What to build MLR-approved materials for next.
  Safety mentions are deliberately not here: pharmacovigilance owns them, each goes to the Safety queue.
- **4. Where to act: HCP segmentation** (draft rules): how commercial teams already segment, potential (CDK4/6
  volume tiers, like deciles) × Kisqali's NBRx share, built twice a year and held. PFNA adds *why*: what reps hear.
  - **Access, every segment**: 12 issues with no resolution logged go to the access & reimbursement (hub) team
    whatever the segment: revenue at risk $838,080, an estimate at WAC list price, not a forecast. Access help is
    never steered by how much a doctor prescribes (OIG / Anti-Kickback, A2). 4 of the 12 sit with Light touch
    doctors, whom a volume-based call plan sees least.
  - **Grow**: 15 doctors, 44% of volume, Kisqali 45% of new patients vs 55% across all doctors (Jan–May): more call
    time with approved materials; unsolicited questions beyond them go to Medical Information; 3 with no call in 60+
    days: check the call plan.
  - **Why is Defend "numbers hidden"?** Only 2 doctors fall in it. Under 3, its shares would be those two doctors'
    own prescribing, so we show the size only. More doctors in the data (a full district) make it appear.
- **Privacy minimum** (expander at the bottom): *real-world rule* 5 notes · 3 reps · 3 doctors (A14) vs *demo rule*
  2 · 2 · 2 (A17), which shows what a full district would look like (15 of 24 topics instead of 5). Demo numbers are
  for illustration, not decisions. Segments keep their 3-doctor rule in both.
- **Industry terms on this page** (expander on every page): worded after our course glossary (Week 1 handout, S106):
  NBRx vs NRx vs TRx, share, Rx panel / syndicated data, decile, writer, targeting / segmentation, reach and frequency,
  hub, utilization management (PA, step edit), WAC / gross-to-net, MLR, medical affairs / MSL, PV, human in the loop,
  agentic AI. Use the terms out loud: "our dollars are at WAC, before gross-to-net, so net would be lower."

## Safety queue (drug safety / PV)
"Every possible safety mention goes here separately from any sales action. A person decides; the AI never
closes a case." The day picker is a demo clock: it shows what is due today vs past target on that day.

## Likely questions
- *How is your segmentation different from what we buy?* Same inputs and method (deciles on class volume, new-patient
  share, rebuilt once or twice a year); we add the field's documented barriers per segment and flag open access issues
  the volume ranking would deprioritize. Limits we state: real prescriber Rx data has no diagnosis, so class volume mixes adjuvant and metastatic use (our
  synthetic data is adjuvant-only by design); an adjuvant team would add claims-based eligible-patient estimates; cut
  points are our convention; with few new patients per doctor, one patient can move a doctor between groups.
- *Why so few words on screen?* Executives scan numbers; definitions are one hover away and the calculation
  panel cites every source.
- *Are these real dollars?* No, they're labeled estimates from public sources plus a mentor-confirmed lifetime
  value. We show the conservative case too.
- *Is the data in sync?* Every page, the memo and the slides come from the same code
  (`python scripts/numbers_sheet.py`); the data check passes with 0 errors.
