# Worklog: data spine (ROADMAP_V2 A1 + A2, first three datasets)

Nov 24, 2026 (night), session `data-spine`, branch `claude/data-spine-a15c9a`. Status: **proposal for review**; nothing
here changes SPEC, ASSUMPTIONS or existing data.

## 1. What was built

| Piece | File(s) | What it does |
|---|---|---|
| Rules | `config/calls_rules.yaml`, `config/territory_rules.yaml`, `config/formulary_rules.yaml` | Every number or rule cites a research row / source, or is tagged `PROPOSED-A#<key>: <why>` |
| Generator | `src/pfna_gen/context_data.py`, `scripts/generate_context_data.py` | Seeded, deterministic, no model calls. `--check` rebuilds in memory and compares with the saved files |
| Data | `data/pilot/context/ctx_v1/` (+ `MANIFEST.md`) | 10 CSVs, see below |
| As-of loader (A1) | `src/pfna/context.py` | Runtime access: returns only rows with `available_at <= decision_at`, scoped to an HCP or to a rep's own territory |
| Tests | `tests/test_context_data.py` (15 tests) | Schema/ranges, every note has one call, no row before its event, goals = forecast, determinism, saved = rebuilt, no-future-leakage of the loader, rep scope, dated policy change |

`ctx_v1` contents (38 HCPs from the same three note sets brand_v2 uses: `approved_v2`, `smoke-1`, `gen-v5-1`; 152 notes):

| File | Rows | Real-world analog | Who would use it (BUSINESS_CASE) |
|---|---|---|---|
| `calls.csv` | 276: 152 noted, 119 plan-based note-less, 5 anchored note-less | CRM call records | Rep (B1 "last contact", follow-through), Leadership (reach/frequency) |
| `territories.csv`, `alignment.csv` | 3 territories / 38 HCPs | Alignment file | Scope for B4 login (R1), C2 roll-ups |
| `call_plan.csv` | 76 (2 quarters × 38) | Call plan from commercial ops | B1 works only on plan HCPs |
| `forecast.csv`, `goals.csv` | 6 / 18 | Brand forecast → territory goals | C2 goal gap (with brand_v2 NBRx) |
| `payers.csv`, `payer_mix.csv`, `formulary_policies.csv` | 10 / 18 / 19 | Formulary database (MMIT-style) | Brief context, C1 "access barrier by payer/region" |
| `anchors.csv` | 18 | (lineage) | C6: which note made which data row look the way it does |

How the stories agree with the notes:
- **Calls ↔ notes:** each note becomes exactly one call with the same rep, HCP/site, time, channel and
  `contact_role` = the note's speaker (speaker kept; a coordinator call is never shown as a physician call). Note-less
  calls have `contact_role = unknown` and no content.
- **Call anchors:** notes that mention another contact get a matching call: "returned my call" (H012-N03,
  H013-N03) → an outbound phone call a few days before; "move/book/reschedule my next visit" (H003-N03, H011-N02,
  H016-N02, H022-N04, H025-N02) → an in-person call inside the stated window (an existing noted call counts), and no
  in-person call in the slot that was moved away from.
- **Access anchors:** the 11 notes where an office raises a PA / coverage-paperwork problem all fall in a region and
  month where ≥ 50% of lives need PA, with a PA policy already visible. North (R01) has 8 of them and is set up as
  the most PA-restricted region. Every note the keyword scan finds must be classified by a human in
  `formulary_rules.yaml` (anchor or not), so new notes can't silently slip past.
- **Goals ↔ brand_v2:** goals are not fitted to actuals (that would be leakage into a plan set in December), but the
  forecast level was chosen so brand_v2 NBRx lands near goal. Result (MANIFEST): T01 above goal in Q1 and below in
  Q2, T02 and T03 mostly below. That gives C2 a real goal gap to show.

As-of behaviour the tests pin down: Q2 goals are invisible until 2026-03-16; payer P04's April PA policy is visible
from its database date (2026-03-03) but flagged "not yet in effect" until 2026-04-01; a call synced two days late
is hidden until it is synced.

## 2. Every PROPOSED assumption, with reasoning

