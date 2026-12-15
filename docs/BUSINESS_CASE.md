# PFNA business case — the "why"

Living document · started November 24, 2026 (Candis + Claude, after the professor's feedback) · **Status: agreed direction (SPEC v1.12)**
Every claim below is either sourced (`S###` in
`research/source_register.csv`), an assumption (`A#` in `docs/ASSUMPTIONS.md`), or marked **[to source]**. Nothing
marked [to source] goes on a slide until it is sourced or reworded.

---

## 1. One-sentence pitch

> Reps forget what they promised and which practices are stuck on access. PFNA turns whatever a rep jots down into a
> private, evidence-cited plan for the next visit, routes potential safety information to drug safety the same day,
> and shows field leadership every practice still stuck on access, so each one gets the access team (whatever the
> doctor prescribes), without anyone reading a rep's notes.

## 2. What went wrong in the first pitch (professor, Nov 2026)

| Feedback | What it means in pharma terms | Our fix |
|---|---|---|
| "Reps are reluctant to write anything… they know it's monitored" | Call notes are company records. Compliance reviews them, and reps write them to be short and safe **[to source: call-note compliance review]** | Lead with the **rep's** benefit (the pre-call brief), accept a 30-second voice or bullet debrief, never show note text to managers |
| "Don't put the dashboard and the rep workbench in the same place" | Reps compete for incentive compensation (IC). Peer visibility is a compliance and morale problem | Three **separate surfaces** with separate access (§3) |
| "Refine your audience to field-force leadership" | Leadership manages reps against goals. Goals come from the brand forecast, and IC pays on attainment | Leadership view speaks in **goal-gap and revenue at risk**, from Rx data, not note text |
| The other NBA group tied to prescribing over a time window | Prescriber-level syndicated Rx data (NRx, TRx, NBRx) is the shared currency of commercial ops, with a lag (S025–S027, A13) | Every recommendation is joined to the HCP's Rx trend (brand_v2), with the data lag shown honestly |

## 3. Who uses it: two products, one engine (decided Nov 24, Candis)

The **Rep Assistant** is the front office. The **Command Center** is the back office, an internal app that reps
cannot open. Details are in ROADMAP_V2 §0.

| Product · area | User | Sees | Never sees | Decision it changes |
|---|---|---|---|---|
| **Rep Assistant** (private login) | One rep | Own call plan: today's follow-ups, pre-call brief, after-call actions, the HCP's Rx trend | Other reps' anything; aggregated insights | What to bring and resolve on the next visit; what to route to whom |
| Command Center · **Brand insights** | Brand team, marketing, insights & analytics | Themes aggregated across all notes (access barriers by payer type, objections, education needs, competitor mentions), above a minimum group size | Any single note, rep or HCP | Where to fix access, what education to build, how the competitive story is shifting |
| Command Center · **Field leadership** | District/regional manager, head of field force | Open access issues × Rx volume, revenue at risk (A10) vs goal, follow-through time | Note text, patient detail | Where to send field reimbursement managers (FRMs) and coaching; which goal gaps are access-driven |
| Command Center · **Drug-safety queue** | Pharmacovigilance intake (simulated) | Potential safety information with verbatim evidence and minimum case elements (SPEC §7, A4) | Commercial actions, Rx data | Whether a field-sourced report is complete and on time |
| Command Center · **AI operations** | Commercial ops / IT / data science | Cost per brief and per rep, latency by stage, versions, quality over time, ROI | Note text | Whether to scale it, to which brands, at what cost |

Why the safety queue matters for the pitch: companies must collect and report adverse events their employees learn about,
and reps are trained to forward them quickly (SPEC A4: 1-business-day convention, interim). A missed report is a
regulatory risk. That makes PFNA something **compliance can approve**, which is the usual blocker for generative AI on
call notes **[to source: AE-in-field-notes obligation; pharma GenAI compliance concerns]**.

## 4. Reality checks (use before every feature)

Each line is a rule the real industry runs on. If a feature breaks one, stop and rethink it.

| # | Reality | Consequence for PFNA | Status |
|---|---|---|---|
| R1 | Reps see only their own territory; managers see their reps; peers never see each other | Separate logins and data scopes | [to source] |
| R2 | Brand forecast → territory goals → IC paid on attainment | Leadership metrics framed as goal gap; never rank reps against each other on screen | Professor, Nov 2026; [to source] |
| R3 | Prescriber Rx data is syndicated, de-identified, weekly, lagged | Show "data as of"; no prediction finer than the lag allows; no patient-level Rx | S025–S027, A13 |
| R4 | Hub/claims data is patient-level, HIPAA-protected, walled off from sales | Reps never see PA status per patient; access issues go to FRMs/access & reimbursement | S033 (low confidence), config/brand_rules.yaml |
| R5 | Medical/MSL is firewalled from sales and not measured on revenue | No dollars on MSL/medical-information referrals | A8, DOLLAR_MODEL.md |
| R6 | Reps may only use MLR-approved (medical-legal-regulatory) materials and claims | PFNA **never writes new messaging to HCPs**; it can point to an approved resource by name only | [to source] |
| R7 | The company must report serious, unexpected adverse experiences to FDA within 15 calendar days of first receiving them, from any source, under written procedures (21 CFR 314.80). The common internal rule that reps forward within 24 hours / 1 business day is a **company SOP convention, not regulation** (no public source found) | Safety result is separate, same-day, never hidden by a commercial action | S013; A4 stays an assumption |
| R8 | Call notes are discoverable company records reviewed by compliance | Treat notes as sparse and strategic; value must not depend on reps writing more | Professor, Nov 2026 |
| R9 | Synthetic data cannot prove sales lift | Impact is shown as counts PFNA produced × labeled assumptions; "estimate" on every dollar | SPEC §10, A10 |

## 5. Impact chain (what we can show now vs what needs a real pilot)

| Metric the org already tracks | How PFNA moves it | What we show with synthetic data | What a real pilot would measure |
|---|---|---|---|
| Rep time on pre-call planning and call reporting | Brief in seconds; 30-second voice debrief | Timed exercise or token/latency per brief | Minutes saved per rep per week **[to source: rep admin time]** |
| Open requests left without follow-up | Pre-call brief lists every undocumented open item with evidence | Recall of open items on held-out cases vs a rule-based baseline | Requests closed per rep per month |
| Time to resolve access issues (speed to therapy) | Access issues routed to the right handler on the day they are noted | Days from note to routed action in the simulated timeline | Days from first mention to hub enrollment **[to source: PA delay → abandonment]** |
| NBRx / TRx vs goal at affected prescribers | Leadership sees access issues where Rx volume is at stake | Revenue at risk = open access issues × A10 value, labeled estimate | Difference-in-differences NBRx, pilot vs control territories |
| Brand decisions informed by field voice (access, objections, education) | Themes from every note aggregated nightly, instead of anecdotes from a few reps | Theme counts and trends from the synthetic notes, checked against the scenarios we planted | Time from emerging field theme to brand action **[to source: field insights practice]** |
| Cost to serve the field with AI | Measured cost per brief and per rep, caching, batch pricing | Real token cost and latency from our runs, projected to N reps and brands | Actual run cost vs rep hours saved |
| Field AE report completeness and timeliness | Potential safety information flagged with evidence and missing case elements | Safety recall on held-out cases; zero misses is the bar | Field-sourced reports within the company's window |

## 5b. What already exists in industry (research, Nov 24, 2026) — read before claiming novelty

Big vendors already ship parts of what PFNA does. We must say this ourselves before a pharma leader does:

| Vendor product (vendor claims, snippet-level) | Overlaps with PFNA | Source |
|---|---|---|
| Veeva Vault CRM AI agents (from Dec 2025): Pre-call Agent, Voice Agent (dictation → draft call report the rep reviews), Free Text Agent (flags compliance issues in notes) | Pre-call brief, voice debrief, note screening | S047, S048, S049, S020 |
| IQVIA NBA and Field Force Agent: recommendations, call prep, territory planning from CRM and notes | Pre-call brief, today's follow-ups | S050 |
| IQVIA Vigilance Detect: AI flags adverse events, product complaints and off-label use in CRM logs, with human validation | Safety screen | S023 |
| Aktana (acquired by PharmaForceIQ, Jan 2026): NBA suggestions | Today's follow-ups | S051 |

**What this means:** the market has validated the need. Novartis-size companies are buying this now, which is the
strongest possible "why." So PFNA's contribution is **not** "AI pre-call briefs exist." It is how to make them
**trustworthy, measurable and connected**, which the vendor materials we found do not show:

1. **Proof, not claims.** A held-out evaluation with reviewed answers, a rule-based baseline, safety recall, and an eval
   gate on every change. Vendors publish marketing claims (for example "100% accuracy" on a case study); we show
   our method and its failures.
2. **Evidence and speaker integrity.** Every claim is validated as a verbatim quote, with the speaker preserved
   (coordinator ≠ physician), and failure becomes `incomplete`. We found nothing showing vendors do this.
3. **Open-item lifecycle.** Tracking a request across months of notes until a record shows it was resolved, instead of
   summarizing the last call.
4. **Field voice → brand decisions.** Aggregating themes across all notes and joining them to Rx and access data
   for the brand team (the Command Center).
5. **Vendor-neutral and portable.** The brand pack, cost model and evaluation harness work for any brand and any CRM.

Pitch line: *"Veeva and IQVIA proved the industry wants this. We built the part nobody shows: how you know it's
right, and how field conversations become brand decisions."*

## 6. Why this is not "just another NBA" (vs the other group)

| | Typical NBA engine (other group) | PFNA |
|---|---|---|
| Question answered | **Who** to call, from structured Rx/CRM data | **What** is still open with that HCP, **why**, and who should handle it |
| Input | Structured tables | Unstructured notes from physicians, nurses, coordinators, plus Rx trend |
| Output | Score or ranked list | Cited findings (verbatim evidence), routed actions, separate safety result |
| Trust | Model accuracy | Evidence validation, no future leakage, speaker attribution, held-out evaluation |
| Fit | Decides the call plan | **Plugs in after any targeting model**: once a rep knows who, PFNA tells them what |

The last row is the pitch: we complement the other group's approach instead of competing with it.

## 7. What we never claim

- That PFNA increased prescriptions (synthetic data, R9).
- Any dollar figure on medical/MSL activity (R5) or on convenience actions (DOLLAR_MODEL.md).
- Patient treatment advice, HCP ranking, or rep ranking (SPEC v1 out of scope; R2).
- Any company policy not sourced or tagged `A#`.

## 8a. Research status (Nov 24 run; registered as S034–S056, raw notes in research/notes/)

| Claim | Result |
|---|---|
| Call notes are discoverable company records | **Supported** (Bloomberg Law / Tucker Ellis, 2017). "Reps keep notes short" itself: no source; it rests on the professor's feedback |
| AE forwarding obligation | Regulation supported (21 CFR 314.80); the one-business-day internal target is a company convention, unsourced (keep as A4) |
| AI screening of notes for AEs exists | Supported (IQVIA Vigilance Detect, Veeva Free Text Agent; vendor claims) |
| Rep admin time | **Weak.** Deloitte: reps spend under a third of their time with customers. No recent pharma call-reporting figure. Don't put a number on a slide |
| PA delays / abandonment (oral oncology) | Supported but not breast-specific: 72% of new oral anticancer scripts needed PA (ASCO 2021); median 12 days to receipt; abandonment 10% → 49% as out-of-pocket rises (JCO 2018). The 2026 Part D $2,100 cap may date the cost figures |
| FRMs and hub data walled off from sales | **Partly.** The firewall varies by manufacturer; the Warner Chilcott 2015 case shows the risk |
| Goals from the forecast | Supported (IQVIA 2023: top-down allocation; fair goal-setting is the top sales-ops challenge) |
| MLR: approved materials only | Human MLR review is required (Veeva); no authoritative "GenAI can't write claims" source. Keep R6 as our design rule, not a cited law |
| Kisqali WAC | **Found (Dec 2026):** $15,280 list price per 28-day cycle (S094; cross-check S093), so about $388k lifetime value per patient (DOLLAR_MODEL). $100k stays as the conservative case (A10); net revenue after rebates is lower |
| Field insights aggregated for brand strategy | Supported in principle (Bain, medical affairs); competitive-intelligence limits need compliance input |
| HCP access restrictions | Supported: oncology among the most restricted (Veeva Pulse 1Q24; ZS: 65% of oncologists limit access). "HCPs prefer fewer, relevant visits" is **not** supported, so say "access is scarce, so every visit must count" instead |
| GenAI value in pharma | McKinsey: $60–110B/yr (industry-wide; not per rep) |

## 8. Claims to source next (researcher subagent → source register)

1. Compliance review of rep call notes and why reps keep them short.
2. Company obligation and typical internal timeline for employees forwarding adverse events (supports A4).
3. Industry use of NLP/AI to screen field interactions for adverse events.
4. Rep time spent on administrative work and pre-call planning.
5. Prior-authorization delays and specialty-drug abandonment (time to therapy).
6. Role of field reimbursement managers vs sales reps.
7. How territory goals and IC are set from the forecast.
8. MLR review: reps can only use approved materials.
9. A dated official WAC for Kisqali (replaces unverified S012).
