# Synthetic brand data `brand_v5`

Fictional. Built by `scripts/generate_brand.py` on top of the notes listed below (notes unchanged).
Rules: `config/brand_rules.yaml`; research: `research/brand_data/BRAND_DATA_RESEARCH.md`; assumptions A9, A13 (revised after the mentor's review, S059).

- Rules sha 69e0a792399e5d75, seed 20261123; months 2026-01 to 2026-06; available 14 days after month end
- Note sets: data/pilot/approved_v5, data/pilot/generated/smoke-1
- Prescribers: 117 (107 reported; not reported: H021, H024, H029, H063, T01-X01, T01-X05, T02-X02, T03-X04, T08-X02, T09-X01)
- Practices with in-office dispensing (account cartons): S015, S016, S017, S018, S020, S021, S025, S028, S029, S03, S034, S035, S037, S040, S045, S047, S048, S049, S057, S060, S062, S066, S07, S072, S08, S14
- Rows: 4806; measures nbrx, nrx, trx (prescriber) and account_cartons (practice, by NDC)
- CDK4/6 class total per prescriber (class_nbrx, class_trx; Kisqali + abemaciclib, adjuvant only; mentor S059; new-patient shares calibrated to S084, A13): Kisqali 9070.4 of 19673.4 class TRx = 46%; share basis per prescriber: default 96, mainly_uses_other_therapy 9, uses_both_options 2. Abemaciclib also shown by itself (abemaciclib_nbrx, abemaciclib_trx; A9)
- Market trend (S001 launch stock, S034 course length, direction from S036/S037/S083/S084; A13): territory TRx by month [1323.5, 1355.7, 1485.0, 1535.6, 1625.2, 1745.4] (+26% last two vs first two months), NBRx [113.3, 87.7, 110.4, 118.4, 114.6, 119.60000000000001]; Kisqali share of new CDK4/6 patients 55% (S084: >60% US); share of class TRx 43% -> 49%
- Reduced-dose (200 mg) cartons: 291.0 of 1955.0 = 14.9% (rule 15%); practices dispensing in-house: 26 of 115 = 23% (rule 35%)
- Adjuvant doses only (400 mg, 200 mg): metastatic use (600 mg) is left out on purpose; real pharmacy counts mix both and cannot separate them
- Stops: front-loaded rate by months on therapy; stops or pauses stated in notes are enforced (7 anchors)
- Alignment: 0 stated anchors contradicted; soft preferences not met: 0 (none)
- Patterns per prescriber are hidden in `runs/brand/<set>/patterns.json` (never runtime input).
- Prescriber values are projected estimates (S026): true count x one factor per prescriber-month (0.85-1.20, A13), one decimal; account cartons are actual shipments (whole numbers)

## Known limits (say these when presenting)
- Metastatic use is left out; real Kisqali counts mix adjuvant and metastatic (600 mg) and cannot separate them (mentor, S059).
- Volume per prescriber is an assumption: no public US prescription counts were found (researcher, 2026-12-10).
- Kisqali is dispensed mainly through specialty pharmacies, which retail-based syndicated data under-counts; companies also use specialty-pharmacy feeds (not modeled).
- Monthly only (real data is also weekly); no working-day or holiday effects.
