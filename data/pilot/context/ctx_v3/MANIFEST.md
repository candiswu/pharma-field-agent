# Synthetic context data `ctx_v3`

Fictional. Built by `scripts/generate_context_data.py` (no model calls) on top of the notes below (notes unchanged). Rules: `config/calls_rules.yaml`, `config/territory_rules.yaml`, `config/formulary_rules.yaml`. Unsourced rules are tagged `PROPOSED-A#...` there and in `docs/worklog/data-spine.md`. Runtime access only through `pfna.context` (as-of filter).

- Rules sha 54f59049a7bce016, seed 20261124; period 2026-01-01 to 2026-06-30
- Note sets: data/pilot/approved_v5 (292 notes)
- Calls: 618 (anchor 6, noted 292, plan 320); channels: email 69, in_person 387, phone 95, virtual 67
- Territories: 9; aligned HCPs: 115; call-plan rows: 230; goal rows: 54
- Payers: 10; policy rows: 19
- Anchors: 32 (all satisfied; details in `anchors.csv`)
- Checks: every note has exactly one call; no row available before its event; goals sum to the forecast; payer shares sum to 1; PA share in band; all access notes in PA-heavy regions.

## Goal vs synthetic brand_v5 NBRx (actual / goal), information only

| Territory | 2026-01 | 2026-02 | 2026-03 | 2026-04 | 2026-05 | 2026-06 |
|---|---|---|---|---|---|---|
| T01 | 24.1 / 24 | 16.0 / 24 | 24.5 / 25 | 25.6 / 25 | 21.3 / 27 | 20.4 / 27 |
| T02 | 15.0 / 23 | 17.9 / 23 | 23.6 / 24 | 27.3 / 24 | 33.2 / 26 | 32.8 / 26 |
| T03 | 12.7 / 16 | 12.2 / 16 | 11.5 / 17 | 13.4 / 17 | 14.0 / 18 | 23.7 / 18 |
| T04 | 11.2 / 7 | 7.4 / 7 | 9.5 / 7 | 7.0 / 7 | 5.1 / 7 | 4.5 / 7 |
| T05 | 16.5 / 9 | 8.7 / 9 | 11.1 / 10 | 12.7 / 10 | 11.0 / 11 | 9.0 / 11 |
| T06 | 5.2 / 7 | 2.1 / 7 | 5.7 / 7 | 7.1 / 7 | 8.8 / 7 | 8.1 / 7 |
| T07 | 11.9 / 7 | 6.8 / 7 | 8.4 / 7 | 6.9 / 7 | 6.6 / 7 | 6.1 / 7 |
| T08 | 5.6 / 7 | 7.2 / 7 | 3.6 / 7 | 6.3 / 7 | 6.4 / 7 | 5.4 / 7 |
| T09 | 9.9 / 7 | 9.4 / 7 | 10.6 / 8 | 10.2 / 8 | 8.2 / 8 | 8.7 / 8 |
