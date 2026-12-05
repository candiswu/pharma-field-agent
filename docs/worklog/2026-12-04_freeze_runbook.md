# After the freeze: run everything on approved_v3 (runbook)

Kira + Claude, 2026-12-03 · **PROPOSED** order of work for Fri Dec 4 / Sat Dec 5, once Candis has reviewed the
pilot_v5 answers. Everything runs on the Claude subscription (`claude-code` backend): **no API credits**
(last dev run: 41 cases in ~2 min). Each command that calls a model asks for permission first.

Why this order: held-out answers must be frozen **before** anyone sees the agent's output on those doctors
(write-eval-answers rule; `scripts/eval_freeze.py` now enforces it per file), and each held-out set is run **once**.

## 0. Put the answers in place (needs Kira's OK; `eval/answers/` is ask-first)

- Copy the 65 held-out drafts (`heldout_v5/drafts/`) and the 60 dev drafts (`dev_v5/drafts/`) into `eval/answers/`;
  set `review_status` (`team-reviewed`; the H022 pair is decided since Dec 4, Q24), `reviewer`, `reviewed_at`.
- `eval/answers/SPLIT.md`: pilot_v5 answers written, reviewed and frozen; data `approved_v3`.
- `eval/answers/CHANGELOG.md`: new-answer entry with the decisions (H022 decided Dec 4 with `safety_also_acceptable`, H032 `safety_also_acceptable`,
  H027 status, MI-only routing), and a note that H008-post-N03's logged Nov 22 taxonomy fix is re-frozen by this tag.
- Review sheets: `eval/answers/REVIEW_DRAFTS_PILOT_V5_HELDOUT.md` and `…_DEV.md` (like the H011–H012 one).

## 1. Freeze

```
pytest -q && git add eval/answers && git commit -m "Freeze pilot_v5 held-out answers"
git tag eval-freeze-20261204
```

## 2. Dev runs (may be repeated; tuning happens here)

```
python scripts/run_eval_cases.py --split dev --data-dir data/pilot/approved_v3 --backend claude-code --workers 4
python scripts/run_eval_cases.py --split dev --data-dir data/pilot/approved_v3 --backend claude-code --workers 4 --prompt-version v12
python scripts/score_eval.py runs/recommendation/<each dev batch>
python scripts/run_safety_screen.py run --split dev --data-dir data/pilot/approved_v3 --backend claude-code --workers 4
python scripts/run_safety_screen.py score runs/safety_screen/<dev run>
```

101 dev cases (41 old + 60 new). If a dev case fails because the *answer* is wrong, fix the answer and log it in
CHANGELOG (dev only). Held-out answers never change after the freeze.

## 3. Held-out runs (once)

Decide first which prompt is the default: **v11** (current) or **v12** (brand pack; same 41/41 on dev). Run held-out
once with that prompt:

```
python scripts/run_eval_cases.py --split heldout --allow-heldout --data-dir data/pilot/approved_v3 --backend claude-code --workers 4
python scripts/score_eval.py runs/recommendation/<heldout batch>
python scripts/run_safety_screen.py run --split heldout --allow-heldout --data-dir data/pilot/approved_v3 --backend claude-code \
    --heldout-rerun-reason "new pilot_v5 held-out histories frozen 2026-12-04 (eval-freeze-20261204)"
python scripts/run_safety_screen.py score runs/safety_screen/<heldout run>
```

80 held-out cases (15 old + 65 new), all scored.

## 4. New eval-gate baseline

Case counts changed (approved_v2 → v3), so the old baseline is not comparable (`require_same_case_counts`).
Build a new baseline scorecard from steps 2–3 (`scripts/eval_gate.py scorecard …`) and commit it. The thresholds
(A29) still need Candis's explicit agreement (SPEC §10).

## 5. Command Center data

```
python scripts/run_insights.py --backend claude-code --data-dir data/pilot/approved_v3 --workers 4
```

## 6. Switch the apps to approved_v3

`src/pfna/followups.py` `DEFAULT_DATA_DIR` and `app/command_center/cc_data.py` `DATA` → `data/pilot/approved_v3`;
About page text; then `pytest -q`, and open both apps (`streamlit run …`) to check Today, Visit prep, Log a call,
the safety queue and Field leadership with the 25 new doctors (rep R03 = South).

## 7. Then the dashboard

Rebuilt from the new runs (memory: dashboard is real, not mock; refreshed when new data is saved).
