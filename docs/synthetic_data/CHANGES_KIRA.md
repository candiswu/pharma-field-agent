# Kira's changes to the synthetic-data agent (branch `kira/pilot-notes-nov15`)

Every edit to the synthetic-data agent on this branch gets its own commit and a row here. The feedback
log and scalability review for both agents live in `docs/ARCHITECTURE.md` on `kira/rec-agent`
(items G1–G6, F21); IDs below refer to that file.

| Date | Commit | Files | What changed | Why |
|---|---|---|---|---|
| 2026-11-17 | `23952d0`, `8bc4dcf` | `legacy_scenario_generator.py`, `scenario_catalog.json`, `tests/test_legacy_scenario_generator.py`, `pyproject.toml`, `examples/pilot-v1/`, `schema-v0.md` | Committed the earlier scripted generator (reference only) and the pilot-v1 example packet + data contract draft | Kira's pilot work, kept on this branch |
| 2026-11-17 | `562c9fe` | — | Merged `origin/main` (6 commits: docs reorganization, SPEC v1.5, A7 merge, dollar model) | Branch was behind `main`; synthetic-agent code changed there |
| 2026-11-17 | `f896ced` | `src/pfna_gen/pipeline.py`, `scripts/generate_notes.py`, `src/pfna/model_client.py`, `src/pfna/claude_code_client.py`, `tests/test_generation.py`, `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md` | **G1:** `--workers N` generates histories in parallel (plan order kept, budget counter thread-safe, same output as sequential, tested). **G2 (part):** a cut-off answer (`stop_reason` max_tokens) is reported as "output truncated" and retried; model clients pass `stop_reason` through (lines identical to `kira/rec-agent`, so the branches merge cleanly). 50 tests | Option (b): scale the synthetic-data agent. Splitting very long histories into several calls is not done yet: current histories are 4–5 notes, well under the limit |
| 2026-11-17 | (this commit) | `data/scenarios/pilot_v3.yaml` (new), `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md` | **Proposed** plan with two histories for A11 (F21): H011 forwarded QT report + drug safety asks the rep to pass along a contact request (the A11 exception); H012 forwarded liver report buried in an access call + a general ECG question that is not an event. Validated with `--dry-run` (no hidden fields reach the generator). Not reviewed, not generated | Only one case tested A11 and none tested its exception |
