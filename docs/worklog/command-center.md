# Worklog: Command Center (ROADMAP_V2 tier C, C1–C4)

Nov 24, 2026 (night), command-center session (Claude), branch `claude/command-center-1f5bd6`. Status: **proposal,
needs Candis's review.** Nothing here changes SPEC, ASSUMPTIONS or Kira's dashboard files.

## What I built

| Piece | File(s) | What it does |
|---|---|---|
| C1 insights pipeline | `scripts/run_insights.py`, `src/pfna/insights.py`, `prompts/insights_v1.md` | One Claude call per approved note (Claude Code backend, subscription; no API backend offered). Extracts themes: type (access barrier, objection, education need, competitor mention, safety theme, other), topic from a fixed list, short label, **speaker role**, a **verbatim evidence quote**, and an optional "office says resolved / still open" access update. Every output is validated (JSON, vocabularies, note ID, verbatim quotes); failures are saved as `incomplete`, never dropped. Aggregation applies **A14** (≥ 5 notes from ≥ 3 reps) and suppressed cells carry no counts |
| Saved run | `runs/insights/20261124-051344-claude-code/` | `manifest.json`, `extractions.jsonl` (raw output, errors, attempts, usage per note), `themes.json`, `aggregates.json` (A14 and demo threshold), `usage.json`, `SUMMARY.md` |
| App | `app/command_center/` (`Home.py`, `pages/1–5`, `cc_common.py`, `cc_data.py`) | Streamlit multi-page app, internal roles only. Run: `streamlit run app/command_center/Home.py` |
| C1 page: Brand insights | `pages/1_Brand_insights.py` | Theme counts by type/topic, month and region. **No note text, labels, rep IDs or HCP IDs** reach the page (dropped on load; a test checks no 6-word span of any note appears). Threshold switch: A14 (default) / labeled demo / custom |
| C2 page: Field leadership | `pages/2_Field_leadership.py` | Access issues (from the insights run) with status **only from records**: follow-up event → "handed off"; later note where the office states it → "office says resolved/still open"; nothing → "no follow-up logged (unknown)". Next to NBRx/TRx from `brand_v2`, as of a chosen date (lag respected). Revenue at risk (A10) with sliders and the formula on screen, labeled ESTIMATE. Follow-through days by territory (never by rep) |
| C3 page: Drug-safety queue | `pages/3_Drug_safety_queue.py` | Latest recommendation run per case; one item per flagged source record with verbatim evidence, minimum case elements documented/missing (A4), hours from interaction to flag, rep-recorded forward and "within 1 business day". Incomplete runs are queued for manual review. Cross-check: safety themes from the insights run that no queue item covers |
| C4 page: AI operations | `pages/4_AI_operations.py` | Latency and cost by stage, pass rate by batch (versions over time), projected cost for N reps per year with the formula on screen |
| About | `pages/5_About.py` | Audience, "reps have no access", who sees what, role table |
| Login | `cc_common.py`, `app/command_center/secrets.toml.example`, `.streamlit/.gitignore` | Demo role check from `[command_center.users]` in `.streamlit/secrets.toml` (git-ignored by `.streamlit/.gitignore`). Least privilege per page; a `rep` role is refused even if configured |
| Tests | `tests/test_insights.py` (32 tests) | Validation → incomplete, A14 suppression, no future notes, formulas, "status only from records", no eval/scenario reads, footer on every page, every page renders (AppTest), brand page shows no note text, login flow |

Every page has the one-line "who uses this and what decision it changes" and the footer
"Student prototype. Fictional HCPs, practices and data. Not affiliated with or endorsed by Novartis."

## Run cost and latency (insights run `20261124-051344-claude-code`)

| | Value |
|---|---|
| Notes | 44 (all of `data/pilot/approved_v2`, available by 2026-06-30); 44 complete, 0 incomplete, 1 speaker warning |
| Themes | 45; topics shown under A14: **0 of 23** (pilot has 2 reps); under demo threshold (≥ 2 notes, ≥ 1 rep): 11 of 23 |
| Model | `claude-sonnet-5-5` via `claude -p` (subscription; not billed per call) |
| Tokens | 109,077 in / 14,626 out (≈ 2,500 in, 330 out per note) |
| Cost-equivalent | $0.35 CLI-reported (≈ $0.008 per note); list-price upper bound $0.36 |
| Latency | median 5.7 s, max 8.5 s per note; 65 s wall with 4 workers |

For comparison (latest dev batch, Opus 5.5, v11): pre-call brief $0.054 and 18.7 s; after-call result $0.037 and 9.2 s.
The AI operations page projects 500 reps × 10 calls/week × 46 weeks at about **$21.7k per year (≈ $3.60 per rep per
month)**, model cost only, with the placeholders below.

A first full run (`20261124-050844`, not committed) had a prompt-loading bug: the loader split the prompt file at the
first mention of the `=== SYSTEM ===` marker, which was inside the documentation header, so a few documentation lines
were sent along with the real prompt. Fixed (marker must be on its own line), covered by a test, and the run was
redone. Two full runs gave 48 vs 45 themes: label output varies run to run.

## Assumptions proposed (not agreed; for Candis/mentor)

