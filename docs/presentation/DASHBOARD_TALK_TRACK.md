# Command Center talk track (demo, ~3 minutes)

How to describe each screen out loud. Numbers are approved_v4, as of Jun 30 2026 (same as docs/NUMBERS.md).
All data is fictional; dollars are labeled estimates (A10).

## Opening line
"This is the back office. Reps never sign in here. Each page is built for one job in a commercial org, and it
answers one decision that person makes every week."

## How to read any tile (say it once)
- **Green arrow = good, red arrow = bad**, whatever the direction. Revenue at risk going *up* is red; NBRx going
  up is green. Gray = activity with no good/bad reading.
- The arrow compares with the **end of the previous quarter** (Mar 31), the cadence sales reviews already use.
- The **ⓘ icon** on every tile and section holds the definition and source. We kept the screen to numbers and
  moved the explanations there, the way commercial BI dashboards do (Tableau/Power BI tooltips).
- **"How these numbers are calculated"** is the audit trail: formula, sources, assumption IDs.

## Overview (everyone, especially leadership)
"Four numbers a VP reads first, then what to act on this week."
- **NBRx vs goal 77%, up 10 pts since March.** New patients vs the forecast-based goal that drives incentive
  pay (S025). Still under goal, but climbing.
- **Revenue at risk $838,080 (red, up $139,680).** 12 open access issues × 18% of new oral oncology scripts
  never filled (S066) × $388,000 lifetime value per patient (A10). Conservative case: $216,000.
- **Value protected $488,880.** 7 issues the office reports resolved × the same amount. "Value at stake, not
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
- **Brand performance**: new patients vs goal (bars vs dashed goal line) and Kisqali vs competitor TRx.
- **Goal gap by territory**: listed by territory, **not ranked**. We never rank reps (out of scope, compliance).
- **Open access issues**: highest-volume prescribers first, so access support (FRM / hub) goes where most
  patient starts are at stake.
- **Safety compliance**: training signal for the manager, not a performance score.

## Brand insights (brand team / marketing)
"What doctors and offices are telling the field, without exposing any note, rep or doctor."
- **What the field is hearing**: note counts by theme (access, education, competitor, objections), Q2 vs Q1.
  "Hidden" = fewer than 5 notes, so the privacy rule suppresses it (A14).
- **Most common topics**: what to build materials for next (e.g. patient materials, monitoring schedule).
- **Brand performance**: Rx trend next to the field themes, with a bold line saying whether the gap to the
  competitor is closing. Syndicated data lags about two weeks.

## Safety queue (drug safety / PV)
"Every possible safety mention goes here separately from any sales action. A person decides; the AI never
closes a case." The day picker is a demo clock: it shows what is due today vs past target on that day.

## Likely questions
- *Why so few words on screen?* Executives scan numbers; definitions are one hover away and the calculation
  panel cites every source.
- *Are these real dollars?* No, they're labeled estimates from public sources plus a mentor-confirmed lifetime
  value. We show the conservative case too.
- *Is the data in sync?* Every page, the memo and the slides come from the same code
  (`python scripts/numbers_sheet.py`); the data check passes with 0 errors.
