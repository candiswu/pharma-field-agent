# Pharma Field Note Assistant — version 1 working specification

Prepared November 14, 2026. Status: agreed product direction; implementation and domain rules still require the reviews identified below. This document is the initial context for Claude Code. It is not a validated pharmaceutical operating procedure.

### Change log
- **v1.16.2 — 2026-12-06 (Kira, closing two open fact checks; no design change).** (1) **Q15 / A12 closed:** a second search (after 2026-11-22) found no public Novartis US title for a field nurse/clinical educator who supports office staff; Novartis Oncology employs nurse-background, patient-facing Patient Navigators (S072) and its US program is Novartis Patient Support (S073). Team decision: keep the clinical-educator route under its generic name, since the role type is common in oncology (S059), and never present it as a Novartis title. No prompt, schema or eval-answer change. (2) **NATALEE side-effect stop rate ([CHECK] from the 2026-12-02 review, S059) closed:** 19.7% stopped for side effects (S064), already used in the lifetime-value math (`docs/DOLLAR_MODEL.md`).
- **v1.16.1 — 2026-12-04 (Kira, data validity; no design change).** New data check `scripts/validate_data.py` (also run by `tests/test_validate_data.py`): unique doctor names and sites, each note's site and rep match its doctor for that month, every "Dr. X" in a note or event is that record's doctor, times are in order and inside the pilot period, no meal or placeholder text, and every answer quote is verbatim and visible at decision time. It found two repeated full names in approved_v3, fixed at the source (`gen-v5-1`, review log updated): **H015 → Dr. Anjali Desai, H019 → Dr. Carmen Ruiz** (dev doctors only; held-out answers untouched). approved_v3 rebuilt (9 rows), dev rerun 100/101, eval-gate `baseline_v3` rebuilt. **Proposed (Candis to confirm): no double counting of access issues.** A later same-topic note at the same office while the issue is unresolved updates it (`also_raised_in`), instead of counting again; different topics stay separate (never assume the same patient). It fixes H019 ×3, H035 ×2, H039 ×2 and makes the dollars stable across AI runs: 11 open ($764,280 at risk), 3 resolved ($208,440 protected). Every presented figure now comes from `docs/NUMBERS.md` (`scripts/numbers_sheet.py`, same code as the apps).
- **v1.16 — 2026-12-04 (Kira, after the mentor meeting; record: `docs/meetings/2026-12-04/mentor_notes.md`, source S060; research S061–S071).** The mentor approved the synthetic data (no second data check) and asked the team to close the remaining open questions itself using research and best judgement. (1) **Mentor answers:** A4 confirmed (rep reports within 1 business day; the drug-safety queue target is **24 hours**, a weekend deadline moves to Monday); A11/A23 confirmed (once forwarded, drug safety owns the case); A19 confirmed and **A10 revised: value per patient = lifetime value** ≈ $386k at list price, lower bound ($15,200 × (62.8% × 39 + 19.7% × 4.5 cycles), S012/S064/S065), $100k kept as the conservative scenario; **value protected** = access issues the office reports resolved × 18% (S066) × LTV, an estimate, not causation. (2) **Team decisions (mentor delegated):** A6, A8, A16, A26, A31–A34 confirmed from research; Q24 (side effect on a competitor's drug, H022) and Q25 (class-wide remark, H032): `unclear_review_needed` so drug safety decides, `potential` also accepted; H022 is scored, no longer ambiguous. New **A35**: about 1% of real field notes carry a safety signal; our data is enriched on purpose and is not regenerated. (3) **Rep Assistant:** Log a call is **Add a call record**: the AI reads the note, the rep **confirms and submits** it (or says what is wrong) before next steps appear and before it moves on; safety does not wait for that click. Visit prep shows **3 talking points** with "open the evidence". Clicking a doctor on Today opens their visit prep. (4) **Field data review (A36, replaces v1.15's 100% review):** a person checks a confirmed record only if the AI run or tags failed, any safety check flagged it, the checks disagree, it changes an access status, the speaker is unclear, the rep flagged a problem, or it is in a 1-in-10 random audit; otherwise it is auto-accepted. (5) **Command Center:** the overview is for business stakeholders: call records, safety items with % forwarded within 24 h, revenue at risk, value protected, and "What to act on". Data lineage is for the platform owner (AI operations, admin) only. (6) Final presentation is **35 minutes**. Candis to confirm (3)–(5) on the PR, since they change her v1.15 design.
- **v1.15 — 2026-12-04 (Candis, decisions for the mentor demo; built on branch `candis/mini-crm`).** (1) **Shared demo CRM** (`src/pfna/crm.py`, SQLite in `demo_crm/`, gitignored): stands in for a company CRM plus analytics warehouse, in two layers. CRM layer: every note a rep writes, the AI's private result for the rep, the rep's ratings, the rep's own follow-up records. Validated layer: historical pilot notes (loaded as **"historical, already reviewed"**) plus live notes a reviewer approved or corrected. The Command Center reads only the validated layer. **Golden data stays read only**: `reset` (About page, admin; `scripts/reset_demo.py`) rebuilds the database from `approved_v2` so the demo replays identically. (2) **Reps submit notes only** (no accept/edit). On submit the note runs live (`src/pfna/live.py`): independent safety screen, post-interaction result, proposed tags; every quote checked; failure → `incomplete`, never "no action". (3) **Rep suggestions are private and unreviewed**; the rep rates each suggestion 👍/👎 with a reason. A rating never hides anything; safety results have no rating. AI operations sees **totals only**, never per rep. (4) **Safety never waits for review**: any flag (or a failed check) is in the drug-safety queue at once. (5) **Field data review** (new Command Center role `data_review`: insights analyst / data steward) approves, corrects or rejects speaker, theme, topic and access status before a note reaches Brand insights or Field leadership. Corrections keep the AI's original for AI operations. Reviewers check nothing about safety (safety themes pass through read only). **Reviewers never see the rep's name, only territory** (a privacy choice of this project, not an industry standard; many US companies show it). Pilot review rate 100%; a later sampling rate is **Proposed**, to be decided. (6) **Marks are follow-up records**: Done → `request_addressed`, Handed off → `request_submitted` (rep recorded, not reviewed: the rep's own report, not an AI reading); they close items and feed follow-through time by territory. The rep can also record forwarding a live safety item. (7) **Live runs use the Claude API** (realistic for a company product; the subscription is not for powering an app): budget phase `live_demo`, **$1.00 inside the existing $5 allocation** (Candis). Measured: about $0.05 and 16–18 s per note (Opus next steps, Haiku screen, Sonnet tags). Batch evaluation stays on the subscription because it would exceed the cap. Cost and scale shows live API cost and spend. (8) **Generator brief** now says who uses the data (`docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`, "Who uses this data"); generator prompt **v7 is Proposed, not active**. Apps stay on `approved_v2` until the pilot_v5 held-out answers are frozen and run (the CRM source switches with one line). Not built yet: multi-brand scoping, a hosted database.
- **v1.14 — 2026-12-02 (Kira, after the professor's pilot_v5 review; record: `docs/meetings/2026-12-02/professor_pilot_v5_review.md`, source S059).** (1) **A9 revised:** a rep sees prescriber NBRx/NRx/TRx beside the CDK4/6 class, refreshed weekly and 1–2 weeks old; cartons only for in-house dispensers; counts mix adjuvant and metastatic use; brand data is used for trends only, never quoted to the HCP and never used to infer a patient event. (2) **A13:** the professor's corrections (falling stop rate, data matching its own rules, new patients and stops carried into TRx, 600 mg or a stated metastatic exclusion) are recorded for **brand_v3**; `config/brand_rules.yaml` is not changed yet. (3) **A12:** the educator role type exists in oncology; Novartis's title is unconfirmed, so it stays hypothetical for Novartis. (4) **A4 safety:** ambiguous mentions of a patient on the drug are treated as potential ("if in doubt, report"), as the spec already does; the professor gives a 3-business-day deadline; **decided (Kira, Q22): keep A4's 1 business day** as the stricter default, noting that companies set 1–3 days. Call formats: **decided (Kira, Q23): keep A7** (no meal or in-service words in note text); group education, virtual visits and rep-initiated calls are added without them. **H033 (Kira):** the fellow becomes a new nurse practitioner (Hillcrest stays a community practice). (5) **Synthetic notes:** reps record their own on-label message (approved materials; no numbers, comparisons or off-label content), not only "nothing new"; access needs are written as concrete steps; printed-PI requests are rare; fellows only at academic sites; some phone notes are the rep calling. 36 notes and 3 events in `gen-v5-1` hand-edited accordingly (reasons in its `review_log.csv`; checked by the data-reviewer; pending Kira's sign-off); `pilot_v5.yaml` designs and evaluation focus synced; anchor quotes in `config/{calls,formulary}_rules.yaml` updated and `ctx_v1` rebuilt (only those quotes and H017-N02's channel change); `write-synthetic-notes` skill updated. No schema, prompt or eval-answer change.
- **v1.14 (cont.) — 2026-12-02 (Kira, brand data after the professor's review).** **brand_v3** replaces brand_v2 (archived in `data/pilot/brand/archive/`). Brand rules v2 (A13 revised): front-loaded stop rate by months on therapy; stops or pauses stated in notes are enforced (hard alignment rule `patient_stopped_or_paused`); exactly round(35% × practices) dispense in-house; cartons assigned fill by fill with colleagues' fills (no rounding of small dose counts); metastatic use left out on purpose and stated in the MANIFEST; CDK4/6 class total is future work. The build now fails if a saved anchor no longer quotes the current notes (8 quotes updated by hand after the note edits). App, Command Center and context data point to brand_v3 (ctx_v1 MANIFEST label only; NBRx unchanged). Rep Assistant's Rx-trend caption adds the A9 use limits (trend only; never quoted to the HCP; never read as a patient event).
- **v1.13 — 2026-12-02 (Candis, decision D2).** In the Rep Assistant's **Today's follow-ups**, unforwarded potential safety information and drug-safety follow-up requests appear as a **red safety banner** above that HCP's to-dos, never as a to-do row, and are not counted as to-dos. The HCP still comes first in the list. This applies v1.6 (forwarding lives only in the safety result, apart from commercial actions) to the follow-ups screen: forwarding is a compliance obligation, not a sales task that can be postponed or checked off. `app/rep_assistant/views/followups.py`; test `test_safety_item_is_a_banner_not_a_todo`.
- **v1.13 (cont.) — 2026-12-02 (Candis, decisions D1 and D6).** D1: the Nov 24 sessions' proposed assumptions are now A15–A30 in `docs/ASSUMPTIONS.md` (open). D6: (a) an after-call result judges only its trigger note; an earlier unforwarded safety item is **not** re-flagged on later unrelated notes (confirms v1.6 and A28). It stays visible in every pre-call brief and as the follow-ups safety banner until a forwarding record exists. In the stress set, H111-post-N03 is therefore scored as a false positive. (b) Stress-set safety rules accepted as interim A31–A34.
- **v1.13 (cont.) — 2026-12-02 (Candis, decision D5).** **Minimal brand pack now** (ROADMAP_V2 A3): brand facts (product, generic, country, indication, label-based safety keyword rules, sources) live in `brands/kisqali/brand.yaml`, read by `src/pfna/brand.py`. New prompt versions with `{{brand.*}}` placeholders: safety screen v2 and pre-call v12 render byte-identical to v1/v11; post-interaction v12 differs from v11 by one moved line break. The default stays v11 until v12 passes dev and held-out (eval gate). A second brand (ROADMAP A8) only in week 3 if deployment and the demo are on track.
- **v1.12 — 2026-11-24 (Candis, after the professor's feedback).** **Business impact is the point**: every feature must name who in a real commercial pharma organization uses it, what decision changes and which metric they already track (CLAUDE.md rule; `docs/BUSINESS_CASE.md`, with reality checks R1–R9 and a vendor-landscape section). **Two products on one engine** (`docs/ROADMAP_V2.md` §0): the **Rep Assistant** (front office; private login; the rep's own call plan only: today's follow-ups, pre-call brief, after-call results, optional voice debrief that the rep approves) and the **Command Center** (back office; reps have no access: brand insights aggregated across notes above a minimum group size (A14), field-leadership revenue at risk vs goal (A10), drug-safety queue, AI operations cost/latency/quality/ROI). The two are never in one app. **Today's follow-ups** is allowed: only HCPs already on the rep's call plan, ordered by documented, time-sensitive open items with evidence; ranking HCPs by predicted value stays out of scope. **Brand pack**: the engine stays Kisqali-deep but brand facts move behind a pack so other brands are configuration. **Planned datasets** (each research-anchored, `available_at`-dated, validated, and kept only if an ablation shows value): CRM call activity; territory, call plan and goals; payer formulary/PA requirements; aggregated hub/specialty-pharmacy metrics (Command Center only); approved resource library; medical-information request counts; public competitive events. **Trust**: dual safety screen (main call + independent cheap screen; flag if either fires) and an eval gate (no new default prompt/model unless dev, held-out and safety recall hold). PFNA never writes promotional messaging to HCPs; it may name an approved resource only. Kira's dashboard v1.2 (`kira/dashboard`) merged as the starting point of the Command Center. Repo cleanup: legacy pre-pipeline files removed (tag `pre-cleanup-20261124`), Kira's Nov 17 handoff notes archived in `docs/history/`. `docs/ROADMAP_V2.md` replaces `docs/PLAN.md` as the schedule.
- **v1.11 — 2026-11-23 (Candis).** Brand data is now **built on top of the generated notes** and aligned with them; notes are never changed or regenerated for it. Pipeline: research (researcher subagent; S025–S033; `research/brand_data/BRAND_DATA_RESEARCH.md`) → rules in `config/brand_rules.yaml` → per-HCP **anchors** read from the notes (model or rules; quotes verified word for word; only `stated` anchors constrain) → seeded build with an alignment check. Measures: prescriber `nbrx`, `nrx`, `trx` (family B) and practice `account_cartons` by NDC for in-office-dispensing practices (family A); claims (C) excluded from the rep view; publications (D) deferred. Available 14 days after month end (new **A13**). `scripts/generate_notes.py` runs the brand step after every note run (`--no-brand` to skip). Set `brand_v2` replaces `brand_v1` (archived), which was not aligned with the notes.
- **v1.10 — 2026-11-23 (Candis).** **Synthetic brand data built** (A9 stays open until the mentor confirms what a rep sees): monthly `nrx`, `trx` (prescriber) and `account_trx` (site) counts, kept as separate measures, available 21 days after month end, generated without a model from hidden per-HCP patterns (`data/scenarios/brand_v1.yaml`, assigned independently of the notes) by `scripts/generate_brand.py` into `data/pilot/brand/brand_v1/`. No dollars, market share, competitor volumes or patient-level data; brand data never changes the safety result, never ranks HCPs and does not feed the dollar model (A10). Not yet wired into retrieval or prompts: the with/without evaluation (§11.8) needs a retrieval loader and a pre-call prompt v12. Also: pilot_v5 (H015–H039, run gen-v5-1) generated and its dev/held-out split decided (eval/answers/SPLIT.md).
- **v1.9 — 2026-11-22 (Candis, mentor feedback for the synthetic-data agent).** Generator prompt **v6** and reviewer **v4**: oral therapy only (no infusion or administration content), no invented company roles or programs, practical education recorded without patient-specific advice, financial needs in plain words without program details. New automatic checks (`INFUSION` error, `COMPANY_ROLE` warning), plan validation rejects meal/infusion designs, and a physician-share warning. Scenario rules updated in the `write-synthetic-notes` skill. Source S024 (SPL v27, dosing). Proposed smoke-test plan `pilot_v4.yaml` (H013–H014), awaiting approval.
- **v1.8 — 2026-11-22 (Candis, after mentor feedback).** Handler taxonomy revised: financially oriented patient-support needs route to **access & reimbursement**; `patient_support` removed; new **`clinical_educator`** for practical oral-therapy education for office staff, a **hypothetical prototype pathway (A12)** pending mentor review (no Novartis role verified). No infusion scenarios (Kisqali is oral). Safety stays in its own result even when education or access needs are present. Prompts v11 (default) state the new routing; five answer files updated (one held-out, H008-post-N03, logged as a taxonomy correction). **Paid API calls are now budget-controlled** (docs/BUDGET.md): persistent ledger, per-request upper-bound reservations, run/phase limits with a protected reserve, no hidden SDK retries, sequential only, uncertain outcomes stop the run, no automatic model fallback. Fail-closed until an allocation is set.
- **v1.7 — 2026-11-17 (Candis + Kira, after the v5 dev runs).** In the pre-call brief, potential safety information that a record shows was already forwarded to drug safety appears **only in the safety result** (still flagged, with the forwarding noted), not as an outstanding item: after forwarding, drug safety owns the case, and an outstanding item would read as a task for the rep. Exception: a record showing that drug safety asked the rep for follow-up information is an outstanding item. New assumption **A11** (open; mentor to confirm Friday Nov 20). One dev answer updated (H003-pre-0515, reason in `eval/answers/CHANGELOG.md`); no held-out answer affected. Prompt v6 (proposal) states the rule.
- **v1.6 — 2026-11-17 (Candis, after the first dev evaluation).** (1) After-interaction results cover only what the current note raises; prior records are context (updates, conflicts, avoiding duplicates). Older open items with no documented completion appear in the pre-call brief, not repeated after every note. (2) Forwarding potential safety information appears only in the separate safety result, never as a proposed action; `drug_safety` removed from `HandledBy`. (3) Status is what a record documents: a rep's promise is not a submission. Prompts v2 implement these; seven dev answers updated with reasons in `eval/answers/CHANGELOG.md`.
- **v1.5.1 — 2026-11-17 (housekeeping, no decisions changed).** Docs reorganized: synthetic-data docs in `docs/synthetic_data/`, the Nov 16 meeting record in `docs/meetings/2026-11-16/`, `pilot_v2_draft.yaml` renamed `pilot_v2.yaml`, superseded generation runs moved to `archive/` folders (approved runs in `data/pilot/generated/APPROVED.md`). §11 aligned with v1.3 (Claude Code backend) and v1.5 (brand context recommended); §14 marked historical.
- **v1.5 — 2026-11-17 (Candis, after the Nov 16 mentor meeting).** December 15 scope: **must have** both modes, held-out evaluation and a **dollar dashboard** (labeled estimate model, A10, `docs/DOLLAR_MODEL.md`); **recommended** brand and claims data (A9); trial research and HCP public-activity context (approved-publication list, no live social-media monitoring) pending a team decision; anything unfinished becomes future work. Pre-call brief kept (mentor supports it). Safety path made concrete: A4 revised (1-business-day forwarding convention, minimum case elements), A6 revised (special situations vs product complaints), both interim until the mentor confirms. A7 confirmed. New A8 (who handles each action: medical information, MSL, access & reimbursement, patient support, drug safety; no dollar value on MSL referrals). Schema: `ProposedAction.handled_by` and `SafetyScreen.minimum_elements_documented`. Sources S013–S018 added.
- **v1.4 — 2026-11-16 (Kira, team feedback on pilot notes).** Synthetic call notes no longer mention lunches, meals, food or in-service/lunch-and-learn events: reps record the substance of an interaction, and meals go in separate CRM expense fields (assumption **A7**, open, mentor to confirm). Rule added to §8, the `write-synthetic-notes` skill, generator prompt v5, reviewer prompt v3 and a deterministic check (`MEAL` in `src/pfna_gen/checks.py`). Six approved pilot notes (H002-N01–N03, H005-N01, H007-N03, H009-N03) and their scenario designs were reworded; what each note tests is unchanged.
- **v1.3 — 2026-11-15 (Candis).** API credits are not yet available on the account (new-account waiting period), so model calls can also run through **Claude Code headless mode (`claude -p`) on the Claude subscription** (`src/pfna/claude_code_client.py`). Same pipeline, checks and logging; backend recorded in every manifest. Differences: no temperature control and no per-call billing figures. The API backend stays for later runs and model comparisons (§10), which should not mix backends.
- **v1.2 — 2026-11-15 (Candis).** Synthetic-data pipeline built for the Nov 16 mentor review: a **3-history pilot** (`data/scenarios/pilot_v1.yaml`: routine; general question vs. actual patient event + medical question; mixed issues, site-level note, conflicting status). Python fixes IDs, dates, speakers and links; the model writes only note prose; deterministic checks → one retry → separate reviewer call → human review log. Demo: pre-generated run plus an optional live single-history run. Output is provisional pending mentor review.
- **v1.1 — 2026-11-15 (Candis + Claude setup session).** Decisions: (a) starting from a fresh repository — no prior code to reuse; (b) Dec 15 target includes **both modes plus held-out evaluation** (see `docs/PLAN.md` for cut lines); (c) synthetic notes are generated by **scripted API runs** that log prompt, model, settings and outputs; (d) an API key with a spend limit exists; (e) dashboard defaults to **Streamlit** (proposal, reversible). Unconfirmed domain rules are now tracked as numbered prototype assumptions in `docs/ASSUMPTIONS.md`. "Authorized records" (§4) means records visible to the rep under assumption A1. Status levels in §5 become a fixed enum in `src/pfna/schemas.py`. Site-level notes use `hcp_id` empty + `site_id` set (§5).
- **v1.0 — 2026-11-14.** Initial working specification.

## 1. Read this first

Candis and three teammates are building a semester project and engineering portfolio piece. They are learning agent development and need understandable explanations as they build. The goal is a useful, testable decision-support prototype, not complexity for its own sake. The mentor emphasizes realistic retrospective rep notes, business usefulness, simple schemas, and a connected view of the system.

The user has agreed to the product scope and design choices marked **Agreed** below. Do not repeatedly seek approval for them. Clearly distinguish a new proposal from an agreed requirement. Ask targeted questions when an unresolved point would change system behavior; proceed with independent work while awaiting answers.

The synthetic dataset is being redesigned from scratch. Previous notes, schemas, categories, prompts, expected answers, and dataset sizes are not requirements or validated ground truth. Preserve existing experiments. The previous target of 100 HCPs, five sites, and 300 notes is superseded by a coverage-driven sizing decision that is still open.

Candis intends to use Claude Code for development and research-assisted synthetic generation, and the Claude API for model calls inside the prototype. Subscription access and API usage are different. Verify current model IDs, account entitlements, prices, and budgets before configuring paid runs. Opus 5.5 was discussed as a candidate, not a required or validated model.

## 2. Product purpose and boundaries — agreed

Primary user: a commercial pharmaceutical representative working with an already selected HCP and practice.

Purpose: turn available field interaction history into evidence-supported follow-up recommendations and useful preparation for the next visit. Support human judgment; do not make patient treatment decisions.

Two experiences:

| Experience | Trigger | Result |
|---|---|---|
| After an interaction | A new rep note becomes available | Findings, evidence, proposed actions, uncertainties, and a separate safety-screening result |
| Before a visit | Rep selects an HCP and upcoming visit/briefing time | Relevant recap, outstanding items and known status, up to three supported discussion objectives, clarification questions, and evidence |

The first interface is a dashboard. It does not need a chatbot. Build the post-interaction flow first and then add the pre-call view using the same records and decision logic.

First version excludes: automatic email or referral execution, email drafting, patient treatment advice, HCP targeting/ranking by value (v1.12: a "today's follow-ups" list within the rep's own call plan, ordered by documented open items, is allowed; v1.13: safety items show there as a separate banner, never as a to-do), writing promotional messaging to HCPs, fine-tuning, claims of prescribing or patient-outcome improvement, and a full ticket-management application. Acceptance of a recommendation never proves execution.

For December 15 (v1.5): a dollar dashboard showing estimated business impact from a labeled, adjustable model (A10) is required; synthetic brand and claims data (A9) is recommended, added as separate inputs and evaluated on the same cases with and without it.

Optional later extensions: manually recording actions, constrained questions about the displayed HCP history, draft messages from an appropriate content library, authorized execution integrations, wider simulation periods. Add these only after evaluating the baseline.

## 3. Drug, geography, time, and people — agreed

- United States; Kisqali (ribociclib) in adjuvant HR-positive/HER2-negative early breast cancer. The FDA indication is stage II/III disease at high risk of recurrence with an aromatase inhibitor. Verify historical source versions before generating clinical details.
- Competitors may appear when relevant to the interaction. Do not import metastatic-treatment facts or foreign reimbursement rules into this setting.
- Main fictional interaction period: January 1–June 30, 2026. Small, explicitly dated late-2025 context may be added where needed.
- Records and factual references must respect the simulated decision date. Future outcomes and later research cannot leak backward.
- All people and practices are fictional. Notes may document interactions with physicians, nurses, coordinators, navigators, or other appropriate office staff. Preserve the actual speaker; do not attribute a staff member's opinion to the physician.
- Do not invent a precise market-share trend, competitor launch, coverage policy, or company workflow merely to make a scenario interesting.

## 4. Architecture: two workflows, one product

Claude Code is the development/research environment. The application is Python plus model calls, saved instructions, controlled data access, validation, and a dashboard. An API key authenticates calls; it is not an agent. The initial implementation is a controlled LLM workflow, not a network of autonomous agents.

```mermaid
flowchart TD
    A[Research and dated source register] --> B[Fictional scenario and history design]
    B --> C[Generate original rep notes and follow-up events]
    C --> D[Consistency checks and human review]
    D --> E[Versioned synthetic inputs]
    D --> R[Separate reviewed evaluation answers]
    E --> F[Python selects authorized records available at decision time]
    F --> G[Claude: post-interaction analysis OR pre-call brief]
    P[Reviewed decision guide and dated references] --> G
    G --> H[Python validates and saves result]
    H --> I[Dashboard with evidence and human review]
    H --> J[Evaluation against separate answers]
    R --> J
```

### Workflow A: research and data preparation

Research first, design situations second, generate notes third. This happens during preparation, not every time a rep requests a recommendation. Save inputs, source versions, prompts, model settings, generated outputs, and review decisions. LLM output is not guaranteed byte-for-byte reproducible; preserve actual outputs and versions.

### Workflow B: application runtime

1. Receive an HCP, a decision timestamp, a mode, and a triggering note when applicable.
2. Python selects relevant, permitted records with `available_at <= decision_at`. Keep current note and prior context distinguishable. Missing history stays unknown.
3. Send the selected records, reviewed instructions, applicable reference excerpts, and response schema to Claude. Do not include test reference answers, hidden scenario intent, or future records.
4. Initially use one model call to produce findings and recommendations with a separately represented safety result. Separate calls later only if tests justify them.
5. Validate response structure, allowed values, source IDs, evidence quotations, and date restrictions. These checks cannot establish medical or semantic correctness.
6. Preserve the original output and validation failures. Allow a bounded repair/retry; otherwise display analysis incomplete/review required. Never convert failure into no action or no safety concern.
7. Save the result, input record IDs, prompt/schema versions, model identifier/settings, timestamps, usage, estimated cost, and latency. Display the result with its evidence.

The dashboard is ordinary application code, not another agent. For the initial dataset, explicit filtering and simple record retrieval are sufficient; a vector database, multi-agent framework, and live web search at runtime are not requirements.

## 5. Data contracts — proposed minimum, to finalize through examples

Store machine-readable data separately from human-friendly review exports. CSV tables plus structured JSON outputs are a reasonable starting implementation; exact storage and dashboard technology remain open.

| Input | Minimum information | Why it exists |
|---|---|---|
| HCP/site directory | Fictional HCP ID/name/specialty; site ID/name; associations as needed | Identity and practice context |
| Interaction notes | Note ID, associated HCP/site, rep ID, actual speaker role, occurred_at, available_at, channel, free-text note | Observations, attribution, and temporal eligibility |
| Follow-up events | Event ID, originating note/request where explicitly known, event description, occurred_at, available_at, information source | Evidence that an action occurred or status changed |
| Reviewed references and policy | Source/policy ID, URL, dated version, supported fact or rule, applicability, review status | Controlled factual and decision context |

Site-wide staff interactions must not silently be attributed to one HCP. Allow unknown or site-level association when appropriate; finalize retrieval behavior before generating such cases.

Follow-up events are synthetic historical inputs in version 1. The user does not have to enter them during the demo. They represent information the rep may plausibly and permissibly know—not unrestricted access to patient support or medical-team records. That visibility requires mentor confirmation.

Explicit originating-request links may be supplied when a real workflow could record them. A later free-text note does not automatically receive an omniscient issue link. Claude must assess the relationship from evidence or state uncertainty. Preserve generator-only issue links outside runtime inputs if used for evaluation.

Do not require a new status record for every update already present in a note. Preserve its original source. Distinguish: assistance recommended, request submitted, contact made, request addressed, and ultimate outcome. These are not interchangeable.

### Model output contracts

Post-interaction output (v1.6: about what the current note raises; older open items go to the pre-call brief): findings (possibly multiple), evidence references/excerpts, proposed actions (possibly multiple), intended recipient when justified, channel/date only when supported, brief rationale, missing information, and separate safety-screening result.

Pre-call output: relevant recap, outstanding items with dated evidence and uncertainty, at most three supported discussion objectives, clarification questions, and source references. An outstanding issue does not necessarily require a new task.

Evaluation answers are a separate artifact: acceptable actions, required evidence, unacceptable inferences, safety expectations, review status, and reviewer rationale. They are not model inputs for their own test cases. Human review fields belong to review artifacts, not mandatory rep documentation.

## 6. Decision guide — initial action vocabulary

| Action | Evidence needed | Important boundary |
|---|---|---|
| Clarify missing information | A specific uncertainty that affects a decision | Ask a purposeful question; do not invent the answer |
| Plan a follow-up | Documented reason to reconnect | State objective; do not invent a deadline or channel preference |
| Provide a requested resource | Documented request and appropriate reviewed resource | Public content is not automatically company-approved promotional material |
| Request medical follow-up | A question requiring the reviewed medical-information pathway | Do not generate patient-specific treatment advice or assume every question requires an MSL |
| Request access support | Documented assistance need/request under the reviewed policy | No promises of coverage; do not treat all access issues as identical |
| Check existing assistance | Evidence that relevant assistance exists for this same issue and reason to check | An unrelated open request does not justify suppressing new help |
| No additional action | No supported new action, including assistance already underway with no new request | Preserve useful context; does not mean issue resolved |

Categories describe the issue; actions describe what to do. Do not force one-to-one mappings. Final category/subcategory taxonomy remains open; retaining the former 22 is not required.

## 7. Safety path — agreed boundary, policy needs expert review

Represent safety screening separately from ordinary recommendations so a commercial action cannot hide a potential concern. A note may have both. Candidate results: potential safety information; unclear/review needed; none detected. Execution failure is a separate incomplete state.

Show exact evidence, product/event as documented, uncertainty, missing details, and the proposed designated review pathway. Do not claim causality, formal reportability, or absence of risk. Known/expected effects and uncertain causality are not automatic suppression reasons. Missing details should not hide a potential concern. General side-effect education requests differ from reports of an actual patient event; evaluate both.

Potential safety information is surfaced after note processing, not deferred to the next pre-call view. The demo simulates the handoff; it sends nothing and is not a production safety intake system. Ordinary recommendation dismissal must not silently clear safety review.

After forwarding (v1.7, A11): when a record shows potential safety information was already forwarded to drug safety, the pre-call brief keeps it in the safety result (flag kept, forwarding noted) and does not list it as an outstanding item, because drug safety owns the case. If a record shows drug safety asked the rep for follow-up information, that request is an outstanding item.

Open expert questions: exact intake/routing policy, applicable timing, reviewer role, report visibility, treatment of special situations/product complaints, and acceptable safety evaluation criteria. Do not invent these rules. A qualified pharmacovigilance reviewer may be needed beyond the mentor's expertise.

## 8. Research and synthetic realism requirements

Use three evidence layers:

1. Historical U.S. labeling, primary research, and relevant authoritative guidance for medical facts.
2. CRM documentation and public clinician discussions for workflow and practical concerns.
3. Public patient forums for themes and language of experience, not verified clinical facts or population frequencies.

For each source, save URL/title, publication/version date if established, access date, jurisdiction, treatment setting, supported claims/themes, and limitations. A current page or search-engine date does not prove historical availability. Later forum posts may suggest research questions but cannot establish the historical basis of a scenario. Find earlier corroboration or omit it.

No verified public collection of authentic Kisqali rep notes has been established. Describe the result as research-informed fictional field documentation, not reproduced company records.

Notes are retrospective rep documentation, not recorded physician-patient transcripts or invented dialogue. Depth comes from plausible context, requests, uncertainty, and consequences—not jargon quotas. Vary length, specificity, routine content, neutral/positive updates, ambiguity, and multiple issues. Avoid making every note a textbook case or every encounter actionable. Do not use the mentor's illustrative 5-in-100 figure as a frequency estimate.

Record the substance of the interaction, not the hospitality around it: no lunches, meals, food, catering or in-service/lunch-and-learn events in note text. Meals are logged in separate CRM expense fields (A7). Scheduling time with the care team is fine; describe it as a meeting.

For each scenario, identify why the information plausibly reached the rep. Do not convert a patient's public forum post directly into a physician's reported statement. Create original fictional combinations, do not copy personal narratives or identifying details. Protect the boundary between a general field note and a detailed patient medical record.

Research artifacts and expected answers stay separate from the natural note text. Include both realistic routine mixtures and deliberate challenge cases, labeled as different evaluation purposes. Dataset size and scenario proportions will follow coverage needs, not arbitrary volume or claimed real-world prevalence.

## 9. Worked example: access guidance, not guaranteed coverage

Design illustration only; historical program details and role visibility still require verification. Fictional Dr. Maya Chen at Lakeview Oncology. The coordinator is the speaker, not the physician. Records are available on their recorded dates in this simple example.

| ID/date | Record |
|---|---|
| N01 / May 4, 2026 | Stopped by after morning clinic; spoke with the office coordinator, not Dr. Chen. She asked who could walk their team through the coverage-request process for adjuvant Kisqali. They have a pending request with the specialty pharmacy but aren't clear on the next step. Asked me to help connect them with an access contact. No denial details discussed. |
| U01 / May 5 | Rep recorded that the requested introduction to access support was submitted for the request originating in N01. |
| N02 / May 8 | Coordinator said the access contact reached their navigator yesterday. They're working through the outstanding questions together. No additional help requested from me. Dr. Chen was unavailable. |
| N03 / May 18 | Coordinator confirmed the team got the process guidance they needed and doesn't need another introduction. She did not provide an update on the coverage decision. |

Proposed acceptable behavior:

- May 4: recognize explicit request for access connection; do not infer denial, submission, or approval.
- May 8: preserve assistance underway, with no additional outreach supported; avoid duplicate connection.
- May 15 pre-call: use N01/U01/N02 only. Recap known assistance and suggest confirming whether questions were addressed if relevant. Coverage outcome remains unknown.
- May 18: guidance request addressed; insurance outcome still unknown. These are different conclusions.
- Remove U01/N02: the system must acknowledge unknown follow-up status.

Mentor questions: realistic wording/speaker; actual access pathway; whether these updates are visible to a commercial rep; usefulness of separating guidance fulfillment from coverage outcome.

## 10. Evaluation and business value

Hypotheses: less preparation effort, fewer unsupported or duplicate follow-ups, better retention of outstanding requests, and checkable recommendations. Synthetic data cannot establish improved prescribing, real patient access, clinical outcomes, or enterprise ROI.

Evaluate:

- Appropriate actions, including appropriate no-action decisions and acceptable alternative wording.
- Evidence support, speaker attribution, uncertainty, and absence of invented facts.
- Missed potential safety information and unnecessary safety flags separately.
- Duplicate referrals, wrong-issue matches, and future-information leakage.
- Pre-call completeness, unsupported briefing statements, and discussion-objective usefulness.
- Model failures, latency, actual token/tool usage, cost per run and per acceptable result.
- A small timed human exercise comparing source-note review with brief-assisted review, if feasible. Report participants and limitations; do not generalize student results to field reps.

Split development and held-out evaluation by whole HCP histories, not adjacent notes randomly. Keep near-duplicate scenario variants together. Freeze reviewed reference answers before inspecting test outputs. Ambiguous or unvalidated answers should not be scored as established truth. Compare models with the same workflow and inputs; compare workflow changes separately. Include a simple baseline such as a fixed extraction template or rule-based action mapping where appropriate.

Before expansion, demonstrate date filtering, hidden-answer exclusion, evidence validation, correct incomplete states, and walkthrough cases with plausible outcomes. Quantitative acceptance thresholds need an explicit agreement; do not declare the prototype validated merely because it runs.

## 11. Build sequence and extension boundaries

1. Resolve blocking domain assumptions; prepare a dated source register and provisional decision guide.
2. Design a small coverage-driven set of histories, including ordinary, ambiguous, mixed-issue, and safety-related examples. Review before scaling.
3. Finalize schemas from worked examples; save reviewed answers separately.
4. Build one end-to-end post-interaction path: retrieval, Claude call (API or Claude Code backend, v1.3), validation, saved output, dashboard.
5. Test and refine on development cases; add pre-call mode using the same records.
6. Freeze the evaluation setup, run held-out tests, and compare candidate models under a capped budget.
7. Expand histories only after generation and review checks work. Prepare a reproducible demo and mentor-facing overview.
8. Brand context (recommended for Dec 15 since v1.5; the dollar dashboard is required): evaluate the same cases with/without it. Do not assume added metrics help or reveal causes. Access rights, metric definitions, reporting lag, and incremental value require validation.

Keep retrieval, model access, decision policy, validation, evaluation, and UI responsibilities distinct in code so models and extensions can change independently. This does not require a separate file or service for every function. Pin dependencies and record versions when implementing. Keep secrets outside Git; avoid uploading datasets or files without the user's requested repository workflow. The intended repository is private, under candiswu; verify the actual remote before any push.

9. From v1.12, follow `docs/ROADMAP_V2.md` (two products, build tiers, cut order, schedule to Dec 15).

## 12. Open questions and how to handle them

| Question | Why it matters | When needed / interim handling |
|---|---|---|
| Historical source versions and program details | Prevent anachronistic facts | Before final scenario approval; example remains provisional |
| Rep access to follow-up status | Prevent unrealistic data access | Before finalizing event types; use explicitly sourced rep-visible updates only |
| Medical/access/safety routing and timing | Determines valid actions | Before treating these recommendations as validated; use named prototype assumptions, never fabricated company SOPs |
| Safety specialist availability | Determines review quality | Before claiming safety performance against a validated reference set |
| Category taxonomy and scenario coverage | Determines generation and scoring | Next design stage; do not inherit old labels automatically |
| HCP count, notes per history, scenario proportions | Determines scale and diversity | After pilot coverage and budget estimate |
| Site-only notes and ambiguous issue matching | Determines retrieval scope | Before generating those cases; retain unknown associations |
| Do reps ever mention meals/in-services in call-note text? | Affects note realism | Never (A7, confirmed by Candis 2026-11-17) |
| Real-world safety handling by a rep | Determines the safety output and evaluation | **Settled v1.16:** A4 confirmed by the mentor (1 business day; queue target 24 h); A11/A23 confirmed; A6, A31–A34 confirmed by the team from 21 CFR 314.80/211.198 and ICH E2D (S061–S063); competitor-drug and class-wide remarks → `unclear_review_needed` (Q24, Q25) |
| Who handles each action (MI, MSL, access & reimbursement) | Routing detail and dashboard counts | **Settled v1.16:** A8 confirmed by the team (mentor delegated); Novartis access title "Associate Director, Access & Reimbursement" (S067) |
| Which brand data a rep sees, and its lag | Shapes synthetic brand data and pre-call context | A9 revised from the professor's review (v1.14); Novartis-specific details still unconfirmed |
| Price basis and value per patient for the dollar model | Dashboard dollar figures | **Settled v1.16:** lifetime value per patient (mentor) ≈ $386k at list, lower bound (A10); price still S012 (no official WAC found; CMS list baseline ≈ $15,120 per a secondary source); $100k conservative scenario |
| Trial research and HCP public-activity context | Realism, pre-call usefulness, compliance | Team decision pending; no live social-media monitoring at runtime |
| Conflicting/stale status records | Affects summaries and actions | Design explicit test cases; do not silently choose a convenient status |
| Dashboard stack and feedback capture | Affects implementation effort | Choose a simple local-first stack; execution tracking remains deferred |
| Model availability, budget, retry limits | Controls spend and reproducibility | Verify before paid runs; no purchase assumed |
| Rubric and final deadline | Determines deliverable priorities | Confirm; December 15 noon was discussed for mentor/company presentation, class deadline remains unconfirmed |
| Rep territory size, calls per day, call frequency; how goals/quota and IC are set | Realism of call-activity and goal data (v1.12) | **Settled v1.16:** mentor approved the synthetic data (A30); oncology reps ~2.6 calls/day (ZS, S056); A16 keeps 10 documented calls/week |
| Which data each role may see (rep vs manager vs brand/analytics; hub data walls) | Command Center scope, compliance | Firewall varies by manufacturer (research Nov 24); interim: reps see no aggregated insights or patient-level data (A14, A1) |
| Aggregated hub numbers (PA approval, abandonment, time to fill) for Kisqali | Hub metrics dataset | Not published; calibrate from general oral-oncology literature, labeled as such |
| Quantitative acceptance criteria | Determines readiness | Set before final evaluation; no unsupported accuracy target |

Resolve questions by consulting reliable sources where possible. Ask Candis about product preferences and constraints; route domain questions to the mentor or appropriate expert. AI review helps find inconsistencies but is not expert validation. Do not block unrelated implementation work on a question that can be isolated.

## 13. Source starting points — recheck applicability before use

These sources informed planning. Listing them is not proof that every current page version existed during the simulation.

- FDA September 17, 2024 indication approval: https://www.fda.gov/drugs/cancer-approvals/fda-approves-ribociclib-aromatase-inhibitor-and-ribociclib-and-letrozole-co-pack-early-high-risk
- Historical 2024 FDA label: https://www.accessdata.fda.gov/drugsatfda_docs/label/2024/209092s018lbl.pdf
- 2025 FDA label: https://www.accessdata.fda.gov/drugsatfda_docs/label/2025/209092Orig1s025%2C209935Orig1s031lbl.pdf
- October 17, 2025 NATALEE announcement (manufacturer source; verify scientific claims against underlying research): https://www.novartis.com/us-en/news/media-releases/novartis-kisqali-5-year-natalee-data-demonstrate-28-reduction-risk-recurrence-broadest-early-breast-cancer-patient-population
- Novartis patient support and reimbursement limitations: https://www.novartis.com/us-en/patients-and-caregivers/patient-assistance/novartis-patient-support
- Kisqali access guide (search text found; direct retrieval returned unauthorized during planning; full version/date not verified): https://www.kisqali-hcp.com/assets/kisqali-access-support-guide.pdf
- Novartis adverse-event reporting: https://www.novartis.com/report
- Veeva suggestion types: https://vaultcrmflightpath.veeva.com/doc/Content/Accounts/Suggestions/Introductions/5-Types.htm
- Veeva pre-call capabilities: https://vaultcrmhelp.veeva.com/doc/Content/CRM_topics/VeevaAI/PreCallAgent/PreparingForHCPInteractions.htm
- Veeva free-text monitoring: https://vaultcrmhelp.veeva.com/doc/Content/CRM_topics/VeevaAI/TextMonitoringAgent/EndUser/TMOverview.htm
- Veeva medical inquiries: https://vaultcrmhelp.veeva.com/doc/Content/CRM_topics/Medical_Inquiries/Medical_Inquiries_Overview.htm
- Public clinician interview: https://www.onclive.com/view/adjuvant-cdk4-6-inhibitors-lay-a-solid-treatment-foundation-in-hr-her2-breast-cancer
- Care-coordination discussion (date eligibility needs verification): https://www.onclive.com/view/practical-care-coordination-adherence-and-toxicity-management
- Public patient-theme leads, not medical evidence (verify dates, setting, and corroboration): https://www.reddit.com/r/breastcancer/comments/1ua3v7x/kisquali_and_side_effects/ and https://www.reddit.com/r/breastcancer/comments/1soyxi9/kisquali_for_early_stage/

## 14. Instructions for Claude's first session (historical, Nov 14; completed)

Read this specification before generating data or changing code. Briefly explain the two product modes and the development-versus-runtime distinction back to Candis. Inspect existing work only to identify reusable infrastructure and preserve experiments—not to inherit old dataset assumptions. Identify contradictions or blocking questions, distinguish them from routine implementation choices, and propose the smallest next deliverable.

The next deliverable should be a dated research register plus a small scenario-coverage proposal, followed by final input/output contracts and a reviewed pilot. Do not immediately generate hundreds of notes, create numerous autonomous agents, train a model, or add execution integrations. Explain unfamiliar concepts as they arise. Maintain this specification as decisions change, with explicit version/change notes, so later additions build on tested behavior rather than uncertain assumptions.
