# Prototype assumptions and open questions

These are **named prototype assumptions**, not company policy. Code, prompts, and eval answers reference
them by ID (e.g. `A1`) so they can be swapped when the mentor or an expert answers. Status:
`open` → `confirmed` / `revised` (record who, when, and what changed).

| ID | Assumption used for now | Why it matters | Ask | Status |
|---|---|---|---|---|
| A1 | A rep can see only: their own notes, follow-ups they themselves recorded, and updates the office told them. No patient-support or medical-team system records. | Defines "authorized records" and which follow-up event types exist | Mentor | open |
| A2 | Access help = rep connects office to a field access/reimbursement contact on request; rep makes no coverage promises and doesn't see coverage decisions unless the office says so. | Shapes access-support actions and the worked example | Mentor | open |
| A3 | Medical questions beyond on-label promotional content → "request medical follow-up" via a medical-information pathway (not automatically an MSL). | Medical-follow-up action boundary | Mentor | open |
| A4 | Any potential safety information in a note is surfaced immediately in the demo as "route to designated safety review" — no timing, reportability, or causality claims. | Safety path behavior | Mentor + PV reviewer if possible | open |
| A5 | Site-level staff notes may have no HCP; pre-call for an HCP includes site-level notes for that HCP's site, marked as site-level. | Retrieval scope | Mentor | open |
| A6 | Product complaints / special situations (e.g., pregnancy, overdose, off-label use) are flagged as "unclear/review needed" until a policy exists. | Safety categories | PV reviewer | open |
| A7 | Rep call notes record the substance of an interaction, not the hospitality around it. Lunches, meals, catering and in-service/lunch-and-learn events go in separate CRM expense/attendee fields (for meal reporting), not in note text. Source: team feedback 2026-11-16 (Kira); not yet checked against a CRM document. | Synthetic-note realism; generator prompt v5 and `MEAL` check | Mentor | open |
| A10 | Dollar impact is an estimate, not a finding: value per patient who starts therapy = $100,000 (mentor's figure; ≈ 6 months at list price, vs ≈ $600,000 for a full 3-year course). Conversion rates are adjustable team assumptions; no dollars on convenience actions or MSL referrals. Math and reasons: `docs/DOLLAR_MODEL.md` (sources S009, S011, S012; price unverified). | Dashboard business-impact numbers | Mentor | open |

## Questions to send the mentor this week
1. Is the worked example (§9) realistic in wording and speaker? Would a rep actually record U01?
2. Which follow-up updates would a commercial rep realistically and permissibly see? (A1)
3. What is the realistic access pathway a rep can offer for adjuvant Kisqali, and what must they never say? (A2)
4. How should a rep route medical questions vs. safety information, and how fast? (A3, A4)
5. Is a pharmacovigilance reviewer available to check safety cases? If not, we will report safety results as unvalidated.
6. Is separating "guidance request fulfilled" from "coverage outcome" useful to a field team?
8. Do reps ever mention lunches or in-services in call-note free text, or only in expense/attendee fields? (A7)
7. Confirm the Dec 15 presentation format and the class deadline/rubric.