- **PROPOSED-A15: analytics taxonomy.** The topic lists in `prompts/insights_v1.md` (e.g. access barrier →
  prior_authorization, coverage_process, patient_out_of_pocket_cost, specialty_pharmacy, support_program_paperwork)
  are aggregation keys I designed from the pilot notes, not company categories. A real brand team would define them.
- **PROPOSED-A16: projection placeholders.** 10 documented calls per rep per week and 46 working weeks per year are
  unsourced placeholders on the AI operations page (editable, labeled). Needs a source or the mentor's figure.
- **PROPOSED-A17: demo threshold.** For the 2-rep pilot, a labeled demo view shows groups with ≥ 2 notes from ≥ 1 rep.
  It is never the default and every screen using it says "DEMO, below A14".
- **PROPOSED-A18: suppression also on trend cells.** A14 is applied to every cell (topic × month, topic × region), not
  only to the overall topic. Suppressed cells show no counts at all.
- **PROPOSED-A19: revenue at risk does not multiply by Rx volume.** One open access issue ≈ one patient start at stake,
  so the A10 estimate is issues × abandonment × value; Rx volume is shown beside it to prioritize. Multiplying would
  double count. Abandonment default 18% (range 10–49%) is reused from Kira's `app/dashboard_config.json` (Doshi et
  al. 2018, read from summaries, **not yet in the source register**).
- **PROPOSED-A20: access status from office statements.** A later note in which the office says an access problem is
  resolved or still open updates the status ("as reported by the office", speaker kept). It is the office's word, not a
  coverage decision. The latest record wins (H004: navigator said resolved in March, coordinator said still pending in
  April → "still open").
- Model choice: Sonnet 5.5 for extraction (cheaper, simple task). Not evaluated against Opus or Haiku yet.

## Limits (say these before someone else does)

- **Tiny pilot.** 44 notes, 2 reps, 11 HCPs. Under A14 the brand page correctly shows nothing; every trend in the
  demo view rests on 2–7 notes. The page proves the mechanism, not any insight.
- **Regions are a proposal and may expose reps.** Region = Kira's `data/dashboard/territories.csv` (pilot notes carry no
  territory). The data-spine session reports that this file splits reps and realigns territories by rep in
  `data/pilot/context/ctx_v1/` (not merged yet). If a region has one rep, a region cell *is* that rep's notes: A14's
  ≥ 3 reps rule suppresses it, but the demo threshold (≥ 1 rep) does not. Re-run with the agreed territory file after
  data-spine merges (`--territories`).
- **Labels are checked for evidence, not meaning.** Validation proves each quote is verbatim; it cannot prove the topic
  is right. Seen in this run: one note's "support program brochures" labeled `patient_materials`; N02 (H001) read as
  "still open" when the coordinator said they were "working through" questions.
- **Complementary suppression is not implemented.** Overall totals minus visible cells could reveal a suppressed cell.
- **Access status** has only `request_submitted` events in the data; outcomes come from office statements. No coverage
  decision is ever inferred.
- **Safety queue timing is simulated** (flag time = when the note became available). It reads recommendation runs only
  for cases that were run (dev/held-out batches), so not every note is screened. The trust-layer session's dual screen
  (`runs/safety_screen/`, PR #5) is not wired in yet.
- **Goal gap** needs the territory goals dataset (ROADMAP A2); the page says so instead of inventing goals.
- **ROI** is not shown: rep admin time has no source yet (BUSINESS_CASE §8a).
- Login is a demo (plain-text demo passwords in an ignored file, no hashing/SSO).
- Insights run uses only `data/pilot/approved_v2`. `gen-v5-1` and `smoke-1` (used by brand_v2) are not listed in
  `data/pilot/generated/APPROVED.md`, so I left them out (conservative).

## Follow-ups (not done here)

1. Re-run insights on the agreed territory alignment and on the larger approved note set once it exists.
2. Wire the trust-layer dual safety screen results into the safety queue.
3. Message Batches API for the nightly run (50% off list price) once API spend is approved; prompt caching of the
   stable system prompt.
4. Register the Doshi 2018 abandonment source; get the mentor's view on A15–A20.
5. Goal gap once territory goals exist; complementary suppression.

## Explain it to Candis

- **What it is:** a second, separate app for people inside the company, never reps. Each page names who uses it and
  what decision it changes: brand (themes), managers (open access issues × Rx), drug safety (flag queue), and ops
  (cost/latency).
- **How insights work:** Claude reads each note once and returns themes with a quote copied word for word; code checks
  every quote against the note, and anything that fails is kept as "incomplete" instead of disappearing.
- **Why the brand page is empty by default:** A14 needs 5 notes from 3 reps per group and the pilot has only 2 reps.
  That is the privacy rule working. A clearly labeled demo switch shows what it would look like at scale.
- **The dollar number:** open access issues × 18% chance the patient never starts × $100k (A10), shown with sliders
  and the formula, labeled ESTIMATE. Rx volume ranks where to act; it isn't multiplied in.
- **What it cost:** the whole 44-note insights run took about a minute and about $0.35 of subscription-equivalent
  tokens (under a cent per note). At 500 reps, model cost projects to roughly $22k a year with placeholder call volumes.
