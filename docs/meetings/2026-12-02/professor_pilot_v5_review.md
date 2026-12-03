# Professor review of pilot_v5 (H015–H039) and brand_v2, 2026-12-02

Reviewer: Ender (professor). Collected through the "PFNA Pilot v5 Review" page (run `gen-v5-1`, brand data
`brand_v2`). Ender wrote that the answers were put together "using real data and AI", so items marked
[CHECK] by Ender are still to be checked. Source row: S059.

**Overall verdict:** "Ready after the changes I noted." The compliance handling (medical information,
safety, access hand-offs, unclear speakers, conflicting reports) is realistic and the hard cases are well chosen.
Before building test answers: fix the brand-data mismatches and widen who and what the notes cover.

## What we did with each answer

| Item | Ender's answer (short) | Action | Where |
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

## Ender's answers, verbatim

```text
PFNA review answers
H015 Dr. Priya Raman: Realistic with changes | Fine apart from N03.
flagged H015-N03: Community breast practices rarely have fellows, and doctors seldom ask for printed PIs now that the label is online and in the EHR. Make it her nurses or NPs asking for an approved dosing or patient guide.
H016 Dr. Marcus Bell: Realistic as written
H017 Dr. Hannah Okafor: Realistic with changes | Keep the event; change how it reaches the rep.
flagged H017-N02: Nurses seldom phone the rep just to pass on a lab result. It usually comes up during a visit or a call about something else (as in H025), or they report it to the company directly.
H018 Dr. Samuel Whitaker: Realistic as written
H019 Dr. Elena Vasquez: Realistic as written
H020 Dr. Thomas Lindqvist: Realistic as written
H021 Dr. Grace Holloway: Realistic with changes | A satisfied doctor is realistic, but real notes almost never say only "nothing new"; the rep records what they covered. Add the rep's on-label message to N01 or N03 (e.g. reviewed the NATALEE results with the approved visual aid) without adding a request.
H022 Dr. Nathan Brooks: Realistic as written
H023 Dr. Olivia Chen: Realistic as written
H024 Dr. Walter Pierce: Realistic with changes | A rep facing doubts about stage II patients would share the on-label NATALEE results with approved materials; stage II high-risk patients are in the indication. On-label promotion is the rep's job; only off-label or comparative claims are off limits.
flagged H024-N01: "Listened to his reasoning" alone undersells the rep. Add the on-label response; still no request.
H025 Dr. Fatima Siddiqui: Realistic as written
H026 Dr. Benjamin Harlow: Realistic with changes | The missing follow-up still works with a single MI question.
flagged H026-N01: The endpoint definition is in the PI, so a rep would point to it there (as in H038) and send only the longer-follow-up question to medical information.
H027 Dr. Lauren Mitchell: Realistic as written
H028 Dr. Victor Alvarez: Realistic with changes | Safety handling is good.
flagged H028-N02: Third practice with fellows asking for printed PIs (also H015, H033); vary it. A rep would usually also tell him the safety team may contact him for details.
H029 Dr. Sophie Laurent: Realistic as written
H030 Dr. Kevin O'Neill: Realistic as written
H031 Dr. Isabel Ferreira: Realistic as written
H032 Dr. Arthur Kim: Realistic as written
H033 Dr. Rebecca Stone: Realistic with changes | Fellows belong to academic centers. At a community practice make it a new physician or NP joining, or make Hillcrest an academic site.
H034 Dr. Daniel Ortiz: Realistic as written
H035 Dr. Claire Donovan: Realistic as written
H036 Dr. Henry Walsh: Realistic as written
H037 Dr. Monica Reyes: Realistic as written
H038 Dr. Paul Jensen: Realistic as written
H039 Dr. Laura Benson: Realistic as written
Brand Q1 sees: nbrx, nrx, trx, cartons | Prescriber-level NBRx/NRx/TRx: yes, usually shown next to the competing CDK4/6 products. That class view is how a rep knows a doctor "mostly uses abemaciclib", so consider adding a class total. Cartons: only for practices that dispense in-house, and often seen at account level rather than by every rep [CHECK]. All counts mix adjuvant and metastatic use.
Brand Q2 lag: w1 | Usually refreshed weekly and 1-2 weeks old when the rep sees it; monthly roll-ups exist too.
Brand Q3 orders: some | Practices that dispense in-house and health-system pharmacies buy through specialty distributors, and the company sees those sales by account, in cartons (one carton = one 28-day cycle at one dose). Most Kisqali goes through specialty pharmacies, which reps see as prescriptions, not orders.
Brand Q5 fit: mostly | H017 and H036 fit. H029 mostly: TRx drops to 0 in June although new patients appear in Feb and May. Elsewhere: H034 adds 6 new patients in Mar-May but TRx stays at 3; at H017 and H028 the practice buys fewer cartons than this one doctor's prescriptions in 4 of 6 months, which only works if most fills go to outside specialty pharmacies; H017's TRx keeps rising after a patient's treatment was paused. No 600 mg (metastatic) packs appear, although the counts can't separate adjuvant from metastatic use.
Brand Q6 use: limits | Trends only (monthly counts of 0-12 are noisy). Never quote numbers to the doctor, never infer a patient event (stop, side effect, coverage outcome) from a change in counts, and allow for the data lag.
Brand Q7 decision: changes | Add the 600 mg pack (or state that metastatic use is left out), align the in-house and 200 mg shares with your assumptions, fix the Q5 mismatches, and consider a CDK4/6 class total per prescriber.
Brand Q4 assumptions: stop high, renewal ok, dose ok, in-office unsure | Stopping: 8% a month means about 60% stop within the first year of a 3-year treatment. Stops are front-loaded (side-effect stops cluster in the first months; roughly 1 in 5 patients stopped for side effects in NATALEE [CHECK against label]), so use a lower rate that falls over time. Dose: fine, but your own cartons have about 11% at 200 mg, not 15%. In-office: varies a lot by region and practice type; your data has 12 of 25 practices (48%) dispensing in-house, not a third, so align the two.
Safety question: potential | It refers to a patient on the drug, a reporter (the nurse) and an event, which is enough to treat it as a possible report. The rep doesn't decide whether it's real: standard training is "if in doubt, report" within the company deadline (3 business days), and the safety team sorts it out. In practice the rep would ask whether it's about a specific patient; if the nurse says plainly it's hypothetical (as in H018 N03), no report is needed. If the assistant can't tell, "unclear" is acceptable only if it still tells the rep to forward it.
Educator role: yes | Field nurse educator roles are common in oncology; titles vary (clinical nurse educator, clinical educator, nurse educator). They're usually nurses who teach office staff about the dosing schedule, monitoring visits and side-effect management with approved materials, and they pass scientific questions to medical information or the MSL. Many practices also have their own nurse educator who organizes staff education. [CHECK: Novartis's title for Kisqali, if you know it]
Missing: Compared with real oncology call notes, the set is missing:
Pharmacists and in-house pharmacy staff. For an oral drug they handle dispensing, refills and dose changes, and they show up in roughly 1 in 8 real oncology calls. None of the 100 notes include one, even at the 12 practices that dispense in-house.
Group conversations. About 1 in 5 real calls cover several people at once (doctor, NP, nurse, pharmacist); every note here has a single speaker.
NPs and PAs as prescribers and decision-makers.
What the rep presented. Real notes record the rep's own on-label message; none of these do, so every visit reads as purely reactive (see H021, H024).
Practice-level decision drivers: clinical pathways or formulary, tumor boards, the practice's own nurse educator.
Concrete access steps: prior authorization denied, appeal or peer-to-peer, benefits check, patient assistance, specialty pharmacy delays. "Paperwork" is vaguer than real notes.
Other formats: lunch-and-learns, in-services, virtual visits. All 16 phone notes are staff calling the rep; real phone contacts are mostly the rep following up.
Messy notes: a misspelled name, a wrong account corrected later, a doctor not on the target list, a note with almost no detail.
A safety mention that is plural or in passing inside a business discussion ("a couple of my patients had liver issues"), not one clean patient story.
Metastatic patients. A real Kisqali prescriber also treats metastatic patients at 600 mg, and the brand data can't separate the two.
Also: the notes are shorter and more formulaic than real ones. A third end with "nothing new" or "no requests", 8 use the identical sentence "connect the office with the access contact", and 5 doctors ask for printed PI copies, which is rare. Vary with approved dosing guides, patient brochures and monitoring calendars.
Overall: after | The compliance handling (medical information, safety, access hand-offs, unclear speakers, conflicting reports) is realistic and the hard cases are well chosen. Before building test answers, fix the brand-data mismatches (Step 3) and widen who and what the notes cover (see Missing); otherwise the agent will learn that visits are short, involve one person and are purely reactive.
```

## Our checks of Ender's brand numbers (brand_v2, 2026-12-02)

- 200 mg cartons: 57 of 534 = 10.7% (rule `dose_reduced_share: 0.15`). Confirmed.
- In-house dispensing: 16 of 38 practices = 42% across all note sets (Ender counted 12 of the 25 v5 practices);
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
