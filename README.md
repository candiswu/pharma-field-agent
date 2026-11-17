# Pharma Field Note Assistant (PFNA) — student prototype

Decision support for a fictional US Kisqali (adjuvant HR+/HER2− early breast cancer) sales rep:
recommendations after each field interaction and briefs before each visit, built from synthetic field
notes. Not a validated pharmaceutical procedure; all people and practices are fictional.

PFNA has two separate agents:

| | Synthetic-data agent | Recommendation agent |
|---|---|---|
| Job | Writes realistic fictional rep notes to build and test with | Reads a history and recommends what the rep should do or prepare |
| Status | Built; 8 histories approved (H002–H009) | Runs end to end in both modes; held-out 13/15, no missed safety flags (branch `candis/recommendation-agent` until merged) |
| Guide | [`docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`](docs/synthetic_data/SYNTHETIC_DATA_AGENT.md) [`docs/recommendation/RECOMMENDATION_AGENT.md`](docs/recommendation/RECOMMENDATION_AGENT.md) |

**Start here:** [`docs/PROJECT_GUIDE.md`](docs/PROJECT_GUIDE.md) explains the whole project, how the
pieces connect, and what is built versus planned.

## Where things are

```text
docs/                 PROJECT_GUIDE (start here) · SPEC (decisions) · PLAN (schedule) ·
                      ASSUMPTIONS (A1–A10, open questions) · DOLLAR_MODEL (business-impact estimate)
  synthetic_data/     how the synthetic-data agent works · approved pilot notes
  recommendation/     how the recommendation agent works, how to run it · RESULTS.html (visual results page)
  meetings/           records of mentor meetings
research/             dated source register (S001–S018)
data/scenarios/       hidden scenario plans (pilot_v1.yaml, pilot_v2.yaml) — never read by the app
data/pilot/           app inputs: worked example · approved_v1/ (all approved records) ·
                      generated/ (approved runs in APPROVED.md, rest in archive/)
prompts/              versioned prompts: generation/ (synthetic-data agent) and the recommendation prompts
src/pfna_gen/         synthetic-data agent code      src/pfna/   recommendation agent code
scripts/              command-line entry points       tests/      automated checks
eval/answers/         reviewed reference answers — never read by the app
runs/                 generation/ evidence and recommendation/ runs + scored batches; never read by the app
app/                  dashboard (planned)
```

## Setup (each teammate)

1. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. `pip install -e ".[dev]"`
3. `cp .env.example .env`. API credits are optional: without them, use the `claude-code` backend,
   which runs on your Claude subscription. **Don't** `export ANTHROPIC_API_KEY` in your shell —
   Claude Code would then bill the API key instead of your subscription.
4. Install the `claude` CLI and log in once (`claude --version` should work in your terminal).
5. `pytest -q` → 53 tests pass (runtime rules, recommendation runner, synthetic-data pipeline, Claude Code client).
6. Optional: open the folder in VS Code with the Claude Code extension. Windows: if `python3` isn't on
   PATH, override the two hook commands with `python` in `.claude/settings.local.json`.

## Common commands

```bash
python scripts/generate_notes.py --backend mock                 # free plumbing test of the data pipeline
python scripts/generate_notes.py --dry-run --history H003       # see exactly what the model is given
python scripts/generate_notes.py --backend claude-code --history H003   # real run on your subscription
pytest -q && ruff check .                                       # tests and lint
python scripts/run_recommendation.py --backend mock --mode post_interaction --hcp H001 \
    --decision-at 2026-05-04T16:00 --trigger N01               # recommendation agent, free test
python scripts/run_eval_cases.py --split dev --backend claude-code   # evaluate, then score_eval.py
```

Paid API runs (`--backend api`) always need approval; check the cost logs in `runs/` first.

## What Claude Code gets from this repo

| Piece | Where | Why |
|---|---|---|
| Short project memory | `CLAUDE.md` | Rules + commands every session; full docs stay in `docs/` |
| Permissions | `.claude/settings.json` | Tests/lint run freely; `git push`, paid scripts and eval-answer edits ask first; `.env` unreadable |
| Hooks | `.claude/hooks/` | Auto-format edited Python; run invariant tests before Claude finishes (blocks on failure) |
| Skills | `.claude/skills/` | Loaded when relevant: source register, synthetic notes, eval answers, spec updates |
| Dev subagents | `.claude/agents/` | `researcher` (web, read-only) and `data-reviewer` (independent check); dev helpers, not part of the app |

Personal tweaks go in `CLAUDE.local.md` / `.claude/settings.local.json` (both gitignored).
