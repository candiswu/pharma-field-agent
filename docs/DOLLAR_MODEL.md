# Dollar model: how PFNA estimates business impact

Prepared November 17, 2026 · updated December 4, 2026 · Assumption **A10** in `docs/ASSUMPTIONS.md` · Status: revised to lifetime value (mentor, Dec 4); the sections below the update are the original Nov 17 model

## Update Dec 4, 2026 (mentor): lifetime value per patient

The mentor asked for the brand view: **how much revenue one patient brings on average (lifetime value, LTV)**, and
how winning or losing one patient through an action here turns into dollars. This replaces the $100,000 default
(kept as the conservative scenario). Inputs live in `app/dashboard_config.json`, computed in
`app/command_center/cc_data.py` (`lifetime_value`, `revenue_at_risk`, `value_protected`).

| Step | Math | Result | Source |
|---|---|---|---|
| Patients who finish 3 years | 62.8% × 39 cycles | 24.5 cycles | S065 (NATALEE 5-year), S009/S011 |
| Patients who stop for side effects | 19.7% × ~4.5 cycles (median ~4.2 months) | 0.9 cycles | S064 |
| Patients who stop for other reasons | counted as 0 | 0 | lower bound (no source for their duration) |
| Expected cycles per patient who starts | sum | **≈ 25.4 cycles** | |
| **Lifetime value (list price)** | 25.4 × $15,280 | **≈ $388,000** | S094 (Novartis list price) |
| Revenue at risk per open access issue | 18% abandonment × $388k | **$69,840** | S066 (Doshi 2018); per-issue use A19 |
| Value at stake per resolved access issue | same | $69,840 | help text only, not causation |

- **Revenue at risk** = access issues × 18% × LTV, shown as a **range** (final review, Dec 11; A19): known open
  issues (handed to the access contact, or the office says still open) up to all open or unknown (nothing logged
  since, or an unclear office update). On Jun 30: 21 to 30 issues = $1.47M–$2.10M ($0.38M–$0.54M at $100k). It
  sizes the opportunity a pilot would test; it is not a forecast or a result.
- **Resolved issues are a count** ("Access issues resolved: 8 of 38"). The value at stake in them (8 × $69,840 =
  $558,720) is help text only, not a headline: the office, the access team and the payer do the work (SPEC §10).
- **List, not net:** rebates and discounts are not public, so real net LTV is lower. Say so on every slide; the
  $100k scenario (≈ 26% of list LTV) shows the low end.
- Convenience actions and MSL/medical referrals still carry **no dollars**.

> Ready to say: "One patient who starts adjuvant Kisqali is worth about $388,000 at list price on average, counting
> only patients who finish the 3 years or stop early for side effects. About 18% of new oral cancer prescriptions are
> never filled, and we apply that rate to each open access issue, so each one puts about $70,000 at risk."

### How access issues are counted (Dec 4, Kira; Candis to confirm)

One access problem counts once. A later note at the same office about the **same kind** of problem
(same topic), while the first is not yet reported resolved, updates that issue instead of adding a
new one. Different kinds of problems stay separate, because we never assume two notes are about the
same patient (H005). Before this rule, follow-up notes such as "she thinks it got sorted out" were
sometimes tagged as new requests: H019 counted 3 times, H035 and H039 twice. That overstated revenue
at risk by about $208k, and the total moved between AI runs ($1.04M, then $973k). With the rule, both
runs give the same result: **11 open issues = $764,280 at risk; 3 resolved = $208,440 at stake**
(lifetime value $388k × 18%; Dec 4 data, historical). Current figures always come from `docs/NUMBERS.md`
(`python scripts/numbers_sheet.py`).

## Why a model, and not "found" numbers

PFNA runs on fictional data that we write ourselves. If the synthetic-data agent wrote "5 access issues
resolved → 5 new prescriptions," the dashboard would only show back what we put in. So the dashboard
uses a **labeled calculator**:

> estimated value = (count PFNA actually produced) × (assumed conversion rate) × (assumed value per patient)

- **Counts** (for example, access issues caught and routed, and days to follow-up) come from real PFNA outputs.
- **Conversion rates and dollar values** are assumptions, shown on screen and adjustable.
- The result is always labeled **"estimate"**. It is not a claim that PFNA increased sales (SPEC §10).

## Inputs

| # | Input | Value | Source | Status |
|---|---|---|---|---|
| 1 | List price per 28-day cycle, 400 mg adjuvant dose | **$15,280** | S094: Novartis's published list price (WAC), "$15,280 per month" (a month = 4 weeks) for the 400 mg dose strength, as of 2026-08-26 (same figure reported as of 2025-02-24) | **Confirmed** 2026-12-10 (replaces the secondary $15,200, S012) |
| 2 | Adjuvant treatment length | **3 years** | S009 (NATALEE trial); S011 (label) | Confirmed |
| 3 | Cycle length | **28 days** (21 on, 7 off) | S011 (label) | Confirmed |
| 4 | Default value per patient who starts therapy | **$100,000** | Mentor's figure, Nov 16 meeting | Assumption (A10) |

