# Synthetic context data `ctx_v2`

Fictional. Built by `scripts/generate_context_data.py` (no model calls) on top of the notes below (notes unchanged). Rules: `config/calls_rules.yaml`, `config/territory_rules.yaml`, `config/formulary_rules.yaml`. Unsourced rules are tagged `PROPOSED-A#...` there and in `docs/worklog/data-spine.md`. Runtime access only through `pfna.context` (as-of filter).

- Rules sha 6881d3f12cfee5e2, seed 20261124; period 2026-01-01 to 2026-06-30
- Note sets: data/pilot/approved_v4, data/pilot/generated/smoke-1 (192 notes)
- Calls: 376 (anchor 5, noted 192, plan 179); channels: email 34, in_person 254, phone 57, virtual 31
- Territories: 3; aligned HCPs: 70; call-plan rows: 140; goal rows: 18
- Payers: 10; policy rows: 19
- Anchors: 20 (all satisfied; details in `anchors.csv`)
- Checks: every note has exactly one call; no row available before its event; goals sum to the forecast; payer shares sum to 1; PA share in band; all access notes in PA-heavy regions.

## Goal vs synthetic brand_v4 NBRx (actual / goal), information only

| Territory | 2026-01 | 2026-02 | 2026-03 | 2026-04 | 2026-05 | 2026-06 |
|---|---|---|---|---|---|---|
| T01 | 25.3 / 29 | 16.0 / 29 | 25.5 / 31 | 26.5 / 31 | 21.3 / 33 | 21.3 / 33 |
| T02 | 15.0 / 27 | 17.9 / 27 | 24.5 / 28 | 28.3 / 28 | 33.2 / 29 | 32.8 / 29 |
| T03 | 12.7 / 18 | 12.2 / 18 | 11.5 / 19 | 13.4 / 19 | 14.0 / 20 | 23.7 / 20 |
