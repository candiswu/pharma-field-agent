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

## Added 2026-11-18: H011, H012 → dev (Kira)

Kira reviewed and approved the 11 answers (`team-reviewed`, reviewer Kira) and put both histories in **dev**. Adding
to dev doesn't touch the frozen held-out set. H011 stays dev-only while its drug-safety relay event (H011-E02) has no
source (mentor question Q14). H012 could move to held-out later only with Candis's agreement and a new freeze tag.
Data: run `20261118-091800` from `kira/pilot-notes-nov15`, built into `data/pilot/approved_v2/`.