Citation keys: `RN1-<row>` / `RN2-<item>` = rows in `research/notes/2026-11-24_researcher_runs.md` (not yet in the
source register; the coordinator should register the ones used: RN1-11, RN1-12, RN1-14, RN1-17, RN1-18, RN2-5, RN2-7, RN2-12).

| Key | Rule | Why this choice | Realistic or guessed |
|---|---|---|---|
| T1 | One rep ↔ one territory; one district for the panel | The notes give every HCP exactly one rep; simplest structure consistent with R1 | Structure realistic; overlays/shared territories left out |
| T2 | Territory name = payer region (North/Central/South) | Lets formulary data join to HCPs; reuses Kira's names | Guessed; real payer geography is by state/plan market |
| T3 | Alignment published 2025-12-15, no mid-year realignment | Annual alignment before the year is common practice; no source | Guessed date |
| T4 | Quarterly call-plan cycles published ~2 weeks ahead | Gives the as-of loader a real mid-period change | Guessed cadence |
| T5 | Every HCP with notes is on plan | Conservative: B1 only works on plan HCPs, so nobody with open items is hidden | Choice, not a fact |
| T6 | Planned frequency 1 or 2 calls/month (40% at 2); 20% change in Q2 | RN1-18 gives only territory totals (5–7 calls/day, low confidence); our panel is a sample of each territory | Guessed |
| T7 | District NBRx forecast 48→52/month | Fictional; set near brand_v2 level, gently rising (RN1-7: Kisqali +55% in Q1'26) | Guessed level, sourced direction |
| T8 | Territory market-potential index 40/36/24 | Top-down allocation by a driver (RN2-7); territory level only so it never ranks HCPs | Method sourced, numbers guessed |
| T9 | No field-leader goal adjustment | RN2-7 says 65% of companies allow it; left out to keep "goals sum to forecast" exact | Simplification |
| C1 | Plan attainment 70–100% per rep-month | Nobody hits plan every month; no source | Guessed |
| C2 | Note-less channel mix 50/15/15/20 (in-person/virtual/phone/email) | RN1-17, RN2-12 say oncology access is restricted and digital grows, no readable numbers | Guessed |
| C3 | No note-less call before an HCP's first note, on a noted day, or within 3 days of another call | Conservative: avoids contradicting notes that read like a first contact or a single visit | Choice |
| C4 | Weekdays, business hours, US federal holidays skipped | Common sense | Realistic |
| C5 | Duration ranges (in-person 5–20, virtual 10–25, phone 3–12 min; email none) | Oncology visits are often brief (RN2-12 context) | Guessed |
| C6 | Note-less calls submitted 0–2 days after, at 18:00 | Company SOPs usually require prompt call reporting; no public source | Guessed lag |
| F1 | Policies posted before effective date (Jan versions on 2025-12-01); database picks up 1–3 days later | MMIT "daily refresh" (RN1-12, snippet) + vendor processing | Lag plausible, dates guessed |
| F2 | Lives-weighted PA share per region in [0.60, 0.90] | ASCO 2021: 72.3% of new oral anticancer Rx needed PA (RN2-5, snippet); lives ≠ prescriptions | Anchored to a source, proxy |
| F3 | Access notes only where ≥ 50% of lives need PA | A PA problem is plausible where PA is common | Choice |
| F4 | 10 fictional payers (national/regional commercial, 2 Part D, 3 Medicaid) and which need PA | Realistic mix; Part D/Medicaid PA rules for oral oncology NOT researched | Structure realistic, details guessed |
| F5 | Specialty pharmacy required for commercial plans; blank for Part D/Medicaid | Kisqali goes through an SP network (RN1-14, low-medium; A9) | Partly sourced |
| F6 | Payer lives shares; North most PA-restricted | Deliberate anchoring to where PA notes cluster | Guessed numbers |
| F7 | P07 (Part D) has no PA; P04 adds PA from 2026-04-01 (posted 2026-03-01) | Shows not every plan restricts, and gives a dated change for as-of tests | Invented |

Sourced (not PROPOSED): PA criteria themes (with an aromatase inhibitor; stage II–III node-positive or high-risk
node-negative; HR+/HER2- labs), initial authorization 12 months, reauthorization up to 3 years total, all modeled on the
Aetna Kisqali precert policy SGM 1639-A P2026 (RN1-11). **The version in force Jan–Jun 2026 is unconfirmed** (page
shows 2026-07-14), so every PA row says `basis = modeled_on_RN1-11_unconfirmed`. Top-down goals from forecast: RN2-7.
NBRx as an IC goal metric: S025.

## 3. Realistic vs guessed (short version)

- **Realistic:** the shapes. CRM calls with optional notes; alignment → call plan → goals from a forecast; plan-level PA
  policies with versions and effective dates; data that arrives late (`available_at`); reps scoped to their territory;
  no patient-level PA status anywhere (R4).
- **Guessed:** almost every number (frequencies, attainment, channel mix, durations, lags, payer shares, forecast).
  They are all in the yaml files with a tag, so they can be changed in one place and rebuilt.
- **Known gaps:** our "territory" holds 8–16 HCPs, while a real one has many more; call volumes are not comparable to
  real field metrics (5–7 calls/day). Hub/SP metrics, MIR logs and the resource library are later datasets.

## 4. Decisions taken alone (conservative), for the coordinator

1. **Note sets:** used the same three sets as brand_v2 (approved_v2 + smoke-1 + gen-v5-1), not only approved_v2. The
   approved set is fully covered (tested separately); the others keep all datasets on the same 38 prescribers.
2. **Kira's territories.csv is not reused as alignment.** It puts H001–H004 in North, H005–H008 Central, H009–H012
   South, which splits each rep's HCPs (e.g. H003 is R02's but in "North" with R01's). I kept her names and realigned
   by rep. Differences: H003 (North→Central), H006 and H008 (Central→North), H009 and H011 (South→Central), H012 (South→North). H010 has no notes and is left out. Her file and
   `nbrx_sample.csv` are untouched; the Command Center should switch to `ctx_v1` alignment.
3. **No new HCPs** were invented for the call plan; note-less calls go only to HCPs that already exist.
4. **Retrieval rule reuse:** `src/pfna/context.py` imports `_rows` and `_visible` from `pfna.retrieval` and applies the same
   `available_at <= decision_at` test. Suggest the coordinator expose a public `is_available()` there later.
5. `H005-N03` ("paperwork ... support options") is ambiguous between PA and patient support, so it is not an access
   anchor. `H035-N02` (a nurse heard coverage was denied) is not used either: hearsay, and we never infer a denial.

## 5. Open questions for the mentor

1. How big is a real adjuvant breast-oncology territory (HCPs on plan), and how many calls per HCP per month?
2. Are goals set on NBRx, TRx or dollars for an oncology launch brand, and are they quarterly or by trimester?
3. How fast do call records reach the CRM (same day? SOP deadline?), and do reps log calls without notes often?
4. Which channels count as a "call" in your CRM (approved email? virtual?), and is the split we guessed sane?
5. For oral oncology in 2026: do Medicare Part D and state Medicaid plans usually require PA for Kisqali in eBC?
   Is a 12-month initial authorization typical beyond Aetna?
6. Can reps see plan-level formulary/PA status in the CRM (we assume yes; patient-level status never)?

## 6. Explain it to Candis

- **As-of join:** every row has a "known since" timestamp (`available_at`). When the app prepares a brief for a given
  moment, it only looks at rows known by then, exactly like a rep who can't read tomorrow's CRM. That's our
  no-future-leakage rule applied to calls, goals and payer policies, not just notes.
- **Seeded generation:** the generator rolls dice, but with a fixed seed, so the "random" choices are identical every
  run. Same rules + same seed = byte-identical files, which is why a test can say "the saved data matches the rules".
- **Rules file → generator → anchors:** numbers live in yaml with a source or a `PROPOSED` tag; the code only follows
  them. Anchors tie the tables to the notes (a note saying "she returned my call" gets a phone call a few days
  earlier; a note about a stuck PA sits in a PA-heavy region), so the stories never contradict each other.
- **Top-down goals:** the company forecasts the brand, splits it to districts and territories by a driver (here,
  market potential), and pays reps on hitting those goals. Our goals add up exactly to the forecast every month,
  and comparing them with the brand_v2 prescriptions gives the "goal gap" leaders track.
- **Validation as a gate:** the build refuses to write data if any check fails (a note without a call, a row visible
  before it happened, goals not adding up, an unclassified access note). Bad synthetic data never reaches the app.
