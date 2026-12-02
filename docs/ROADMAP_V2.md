# Roadmap v2: from working prototype to a deployable "field intelligence" platform

v2.1, November 24, 2026 (Candis + Claude) · Presentation Tue Dec 15, noon · **Status: agreed (SPEC v1.12)**; build-tier details may still change.
The "why" behind each item is in `docs/BUSINESS_CASE.md`. `docs/PLAN.md` stays the
record of the original plan.

## 0. The shape of the product (decided Nov 24 by Candis)

The professor's main point was that the rep tool and the dashboard must not live together. So PFNA becomes **two
products sharing one engine**:

```text
                       ┌──────────────── one engine (src/pfna) ────────────────┐
 rep notes, voice  ──► │ retrieval (as-of dates) → Claude → validation → safety │ ──► results store (runs/)
 Rx, calls, access ──► │ brand pack: rules, label facts, handlers, sources       │
                       └───────────────────────────────────────────────────────┘
        │                                                     │
        ▼  FRONT OFFICE (field)                                ▼  BACK OFFICE (internal only; reps have no access)
 ┌──────────────────────────────┐            ┌────────────────────────────────────────────────────┐
 │ Rep Assistant (private login)│            │ Command Center                                      │
 │ • Today's follow-ups         │            │ • Brand insights: access barriers, objections,      │
 │ • Pre-call brief             │            │   education gaps, competitor mentions (aggregated) │
 │ • 30-second voice debrief    │            │ • Field leadership: revenue at risk vs goal         │
 │ • After-call actions + safety│            │ • Drug-safety queue                                 │
 └──────────────────────────────┘            │ • AI operations: cost, latency, versions, quality  │
                                             └────────────────────────────────────────────────────┘
```

- **Rep Assistant** sells the rep on writing: it gives back memory, saves time, and helps them hit goal.
- **Command Center** sells the company: it aggregates what thousands of field conversations say, which is where
  most of the strategic value is. It never shows a single rep's notes, and every insight respects a minimum group size
  (proposal: at least 5 notes from at least 3 reps) so it can't be traced back to one rep or HCP.
- The honest tension (say it before the professor does): if notes feed insights, reps know. Our answer has three
  parts: (1) the give-to-get loop, where better notes produce better briefs; (2) aggregation thresholds, so nobody is
  surveilled; (3) the insights fix *their* problems, for example "access barrier at Payer X in your region" leads the
  company to deploy FRMs there.

**Positioning after the Nov 24 research** (BUSINESS_CASE §5b): Veeva and IQVIA already sell AI pre-call briefs,
voice call reports and note screening. So the features alone aren't the novelty. The novelty is the **proof**
(held-out evaluation, eval gate, safety recall), the **evidence and speaker integrity**, **open-item lifecycle
tracking**, and the **Command Center** turning field voice into brand decisions. Build priorities follow from that:
C1, C5, D2 and A4 matter more than B3 (voice), which vendors already have.

## 1. What we already have (keep all of it)

Two separated agents, 25+ reviewed histories (pilot_v5), prompt v11 (dev 41/41), held-out answers kept apart,
invariant tests, brand_v2 Rx data with lag, 33 dated sources, a budget-controlled API client, and Kira's
**dashboard v1.2** (branch `kira/dashboard`, HTML, built from real agent runs). That dashboard becomes the starting
point of the Command Center.

## 2. Build tiers

**Must** = the story fails without it · **Should** = what makes it stand out · **Stretch** = only if ahead.

### A. Data and engine

