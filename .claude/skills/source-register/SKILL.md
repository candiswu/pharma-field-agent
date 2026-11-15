---
name: source-register
description: Add or update a dated research source in research/source_register.csv. Use whenever a web page, label, paper, CRM doc, clinician interview, or forum post informs scenario design or a clinical/workflow fact.
---

# Adding a source to the register

Every fact used in scenarios or prompts must trace to a row in `research/source_register.csv`.

## Columns (keep order)
`source_id,title,url,evidence_layer,publisher,publication_or_version_date,date_basis,access_date,jurisdiction,treatment_setting,supports,limitations,usable_from,review_status`

- `source_id`: `S###`, next unused number. Never renumber.
- `evidence_layer`: `1-label-research-guidance` · `2-workflow-clinician` · `3-patient-themes` (SPEC §8).
- `publication_or_version_date`: only if the page/document itself establishes it. A search-engine or "last updated" date of the current page does **not** prove historical availability. Leave blank if unknown.
- `date_basis`: how you know the date (e.g. "label PDF revision date", "article byline"). Blank date → `unknown`.
- `jurisdiction`: must be `US` for clinical/reimbursement facts used in scenarios.
- `treatment_setting`: `adjuvant eBC` / `metastatic` / `general`. Metastatic facts must not be used for adjuvant scenarios.
- `supports`: short claims or themes this source supports, in your own words (no long quotes).
- `limitations`: e.g. "manufacturer source", "forum anecdote, not frequency", "access returned 401".
- `usable_from`: earliest simulated date the information could be known (≤ 2026-06-30 for main period). If it postdates the scenario date, the source can't support that scenario.
- `review_status`: `unreviewed` → `team-reviewed` → `mentor-reviewed`.

## Rules
- Layer 3 (patient forums) supports themes and language only — never clinical facts or how often something happens. Never copy personal narratives.
- If two sources conflict, add both and note the conflict in `limitations`.
- Don't invent a date to fill a cell.
