# Development / held-out split

Decided by Candis, 2026-11-17. Split by **whole HCP history** (rule in docs/rules/EVAL_ANSWERS.md).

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

## 2026-12-10: mentor review applied to the golden set (approved_v4) — re-freeze needed (Kira)

26 notes in H001–H039 changed (SPEC v1.18; `docs/worklog/mentor-review-dec10-signoff.md`). The split is unchanged. The
H007 and H011 answers were updated for the printed-PI change (`changed_at` 2026-12-10). **Before any rerun**, a person
re-reviews the answers of the edited histories and re-freezes them with a new tag; the Dec 4 held-out result (74/80 on
approved_v3) then stays a record of the old set. Histories to re-review: dev H001, H003, H004, H005, H007, H011, H018,
H019, H023, H030, H031, H037, H039; held-out H016, H021, H025, H026, H028, H034, H038 (H012 changed back, no review needed).

## Added 2026-12-10: pilot_v6 (H040–H049) split (Kira asked Claude to choose; decided before the agent saw any note)

Split by whole history, pairing similar cases so each skill appears on both sides (gen-v6-1, mentor review coverage):

| Split | Histories | Pairs (dev ↔ held-out) |
|---|---|---|
| dev | H040, H041, H046, H047, H048 | pharmacist + plural safety mention (H040 ↔ H045 pharmacy staff + stopped therapy); group visit + NP question + metastatic mention (H041 ↔ H049 pathway + metastatic); in-service + PA cost question (H046 ↔ H042 NP safety report on video/in person); video visit + benefits check + corrected account (H047 ↔ H043 PA denied, appeal pending, missing follow-up); group presentation + unknown speaker + plural mention (H048 ↔ H044 tumor board + safety in passing + fellow's off-label question) |
| heldout | H042, H043, H044, H045, H049 | |

Held-out answers are written and frozen (new tag) before the recommendation agent runs on these histories.

## Freeze 2026-12-10 (`eval-freeze-20261210`)
- Covers every answer file in this folder, including the H001–H039 answers revised for the mentor's review and the
  new pilot_v6 answers H040–H049 (dev H040, H041, H046, H047, H048; held-out H042, H043, H044, H045, H049).
- pilot_v6 answers: drafted by Claude before any model run, checked by the independent data-reviewer subagent
  (2 errors and 13 warnings, all applied), then approved by Kira on the strength of that pass (spot-checked, not
  line by line). Review sheet: `REVIEW_DRAFTS_PILOT_V6.md`.
- Data: `data/pilot/approved_v4` (184 notes, 46 HCPs). Any later change to a held-out answer goes in CHANGELOG.md
  with the reason, and held-out results from before the change are reported as such.
- 2026-12-10: the first held-out run on approved_v4 (`batch-20261210-205646-heldout-v13`) stopped after 26 of 105
  cases because the computer's disk was full (OSError 28). Its outputs were not inspected or scored; the folder was
  moved to `runs/aborted/` and the full held-out set was rerun once from scratch.

## 2026-12-10: held-out run on prompt v15 (re-frozen eval-freeze-20261210b)

The four answer-key fixes after the v13 held-out run (CHANGELOG, 2026-12-10) were committed and tagged
`eval-freeze-20261210b` before this run. Prompt v15 was developed on dev only (v14 125/126, v15 126/126), then
run once on held-out: `runs/recommendation/batch-20261210-220618-heldout-v15`, **102/105**, safety 105/105 (main
agent alone: no misses on 16 positives, no unnecessary flags). Misses: H006-post-N01, H027-post-N01,
H035-post-N03 (action choices; answers unchanged). The v13 run (100/105 on the original key, 104/105 on the
corrected key) stays on record. Eval gate: baseline_v4 (v13) → baseline_v5 (v15) PASSED.