| # | Item | Tier | New thing you learn |
|---|---|---|---|
| A1 | **Point-in-time joins**: every result gets only the Rx/call/access data available at `decision_at` | Must | As-of joins: the data-engineering version of our no-leakage rule |
| A2 | **New synthetic datasets** (§4), each with a rules file, sources and validation checks | Must | Generating data from research-anchored rules; cross-dataset consistency checks |
| A3 | **Brand pack** (minimal version done Dec 2, `brands/`; SPEC v1.13): everything specific to Kisqali (label facts, handler taxonomy, approved resources, sources, brand rules) moves into `brands/kisqali/`; the engine reads a pack | Must | Configuration-driven design, which is how one engine serves many brands |
| A4 | **Dual safety screen**: the main call flags safety, and an independent cheap screen (Claude Haiku 5.5 plus keyword rules) runs on every note. Flag if *either* fires; measure recall of each | Must | Redundancy for high-stakes AI, the same idea as two pilots |
| A5 | **Citations API trial**: let Claude return verbatim cited spans natively, compared with our own verbatim validator | Should | Grounding and citations; the trade-off is that it can't be combined with structured outputs |
| A6 | **Prompt caching + effort tuning**: cache the stable decision guide and system prompt; measure cost and latency at `low`/`medium`/`high` effort | Should | Caching as a prefix match; cost and quality curves |
| A7 | **Agent v2 with tool use** (`get_notes`, `get_rx_trend`, `get_open_items`, `get_access_status`, `compute_revenue_at_risk`) vs single-call v11 on held-out | Should | Agent loops and tools. SPEC §4 allows more calls only if evaluation shows they help, and this is that test |
| A8 | **Second brand pack, minimal** (3 histories on a different oral oncology brand) to prove portability | Stretch | Demonstrated generalization, not just claimed |

### B. Rep Assistant (front office)

| # | Item | Tier | New thing you learn |
|---|---|---|---|
| B1 | **Today's follow-ups**: from the rep's *own* call plan, list HCPs with time-sensitive open items (due promises, waiting access issues), each with a reason and evidence; drug-safety items show as a separate red banner, never a to-do (SPEC v1.13). Not a ranking of HCP value (§5) | Must | Explainable prioritization; why "why this one" matters more than a score |
| B2 | Pre-call brief + after-call results (existing) with the Rx trend and "data as of" | Must | — |
| B3 | **Voice debrief**: browser audio → local Whisper → Claude drafts the note → rep edits and approves | Should | Speech-to-text, human-in-the-loop |
| B4 | Simple private login; the rep sees only their territory | Must | Authentication and role-based access control (RBAC) |

### C. Command Center (back office)

| # | Item | Tier | New thing you learn |
|---|---|---|---|
| C1 | **Brand insights**: nightly run over all notes extracts themes (access barrier by payer type, objection, education need, competitor mention, safety theme), aggregates with thresholds, and trends them by month and region | Must | Message Batches API (50% cheaper for offline work); aggregation and k-anonymity thresholds |
| C2 | **Field leadership**: open access issues × Rx volume = revenue at risk (A10, labeled estimate), goal gap by territory, follow-through time | Must | Sensitivity analysis on assumptions |
| C3 | **Drug-safety queue**: flags with evidence, minimum case elements, and time from note to flag | Must | — |
| C4 | **AI operations**: cost per brief, per rep per month, projected for N reps; latency by stage; prompt/model version; eval scores over time; ROI = rep hours saved × loaded cost vs model cost | Must | Unit economics of AI; observability |
| C5 | **Quality page**: held-out eval vs rule-based baseline, with/without each dataset (ablation), safety recall, judge agreement | Must | Ablation studies; why held-out sets prevent self-deception |
| C6 | **Research lineage page**: dataset → rule → source ID, with confidence and date | Must | Data provenance, which auditors ask for first |

### D. Platform and trust

| # | Item | Tier | New thing you learn |
|---|---|---|---|
| D1 | **CI**: GitHub Actions runs invariants and lint on every push | Must | Continuous integration |
| D2 | **Eval gate**: a prompt or model change can't become the default unless dev and held-out scores hold and safety recall doesn't drop | Must | Regression testing for AI; "versioning" made real |
| D3 | **Deploy** both apps (Streamlit Community Cloud from the private repo, synthetic data only); the public sees precomputed results, live calls owner-only, budget-capped | Should | Deployment, secrets, why visitors must not spend your API budget |
| D4 | **LLM-as-judge** (Claude Sonnet 5.5) calibrated against our human answers; it is reported only if agreement is high | Should | Judge calibration; an uncalibrated judge is worthless |
| D5 | **Tracing** with OpenTelemetry spans per stage (retrieve → call → validate → safety) | Stretch | Observability standards |
| D6 | **MCP server**: `prep_me(hcp)`, `todays_followups()` callable from any Claude client, showing how PFNA would plug into a company's CRM assistant | Stretch | Model Context Protocol |
| D7 | **Scheduled nightly insights** as a Managed Agents scheduled deployment instead of a local script | Stretch | Hosted agents and scheduling |

