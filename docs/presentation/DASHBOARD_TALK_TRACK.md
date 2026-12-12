# Field Insights Hub talk track (demo, ~3 minutes)

(The back-office app was called "Command Center" in early docs; on screen it is the Field Insights Hub.)

How to describe each screen out loud. Numbers are approved_v5 (9 reps, 292 notes), as of Jun 30 2026 (same as docs/NUMBERS.md).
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
- **NBRx vs goal 80%, up 3 pts since March.** New patients vs the forecast-based goal that drives incentive
  pay (S025). Still under goal, but climbing.
- **Revenue at risk $2,095,200 (red, up $488,880).** 30 open or unknown access issues × 18% of new oral oncology scripts
  never filled (S066) × $388,000 lifetime value per patient (A10). Conservative case: $540,000. It is an AI reading
  of the notes, so it moves between runs (21 → 26 issues on an earlier rerun): say "estimate".
- **Value protected $558,720.** 8 issues the office reports resolved × the same amount. "An estimate, not
  proof we caused it." If one office note says "it's handled" while issues on different topics are open there,
  none counts as resolved (shown as "Office update, topic unclear"): we never guess which one they meant.
- **Safety on time 65% (11 of 17), down 8 pts.** Forwarded to drug safety within 24 hours / one business day
  (A4). The target is 100%, so the "Urgent" line below points straight at the 6 late ones.
- **What to act on**: urgent / review / this-week items, each one click from the page that fixes it.
- (The platform pages, cost, quality and data review, were removed from the demo app on Dec 11, SPEC v1.26; their
  numbers are on the slides and in `docs/NUMBERS.md`.)

## Field leadership (district / regional sales director)
"Are we on goal, where are patient starts at risk, and are safety reports on time?"
- **Month selector (Jan–Jun)**: rewinds the whole page to what was known at that month end (no future data).
  Demo move: click **Mar**, then **Jun**: open issues 23 → 30, at risk $1,606,320 → $2,095,200, NBRx 77% → 80%.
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
- **Top line** (bold, built from the data): Kisqali's new-patient share is down at about 54% (Apr–May) while CDK4/6
  new patients grew 21%; Grow doctors write 36% of CDK4/6 prescriptions but give Kisqali 41% of their new patients,
  and reps there mostly hear education needs and access barriers.
  Say "directional, not a cause": notes show where to look, not why share moved.
- **1. Result: brand performance** (syndicated Rx, ~2-week lag): tiles on one baseline (Apr–May vs Jan–Feb). Say it
  straight: NBRx is up 16% but the whole CDK4/6 market grew 21%, so NBRx share slipped 2 pts to 54%. TRx share is up
  4 pts and the TRx gap to the competitor narrows (441 → 142 a month) partly by itself (3-year vs 2-year course): TRx
  is a lagging indicator.
- **2. Why: what the field is hearing**: notes by theme. The change compares each theme's **share of notes** in Q2
  with Q1 (Q2 has 121 notes vs 171), e.g. education needs 39% → 37%, access barriers 22% → 13%. "Hidden" = under the privacy minimum (5 notes from
  3 reps about 3 doctors, A14); it does not mean "few". Competitor mentions get no good/bad colour.
- **3. Most common topics**: one colour, bars labelled "notes · theme". What to build MLR-approved materials for next.
  Safety mentions are deliberately not here: pharmacovigilance owns them, each goes to the Safety queue.
- **4. Where to act: HCP segmentation** (draft rules): how commercial teams already segment, potential (CDK4/6
  volume tiers, like deciles) × Kisqali's NBRx share, built twice a year and held. PFNA adds *why*: what reps hear.
  - **Access, every segment**: 30 issues with no resolution logged go to the access & reimbursement (hub) team
    whatever the segment: revenue at risk $2,095,200, an estimate at WAC list price, not a forecast. Access help is
    never steered by how much a doctor prescribes (OIG / Anti-Kickback, A2). 9 of the 30 sit with Light touch
    doctors, whom a volume-based call plan sees least.
  - **Grow**: 22 doctors, 36% of volume, Kisqali 41% of new patients vs 55% across all doctors (Jan–May): more call
    time with approved materials; unsolicited questions beyond them go to Medical Information; 3 with no call in 60+
    days: check the call plan.
  - **Why is Defend "numbers hidden" with 9 doctors?** "Too early to tell" has only 1 doctor, so its numbers are
    hidden (they would be that doctor's own prescribing). Shares add up to 100%, so if only that one were hidden it
    could be worked out by subtraction; the next smallest segment, Defend, is hidden too (A18's rule). We show sizes
    only for both.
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
