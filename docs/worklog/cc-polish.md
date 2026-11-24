# Worklog: Command Center polish (regions, dual safety check, rule baseline, lineage keys)

Nov 24, 2026 (night), session `cc-polish`, branch `claude/happy-yonath-25028e`. Status: **proposal for review**.
Nothing here changes SPEC, ASSUMPTIONS, BUSINESS_CASE, ROADMAP, CLAUDE.md, the source register, data, prompts or
eval answers. One model run (insights, subscription via `claude -p`); no paid API calls.

## Explain it to Candis (5 bullets)

- **Brand and Field leadership now agree on regions.** The insights run was redone with the data spine's territory
  alignment (ctx_v1). In the old run, 28 of 45 themes sat in a different region than the Field leadership page put
  the same HCP. In the new run: 0 of 47. The old run is kept; the app reads the newest one by default.
- **The drug-safety queue shows both safety checks side by side.** For every note: what the main assistant said, what
  the keyword rules said, what the small model said, which one fired, and what the queue does. If one check flags and
  the other doesn't, the note is "unclear, review needed" and a person decides. A failed check is "incomplete:
  manual review", never "no concern".
- **We can now say how much the model adds.** A rule-based baseline (keywords only, no model, free, instant) answered
  the same test cases and was scored by the same scorer. On held-out it passes 6 of 15 cases; the model passes 13 of
  15. That 47-point gap is the honest answer to "couldn't you do this with keyword rules?"
- **The baseline also shows why we need a model for safety.** On held-out, the keyword rules missed "her heart feels
  like it's racing" (a real potential event) and over-flagged a nurse's general side-effect education question. The
  models got both right.
- **Lineage now shows real sources.** Rules that cited raw research-note keys (`RN1-11`…) now show the registered
  source they map to (`S039`…), with the caveat from the key map (e.g. "version for Jan–Jun 2026 unconfirmed").

## What changed

