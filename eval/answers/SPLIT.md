# Development / held-out split

Decided by Candis, 2026-11-17. Split by **whole HCP history** (write-eval-answers skill).

| Split | Histories | Notes |
|---|---|---|
| dev | H001 (SPEC §9 worked example, Dr. Chen), H002, H003, H004, H005, H007 | H004 and H005 (both access / unclear) kept together |
| dev (when approved) | H010 (second competitor case) | gives dev a competitor case |
| heldout | H006, H008, H009 | do not run the recommendation agent on these until their answers are frozen (frozen Nov 17 with tag `eval-freeze-20261117`, ahead of the Fri Nov 20 mentor review — Candis) |

Already run: only H001 (8 runs in `runs/recommendation/`, prompts v0 and v1). Its expected behavior was
written in SPEC §9 before any run, so it still counts as a dev case with pre-specified answers.

New histories generated later get assigned here **before** the agent sees them.

Why freeze first: the held-out score is only honest if the expected answers are final before anyone sees the agent's held-out output. See `docs/PROJECT_GUIDE.md` §11.

## Pending (2026-11-18): H011, H012

Draft answers (11 cases, `review_status: draft`, `split: unassigned`) written by Claude at Kira's request **before**
the recommendation agent has run on these histories. `run_eval_cases.py` selects only `dev`/`heldout`, so these can't
run by accident. **Candis decides the split.** Recommendation: H011 → dev (its drug-safety relay event H011-E02 has no
source; mentor question Q14). H012 → dev, or held-out with a new freeze tag. The data lives on `kira/pilot-notes-nov15`
(run `20261118-091800`) and must be added to `APPROVED_RUNS` in `scripts/build_input_set.py` once the branches meet.

