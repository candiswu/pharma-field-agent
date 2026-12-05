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

## Added 2026-11-23: pilot_v5 (H015–H039) split (Candis)

Decided by Candis on 2026-11-23, before the recommendation agent has seen any of these histories. Similar
histories were paired so that each skill appears on both sides.

| Split | Histories |
|---|---|
| dev (12) | H015, H017, H018, H019, H023, H029, H030, H031, H033, H036, H037, H039 |
| heldout (13) | H016, H020, H021, H022, H024, H025, H026, H027, H028, H032, H034, H035, H038 |

Answers are not written yet. They will be drafted, reviewed by Candis and then the mentor, and the held-out set
frozen with a new `eval-freeze-YYYYMMDD` tag **before** the agent runs on any of these histories. Data:
run `gen-v5-1` (`data/pilot/generated/gen-v5-1/`), not yet approved.

**Update 2026-12-03 (Kira):** gen-v5-1 approved and built into `data/pilot/approved_v3`. All 125 answers drafted by
Claude before any agent run on these histories, checked and independently reviewed; decisions by Kira at the top of
`REVIEW_DRAFTS_PILOT_V5_HELDOUT.md`. Status `draft`: Candis reviews next, then the held-out set is frozen with a new
tag. The held-out runners check every answer file against a freeze tag (`scripts/eval_freeze.py`), so these cannot
run before that. Dev runs on the 60 dev answers started 2026-12-03. H022-post-N02 and H022-pre-0501 were
`ambiguous` until Dec 4; decided then (question 24, SPEC v1.16) and scored like the rest.

**Frozen 2026-12-04 (Kira), tag `eval-freeze-20261204`.** Kira reviewed all 65 held-out answers case by case
(walkthrough with Claude); status `team-reviewed`. Candis agreed to freeze without her own review; the mentor
said no second check is needed (S060). The 60 dev answers stay `draft` (independently AI-checked; dev answers may
still be corrected, with a CHANGELOG entry). No agent had run on any held-out pilot_v5 history before this tag.