### Why we chose each number

| Choice | Why |
|---|---|
| **$15,280 per cycle** | Novartis's own published list price (S094); the same figure was reported for Feb 2025, so it was in force through the simulated period (Jan–Jun 2026). Earlier we used a secondary $15,200 (S012). The official 2017 launch price (≈ $8,760/cycle, snippet only) is too old because drug prices usually rise every year. We use $15,200 only as a reference point, not as the default value. |
| **Price per 28-day cycle** (not per month or per pack) | Kisqali is dosed in 28-day cycles (21 days on, 7 off), so billing and supply follow cycles. Counting cycles avoids overcounting the 7 days off. |
| **3 years** | This is the treatment length in the NATALEE trial and on the label, so it is the maximum a patient would normally receive in the adjuvant setting. |
| **Rounding** (13 cycles/year, 39 cycles, ≈ $200k, ≈ $600k) | The price itself is uncertain, so exact figures would suggest precision we don't have. Round numbers are easier to explain and remember. |
| **$100,000 as the default** | It is the mentor's figure, and it sits safely below every list-price estimate: about 6 months of therapy, a sixth of the full course. It leaves room for discounts, rebates and patients who stop early, so it is hard to call an overstatement. |
| **50% conversion in the example** | It is a round, neutral placeholder with no source. It only shows how the calculator works. The dashboard lets the user change it, and the mentor is asked to suggest a realistic value. |
| **2-month baseline** | The mentor described this as what happens without PFNA ("MSL would reach out 2 months later"). It is his estimate, not a measured figure. |
| **No dollars for convenience actions** | You confirmed that 1–2 in 10 actions are convenience items (scheduling, materials). They don't lead to a patient starting therapy, so giving them a dollar value would inflate the result. |
| **No dollars for MSL/medical referrals** | In real companies, medical affairs is separated from sales and not measured on revenue (industry articles found in research, not yet added to the register). Putting dollars on MSL activity would look like a compliance problem to a pharma audience. |

Note on S011: the label version we opened is dated July 2026, which is after the simulated period
(Jan–Jun 2026). It is used here only to explain the cycle arithmetic. It is never used for note content.
The 3-year duration matches NATALEE (S009, 2024).

## Calculations (rounded)

| Step | Math | Result |
|---|---|---|
| Cycles per year | 365 ÷ 28 = 13.04 | **≈ 13 cycles** |
| Cycles in the full course | (3 × 365) ÷ 28 = 1,095 ÷ 28 = 39.1 | **≈ 39 cycles** |
| Cost per year (list) | 13 × $15,280 = $198,640 | **≈ $200,000** |
| Cost per month (list) | $197,600 ÷ 12 = $16,467 | **≈ $16,500** |
| Full 3-year course (list) | 39 × $15,280 = $595,920 | **≈ $600,000** |
| What $100,000 represents | $100,000 ÷ $15,280 = 6.5 cycles | **≈ 6–7 cycles (~6 months)** |

## Why we use $100,000 rather than $600,000

- **List price is not revenue.** Rebates, discounts and copay assistance lower what the company actually earns, and those figures are not public.
- **Not every patient finishes 3 years.** Some stop early because of side effects or other reasons. (NATALEE: 19.7% stopped for side effects, S064; used in the lifetime-value math above. Closed 2026-12-06.)
- **Conservative numbers are easier to defend** in a presentation.

## Example scenarios

The example uses 12 access issues resolved × an assumed 50% that lead to a patient starting therapy = 6 patients.

| Scenario | Value per patient | 6 patients |
|---|---|---|
| Conservative (default) | $100,000 | **$600,000** |
| 1 year on therapy, list price | ≈ $200,000 | ≈ $1.2 million |
| Full 3-year course, list price | ≈ $600,000 | ≈ $3.6 million |

## How the dashboard uses this

- **Access issues (FRM / access support):** count × conversion rate × value per patient, with sliders for both assumptions.
- **Speed:** days from request to follow-up with PFNA, compared with a baseline of about 2 months (mentor: "MSL would reach out 2 months later"). The baseline is an assumption.
- **Convenience actions** (about 1–2 in 10, such as scheduling or dropping off materials): **no dollar value**.
- **MSL / medical-information referrals:** shown as counts and response times only. Medical affairs is kept separate from sales and is not measured on revenue.

## Ready-to-say version

> "At a list price of about $15,280 per 28-day cycle, a full 3-year adjuvant course is about $600,000 per
> patient. We use $100,000, roughly six months of therapy, as a conservative value, because net prices
> and early discontinuation lower real revenue. All inputs are adjustable assumptions, not company figures."

## To do before December 15

1. Replace input 1 with a dated official price from Novartis or a pricing compendium. Record it in `research/source_register.csv` and note whether its date falls after June 2026.
2. Done 2026-12-06: NATALEE early-discontinuation rate found (19.7% for side effects, S064).
3. Mentor to confirm the $100,000 value and the conversion-rate default.
