# Pharma Field Note Assistant (student prototype)

Decision support for a fictional US Kisqali (adjuvant eBC) rep: post-interaction recommendations and
pre-call briefs from synthetic field notes. Not a validated pharmaceutical procedure. See `docs/SPEC.md`.

## Setup (each teammate)
1. `python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
2. `pip install -e ".[dev]"` then `pip freeze > requirements.lock` once and commit it
3. `cp .env.example .env` and fill in the key and a model ID verified in the Console.
   **Don't** `export ANTHROPIC_API_KEY` in your shell — Claude Code would then bill to the API key instead of your subscription.
4. `pytest -q` → 27 passing tests (runtime invariants + synthetic-data pipeline).
5. Install the Claude Code VS Code extension, open this folder, run `/permissions` and `/hooks` once to see what's pre-configured.
   Windows: if `python3` isn't on PATH, override the two hook commands with `python` in `.claude/settings.local.json`.

## Synthetic data
`python scripts/generate_notes.py --backend mock` runs the whole pipeline for free. `--backend claude-code` makes real model calls through `claude -p` on your Claude subscription (no API credits); `--backend api` uses the Anthropic API.
See `docs/MENTOR_DEMO.md`.

## What Claude Code gets from this repo
| Piece | Where | Why |
|---|---|---|
| Short project memory | `CLAUDE.md` | Rules + commands every session; full spec stays in `docs/` |
| Permissions | `.claude/settings.json` | Tests/lint run freely; `git push`, paid scripts, and eval-answer edits ask first; `.env` unreadable |
| Hooks | `.claude/hooks/` | Auto-format edited Python; run invariant tests before Claude finishes (blocks on failure) |
| Skills | `.claude/skills/` | Loaded only when relevant: source register, synthetic notes, eval answers, spec updates |
| Dev subagents | `.claude/agents/` | `researcher` (web, read-only) and `data-reviewer` (independent check). Dev helpers — not part of the app |

Personal tweaks go in `CLAUDE.local.md` / `.claude/settings.local.json` (both gitignored).

## Suggested first Claude Code prompt
> Read CLAUDE.md and docs/PLAN.md. Use the researcher subagent to fill in dated rows for S001–S003 in
> research/source_register.csv (which Kisqali label was in force Jan–Jun 2026?), then propose a coverage
> plan of 8–10 HCP histories using the write-synthetic-notes skill. Don't generate notes yet.
