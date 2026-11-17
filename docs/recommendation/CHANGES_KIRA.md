# Kira's changes to the recommendation agent (branch `kira/rec-agent`)

Branched from `candis/recommendation-agent` at `ab7d9dd` on 2026-11-17.
Every edit gets its own commit and a row here, so a reviewer can see what changed, where, and why.
Full diff against Candis's branch: `git diff ab7d9dd..kira/rec-agent`.

| Date | Commit | Files | What changed | Why |
|---|---|---|---|---|
| 2026-11-17 | `fd47d6a` | `docs/recommendation/CHANGES_KIRA.md` | Started this change log | Track Kira's edits separately from Candis's work |
| 2026-11-17 | `4cbaab3` | `src/pfna/runner.py`, `src/pfna/model_client.py`, `scripts/run_eval_cases.py`, `scripts/run_recommendation.py`, `tests/test_runner.py` | Call retries with backoff (`--retries`, default 2 in scripts); truncation reported as "output truncated"; API `max_tokens` 2000 → 8000; parallel eval cases (`--workers N`); 5 new tests (58 total) | Scalability review (`docs/ARCHITECTURE.md` §6–7, feedback F1–F3): sequential batches, no retry on timeouts, 15/75 saved answers longer than the old API limit. No prompt, schema, validation or answer changes; published scores unaffected |
| 2026-11-17 | `2c12382` | `docs/ARCHITECTURE.md` (new), `docs/recommendation/RECOMMENDATION_AGENT.md` | Architecture and agent review: Mermaid diagrams of both agents and how they connect, inputs/outputs, best-practice comparison, scalability review, proposals P1–P8 and G1–G6, feedback log F1–F11, pharma enterprise gaps. Guide links to it and shows `--workers 4` / `--retries` | Kira asked for an architecture diagram, a scalability review and a record of feedback |
| 2026-11-17 | `a32a89a` | `docs/ARCHITECTURE.md`, `docs/diagrams/*.png` (new) | Redrew both agent diagrams in the team's data-flow style: numbered steps with real limits (max 2 retries, max 1 repair, max_tokens), decision diamonds, error paths, side column of data/prompts/Claude/run logs with labeled dashed arrows, logging span. Rendered and checked; PNG copies for viewers without Mermaid | Kira's reference photos of the draw.io data-flow diagram |
| 2026-11-17 | (this commit) | `runs/recommendation/batch-20261117-143211-dev-v2/` (new), `scripts/score_eval.py`, `docs/ARCHITECTURE.md` | Real dev run, prompt v2, `--workers 4`, Claude Code backend: **29/30**, 1.6 min (was ≈7 min), 0 safety misses, $0.052/case. Scorer now labels batch time with the worker count instead of "sequential". F1 marked verified | Confirm the parallel speed-up keeps the same scores before quoting new timings |
