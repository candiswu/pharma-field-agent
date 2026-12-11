# Synthetic context data `ctx_v2`

Fictional. Built by `scripts/generate_context_data.py` (no model calls) on top of the notes below (notes unchanged). Rules: `config/calls_rules.yaml`, `config/territory_rules.yaml`, `config/formulary_rules.yaml`. Unsourced rules are tagged `PROPOSED-A#...` there and in `docs/worklog/data-spine.md`. Runtime access only through `pfna.context` (as-of filter).

- Rules sha 494e3c40ee3ca806, seed 20261124; period 2026-01-01 to 2026-06-30
- Note sets: data/pilot/approved_v4, data/pilot/generated/smoke-1 (192 notes)
- Calls: 349 (anchor 5, noted 192, plan 152); channels: email 27, in_person 243, phone 52, virtual 27
- Territories: 3; aligned HCPs: 48; call-plan rows: 96; goal rows: 18
- Payers: 10; policy rows: 19
- Anchors: 20 (all satisfied; details in `anchors.csv`)
- Checks: every note has exactly one call; no row available before its event; goals sum to the forecast; payer shares sum to 1; PA share in band; all access notes in PA-heavy regions.

## Goal vs synthetic brand_v3 NBRx (actual / goal), information only

| Territory | 2026-01 | 2026-02 | 2026-03 | 2026-04 | 2026-05 | 2026-06 |
|---|---|---|---|---|---|---|
| T01 | 26 / 19 | 23 / 19 | 23 / 20 | 21 / 20 | 18 / 21 | 17 / 21 |
| T02 | 16 / 17 | 14 / 17 | 12 / 18 | 15 / 18 | 18 / 19 | 11 / 19 |
| T03 | 11 / 12 | 12 / 12 | 10 / 12 | 9 / 12 | 8 / 12 | 7 / 12 |
