# Pharma Field Agent

Help pharmaceutical field reps turn scattered HCP interaction history into an appropriate next step, with evidence and a short explanation.

**Business question:** Can we help reps prepare follow-ups faster while reducing missed needs and unnecessary repeat outreach?

**Scope:** U.S. Kisqali early-breast-cancer field engagement. First use an HCP's history and previous follow-ups; later test whether shared patterns, prescribing/claims indicators, and dated competitor context improve decisions. Human review remains part of the workflow.

**Now:** five fictional HCP histories are ready for mentor review. The agent, extraction/sentiment model, API integration, and automated evaluation are not built yet.

## Start with these three files

1. [Read the pilot](examples/pilot-v1/mentor_review.md): 15 conversations and referral histories across 5 HCPs at 2 sites. Dates run January–March 2026, a slice of our planned January–June window.
2. [Generate new examples](examples/pilot-v1/generate_with_any_model.md): reusable prompt, supplied inputs, review checklist, file explanations, and next steps for the team, mentor, and professor.
3. [Understand the schema](schema-v0.md): draft v0.1.0 dictionary for source records, extracted needs/sentiment, agent outputs, evaluation answers, and planned context extensions. Planned fields are not implemented outputs.

## How the pieces fit

**Scenario cards → connected story plans → fictional transcripts → mentor review → larger dataset → extraction and agent evaluation.**

- [scenario_catalog.json](scenario_catalog.json): our 20 earlier situations, sources, and assumptions. The pilot builds on a subset of these.
- [pilot_records.json](examples/pilot-v1/pilot_records.json): the conversations, HCP links, dates, and follow-up events in a machine-readable format.
- [Hidden answers](examples/pilot-v1/evaluation_answers_DO_NOT_GIVE_AGENT.json): draft expected actions for evaluation. Never give these, story plans, or catalog labels to the agent.

When evaluating an earlier date, future records must be excluded. That retrieval feature is still to be built. Prepared agent-input files have been removed for simplicity.

## Two different ways to repeat the work

**Create new wording:** use the reusable prompt in chat with one story plan. Save the model response as a new version and review it. The same prompt does not guarantee identical text.

**Restore the exact saved pilot (optional):**

```sh
python3 examples/pilot-v1/reproduce.py
```

Python 3.10+; no API or packages required. This restores the authored examples and checks structure/evidence dates; it does not call an LLM or establish realism. It overwrites generated pilot files, so keep comments/edits in a separate copy. It leaves usage_log.json unchanged. manifest.json is generated bookkeeping, not a reading assignment.

## Earlier code, clearly separated

[legacy_scenario_generator.py](legacy_scenario_generator.py), previously pipeline.py, creates the earlier larger scripted dataset. It is optional reference code for repeatability and integrity checks—not the connected pilot or a claims simulator. [Its tests](tests/test_legacy_scenario_generator.py) were renamed to match. Commands are in the generation guide; you can ignore this code while reviewing chat-generated examples.

## Next steps and boundaries

**Next:** mentor review of transcript style, data availability, and routing assumptions; then revise the pilot before scaling. The generation guide lists the specific review questions and professor/team tasks.

The pilot is fictional, not clinically validated, and does not include positive safety/quality cases. Final evaluation needs separate held-out histories. Sentiment must identify what the attitude is about; it cannot alone determine an action.

Use branches and pull requests for team changes. Keep small examples versioned and larger generated runs in ignored data/ folders. Never commit real patient information, proprietary records, or API keys. When hosted API runs start, use the pilot's usage_log.json to track model/tokens/retries/cost; it is a placeholder, not an automatic logger yet.

Educational prototype; not affiliated with a manufacturer.