## 3. "AI slop" defense: how we keep it correct, not just impressive

PFNA gives no treatment advice, so the life-relevant failure modes are a **missed safety signal**, a **wrong
attribution** (a nurse's words presented as the physician's), or an **invented fact** reaching a rep. Each has a
specific guard:

| Failure | Guard |
|---|---|
| Missed potential adverse event | Dual safety screen (A4) plus held-out recall target of 100%; failure → `incomplete`, never "no concern" |
| Invented quote or fact | Verbatim evidence validator (exists) + Citations trial (A5) |
| Wrong speaker | Speaker-preservation invariant (exists) |
| Using future data | `available_at <= decision_at` everywhere, including new datasets (A1) |
| Quality drifts after a change | Eval gate in CI (D2); every result records prompt, model and data version |
| Synthetic data unlike the real world | Research-anchored rules, cross-dataset checks, `data-reviewer` subagent, human review, lineage page (C6) |
| Overclaimed business impact | BUSINESS_CASE reality checks; "estimate" labels; no sales-lift claims |

## 4. Additional synthetic data (what, why, how, how we validate)

Rule: a dataset is added only if a screen uses it and a real company actually has it. Benchmarks for each will come
from the research run of Nov 24 (to be added through `source-register`).

| Dataset | Real-world analog | Used by | Business purpose | Priority |
|---|---|---|---|---|
| **CRM call activity** (date, channel, HCP, rep, duration) | CRM call records | Rep (B1), Leadership | Follow-through time; reach and frequency; "last contact" | Must |
| **Territory, call plan, goals** | Alignment files; goals from forecast | Rep (B1 scope), Leadership (C2) | Goal gap; the rep sees only their call plan | Must |
| **Payer formulary and PA requirements** by plan/region | Formulary databases | Rep (brief context), Insights (C1) | Explains *why* access issues cluster; links insights to payers | Must |
| **Aggregated hub and specialty-pharmacy metrics** (time to fill, PA approval rate, abandonment, by region and month; no patients) | Hub/SP aggregate reports | Command Center only (HIPAA wall) | Speed to therapy; validates access themes from notes | Should |
| **Approved resource library** (fictional titles, topic, audience, MLR ID) | Promotional content library | Rep (actions point to approved items only) | Shows PFNA respects MLR; no generated messaging | Should |
| **Medical information requests / MSL referrals** (counts, topics) | MIR logs | Command Center | Education-gap insights; no dollars (firewall) | Should |
| **Competitive events timeline** (public label changes, guideline updates, dates) | Competitive intelligence from public sources only | Insights (C1) context | Explains shifts in objections over time | Should |

**How we generate them**, following the pattern brand_v2 already uses:
`config/<dataset>_rules.yaml` (every rule cites `S###` or `A#`) → deterministic Python generator with a seed (no
model needed for tables) → anchored to the notes so stories agree (an access issue in a note ⇒ a matching PA
pattern for that payer) → available-at dates with realistic lag.

**How we validate them:** (1) schema and range checks; (2) cross-dataset consistency (every note has a call record,
Rx never moves before the story allows, hub aggregates respect minimum cell sizes); (3) distribution checks against
sourced benchmarks; (4) `data-reviewer` subagent; (5) human review; (6) the with/without ablation shows whether each
dataset actually improves results. If it doesn't, we drop it.

## 5. "Today's follow-ups" vs HCP ranking (needs a SPEC change)

SPEC v1 puts HCP ranking out of scope, and for good reason: targeting is set by the brand and commercial ops
teams, not by a note assistant. B1 stays inside that rule if it:
- works only on HCPs **already on the rep's call plan**;
- orders them by **documented, time-sensitive open items** (with evidence), not by predicted prescribing value;
- always shows the reason ("Coordinator asked for PA form, 9 days ago, no follow-up documented").

