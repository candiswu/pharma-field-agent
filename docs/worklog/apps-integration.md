# Worklog: apps integration (Rep Assistant + Command Center, C5, C6)

Nov 24, 2026 (night), session `apps-integration`, branch `claude/apps-integration-87c257`. Status: **proposal for
review**. Nothing here changes SPEC, ASSUMPTIONS, BUSINESS_CASE, ROADMAP, data, prompts, eval or runs. No model calls.

## Explain it to Candis (5 bullets)

- **The rep now works from the real call plan.** The temporary "whoever wrote the notes owns the HCP" rule is gone.
  The Rep Assistant reads the data spine's quarterly call plan *as it was published on the demo date* (Q1 plan in
  February, Q2 plan from March 16). If no plan is published yet, the rep sees nobody, rather than a guess.
- **Two new things for the rep, both only about themselves.** A *My territory* page shows their own NBRx goal vs
  actual (only months whose Rx data was out by then), and the pre-call brief now shows which payers in that region
  require prior authorization, with criteria and "starts April 1" style warnings. It's plan-level only: never any
  patient's coverage.
- **Managers now see the goal gap.** Field leadership puts goal vs actual per territory next to open access issues
  and revenue at risk (ESTIMATE). It's listed by territory, never ranked, and territories now come from the data
  spine's alignment instead of Kira's older block mapping.
- **Quality page = "can we trust the AI?"** Dev vs held-out pass rate per prompt version, safety recall and
  precision for both safety checks, and the eval gate re-checked live from the saved scorecards. It says plainly
  that held-out has only 2 safety cases and that no rule-based baseline exists yet.
- **Lineage page = "where did this number come from?"** Pick a dataset, see every rule, what it cites (source title,
  date, limitations), and which rules rest on PROPOSED or still-open assumptions. In the data-spine files most rules
  are PROPOSED, and the page shows that honestly.

## What changed

| Area | File(s) | Change |
|---|---|---|
| Call plan (B1 scope) | `src/pfna/followups.py` | `call_plan_as_of(dataset, decision_at)` builds each rep's plan from `pfna.context.context_for_rep` (as-of filtered, own territory). Removed `derive_call_plan_from_notes`, `load_call_plan`, `CALL_PLAN_CANDIDATES`. HCPs on a plan with no notes in `approved_v2` are counted in `without_records`, never shown |
| My territory | `followups.territory_view`, `app/rep_assistant/views/territory.py` | One rep → one territory: goals published by then, actual NBRx = brand_v2 summed over HCPs aligned to that territory, only months published by then. No other rep's data enters the function |
| Payer PA in the brief | `followups.payer_access`, `views/brief.py` | Per payer in the HCP's region: version in effect today plus any already-posted later version ("PA required from Apr 1, 2026"), lives share, criteria themes, initial approval months, specialty pharmacy. Checks the rep's plan first (`PermissionError` otherwise) |
| Rep app wiring | `app/rep_assistant/common.py`, `Home.py` | Plan cached per demo day; sidebar shows which plan cycle is in force; new page in the nav |
| Field leadership (C2) | `app/command_center/cc_data.py` (`territory_of`, `goal_gap`, `access_issues(territories=…)`), `pages/2_Field_leadership.py` | Territories from `ctx_v1` alignment (as of the decision date). New "Goal gap and access issues by territory" table for the latest cycle with published Rx, plus month detail |
| Quality (C5) | `pages/5_Quality.py`, `cc_data` (`scores_by_version`, `rule_baseline`, `safety_screen_scores`, `eval_gate_status`) | See the bullets above. Role: `ai_ops`, `admin` |
| Lineage (C6) | `pages/6_Lineage.py`, `cc_data` (`rules_lineage`, `source_register`, `assumptions`, `research_notes`) | Rules files: `config/calls_rules.yaml`, `territory_rules.yaml`, `formulary_rules.yaml`, `brand_rules.yaml`, and `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md` for note generation. Role: every internal role |
| Nav / About | `Home.py`, `pages/7_About.py` (renamed from `5_About.py` so it stays last), `cc_common.PAGE_ROLES` | New rows for Quality and Lineage |
| Run guide | `app/README.md` | Setup, start commands, demo logins, every page's user, decision and metric (metrics taken from BUSINESS_CASE §5) |
| Secrets | `.gitignore` | `.streamlit/secrets.toml` (was only in `.streamlit/.gitignore`) |
| Tests | `tests/test_followups.py` (22), `tests/test_apps_command_center.py` (14, new) | Real plan = data-spine plan; nothing before publication; plan HCPs without records hidden; own-territory goal view with Rx lag; Q2 goals invisible in February; P04's April PA policy invisible → posted-not-in-effect → in effect; PA view refuses another rep's HCP; territory page shows only the rep's own territory; goal gap lag and sums; eval gate reproduces REPORT.md; Quality caveat and missing-baseline text; Quality refused for `brand`; every cited `S###`/`RN…` resolves; PROPOSED and open-assumption flags; Lineage renders a source row for every role |

