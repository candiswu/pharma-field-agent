# Approved synthetic-data runs

These six run folders hold the **human-approved** pilot data (H002–H009, H011–H012, H015–H039). Everything in `archive/`
is an earlier or superseded iteration kept only as a record; do not use it as data.

| Run | Histories | Scenario file at the time | Generator / reviewer prompt | Approved by |
|---|---|---|---|---|
| `20261115-162605` | H002 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-162747` | H003 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-165631` | H004 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-170751` | H005–H009 | `data/scenarios/pilot_v2_draft.yaml` (now `pilot_v2.yaml`) | v3 / v2 | KJ, 2026-11-15 |
| `20261118-091800` | H011–H012 | `data/scenarios/pilot_v3.yaml` | v5 / v3 | KJ, 2026-11-18 |
| `gen-v5-1` | H015–H039 | `data/scenarios/pilot_v5.yaml` | see `runs/generation/gen-v5-1/` | KJ, 2026-12-03 |

Notes:
- Six approved notes (H002-N01–N03, H005-N01, H007-N03, H009-N03) were reworded by hand on
  2026-11-16 to remove meal and in-service mentions (A7, SPEC v1.4). The edits are logged in each
  run's `review_log.csv`. New generations use generator v5 / reviewer v3, which prevent this.
- Each run's evidence (manifest, raw model output, checks, reviewer output, `SUMMARY.md`) is in
  `runs/generation/<same run_id>/`. The CSVs here are what the app may read; `runs/` never is.
- The scenario plan `pilot_v2_draft.yaml` was renamed `pilot_v2.yaml` on 2026-11-17 after approval;
  old manifests keep the old name.
- How runs are made and reviewed: `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`.
- H011–H012 (2026-11-18) test A11 (SPEC v1.7, defined on `kira/rec-agent`). Seven records were edited on review
  (reasons in that run's `review_log.csv`). **H011-E02 is not source-backed** (no source shows drug safety using a
  rep for follow-up): keep H011 out of the held-out set until the mentor answers ASSUMPTIONS Q14. Realism research:
  sources S019–S023. The run's scenario sha differs from commit `d6c886a` only in comment/`status:` lines.
- gen-v5-1, **2026-12-04 name fix (Kira):** H015 Dr. Priya Raman → **Dr. Anjali Desai** and H019 Dr. Elena Vasquez →
  **Dr. Carmen Ruiz**: their full names duplicated H005 and H007. Only those 9 records changed (logged in the run's
  `review_log.csv`); approved_v3 rebuilt, every other record byte-identical; ctx_v1 and brand_v3 rebuild unchanged.
  Found by `scripts/validate_data.py`.
- gen-v5-1 (H015–H039, approved 2026-12-03): 100 notes, 18 follow-up events. 39 records were edited after the
  professor's review (2026-12-02, `docs/meetings/2026-12-02/professor_pilot_v5_review.md`) and 6 more on Candis's
  independent review (D3, `docs/worklog/gen-v5-1-review.md`); before/after for each in
  `docs/worklog/gen-v5-1-kira-signoff.md`. H023-E02 is rejected (the rep cannot see medical-team records, A1), so
  the approved set has 17 of its 18 events. H020-N01 is site-level (no HCP). Approved input set: `approved_v3`
  (`python scripts/build_input_set.py --set v3`).