This also makes life easier for the HCP office, because the rep arrives with what was asked for instead of making a
generic visit. It complements the other group's propensity model: they decide *who is on the plan*; we decide *what
is due with whom this week*.

## 6. Single brand vs many (Candis's question)

| | Going deep on one brand (Kisqali) | Generic, multi-brand |
|---|---|---|
| Realism | Real label, real competitor, real access programs, dated sources, so it holds up to pharma questions | Shallow; easy to poke holes in |
| Evaluation | Reviewed answers grounded in real clinical and workflow rules | Hard to judge right vs wrong |
| Risk | Can look narrow ("only works for Kisqali?") | Looks scalable but can't show correctness |

**Our answer: deep on one brand, built to be portable.** The brand pack (A3) separates the engine from brand facts,
the cost model projects to N brands and reps, and (stretch A8) a minimal second pack proves it. Pitch line: *"We
went deep where correctness matters, and built it so the next brand is a config folder, not a rebuild."*

Note for J&J conversations: Kisqali is a **Novartis** brand. Present it as "a demo brand from public sources," and
keep the not-affiliated disclaimer on every screen.

## 7. Schedule (Thanksgiving is Thu Nov 26)

| Week | Goal | Done when |
|---|---|---|
| **1 · Nov 24–30** | Clean repo + data spine | Branches merged and cleaned · SPEC v1.12 records this plan · sources registered · A3 brand pack · A1 joins · A2 call activity + territory/goals + formulary · D1 CI |
| **2 · Dec 1–6** | Both products working | B1, B2, B4 · C1–C4 (from Kira's dashboard) · A4 dual safety · A6 caching · **held-out frozen Sun Dec 6** |
| **3 · Dec 7–14** | Proof + polish | C5, C6 · D2 eval gate · D3 deployed · Should items as time allows (A5, A7, B3, D4) · demo script · 2 rehearsals · Q&A drill |
| Dec 15 | Present | — |

**Cut order if behind:** Stretch items → A8 → D4 → B3 → A7 → A5 → D3. The Must items and the CLAUDE.md
invariants are never cut.

## 8. Demo flow (4 minutes)

1. **Rep login → Today's follow-ups** → open Dr. Maya Chen (fictional H001) → brief with evidence, speaker, and an Rx
   trend "as of" date.
2. **Voice debrief** → draft note → rep approves → after-call actions + a separate safety flag.
3. **Switch to the Command Center** (a different app and login): the safety queue already shows the flag.
4. **Brand insights**: "PA requests about QTc monitoring documentation rose in the Northeast in April" (aggregated,
   fictional) → leadership sees revenue at risk where it clusters.
5. **AI operations**: cost per brief, cost for 500 reps per year, hours saved, quality vs baseline, the eval gate.
6. **Lineage**: click any number → the rule → the dated source.

## 9. Compliance and labeling

- Footer on every screen: *"Student prototype. Fictional HCPs, practices and data. Not affiliated with or endorsed by
  Novartis."*
- Synthetic data only, and visitors can't trigger paid calls.
- PFNA never writes messaging to HCPs (MLR, BUSINESS_CASE R6); competitor insights come only from what HCPs
  volunteer and from public sources.

## 10. Becoming the expert (Candis, local only)

Learning notes live in `learn/` (excluded from git through `.git/info/exclude`). Each feature ends with a teach-back
(Claude explains, then asks 3 questions). Professor question bank, to answer out loud in under 30 seconds by Dec 13:

1. Why would a rep use this if they hate writing notes?
2. If notes feed brand insights, isn't that monitoring?
3. Who pays for it, and what metric moves?
4. How do you know it's right and not AI slop? What happens when it fails?
5. How is this different from the other NBA group and from what CRM vendors sell?
6. Why one brand? Does it work for others?
7. Why synthetic data, and how do you know it's realistic?
8. What stops the model from seeing the answer or the future?
9. What does it cost per brief, and for 500 reps? What's the ROI?
10. What would a real pilot look like, and how long until NBRx impact shows?
