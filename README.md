# Pharma Field Agent

A semester project exploring next-best-action recommendations from synthetic pharmaceutical field-interaction transcripts.

**Current stage:** research-backed scenario catalog and runnable data-generation pilot. The agent is not built yet.

## Project scope

U.S. field interactions about adjuvant Kisqali (ribociclib) in HR-positive/HER2-negative stage II–III early breast cancer at high risk of recurrence. Adjuvant means treatment after surgery to reduce recurrence risk. Verzenio is competitor context; the drugs have different eligible populations.

The planned agent will identify documented needs, retrieve relevant evidence, and suggest an appropriate follow-up for human review. Potential safety and product-quality concerns need separate review routes. Treatment selection and automatic outreach are outside this prototype's scope.

**Simulation window:** January–June 2026, with a longer period possible after the basics work.

## Start here

| File | Purpose |
|---|---|
| `README.md` | Project overview and instructions |
| `scenario_catalog.json` | 20 fictional scenarios, supporting source links, assumptions, and draft expected actions |
| `pipeline.py` | Generates linked fictional records and validates their structure |
| `tests/test_pipeline.py` | Checks reproducibility, data integrity, and source-reference linkage |
| `.gitignore` | Keeps generated data, credentials, and temporary files out of Git |

## Run the pilot

Use Python 3.10 or newer. No external packages, API key, or payment are needed.

```sh
python3 pipeline.py --output data/pilot
python3 -m unittest discover -s tests -v
```

The pilot produces 24 fictional HCPs, 12 sites, 6 accounts, 288 monthly activity records, and 144 short scripted transcript excerpts. In `data/pilot/`, start with `review_packet.md`. The generator refuses to overwrite an existing run; choose a new output folder when regenerating.

## Evidence and limits

Each scenario links to primary sources in `scenario_catalog.json`, records what the source supports, and separates that from fictional details. Core references include [FDA-hosted Kisqali labeling](https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/209092Orig1s018lbl.pdf), the [FDA Verzenio indication](https://www.fda.gov/drugs/resources-information-approved-drugs/fda-expands-early-breast-cancer-indication-abemaciclib-endocrine-therapy), and [Novartis Patient Support](https://www.kisqali-hcp.com/novartis-patient-support).

The conversations are invented and repetitive; no audio was processed. Sources support topics, not exact dialogue or real-world frequency. Some sources are live pages whose historical versions have not been verified. Routing actions remain draft simulation policies, not manufacturer procedures. The pilot does not yet model connected interaction histories or demonstrate clinical or commercial effectiveness.

Generator intent, the catalog, and its generated snapshot contain expected actions. Keep them out of the agent's inputs and evaluation retrieval. Future test labels require independent review.

## Working together

Use a branch for a change and open a pull request so another teammate can review it. Keep contributions small and explain what changed and why. Never commit real patient data, recordings, credentials, or proprietary material.

We will add folders and supporting files gradually as the team approves them. Next: review scenario realism and assumptions, connect interactions over time, then add model-based generation and extraction.

Educational research prototype; not clinically validated and not affiliated with a manufacturer.
