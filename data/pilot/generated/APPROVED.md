# Approved synthetic-data runs

These four run folders hold the **human-approved** pilot data (H002–H009). Everything in `archive/`
is an earlier or superseded iteration kept only as a record; do not use it as data.

| Run | Histories | Scenario file at the time | Generator / reviewer prompt | Approved by |
|---|---|---|---|---|
| `20261115-162605` | H002 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-162747` | H003 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-165631` | H004 | `data/scenarios/pilot_v1.yaml` | v2 / v2 | KJ, 2026-11-15 |
| `20261115-170751` | H005–H009 | `data/scenarios/pilot_v2_draft.yaml` (now `pilot_v2.yaml`) | v3 / v2 | KJ, 2026-11-15 |

Notes:
- Six approved notes (H002-N01–N03, H005-N01, H007-N03, H009-N03) were reworded by hand on
  2026-11-16 to remove meal and in-service mentions (A7, SPEC v1.4). The edits are logged in each
  run's `review_log.csv`. New generations use generator v5 / reviewer v3, which prevent this.
- Each run's evidence (manifest, raw model output, checks, reviewer output, `SUMMARY.md`) is in
  `runs/generation/<same run_id>/`. The CSVs here are what the app may read; `runs/` never is.
- The scenario plan `pilot_v2_draft.yaml` was renamed `pilot_v2.yaml` on 2026-11-17 after approval;
  old manifests keep the old name.
- How runs are made and reviewed: `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`.
