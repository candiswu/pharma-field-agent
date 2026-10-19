# Pharma Field Agent

An educational next-best-action agent project for pharmaceutical field representatives.

**Business question:** Can we help reps prepare appropriate follow-ups faster, while reducing missed needs and unnecessary repeat outreach?

**Current stage:** scenario research and mentor-review data pilot. No agent, LLM extraction, sentiment model, automated LLM grader, or API integration has been implemented yet.

## Project scope

U.S. field interactions about adjuvant Kisqali (ribociclib) in HR-positive/HER2-negative stage II–III early breast cancer at high risk of recurrence. Adjuvant means treatment after surgery to reduce recurrence risk. Verzenio is competitor context; the drugs have different eligible populations.

The planned agent will identify documented needs, retrieve relevant evidence, and suggest an appropriate follow-up for human review. Potential safety and product-quality concerns need separate review routes. Treatment selection and automatic outreach are outside this prototype's scope.

**Simulation window:** January–June 2026, with a longer period possible after the basics work.

The first agent will retrieve an HCP's dated interaction history, check previous follow-ups, consult guidance, and propose a next action with an evidence-backed rationale. Broader context (same-site concerns, selected prescribing/claims indicators, dated competitor information) is a planned extension; each addition must improve a defined decision in evaluation. Segmentation is optional for visualization, not a required modeling deliverable.

## Start here

| File or folder | Purpose |
|---|---|
| [schema-v0.md](schema-v0.md) | Consolidated v0.1.0 data dictionary: inputs, extraction including targeted sentiment, agent outputs, evaluation, usage, and reserved extensions |
| [examples/pilot-v1/mentor_review.md](examples/pilot-v1/mentor_review.md) | New connected pilot: 5 HCPs, 2 sites, 15 dialogue excerpts, 6 follow-up status events |
| [examples/pilot-v1/README.md](examples/pilot-v1/README.md) | Reproduction, file boundaries, review instructions, limitations |
| [examples/pilot-v1/generate_with_any_model.md](examples/pilot-v1/generate_with_any_model.md) | Portable prompt and manual workflow for new model-generated wording |
| scenario_catalog.json | Existing 20 scenario cards and research provenance; generator-only because it includes draft answers |
| pipeline.py | Legacy structural pilot generator, retained unchanged |
| tests/test_pipeline.py | Existing legacy-generator integrity checks |

## Reproduce the connected mentor pilot

Python 3.10+; no external packages or paid API required:

```sh
python3 examples/pilot-v1/reproduce.py
```

This restores frozen chat-authored examples; it does not call an LLM or produce new wording. It overwrites generated files within that example folder, so keep reviewer edits in a separate copy. SHA-256 fingerprints are saved in manifest.json. The fixture validates counts, scenario links, and required evidence availability. Small synthetic fixtures under examples/ are versioned; large generated datasets remain outside Git.

The dates are a January-March 2026 slice of the intended January-June window. Date precision is one day; decisions are end-of-day snapshots. Source event dates and availability dates are separate. Follow-up statuses are historical events, not a mutable current status.

For an agent task, use ONE decision object from agent_inputs_individual.json or agent_inputs_same_site.json. Do not pass the full file or all source records for a historical decision: later cases include future information. Keep evaluation_answers_DO_NOT_GIVE_AGENT.json, history_plans.json, and catalog labels out of agent retrieval. General routing rules may be supplied; case-specific answers may not.

## Generate new text with any model

Use the portable prompt with one history plan and matching scenario context. Save the exact prompt, model/settings, raw response, and review decisions in a new run/version. Verify the text expresses its intended history before labeling it. Another model may create different wording; identical prompts/seeds do not guarantee identical outputs. Do not overwrite the frozen fixture with unreviewed outputs. An automated response importer and API pipeline are future work.

## Legacy generator

The original commands still work:

```sh
python3 pipeline.py --output data/pilot
python3 -m unittest discover -s tests -v
```

This separate pilot produces 24 HCPs, 12 sites, 6 accounts, 288 activity records, and 144 repetitive excerpts. It does not model connected histories or implement the new output contracts. Its prescribing counts are placeholders. Do not merge them into the connected pilot as validated context.

## Extraction and evaluation plan

Extract evidence-backed needs, issue status, assertion/negation, temporality, brand attribution, requests, uncertainty, and targeted sentiment into separate findings. Negative sentiment about an access process must not become a negative opinion of the medicine. Test whether sentiment helps action selection rather than assuming it does.

Primary evaluation: whether the agent completes the decision task appropriately, with supporting evidence and no critical unsupported actions. Report extraction F1 and sentiment performance separately with category counts. Compare keyword/rule routing, individual-history agent, and added-context variants; evaluate outreach-prioritization baselines separately under a common budget. Calibrate any LLM grader with reviewed examples. Use independently held-out HCP histories and wording families for final testing, not this development pilot.

## Evidence, review, and limits

These are fictional dialogue excerpts, not real recordings or validated replicas of field conversations. Research supports scenario topics, not dialogue authenticity, prevalence, company routing procedures, or historical program terms. Source links and limitations are preserved in the catalog snapshot. Mentor review is pending. The 15-example pilot excludes positive safety/quality cases, so it cannot validate those functions; review and add separate cases before claiming coverage. Transcript availability, referral-system access, and permissions need operational confirmation.

Usage tracking currently records unmeasured chat generation honestly. Later runs should record provider-reported tokens, retries, cost, runtime, and local hardware/memory where measurable. Null means unmeasured, not zero.

## Working together

Make changes through branches and pull requests. Version schema, prompts, generator, and evaluation labels separately; keep old runs reproducible. Never commit real patient data, recordings, credentials, or proprietary material. Do not share API keys. Keep future generated datasets in ignored data/ directories; commit only small reviewed fixtures.

Next milestone: mentor review, then machine-readable validation and LLM generation/extraction, followed by the working agent. Schema fields marked planned are not already generated or implemented.

Educational research prototype; not clinically validated and not affiliated with a manufacturer.