## Checks run

- `pytest -q`: 271 passed.
- `ruff check . && ruff format --check .`: clean.
- Both apps started with `streamlit run … --server.headless true`; `/_stcore/health` = ok for both.
- AppTest sweep (not committed): both reps × 4 demo dates (Jan 2, Mar 20, May 15, Jun 30) × 4 pages, and 5 roles × 8
  Command Center pages: 0 exceptions.
- **Not done:** a visual check in a browser. The in-app browser pane was hidden and its site check never finished,
  so I couldn't take screenshots. Layout is standard Streamlit tables/metrics; worth one look before the demo.

## Decisions taken alone (conservative)

1. **No plan → nobody**, instead of falling back to the old note-author rule. On today's data the real plan gives
   exactly the same HCP split as the old adapter (R01: H001, H002, H004, H006, H008, H012; R02: H003, H005, H007,
   H009, H011), so the demo doesn't change.
2. **Region = territory name** for the PA table, as the data spine does (its PROPOSED-A#T2).
3. **Goal gap is shown for the latest cycle with published Rx** (e.g. on Jun 30: Q2, April and May), sorted by
   territory ID. Revenue at risk sits beside the gap and is not subtracted from it (one open issue = a start at
   stake, not a start lost; CC worklog PROPOSED-A19).
4. **Eval gate is re-checked live** by loading the pure `check()` function from `scripts/eval_gate.py` (no file or
   model access) on the committed scorecards; if that fails, the page falls back to `runs/eval_gate/REPORT.md` and
   says so. The page reads only aggregate metrics from `runs/safety_screen/*/score.json`, not the per-case rows.
5. **"Open assumption" = any A# whose status doesn't start with "confirmed"** in ASSUMPTIONS.md, so "revised
   (interim)" items like A4/A6/A8 count as open. Stricter is safer for a lineage page.
6. Brand insights page left as it was (out of this task's list).

## Remaining limits (say these before someone else does)

- **Brand insights still uses the old region mapping** saved inside the insights run (Kira's
  `data/dashboard/territories.csv`). Fixing it needs a re-run of `scripts/run_insights.py --territories …` (model
  calls), so I didn't. Field leadership already uses the new alignment, so the two pages can disagree on which
  region an HCP is in until that re-run.
- **One rep per territory**, so a goal gap per territory *is* that rep's gap. It is a manager-only view and not
  ranked, which fits R1/R2, but the mentor should confirm managers may see it this way.
- **The rep only sees HCPs with notes in `approved_v2`** (6 of 16 for R01, 5 of 14 for R02 on the Q2 plan). The
  others are counted ("10 of them have no notes in this data set"), never shown. R03 (South) has no demo login and
  no approved notes.
- **Goals and PA data are fictional and mostly PROPOSED** (data-spine T1–T9, F1–F7). PA criteria are modeled on one
  public commercial policy whose Jan–Jun 2026 version is unconfirmed; the brief says so.
- **Quality:** no rule-based baseline exists (ROADMAP C5 asks for it); dev grew from 30 to 41 cases at v8; held-out
  was run for v2 and v9 only, while dev is at v11; held-out has 15 cases with 2 expected safety flags. No ablation
  (with/without each dataset) and no judge agreement yet (both C5 items).
- **Lineage parsing is a heuristic.** A comment block directly above a yaml key belongs to that key; child keys that
  cite nothing are folded into their parent. Note generation has no rules yaml, so the page reads
  `SYNTHETIC_DATA_AGENT.md` by heading; the generation prompts themselves cite no sources. `RN…` citations point to
  raw research notes that are not yet in the source register (the data-spine worklog asks the coordinator to
  register them).
- The Command Center login is still plain-text demo passwords; the Rep Assistant uses SHA-256 in the same ignored file.

## Follow-ups (not done here)

1. Re-run insights with the `ctx_v1` alignment so Brand insights and Field leadership agree on regions.
2. Score a rule-based baseline on dev and held-out so Quality can show "how much the model adds".
3. Register the `RN…` research rows in the source register; the Lineage page will then show them as sources.
4. Wire `runs/safety_screen` per-note results into the Drug-safety queue (trust-layer follow-up).
