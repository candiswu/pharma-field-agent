# For Candis: what's on `kira/rec-agent` and what needs you

From Kira, November 17, 2026. Start here. Everything is on the branch `kira/rec-agent` (based on your
`candis/recommendation-agent`); nothing is merged into your branch or `main`.

```bash
git fetch origin
git switch kira/rec-agent      # first time: git switch -c kira/rec-agent origin/kira/rec-agent
pytest -q                      # 68 tests, no model calls
```

## Your to-do list

| # | What | Why it needs you | How |
|---|---|---|---|
| 1 | **Run the held-out cases once with prompt v9** and compare with v2 (13/15) | v3–v9 were built from dev failures, so only held-out can show they generalize. The default prompt stays **v2** until you decide | `python scripts/run_eval_cases.py --split heldout --backend claude-code --allow-heldout --prompt-version v9 --workers 4`, then `python scripts/score_eval.py runs/recommendation/<batch>` and `python scripts/render_review.py runs/recommendation/<batch>` |
| 2 | **Decide on adopting v9** as the default (`prompt_version` default in `src/pfna/runner.py` and the scripts) | Your call as owner of the agent | After #1 and a manual read of the held-out `REVIEW.md` |
| 3 | **Answer R6:** should `eval/answers/H005-post-N02.json` also accept `provide_requested_resource` (sharing patient support / affordability information; handled by rep or patient support)? | The answer files are yours. H004-post-N01 already accepts the patient support sheet as `provide_requested_resource`; the model chose it in 2 of 12 runs | If yes: edit the answer and log it in `eval/answers/CHANGELOG.md` |
| 4 | **Check the A11 decision is recorded the way we agreed** | We decided it together; I wrote it up | SPEC v1.7 (change log, §7, §12), `docs/ASSUMPTIONS.md` A11 + question 14, answer `H003-pre-0515` + `eval/answers/CHANGELOG.md`. Held-out answers are unchanged (identical to tag `eval-freeze-20261117`) |
| 4b | ~~Review the draft answers for H011–H012 and assign their split~~ **Done by Kira 2026-11-18**: reviewed, both histories in **dev** (held-out untouched). Inputs: new `data/pilot/approved_v2` (v1 frozen). Dev v8 on 41 cases: 40/41 twice; see INVESTIGATION §11 | — | Optional: check `eval/answers/CHANGELOG.md` (2026-11-18) |
| 5 | **Friday mentor questions** (added) | — | ASSUMPTIONS Q14 (A11; would drug safety ever ask a rep to relay a message?); do companies want AE details in call notes or a separate form + "AE reported" marker (sources S019–S023 on `kira/pilot-notes-nov15`)?; H006 "potential vs unclear"; are "no requests" findings and "was it done but not recorded?" questions useful (filler)?; may a rep bring up trial design again at a later visit if the HCP asked before? |

## What changed, in one minute

- **Why the failure kept moving:** the answer keys and scorer used rules the prompt never stated. Prompts v3–v7
  add them one at a time (clarify criterion, observation speaker, clarify is the rep's, plain-string objectives,
  forwarded safety stays in `safety`, no persuasion, A5 scope, rep's own actions, pathway after forwarding).
  v8 then makes the answers shorter and the schema compact.
- **Manual review matters:** v6 scored 30/30, but reading it found a **persuasion objective** (H007-pre-0415) and the
  safety pathway asking to forward an already-forwarded report. Both had been in most runs since v2. v7 fixes them.
- **Dev results:** v2 29/30 ×2 · v7 29/30 and 30/30 · **v8 (= v7 + speed/cost) 30/30 twice, 0 safety misses, 0 repairs,
  0 quality flags, 22% cheaper and 23% shorter answers than v7** (INVESTIGATION §10). Your PROJECT_GUIDE §15 item
  "Shorten the output" is done in v8 on dev. **v9** (= v8 + after-visit pathway fix after forwarding): **41/41 twice** on dev
  including the new A11 histories H011–H012 (INVESTIGATION §11).
- **Code fixes (no behavior change on the subscription):** retries with backoff for failed calls (`--retries`),
  truncation detection on both backends, API `max_tokens` 2000 → 8000 (20% of answers were longer than 2000),
  parallel eval (`--workers 4`: 30 cases in ~1.6 min instead of ~7).
- **New review tools:** `scripts/render_review.py` (readable `REVIEW.md` per batch) and `scripts/quality_flags.py`
  (heuristic flags at the top of each review page).

## Where to read more

| File | What |
|---|---|
| [`INVESTIGATION_KIRA.md`](INVESTIGATION_KIRA.md) | Full investigation, every run, open questions (§7, §9), speed/cost (§10) |
| [`CHANGES_KIRA.md`](CHANGES_KIRA.md) | Every commit on this branch: files, what, why |
| [`../ARCHITECTURE.md`](../ARCHITECTURE.md) | Diagrams of both agents, scalability review, feedback log F1–F30 |
| `runs/recommendation/batch-20261117-194328-dev-v6/MANUAL_REVIEW.md` | The manual review that found the persuasion problem |
| `runs/recommendation/batch-20261118-153512-dev-v9/REVIEW.md` | Latest v9 outputs (41 cases), readable |
