# Synthetic context data `ctx_v3`

Fictional. Built by `scripts/generate_context_data.py` (no model calls) on top of the notes below (notes unchanged). Rules: `config/calls_rules.yaml`, `config/territory_rules.yaml`, `config/formulary_rules.yaml`. Unsourced rules are tagged `PROPOSED-A#...` there and in `docs/worklog/data-spine.md`. Runtime access only through `pfna.context` (as-of filter).

- Rules sha 504e11bed0bd9d5c, seed 20261124; period 2026-01-01 to 2026-06-30
- Note sets: data/pilot/approved_v5, data/pilot/generated/smoke-1 (300 notes)
- Calls: 631 (anchor 7, noted 300, plan 324); channels: email 71, in_person 393, phone 98, virtual 69
- Territories: 9; aligned HCPs: 117; call-plan rows: 234; goal rows: 54
- Payers: 10; policy rows: 19
- Anchors: 33 (all satisfied; details in `anchors.csv`)
- Checks: every note has exactly one call; no row available before its event; goals sum to the forecast; payer shares sum to 1; PA share in band; all access notes in PA-heavy regions.

## Goal vs synthetic brand_v5 NBRx (actual / goal), information only

| Territory | 2026-01 | 2026-02 | 2026-03 | 2026-04 | 2026-05 | 2026-06 |
|---|---|---|---|---|---|---|
| T01 | 25.3 / 31 | 16.0 / 31 | 25.5 / 32 | 26.5 / 32 | 21.3 / 34 | 21.3 / 34 |
| T02 | 15.0 / 29 | 17.9 / 29 | 24.5 / 31 | 28.3 / 31 | 33.2 / 32 | 32.8 / 32 |
| T03 | 12.7 / 19 | 12.2 / 19 | 11.5 / 20 | 13.4 / 20 | 14.0 / 21 | 23.7 / 21 |
| T04 | 11.2 / 8 | 7.4 / 8 | 9.5 / 9 | 7.0 / 9 | 5.1 / 9 | 4.5 / 9 |
| T05 | 16.5 / 11 | 8.7 / 11 | 11.1 / 12 | 12.7 / 12 | 11.0 / 12 | 9.0 / 12 |
| T06 | 5.2 / 8 | 2.1 / 8 | 5.7 / 8 | 7.1 / 8 | 8.8 / 9 | 8.1 / 9 |
| T07 | 11.9 / 8 | 6.8 / 8 | 8.4 / 8 | 6.9 / 8 | 6.6 / 9 | 6.1 / 9 |
| T08 | 5.6 / 8 | 7.2 / 8 | 3.6 / 8 | 6.3 / 8 | 6.4 / 9 | 5.4 / 9 |
| T09 | 9.9 / 9 | 9.4 / 9 | 10.6 / 10 | 10.2 / 10 | 8.2 / 10 | 8.7 / 10 |
