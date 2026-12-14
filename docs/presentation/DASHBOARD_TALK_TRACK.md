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
- **Revenue at risk (est., WAC) $1.47M–$2.10M (red arrow: +7 open issues since Mar 31, top end +$488,880).** A range: 21 known open access issues
  (handed to the access contact, or the office says still open) up to 30 open or unknown (9 with no update or an
  unclear one), × 18% of new oral oncology scripts never filled within 90 days (S066) × $388,000 lifetime value per
  patient at list price, before rebates (A10). Conservative case: $0.38M–$0.54M. Say "a sized opportunity for a
  pilot to test, not a forecast". It is an AI reading of the notes, so it moves between runs (21 → 26 issues on
  identical notes in an earlier rerun).
- **Access issues resolved 8 of 38 (+2).** A count, not dollars: the office, the access team and the payer did the
  work. The value at stake ($558,720) is only in the help. If one office note says "it's handled" while issues on
  different topics are open there, none counts as resolved ("Office update, topic unclear"): we never guess.
- **AE reports forwarded on time 65% (11 of 17), down 8 pts.** Forwarded by the rep within one business day (A4). The
  target is 100%. All 17 still reached drug safety on time through the assistant's flag: Field leadership's AE
  section shows it as Sent by the rep 11 · Rep did not send 6 · Reached drug safety on time 17 of 17, and the
  Safety queue splits its 44 intake rows into 17 possible AEs and 27 unclear notes sent for review.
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
**Who:** the brand team (brand manager, brand insights & analytics). **Their questions** (BUSINESS_CASE §3): are we
winning new patients; what education to build; where to fix access; how the competitive story is shifting; and
(course Week 4) which doctors to focus on. Read top to bottom in that order.
- **Top line** (bold, from the data): Kisqali's new-patient share slipped to 54% (Apr–May) while CDK4/6 new
  patients grew 21%. Say "directional, not a cause": notes show where to look, not why share moved.
- **1. Brand performance** (syndicated Rx, ~2-week lag; adjuvant only in this fictional data): two tiles on one
  baseline (Apr–May vs Jan–Feb). NBRx up 16% but the market grew 21%, so NBRx share slipped 2 pts. TRx (folded away)
  is up 4 pts partly by itself (3-year vs 2-year course): a lagging indicator.
- **2. What the field is hearing**: four tiles, each theme's **share of notes** Q2 vs Q1 (Q2 has 121 notes vs 171):
  access barriers 22% → 13%, education 39% → 37%. Arrows: green = better, red = worse, gray = no judgement (the colours speak for
  themselves; the legend chips were removed Dec 13). Competitor quarters are under the privacy minimum, so no arrow.
- **3. Most common topics** → *what education to build*: patient materials 39, monitoring schedule 29 (ECG and liver
  tests), prior authorization 21. Catch-all "other" topics left out. Safety mentions never appear: each goes to the
  Safety queue (pharmacovigilance).
- **4. Access and education by payer region** → *where to fix access*: two tiles, **30 unresolved insurance problems**
  (21 still open + 9 with nothing logged) and **revenue at risk $1.47M–$2.10M** (problems × 18% abandon × lifetime
  value, WAC list price, an estimate, not a forecast); next to them access and education as % of each region's
  notes. North has the most access notes (23% vs 15–16%): consistent with our fictional payer rules (more prior
  authorization there, built in by the generator), so not a field discovery. Education leads everywhere (36–41%).
  Competitor and objection are named under the chart, not drawn: too few notes per region (e.g. North competitor 3
  notes; South objections from 2 reps; two more cells hidden so those can't be worked out by subtraction, A18).
  Region = payer region, three reps each (A39); a territory is one rep, so never shown. **Access by region, never by
  segment:** offering access help by prescribing volume is the OIG inducement pattern (A2).
- **5. HCP segmentation: where to focus** (illustrative cut points; course Week 4): potential (CDK4/6 volume tiers,
  like deciles) × Kisqali's share of the doctor's new patients, built twice a year and held. **The problem it solves:**
  limited field effort and materials go where they pay back most; syndicated data says *who*, PFNA adds *why* (what
  reps hear from each segment). The **segment card table** (slides 21 and 28), left to right: segment → play →
  exit trigger ("Moves when": from the cut points, not new data) → HCPs → % of market → Kisqali share (new) →
  % notes asking for education (a rate, so big segments don't win by size). Every play is different (Week 4: same
  play → merge).
  - Jun 30: Grow 22 doctors · 36% · 41% · 51%; Defend 9 · 14% · 74% · 33%; Develop 11 · 12% · 38% · 29%; Maintain
    17 · 18% · 73% · 29%; Light touch 45 · 20% · 62% · 39%. Too early to tell (1 doctor) is a count only, left out of
    every share (in the section help).
  - **Grow line:** "focus here. 36% of the market, Kisqali only 41% of their new patients, education asks up 44% → 61%
    (Q1 → Q2)." The help has the denominators (16 of 36, 14 of 23 notes) and the all-doctor share (55% Jan–May vs the
    headline's 54% Apr–May: different months, both correct).
  - **Calls per doctor are not on the page:** the fictional call plan is flat (~1 a month for everyone), and calls
    are a sales-operations metric (Field leadership), not the brand team's. Ready for Q&A.
- **Privacy minimum** (expander at the bottom): *real-world rule* 5 notes · 3 reps · 3 doctors (A14) vs *demo rule*
  2 · 2 · 2 (A17). With 9 reps the real-world rule now shows 18 of 23 topics (5 of 24 with the old 3 reps), which is
  why we scaled the pilot; the demo rule shows 22. Demo numbers are
  for illustration, not decisions. Segments keep their 3-doctor rule in both.
- **Industry terms** (removed from the Hub on Dec 14; now in `docs/presentation/INDUSTRY_TERMS.md` for Q&A): worded after our course glossary (Week 1 handout, S106):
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

## Finishing pass (Dec 13)
- Secondary text is now dark gray at full opacity on every page of both apps (Streamlit drew captions at 60% opacity,
  which read as draft notes); explanations moved from captions into (?) helps and "How this works" sections.
- Field leadership: no territory ID column; "0 · on goal" instead of "-0 · below"; "Days since raised" (an issue with
  no outcome logged stays open, it is not a patient waiting 172 days); per-territory dollars say "up to".
- The Rep Assistant greets a placeholder login ("Demo Rep 1") without the name.

## Likely questions
- *How accurate is the theme agent?* (Brief 9 asks for extractor precision/recall.) 40 of 292 notes drawn at random
  (fixed seed, all 9 reps), labeled blind from the note text by a separate reviewer agent and committed before
  scoring (`eval/answers/themes/theme_labels_v1.json`, **draft**: team review pending). On the 28 clear-cut notes:
  precision 94% (17 of 18), recall 94% (17 of 18); with the 12 arguable notes: 87% and 93%. Errors: one access tag
  on a note saying a prior authorization was resolved (flagged as resolved, so not in the 30 unresolved) and one
  missed education question. Per theme the counts are small (2-11 positives), so quote the overall figure.
  `python scripts/score_themes.py --run runs/insights/20261211-160656-claude-code`.
- *Why are calls per doctor the same in every segment?* Our synthetic call plan is about one call a month for every
  doctor, by design of the generator. That is the Week 4 opening problem (one call plan for everyone). We left calls
  off the brand page: it's a sales-operations number, and here it carries no signal.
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
