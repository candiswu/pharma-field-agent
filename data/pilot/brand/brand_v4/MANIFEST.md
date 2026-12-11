# Synthetic brand data `brand_v4`

Fictional. Built by `scripts/generate_brand.py` on top of the notes listed below (notes unchanged).
Rules: `config/brand_rules.yaml`; research: `research/brand_data/BRAND_DATA_RESEARCH.md`; assumptions A9, A13 (revised after the mentor's review, S059).

- Rules sha a00c826d03a8ab33, seed 20261123; months 2026-01 to 2026-06; available 14 days after month end
- Note sets: data/pilot/approved_v4, data/pilot/generated/smoke-1
- Prescribers: 70 (63 reported; not reported: H021, H024, H029, T01-X01, T01-X05, T02-X02, T03-X04)
- Practices with in-office dispensing (account cartons): S015, S016, S017, S020, S025, S028, S029, S03, S034, S035, S040, S045, S047, S049, S07, S08, S14
- Rows: 2850; measures nbrx, nrx, trx (prescriber) and account_cartons (practice, by NDC)
- CDK4/6 class total per prescriber (class_nbrx, class_trx; Kisqali + abemaciclib, adjuvant only; mentor S059; new-patient shares calibrated to S084, A13): Kisqali 4453.9 of 10214.9 class TRx = 44%; share basis per prescriber: default 58, mainly_uses_other_therapy 3, uses_both_options 2. Abemaciclib also shown by itself (abemaciclib_nbrx, abemaciclib_trx; A9)
- Market trend (S001 launch stock, S034 course length, direction from S036/S037/S083/S084; A13): territory TRx by month [628.8, 658.5, 719.4, 745.0, 817.3, 884.9] (+32% last two vs first two months), NBRx [53.0, 46.1, 61.5, 68.2, 68.5, 77.8]; Kisqali share of new CDK4/6 patients 56% (S084: >60% US); share of class TRx 39% -> 47%
- Reduced-dose (200 mg) cartons: 180.0 of 1119.0 = 16.1% (rule 15%); practices dispensing in-house: 17 of 70 = 24% (rule 35%)
- Adjuvant doses only (400 mg, 200 mg): metastatic use (600 mg) is left out on purpose; real pharmacy counts mix both and cannot separate them
- Stops: front-loaded rate by months on therapy; stops or pauses stated in notes are enforced (6 anchors)
- Alignment: 0 stated anchors contradicted; soft preferences not met: 0 (none)
- Patterns per prescriber are hidden in `runs/brand/<set>/patterns.json` (never runtime input).
- Prescriber values are projected estimates (S026): true count x one factor per prescriber-month (0.85-1.20, A13), one decimal; account cartons are actual shipments (whole numbers)

## Known limits (say these when presenting)
- Metastatic use is left out; real Kisqali counts mix adjuvant and metastatic (600 mg) and cannot separate them (mentor, S059).
- Volume per prescriber is an assumption: no public US prescription counts were found (researcher, 2026-12-10).
- Kisqali is dispensed mainly through specialty pharmacies, which retail-based syndicated data under-counts; companies also use specialty-pharmacy feeds (not modeled).
- Monthly only (real data is also weekly); no working-day or holiday effects.
