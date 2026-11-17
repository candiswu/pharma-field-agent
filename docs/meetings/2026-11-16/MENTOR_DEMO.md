# Mentor demo — synthetic-data pipeline (Mon Nov 16)

> **Archived record of the Nov 16, 2026 mentor meeting.** Kept as written; parts are out of date
> (e.g. prompt versions and test counts). Current docs: `docs/PROJECT_GUIDE.md` and
> `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`. Open questions now live in `docs/ASSUMPTIONS.md`.


API credits aren't available yet (new account), so tonight's real run uses **Claude Code headless
mode on your Claude subscription**. The pipeline, checks and logs are identical; only the backend differs.

## Tonight (about 30–45 min)
1. In the VS Code terminal, with your environment active: `pip install -e ".[dev]"`, then `pytest -q` → 44 passed.
2. **Make sure the `claude` command works in the terminal.** The VS Code extension has its own copy;
   the terminal needs the standalone CLI:
   - `claude --version`. If "command not found", install it from the Claude Code setup docs
     (`curl -fsSL https://claude.ai/install.sh | bash`), then open a new terminal.
   - Run `claude` once, log in with your Claude subscription, then type `/exit`.
3. `cp .env.example .env`. Keep `PFNA_BACKEND=claude-code`. Optionally set `PFNA_CC_MODEL` (e.g. `sonnet`
   or `opus`); blank uses Claude Code's default. No API key is needed.
4. Free rehearsal: `python scripts/generate_notes.py --backend mock`.
5. One real history first: `python scripts/generate_notes.py --history H002` (2 calls, about a minute).
6. All of a plan: `python scripts/generate_notes.py` (about 2 calls per history; ~7k tokens each).
7. **Read every note yourself**; fill `human_decision` in `data/pilot/generated/<run>/review_log.csv`.
8. Rerun a weak history with `--history H00x`. Don't hand-edit text without a `human_notes` entry.
9. Commit the run folders to your branch.

## Status (updated Sun Nov 15, evening)
Steps 1–8 above are done: CLI installed, real runs completed, all 8 histories human-reviewed (KJ).
Improvements since this morning: generator prompt v4 (no giveaway sentences, no fact-stuffing),
an automatic reviewer-driven revision round, ~90% fewer tokens per call, stricter date/timing checks.
Not done: step 9 (commit) — this folder is not yet a git repository.

## In the meeting (~10 min)
1. **Why** (1 min): no public rep notes exist, so we generate research-informed fictional notes, and
   the prototype is only as good as this data.
2. **How** (2 min): open `data/scenarios/pilot_v1.yaml`. *Python owns the facts that must be exact*
   (IDs, dates, speakers, which note links to which request); *Claude only writes the prose.* Hidden
   evaluation intent never reaches the generator (`--dry-run --history H003` shows exactly what it sees).
3. **Safeguards** (2 min): automatic checks (leaked labels, patient identifiers, invented numbers,
   speaker attribution, length, schema) → one bounded retry → a separate reviewer call → human review log.
   Every run saves prompts, model, raw output and tokens.
4. **Swappable model access** (1 min): the same run works with `--backend claude-code` today and
   `--backend api` once credits are active, with no pipeline changes.
5. **Live** (2 min, optional): `python scripts/generate_notes.py --history H002`.
6. **Ask** (2+ min): `MENTOR_QUESTIONS.md` (same folder). Start with the five ★ questions.

## Be upfront about
- Eight approved histories (40 records) is a pilot to check realism, not a dataset. Size will
  follow coverage, after review. Final approved text is in `docs/synthetic_data/PILOT_NOTES.md`.
- Clinical facts are limited to four statements. The abemaciclib fact (S007) is date-verified; the
  Kisqali label sources (S002/S003) still are not.
- Access and safety handling follow labeled assumptions, not company procedure.
- The model reviewer is a filter, not expert validation.
- This run used the Claude Code backend (no temperature control). Final evaluation and model
  comparisons will use the API so all compared runs share one backend.

## If something goes wrong
| You see | Fix |
|---|---|
| `Claude Code CLI not found` | Install the standalone CLI (step 2), open a new terminal |
| `model_error` with "not logged in" / auth | Run `claude`, log in, `/exit`, retry |
| `model_error` mentioning max turns | The model tried to use a tool; rerun that history |
| `failed_checks` | Open `runs/generation/<run>/<H00x>/checks.json`, rerun with `--history` |
| `needs_human_review` | Normal: read the flags in `runs/generation/<run>/SUMMARY.md` and decide in `review_log.csv` |
