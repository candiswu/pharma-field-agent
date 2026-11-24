# Synthetic brand data `brand_v2`

Fictional. Built by `scripts/generate_brand.py` on top of the notes listed below (notes unchanged).
Rules: `config/brand_rules.yaml`; research: `research/brand_data/BRAND_DATA_RESEARCH.md`; assumptions A9, A13 (open, mentor to confirm).

- Rules sha 323bb1ca537f3f5f, seed 20261123; months 2026-01 to 2026-06; available 14 days after month end
- Note sets: data/pilot/approved_v2, data/pilot/generated/smoke-1, data/pilot/generated/gen-v5-1
- Prescribers: 38 (37 reported; not reported: H007)
- Practices with in-office dispensing (account cartons): S015, S016, S017, S018, S020, S021, S025, S028, S029, S03, S034, S035, S037, S07, S08, S14
- Rows: 858; measures nbrx, nrx, trx (prescriber) and account_cartons (practice, by NDC)
- Alignment: 0 stated anchors contradicted; soft preferences not met: 0 (none)
- Patterns per prescriber are hidden in `runs/brand/<set>/patterns.json` (never runtime input).
