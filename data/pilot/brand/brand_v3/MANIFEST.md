# Synthetic brand data `brand_v3`

Fictional. Built by `scripts/generate_brand.py` on top of the notes listed below (notes unchanged).
Rules: `config/brand_rules.yaml`; research: `research/brand_data/BRAND_DATA_RESEARCH.md`; assumptions A9, A13 (revised after the professor's review, S059).

- Rules sha 05574506a1d5235e, seed 20261123; months 2026-01 to 2026-06; available 14 days after month end
- Note sets: data/pilot/approved_v2, data/pilot/generated/smoke-1, data/pilot/generated/gen-v5-1
- Prescribers: 38 (37 reported; not reported: H007)
- Practices with in-office dispensing (account cartons): S015, S016, S017, S020, S025, S028, S029, S03, S034, S035, S07, S08, S14
- Rows: 822; measures nbrx, nrx, trx (prescriber) and account_cartons (practice, by NDC)
- Reduced-dose (200 mg) cartons: 111 of 640 = 17.3% (rule 15%); practices dispensing in-house: 13 of 38 = 34% (rule 35%)
- Adjuvant doses only (400 mg, 200 mg): metastatic use (600 mg) is left out on purpose; real pharmacy counts mix both and cannot separate them
- Stops: front-loaded rate by months on therapy; stops or pauses stated in notes are enforced (4 anchors)
- Alignment: 0 stated anchors contradicted; soft preferences not met: 0 (none)
- Patterns per prescriber are hidden in `runs/brand/<set>/patterns.json` (never runtime input).