| Task | File(s) | Change |
|---|---|---|
| 1. Insights regions | `scripts/run_insights.py` | `--territories` now defaults to `data/pilot/context/ctx_v1` (a context-set folder → alignment + territory names, **as of `--as-of`**, via `pfna.context`). A CSV with `hcp_id,territory` still works. Manifest records `territories_source` |
| | `runs/insights/20261124-053937-claude-code/` | New run (kept next to `20261124-051344-claude-code`). `latest_run()` already picks the newest non-mock run, so every page reads it by default |
| | `pages/1_Brand_insights.py` | Caption says which mapping the run used ("same as Field leadership") |
| 2. Dual safety check | `cc_data.screen_notes`, `post_run_by_note`, `dual_check` | Per note: main assistant's safety result (its after-call run on that note), rules layer, classifier layer, combined screen, which layer fired, queue decision. Reads only `runs/safety_screen/*/notes/*.json` (runtime output), never `score.json` case rows (they hold the answer key's expected level) |
| | `pages/3_Drug_safety_queue.py` | New metric "notes sent to review by either check", a "second screen" column on the flag table, a "Two independent checks per note" table (toggle: only notes needing review), "why the checks disagree" expanders with the rule hit and the classifier's reason, and the held-out caveat (2 cases with an expected flag) |
| 3. Rule baseline | `scripts/baseline_rules.py` (new) | `baseline-rules-v1`: keyword families → SPEC action types and A8 handlers; safety = the trust layer's `rule_screen` (rules-v1); pre-call open items from access/resource keywords with status only from follow-up events. Case list and run fields come from the reference model batch's saved `input.json`, records through `pfna.retrieval.select_records`. **Never reads eval/** (refuses an eval path). Outputs are validated with the runtime schemas; non-verbatim excerpts → `incomplete` |
| | `runs/baseline/batch-…-dev-…`, `batch-…-heldout-…` | Saved runs, scored with the unchanged `scripts/score_eval.py` (the scorer reads eval/, as it does for model batches) |
| | `cc_data.rule_baseline`, `baseline_comparison`; `pages/5_Quality.py` | Reads `runs/baseline` (was: looked for baseline batches in `runs/recommendation`). Per split: pass-rate metrics (baseline / model / "model adds") and a per-check table against the model batch the baseline was run on |
| 4. Lineage | `cc_data.citation_key_map`, `rules_lineage(key_map=…)`; `pages/6_Lineage.py` | Parses the "Citation key map" table in `research/notes/2026-11-24_researcher_runs.md`. `RN…` keys resolve to `S###`; the table shows "sources" and "cited as" (`RN1-11 → S039`); expanders show the register row plus "cited as `RN1-11` (caveat)". Unmapped keys would still show as raw notes |
| Tests | `tests/test_insights.py` (+2), `tests/test_apps_command_center.py` (+13, 1 updated), `tests/test_baseline.py` (new, 7) | ctx_v1 map as-of; default run regions = Field leadership; old run kept; dual-check decisions (disagree → unclear, both flag → higher, failure → incomplete, main not run → partial); every saved note covered; no answer-key fields; safety page caveat; baseline both splits and below model; baseline deterministic, verbatim, no future records, zero cost; cases never from eval; every `RN` key resolves to a registered source; Lineage page shows `S039` cited as `RN1-11` |

## Run cost and latency

| | Insights run `20261124-053937-claude-code` | Rule baseline (dev + held-out) |
|---|---|---|
| Inputs | 44 notes (`approved_v2`, available by 2026-06-30); 44 complete, 0 incomplete, 1 speaker warning | 41 + 15 cases |
| Output | 47 themes; under A14 0 of 24 topics shown; demo threshold 11 of 24 | 56 saved runs, 0 incomplete |
| Model | `claude-sonnet-5-5` via `claude -p` (subscription; not billed per call) | none |
| Tokens | 109,077 in / 14,320 out | 0 |
| Cost-equivalent | $0.26 CLI-reported (list-price upper bound $0.36) | $0 |
| Latency | median 5.8 s, max 9.7 s per note; 65 s wall, 4 workers | < 1 ms per case |

Run-to-run variation: the previous run had 45 themes / 23 topics, this one 47 / 24 (labels vary, as noted in
`command-center.md`).

## Baseline vs model (same cases, same inputs, same scorer)

| Split | Check | Rule baseline | Model | Model adds |
|---|---|---|---|---|
| dev (41; model = v11, Opus 5.5) | **Passed every check** | 20/41 (49%) | 41/41 (100%) | **+51 pts** |
| | Safety result correct | 36/41 | 41/41 | +12 |
| | Required actions present (after call) | 23/32 | 32/32 | +28 |
| | Only acceptable actions (after call) | 21/32 | 32/32 | +34 |
| | Required evidence cited | 36/41 | 41/41 | +12 |
| | Open items with right status (pre-call) | 4/9 | 9/9 | +56 |
| held-out (15; model = v9) | **Passed every check** | 6/15 (40%) | 13/15 (87%) | **+47 pts** |
| | Safety result correct | 12/15 | 13/15 | +7 |
| | Required actions present (after call) | 7/12 | 12/12 | +42 |
| | Only acceptable actions (after call) | 10/12 | 12/12 | +17 |
| | Required evidence cited | 14/15 | 15/15 | +7 |
| | Open items with right status (pre-call) | 1/3 | 3/3 | +67 |

Held-out safety errors of the baseline: **missed** H006-post-N03 ("heart feels like it's racing"), **unnecessary flag**
H006-post-N01 (nurse's general side-effect education question), wrong level H006-pre-0415. Full per-case lists:
`runs/baseline/*/SCORE.md`.

Process: the keyword lists were written once from the SPEC action vocabulary, run on dev, then on held-out **once**,
with no change after either run. Every case is speaker-correct and handler-correct by construction (the baseline
quotes whole sentences and attributes them to the note's own speaker), so those two checks don't separate the two.

## Remaining limits (say these before someone else does)

- **Tiny held-out set.** 15 cases, 2 with an expected safety flag (1 distinct event). The +47 points and the safety
  comparison are directional, not proof.
- **Different scoring dates.** The model batches' `score.csv` were written when they ran (v9 held-out on Nov 18, v11
  dev on Nov 23); the baseline was scored tonight against the current answers. If an answer changed in between, the
  comparison is slightly off. I did not re-score the model batches (`runs/recommendation/` is outside my scope);
  `python scripts/score_eval.py <batch>` would refresh them.
- **Held-out model is prompt v9**, dev is v11; there is still no v11 held-out run (trust-layer follow-up).
- **The baseline's safety rules saw dev.** They are the trust layer's rules-v1, written after reading the dev notes,
  so its dev safety score (36/41) is optimistic. Held-out is the fair comparison.
- **The baseline is deliberately simple.** A stronger rule system (negation handling, more synonyms) would narrow the
  gap. It answers "what do keywords alone give you", not "the best possible non-AI system".
- **Dual check per note uses the main assistant's after-call run on that note.** Pre-call runs (which look across the
  history) are not shown per note. When both checks flag at different levels, the higher level wins (trust-layer
  PROPOSED-A#S2, not agreed yet). The safety screen was run on the 44 pilot notes only, not on pilot_v5.
- **Regions are still a proposal.** ctx_v1's alignment rests on PROPOSED data-spine rules (T1–T9) and one rep per
  territory, so a region cell is one rep's notes; A14 (≥ 3 reps) suppresses all of them, the demo threshold does not.
- **Not done:** a visual check in a browser (no Command Center login secrets in this worktree). AppTest sweep: 8
  pages × 5 roles, 0 exceptions.

## Checks run

- `pytest -q`: 294 passed. `ruff check . && ruff format --check .`: clean.
- AppTest sweep (not committed): Home + 7 pages × roles admin, brand, field_leadership, drug_safety, ai_ops → 40
  runs, 0 exceptions.

## Follow-ups (not done here)

1. Re-score the v11 dev and v9 held-out model batches with today's answers so both sides share one scoring date.
2. Run the dual screen and the baseline on pilot_v5 once its answers are frozen (more and harder safety cases).
3. Get the mentor's view on PROPOSED-A#S2 (higher level wins when both checks flag) for the queue.
