# Industry terms (for Q&A)

Moved out of the Field Insights Hub on Dec 14 (Candis: the apps keep *How this works*; a real drug safety
or brand user doesn't need a glossary). Worded after Kira's course glossary ("Applied Data Science and AI in
Pharma Commercial", Columbia, Fall 2026, Week 1 handout; S106). General industry usage, not company policy:
our own rules carry their A# in the code and docs.

- **NBRx**: New-to-brand prescriptions: patients with no claim for the brand in a look-back window (typically 12 months), so switches and restarts count. The cleanest adoption metric. NRx (non-refill) is not the same.
- **TRx**: Total prescriptions: NRx + refills. The standard volume measure. It keeps rising while patients stay on a long course (up to 3 years here), so it lags.
- **Share**: Brand ÷ market. Here the market is CDK4/6 inhibitors in adjuvant early breast cancer (Kisqali + abemaciclib in this data). NBRx share shows who wins new patients; TRx share follows later.
- **Rx panel / syndicated data**: Prescription data from pharmacies, projected to 100% and licensed from vendors (IQVIA, Symphony and others); the source of HCP-level NRx/TRx. Published about two weeks after month end, with no diagnosis on it.
- **Brand team**: Cross-functional team (marketing, medical, access, analytics, finance) accountable for the brand's P&L. The main user of Brand insights.
- **Targeting / segmentation**: Choosing which HCPs to promote to (targeting) and grouping them by behaviour, potential and attitudes (segmentation). Ours: potential × Kisqali's NBRx share, rebuilt twice a year (A38).
- **Decile**: HCPs ranked by prescribing volume and split into ten groups; decile 10 = highest. The traditional basis for targeting. We use three volume tiers on the same idea.
- **Writer**: An HCP who wrote at least one prescription in the market in a period. 'Target doctors with prescription data' are writers.
- **Field force / SFE**: Reps organised territories → districts → regions. Sales-force effectiveness (SFE) is the analytics on alignment, targeting, call planning and incentive compensation.
- **Reach and frequency**: Reach: % of target HCPs contacted at least once in a period. Frequency: contacts per reached HCP. The two dials of field-force deployment.
- **Call / detail**: A rep's visit to an HCP (call) and the product discussion within it (detail). Logged in the CRM (e.g. Veeva), the source of promotional activity data.
- **Goal attainment / IC**: Actual NBRx vs goal. Goals split the brand forecast by territory and drive the field's incentive compensation (IC).
- **Leading vs lagging indicators**: Field activity (reach, calls vs plan, follow-through) moves first; prescriptions follow weeks or months later.
- **Market access**: The function that secures formulary coverage and reimbursement with payers and PBMs.
- **Hub / patient services**: Manufacturer-funded help with benefits verification, prior-authorization support, copay assistance. Offered to every eligible patient, never by how much a doctor prescribes (A2).
- **Utilization management (PA, step edit)**: Payer tools that restrict use: prior authorization (the physician must justify), step therapy (try a cheaper drug first), quantity limits. The most common access barrier reps hear.
- **Formulary / tier**: The payer or PBM list of covered drugs, in tiers that set the patient's cost share; specialty tiers often carry coinsurance.
- **Specialty pharmacy**: Dispenses high-cost therapies such as oral oncology and supports adherence; often PBM-owned.
- **Abandonment**: A prescription adjudicated but never picked up, strongly driven by out-of-pocket cost. We assume 18% of open access issues end this way (A10).
- **WAC / gross-to-net**: WAC is the published list price to wholesalers. Gross-to-net (rebates, chargebacks, copay support...) takes it down to net price. Our dollars are at WAC, so real net revenue would be lower (A10, A19).
- **Lifetime value**: List price per cycle × expected cycles on therapy: what one patient who never starts is worth at WAC. A mentor-agreed lower bound, not a forecast.
- **MLR review**: Medical-legal-regulatory review of every promotional asset for label consistency and fair balance. Reps use only MLR-approved materials.
- **Medical affairs / MSL**: The non-promotional scientific function: MSLs, medical information, publications. Unsolicited questions beyond approved materials go to Medical Information, not the rep (A3).
- **Compliance / anti-kickback**: Makes sure promotion, payments to HCPs and data use follow FDA, OIG, anti-kickback and privacy rules. Here: no access help tied to volume, no rep or HCP ranking.
- **Pharmacovigilance (PV)**: Monitoring and reporting adverse events (AEs). Any AE mentioned to a rep must be reported; our target is drug safety within one business day (A4).
- **Human in the loop**: A person reviews AI output before it drives a decision; the norm in regulated commercial functions. The AI never closes a safety case or files a report: a person in drug safety decides.
- **Agentic AI**: AI that performs dedicated tasks with tools and data, with human review kept in the loop. Our assistant reads notes, checks evidence and suggests next steps for the rep to approve.
- **NLP topic extraction**: Reading free-text field notes to tag themes and topics (access barriers, education needs...); each tag is checked against the note's exact words.
