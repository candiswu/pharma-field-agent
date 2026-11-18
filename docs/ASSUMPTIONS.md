# Prototype assumptions and open questions

These are **named prototype assumptions**, not company policy. Code, prompts, and eval answers reference
them by ID (e.g. `A1`) so they can be swapped when the mentor or an expert answers. Status:
`open` → `confirmed` / `revised` (record who, when, and what changed).

| ID | Assumption used for now | Why it matters | Ask | Status |
|---|---|---|---|---|
| A1 | A rep can see only: their own notes, follow-ups they themselves recorded, and updates the office told them. No patient-support or medical-team system records. | Defines "authorized records" and which follow-up event types exist | Mentor | open |
| A2 | Access help = rep connects office to a field access/reimbursement contact on request; rep makes no coverage promises and doesn't see coverage decisions unless the office says so. | Shapes access-support actions and the worked example | Mentor | open |
| A3 | Medical questions beyond on-label promotional content → "request medical follow-up" via a medical-information pathway (not automatically an MSL). | Medical-follow-up action boundary | Mentor | open |
| A4 | Any potential safety information in a note is surfaced immediately and routed to designated drug-safety (pharmacovigilance) review, which a qualified PV reviewer owns. Prototype convention: the rep forwards it within **1 business day** of learning of it (a common company practice, S014, not a US legal rule; the manufacturer's own FDA deadline is 15 calendar days for serious unexpected events, S013). The safety result lists which minimum case elements are documented and which are missing: identifiable patient, identifiable reporter, suspect product, adverse event (S015, unverified). No timing, reportability or causality claims beyond this. | Safety path behavior | Mentor + PV reviewer | revised 2026-11-17 (Candis, interim; mentor to confirm Fri). Was: "route to designated safety review", no timing |
| A5 | Site-level staff notes may have no HCP; pre-call for an HCP includes site-level notes for that HCP's site, marked as site-level. | Retrieval scope | Mentor | open |
| A6 | Special situations (e.g., pregnancy, overdose, medication error, lack of effect, off-label use) are flagged "unclear/review needed" and routed to drug-safety review like A4. Product complaints (e.g., a damaged or defective product) are a separate intake from adverse events; a complaint that also involves an adverse event goes to both. Unconfirmed: no authoritative source opened yet (S013 covers overdose and lack of effect). | Safety categories | PV reviewer | revised 2026-11-17 (Candis, interim; mentor to confirm Fri) |
| A7 | Rep call notes record the substance of an interaction, not the hospitality around it. Lunches, meals, catering and in-service/lunch-and-learn events go in separate CRM expense/attendee fields (for meal reporting), not in note text. Source: team feedback 2026-11-16 (Kira); not yet checked against a CRM document. | Synthetic-note realism; generator prompt v5 and `MEAL` check | Mentor | confirmed 2026-11-17 (Candis, team decision; still worth checking against a CRM document) |
| A8 | Each proposed action names who handles it: **medical information** (written answer to an unsolicited question), **MSL** (in-depth scientific discussion; medical affairs, behind a compliance wall from sales), **access & reimbursement** (FRM, called ARM at Novartis: prior authorization, coverage process), or **patient support**. Forwarding to **drug safety** appears only in the separate safety result, never as a proposed action (Candis, 2026-11-17). Reps hand off and never answer off-label questions themselves. MSL referrals are counted and timed on the dashboard but carry **no dollar value** (S016, S017, S018). | Routing detail for actions; dashboard MSL/FRM counts | Mentor | open (added 2026-11-17, Candis) |
| A9 | Brand data a rep sees: monthly prescriber-level new and total prescriptions (NRx/TRx, IQVIA-style), available about 2–3 weeks after month end, plus account-level totals. Kisqali reaches patients through retail and specialty pharmacies. Unconfirmed: no source opened yet (search previews only). | Synthetic brand data and pre-call context | Mentor | open (added 2026-11-17, Candis) |
| A10 | Dollar impact is an estimate, not a finding: value per patient who starts therapy = $100,000 (mentor's figure; ≈ 6 months at list price, vs ≈ $600,000 for a full 3-year course). Conversion rates are adjustable team assumptions; no dollars on convenience actions or MSL referrals. Math and reasons: `docs/DOLLAR_MODEL.md` (sources S009, S011, S012; price unverified). | Dashboard business-impact numbers | Mentor | open |
| A11 | Once a record shows potential safety information was forwarded to drug safety, drug safety (pharmacovigilance) owns the case, including any follow-up with the HCP. The pre-call brief keeps the item in the safety result (flag kept, forwarding noted) and does not list it as an outstanding item for the rep. Exception: if a record shows drug safety asked the rep for follow-up information, that request is an outstanding item. Basis: common industry practice as described in secondary sources (`docs/ARCHITECTURE.md` §9); not verified against a primary source or company SOP. | Pre-call content; keeps the rep out of case follow-up | Mentor (+ PV reviewer) | open; team decision 2026-11-17 (Candis + Kira), mentor to confirm Fri |

## Questions asked before the Nov 16 meeting (answers pending unless noted)
1. Is the worked example (§9) realistic in wording and speaker? Would a rep actually record U01?
2. Which follow-up updates would a commercial rep realistically and permissibly see? (A1)
3. What is the realistic access pathway a rep can offer for adjuvant Kisqali, and what must they never say? (A2)
4. How should a rep route medical questions vs. safety information, and how fast? (A3, A4)
5. Is a pharmacovigilance reviewer available to check safety cases? If not, we will report safety results as unvalidated.
6. Is separating "guidance request fulfilled" from "coverage outcome" useful to a field team?
7. Confirm the Dec 15 presentation format and the class deadline/rubric.
8. Do reps ever mention lunches or in-services in call-note free text, or only in expense/attendee fields? (A7; team decision Nov 17: never)

## Questions for the mentor on Friday (added 2026-11-17)
9. Is "forward to drug safety within 1 business day, listing the four minimum case elements" how a real rep handles a possible side effect they hear about? Who receives it? (A4)
10. Are special situations and product complaints handled as described in A6?
11. Would a rep route to an MSL, medical information, or an access & reimbursement manager the way A8 describes? (A8)
12. What brand data does a rep actually see, how often, and how delayed? Prescriber-level prescriptions, account sales, specialty pharmacy data? (A9)
13. Is $100,000 per patient a reasonable default for the dollar estimate, and what price basis should we cite? (A10)
14. Once a rep has forwarded a possible side effect, does drug safety own all follow-up, so the rep's visit prep should only show that it was forwarded? Would drug safety ever ask the rep to collect follow-up details? (A11)
