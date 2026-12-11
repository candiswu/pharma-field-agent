# Data flow audit

Built by `scripts/audit_flow.py` from saved files only (no model calls). Input set `approved_v5` (292 notes), context `ctx_v3`, brand `brand_v5`, insights run `20261211-151427-claude-code`. Re-run after any data or run change.

| Stage | What is checked | Notes that pass |
|---|---|---|
| plan | designed in a scenario plan (or the SPEC §9 worked example) | **292 / 292** |
| facts | every allowed drug fact has a registered source usable by the note's date | **292 / 292** |
| human review | a person accepted or edited the record (review_log.csv) | **292 / 292** |
| same text | the app reads exactly the reviewed text | **292 / 292** |
| CRM call | exactly one CRM call carries the note | **292 / 292** |
| territory | the doctor is aligned to a territory | **292 / 292** |
| Rx data | the doctor has synthetic prescription rows, or is a stated not-reported prescriber | **292 / 292** |
| insights | the latest brand-insights run read the note completely | **292 / 292** |
| safety screen | the independent safety screen checked the note | **292 / 292** |
| agent | the recommendation agent made a post-interaction run on the note | **292 / 292** |

Recommendation-agent run status: complete 292.
Doctors in a territory but not on its target list (0 planned calls, A40): H075.

## Gaps

None: every note went through every stage.

## Notes per scenario plan

| Plan | Notes |
|---|---|
| SPEC §9 worked example | 3 |
| pilot_v1.yaml | 13 |
| pilot_v2.yaml | 20 |
| pilot_v3.yaml | 8 |
| pilot_v5.yaml | 100 |
| pilot_v6.yaml | 40 |
| pilot_v7.yaml | 108 |
