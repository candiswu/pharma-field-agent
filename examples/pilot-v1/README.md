# Connected HCP pilot — v1.0.0

## Start here

Read `mentor_review.md`: 5 fictional HCPs at 2 sites, 15 dialogue excerpts, and simulated referral histories. This is a development/review pilot, not a final benchmark or clinically validated dataset. It deliberately covers easy examples and excludes safety-event cases. Its three interactions per HCP do not implement the proposed full dataset's tiered contact distribution.

## Relationship to the earlier scenarios

The unchanged earlier catalog is saved as `scenario_catalog_snapshot.json` (v0.2.0). `history_plans.json` links each HCP story to its original scenario IDs.

- H001/H002: `access` + `negated_current_access`, expanded into request → existing assistance → resolution.
- H003: `monitoring_question` + `routine`, without giving monitoring instructions.
- H004: `access` + `unclear_transcription` + `routine`; adapted from transcription uncertainty to uncertainty in the speaker's knowledge. It does not evaluate speech recognition.
- H005: `routine`, repeated across dates without manufacturing an actionable need.

The catalog has 20 scenarios; this pilot uses only a small subset. Others, especially potential safety events and multiple concurrent needs, remain future coverage. Original intended actions are scenario-level drafts; the new decision-level labels change with history and existing referrals.

The catalog's source links and caveats are inherited provenance, not a fresh verification of clinical claims. No new clinical advice or exact program terms are supplied. Full spoken-transcript availability, same-site permissions, referral tracking, role ownership, and scenario frequency remain simulation assumptions for mentor review. Live pages checked after the fictional window must not establish specific historical program terms.

## Repeat the saved pilot

Run `python3 reproduce.py` in this folder. Python's standard library is sufficient. The script intentionally overwrites its generated pilot files, so save reviewer edits elsewhere or copy the folder before editing. It does not overwrite this README, the portable prompt, or the catalog snapshot.

The script recreates the exact authored data and checks counts, scenario links, evidence references, and decision-date evidence availability. `manifest.json` records SHA-256 fingerprints. No API key, download, or paid model run is required. This is a frozen authored fixture, not a stochastic dataset generator or LLM API integration.

## Generate new wording with another model

Follow `generate_with_any_model.md`. Provide a history plan and matching scenario context, generate one history, save its output as a new version, and review it before using it. This manual workflow is deliberately small while the mentor has not approved the design.

## Agent inputs versus answers

- `pilot_records.json`: all fictional source records, including future records. Do NOT hand the whole file to an agent for a historical decision.
- `agent_inputs_individual.json`: 15 self-contained decision-time input cases containing only that HCP's available history and latest available referral statuses.
- `agent_inputs_same_site.json`: corresponding cases that also permit same-site histories. All pilot records share a fictional access group. In real systems permissions must be confirmed.
- `routing_rules.json`: general educational guidance the agent may consult. These rules are not hidden; the case-specific answers are hidden.
- `evaluation_answers_DO_NOT_GIVE_AGENT.json`: expected actions/roles, required evidence, and prohibited behaviors. Keep outside the agent's retrieval index, together with story plans and catalog labels.

For a decision, supply ONLY ONE case object from one input-view file. Never supply all 15 together: later cases include information unavailable at earlier dates. Cases use end-of-day snapshots; all records are assumed available on their supplied availability date. Missing records are incomplete evidence, not proof of absence.

Same-site context is an exploratory comparison, not a claim of added value. These simple cases may appropriately produce identical actions in both views. Do not infer a causal site-wide problem from two similar reports.

## Mentor review and evaluation

Ask reviewers first what the dialogue supports, then compare with the hidden answers. Check conversation style, workflow availability, chronology, appropriate routing, and acceptable alternatives. Labels are author-checked drafts, mentor review pending. Exact action codes are conveniences, not required final wording; equivalent appropriate actions can pass. No automatic semantic grader is implemented.

These 15 cases are development material, not an independent held-out test. The pilot is too small and narrow to estimate full-system performance, rare-category accuracy, or safety behavior.

## Usage tracking

`usage_log.json` starts with the honest status of this run: dialogue authored in chat, token counts/API costs/model runtime unmeasured. Null does not mean zero. Script runtime does not measure LLM generation runtime. Future API calls should record provider-reported input/output/reasoning/cache usage, model ID, retries, and billed cost. Local model runs should record hardware, token counts if exposed, elapsed generation time, and memory if measurable. Log failures and discarded outputs as well as accepted ones.

This version is preserved as a small mentor-review fixture. The original generator remains a separate legacy pilot; see the repository-level schema-v0.md for the consolidated planned data contract.
