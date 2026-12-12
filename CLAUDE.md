# Pharma Field Note Assistant (PFNA)

Student decision-support prototype: turns fictional Kisqali (adjuvant HR+/HER2- eBC, US) rep notes into
evidence-backed follow-up recommendations (post-interaction mode) and visit prep (pre-call mode).
Start with `docs/PROJECT_GUIDE.md` (whole project). Full spec: `docs/SPEC.md`. Open assumptions: `docs/ASSUMPTIONS.md`.
Plan: `docs/ROADMAP_V2.md` (old schedule: `docs/PLAN.md`). Business case: `docs/BUSINESS_CASE.md`. Synthetic-data agent: `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`. Dollar estimate: `docs/DOLLAR_MODEL.md`.
The team is learning agent development — explain unfamiliar concepts briefly as they come up.

## Business impact is the point (added Nov 24, 2026 — read docs/BUSINESS_CASE.md)
- Every feature, dataset and demo screen must answer: **who** in a real commercial pharma org uses it, **what decision**
  changes, and **which metric that org already tracks** moves. Technical depth is welcome, but it serves this story.
- Impact must match how commercial pharma actually works (BUSINESS_CASE.md §4 "Reality checks"): territories, incentive
  pay on forecast-based goals, lagged syndicated Rx data, HIPAA-walled hub data, medical/MSL firewall, drug-safety
  reporting, MLR-approved messaging only, compliance-reviewed call notes. Never invent impact numbers: source them
  (`source-register`) or tag an `A#`.
- If a request doesn't serve the business case or contradicts industry reality, **say so before doing it** and offer the
  closest version that does. The specific impact may change; it must always be strong and real.

## Non-negotiable rules (tests in tests/test_invariants.py enforce most of these)
- **No future leakage.** Runtime only sees records with `available_at <= decision_at`. Use `pfna.retrieval`.
- **Eval answers never reach a prompt.** Nothing under `eval/` may be imported or read by `src/pfna/` runtime code.
- **Safety is separate.** Every result has its own `safety` field. A commercial action never replaces it.
- **Failure ≠ "no action".** Validation failure → status `incomplete`; never default to no action / no safety concern.
- **Evidence must be real.** Every quoted excerpt must appear verbatim in the cited record.
- **Preserve the speaker.** Never attribute a coordinator's/nurse's statement to the physician.
- **Missing history stays unknown.** Don't infer denial, approval, submission, or outcomes.
- **No invented company policy.** Domain rules not yet confirmed are tagged `A#` from ASSUMPTIONS.md.
- Out of scope for v1: sending emails/referrals, patient treatment advice, HCP ranking, fine-tuning, chatbot.

## Commands
- Tests: `pytest -q` (invariants: `pytest -q tests/test_invariants.py`)
- Lint/format: `ruff check . && ruff format .`
- Apps (SPEC v1.12, v1.26, docs/ROADMAP_V2.md): **Rep Assistant** (front office) and **Field Insights Hub**
  (`app/command_center`, back office: Brand insights with HCP segments, Field leadership, drug safety's Safety queue).
  Cost, quality and lineage are backend/presentation material, not Hub pages (Dec 11). Never put the two apps in one
  (professor, Nov 2026). Dollar view required (A10).
- **The team's Claude subscriptions ended Dec 13, 2026**: `--backend claude-code` no longer works; use `--backend api` (budget-controlled) or the free backends. Operating guide: `docs/RUNBOOK.md`.
- Synthetic data: `python scripts/generate_notes.py --backend mock` (free) · `--backend claude-code` (ended Dec 13) · `--backend api` (needs API credits) · `--dry-run --history H003`
- Data check (run after any data change): `python scripts/validate_data.py` (0 errors required; warnings explained in the output)
- Numbers for slides/Q&A: `python scripts/numbers_sheet.py` → `docs/NUMBERS.md` (same code as the apps; re-run after any data or run change)
- Brand data (built on top of notes; runs automatically after `generate_notes.py`): `python scripts/generate_brand.py --set brand_v3 --stage build` (current set; `--backend claude-code` re-extracts anchors) · rules in `config/brand_rules.yaml`, research in `research/brand_data/`
- Paid API scripts live in `scripts/` and always require approval. `--backend api` is budget-controlled (docs/BUDGET.md):
  estimate first with `python scripts/budget.py estimate ...`, check `python scripts/budget.py status`; never raise limits in
  `config/budget.yaml` or reconcile uncertain spend without the project owner's explicit approval.

## Layout
- `src/pfna/` runtime: `schemas` (contracts + enums) · `retrieval` (date/HCP filter) · `prompting` · `validation` · `model_client` · `claude_code_client` (shared with `pfna_gen`)
- `src/pfna_gen/` synthetic-data pipeline (Workflow A only; runtime never imports it) · `data/scenarios/` hidden scenario plans
- `data/pilot/` versioned synthetic inputs (CSV); generated runs in `data/pilot/generated/<run_id>/` (approved ones in `APPROVED.md`, superseded in `archive/`) · `eval/answers/` reviewed reference answers (separate!)
- `research/source_register.csv` dated sources · `prompts/` versioned prompt files · `runs/` saved outputs + usage

## Workflow
- Before generating notes → use the `write-synthetic-notes` skill. Before writing eval answers → `write-eval-answers`.
- Adding a source → `source-register`. Changing a decision → `update-spec` (bump version + change note).
- Clearly label anything you propose that is not already agreed in the spec. Don't re-ask about agreed items.
- Never put `ANTHROPIC_API_KEY` in code, prompts, or shell exports; the app reads it from `.env`.
- Private repo under candiswu: verify `git remote -v` before any push.
