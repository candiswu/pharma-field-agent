# Design and review records

The reasoning behind decisions, and the sign-offs on every batch of synthetic data. Other documents cite these
files (the assumptions register, the data scenarios, the spec's change log), so they stay as written. They are
records, not current guidance: for that, start at the [README](../../README.md).

## Data sign-offs (a person reviewed every generated batch before it was used)

| File | What it records |
|---|---|
| [`gen-v5-1-review.md`](gen-v5-1-review.md) | Review sheet for batch `gen-v5-1` (100 notes, 18 follow-up events) |
| [`gen-v5-1-kira-signoff.md`](gen-v5-1-kira-signoff.md) | Edits to `gen-v5-1` after the mentor's review, approved by Kira |
| [`gen-v6-1-signoff.md`](gen-v6-1-signoff.md) | Sign-off for pilot_v6 (doctors H040–H049) |
| [`gen-v7-signoff.md`](gen-v7-signoff.md) | Sign-off for pilot_v7 (doctors H050–H077, six more reps) |
| [`mentor-review-dec10-signoff.md`](mentor-review-dec10-signoff.md) | The mentor's Dec 2 review applied to all data in use |

## Design records (the reasoning behind assumptions and rules)

| File | What it records |
|---|---|
| [`data-spine.md`](data-spine.md) | CRM calls, territory and formulary data: rules and assumption A30 |
| [`command-center.md`](command-center.md) | Back-office app design: assumptions A15–A20 |
| [`rep-assistant.md`](rep-assistant.md) | Rep app design: assumptions A21–A23 |
| [`trust-layer.md`](trust-layer.md) | Second, independent safety check and the evaluation gate: assumptions A24–A29 |
| [`safety-stress.md`](safety-stress.md) | Safety stress test (hard cases and decoys): assumptions A31–A34 |
| [`2026-12-11_scale_reps.md`](2026-12-11_scale_reps.md) | Scaling the pilot from 3 to 9 reps: assumption A39 |
| [`2026-12-11_segments_review.md`](2026-12-11_segments_review.md) | Doctor segments (potential × adoption): assumption A38 |
| [`2026-12-11_demo_readiness.md`](2026-12-11_demo_readiness.md) | Demo-readiness review and fixes (SPEC v1.31) |
| [`2026-12-11_final_review.md`](2026-12-11_final_review.md) | Final review before submission and fixes (SPEC v1.32) |
