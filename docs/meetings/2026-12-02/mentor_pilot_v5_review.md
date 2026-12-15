# Mentor review of pilot_v5 (H015–H039) and brand_v2, 2026-12-02

Reviewer: our mentor. Collected through the "PFNA Pilot v5 Review" page (run `gen-v5-1`, brand data
`brand_v2`). The mentor wrote that the answers were put together "using real data and AI", so items marked
[CHECK] by the mentor are still to be checked. Source row: S059.

**Overall verdict:** "Ready after the changes I noted." The compliance handling (medical information,
safety, access hand-offs, unclear speakers, conflicting reports) is realistic and the hard cases are well chosen.
Before building test answers: fix the brand-data mismatches and widen who and what the notes cover.

## The mentor's answers (summarized) and what we did with each

| Item | Mentor's answer (short) | Action | Where |
|---|---|---|---|
| 18 of 25 doctors | Realistic as written | Kept | — |
| H015-N03 | Community practices rarely have fellows; doctors seldom ask for printed PIs | Nurses want an approved patient dosing guide | gen-v5-1 review_log |
| H017-N02 | Nurses seldom phone a rep just to pass on a lab result | Comes up in passing during a visit about something else; speaker still nurse | same |
| H021 | Notes record what the rep covered, not only "nothing new" | Rep's on-label NATALEE message added to N01; no request | same |
| H024-N01 | On-label promotion is the rep's job; stage II high-risk is in the indication | On-label response added; still no request | same |
| H026-N01 | Endpoint definition is in the PI (as in H038) | Rep points to the PI; only the follow-up question goes to MI; still no event | same |
| H028-N02 | Third "fellows + printed PI"; rep would say safety may contact him | Patient brochures; "drug safety team may contact him" added | same |
| H033 | Fellows belong to academic centers | Fellow → new nurse practitioner; Hillcrest stays community (decided by Kira 2026-12-02) | same |
| Formulaic phrasing | A third end "nothing new"; "connect the office with the access contact" ×8; 5 printed-PI requests | 8 "nothing new" notes now record the rep's on-label message with varied materials (11 kept terse on purpose); access sentence varied; 3 access cases made concrete (PA sent back, benefits check, specialty pharmacy hold); 4 phone notes are now the rep calling | same |
| Brand Q1 | Prescriber NBRx/NRx/TRx yes, usually beside competing CDK4/6 products; cartons only for in-house dispensers, often account level [CHECK]; counts mix adjuvant and metastatic | A9 revised | ASSUMPTIONS A9 |
| Brand Q2 | Weekly refresh, 1–2 weeks old; monthly roll-ups exist | A9/A13 revised | A9, A13 |
| Brand Q3 | In-house dispensers and health-system pharmacies buy via specialty distributors (cartons, by account); most Kisqali goes through specialty pharmacies, seen as prescriptions | A9 revised | A9 |
| Brand Q4 | 8%/month stop too high (≈60% stop in year 1); use a falling rate (≈1 in 5 stopped for side effects in NATALEE [CHECK]); 200 mg share in data ≈11% not 15%; in-house share in data ≈48% not ⅓ | A13 revised; applied in brand_v3 | A13, `config/brand_rules.yaml` |
| Brand Q5 | Mostly fits; mismatches at H029, H034, H017, H028; no 600 mg packs | Fixed in brand_v3 (see below) | `src/pfna_gen/brand.py` |
| Brand Q6 | Trends only; never quote numbers to the doctor; never infer a patient event; allow for lag | Recorded in A9. Brand data never enters a model prompt; the Rep Assistant's Rx-trend caption now states these limits | A9, `app/rep_assistant/views/brief.py` |
| Brand Q7 | Approve with changes: 600 mg pack or state metastatic left out; align shares; fix Q5; consider CDK4/6 class total | brand_v3: metastatic left out and stated; shares aligned; Q5 fixed; class total = future work | `data/pilot/brand/brand_v3/` |
| Safety question | "Potential": a patient on the drug, a reporter and an event are enough. "If in doubt, report" within the company deadline (3 business days); rep asks if it's a specific patient; if plainly hypothetical (as H018-N03), no report; "unclear" acceptable only if it still says to forward | Matches A4/A6 routing (unclear → drug safety). **Deadline conflicts with A4 (1 business day, S014): team kept 1 business day as the stricter default (Q22, Kira 2026-12-02)** | A4, Q22 |
| Educator role | Yes: field nurse educator roles are common in oncology; titles vary; teach office staff on schedule, monitoring and side-effect management with approved materials; pass scientific questions to MI/MSL. Many practices have their own nurse educator. [CHECK Novartis's title] | A12: role exists in industry; Novartis title still unconfirmed | A12, Q15 |
| Missing coverage | Pharmacists; group conversations; NPs/PAs as prescribers; the rep's own message; pathways, tumor boards, practice nurse educators; concrete access steps; other formats (lunch-and-learns, in-services, virtual); rep-initiated phone follow-ups; messy notes; plural/in-passing safety mentions; metastatic patients | Partly addressed by the edits above; the rest needs new histories (**Proposed**: a small pilot_v6, not yet agreed) | — |

## Our checks of the mentor's brand numbers (brand_v2, 2026-12-02)

- 200 mg cartons: 57 of 534 = 10.7% (rule `dose_reduced_share: 0.15`). Confirmed.
- In-house dispensing: 16 of 38 practices = 42% across all note sets (the mentor counted 12 of the 25 v5 practices);
  rule `in_office_dispensing_share: 0.35`. Confirmed mismatch.
- H034: NBRx 3, 2, 1 in Mar–May while TRx stays 3. H029: TRx 2 → 0 in June after a May new patient. H017: TRx
  flat-to-rising after the Feb 25 pause. Confirmed: new patients and stops are not carried into TRx.

## brand_v3 result (2026-12-02)

| Check | brand_v2 | brand_v3 |
|---|---|---|
| 200 mg share of cartons | 10.7% | 17.3% (rule 15%; small-count noise, no rounding bias) |
| Practices dispensing in-house | 16 of 38 (42%) | 13 of 38 (34%; rule 35%) |
| H017 TRx (pause stated Feb) | 8, 10, 11, 11, 11, 11 | 8, 10, 11, 12, 12, 12 (one patient leaves in Mar; two new start) |
| H029 TRx | 0, 1, 1, 1, 2, **0** | 0, 1, 1, 1, 2, 1 |
| H034 TRx (6 new Mar–May) | 0, 0, 3, 3, 3, 3 | 0, 0, 3, 4, 5, 5 |
| H028 practice cartons vs doctor's TRx | fewer in 4 of 6 months | more in every month |
| H017 practice cartons vs doctor's TRx | fewer in 4 of 6 months | more in 4 of 6 months |
