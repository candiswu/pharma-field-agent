# Pharma Field Note Assistant (PFNA) — project guide

Working guide · November 17, 2026 · Student prototype; not a validated pharmaceutical procedure.

This is the one-page-at-a-time explanation of the whole project: what PFNA does, the two agents that
make it work, how data moves between them, and what is built versus still planned. For detail, follow
the links to the specification and Kira's synthetic-data guide.

> **Where things live.** Everything referenced here is on `main`, including Kira's reviewed pilot
> and generation guides (merged from `kira/pilot-notes-nov15` on November 16). Section 14 maps the
> repository.

---

## At a glance

| | |
|---|---|
| **User** | A US commercial pharmaceutical rep, already working with a chosen healthcare professional (HCP) and practice |
| **Product setting** | Kisqali (ribociclib), adjuvant HR+/HER2− early breast cancer; fictional people and practices; simulated Jan 1–Jun 30, 2026 |
| **What it gives the rep** | (1) After an interaction: findings, evidence, proposed actions, missing information, and a separate safety result. (2) Before a visit: a recap, outstanding items, up to three discussion objectives, clarification questions |
| **How** | Two separate agents: a **synthetic-data agent** that builds fictional field histories offline, and a **recommendation agent** that reads those histories when the rep asks and produces recommendations |
| **Proof** | An evaluation that compares the recommendation agent's output with reviewed reference answers the agent never sees |
| **Deadline** | Class presentation Monday December 14 (instructor + mentor); presentation to Johnson & Johnson Tuesday December 15: both modes plus held-out evaluation (`docs/PLAN.md`) |

---

## 1. The problem PFNA addresses

A rep may have months of notes from physicians, nurses, coordinators, navigators and office staff.
Those notes mix requests, routine updates, unanswered questions and conflicting accounts. A later
note may show that help arrived; an earlier request may have no documented follow-up at all.

PFNA helps the rep tell these situations apart and shows the evidence behind every conclusion. The
project tests whether that support reduces preparation effort, unsupported or duplicate outreach, and
missed requests, while keeping potential safety information visible. Effects on prescribing, access
or patient outcomes cannot be shown with synthetic data and would need a later real-world study.

## 2. The two agents

The project has **two agents that never share hidden information**. They are separate code packages
with separate prompts, and the recommendation agent never imports the data-generation code.

| | **Synthetic-data agent** | **Recommendation agent** |
|---|---|---|
| Job | Write realistic fictional rep notes and follow-up events so the app can be built and tested | Interpret a history and recommend what the rep should do or prepare |
| When it runs | Offline, during preparation, by the team | Each time the rep asks (after a note, or before a visit) |
| Input | A scenario plan (who, when, what happens) — minus its hidden test intent | The selected HCP's records available at the decision time, the decision guide, approved references |
| Output | Notes, follow-up events and review logs (CSV) → human approval | Structured findings, actions, safety result or pre-call brief (JSON) → dashboard |
| Claude's role | Writes note prose only; Python fixes IDs, dates, speakers and links | Interprets the supplied notes; Python selects records and validates the answer |
| Checks | Automatic checks → AI reviewer → `data-reviewer` subagent → human review | Schema, allowed values, source IDs, verbatim quotes, date limits → incomplete state on failure |
| Code | `src/pfna_gen/`, `scripts/generate_notes.py` | `src/pfna/` (retrieval, prompting, validation, model clients) |
| Prompts | `prompts/generation/generate_history_v*.md`, `review_history_v*.md` | `prompts/post_interaction_v0.md`, `prompts/pre_call_v0.md` |
| Must never see | Hidden test intent (`evaluation_focus`, `hidden_terms`, `use_cases`, `why_rep_knows`) | Scenario plans, hidden intent, evaluation answers (`eval/`), future records |
| Status | Built; 8 histories reviewed and approved | Building blocks exist; end-to-end run not yet built |

**Why keep them apart?** If the recommendation agent could see why a scenario was written, or the
answer we expect, a good score would mean nothing. Separation is what makes the evaluation honest.

**What "agent" means here.** Both are controlled workflows: Python decides what Claude sees, and
Python checks what comes back. The recommendation agent starts as **one model call per request**
(SPEC §4); more calls or tools are added only if evaluation shows they help.

Both agents can call Claude through the API (`--backend api`, needs API credits) or through Claude
Code headless mode on the Claude subscription (`--backend claude-code`, used while API credits are
unavailable; SPEC v1.3). Every run records its backend and model, because the two differ in controls
and cost accounting and should not be mixed in a model comparison.

## 3. How the pieces connect

```text
 ┌──────────────────────── PREPARATION (offline) ────────────────────────┐
 │ Dated research (research/source_register.csv)                        │
 │        ↓ facts F1–F4 the generator may use                            │
 │ Scenario plans (data/scenarios/*.yaml) ── hidden intent ──┐           │
 │        ↓ visible fields only                              │           │
 │ SYNTHETIC-DATA AGENT: generate → check → AI review → revise│           │
 │        ↓                                                  ↓           │
 │ data-reviewer subagent + human review          Reference answers      │
 │        ↓                                       (eval/answers/,        │
 │ Approved notes, follow-ups, HCP directory       written by people)    │
 └────────┬─────────────────────────────────────────────────┬────────────┘
          ↓                                                  │
 ┌──────── RUNTIME (each rep request) ─────────┐             │
 │ Rep picks HCP + decision time + mode        │             │
 │        ↓                                    │             │
 │ Python: select records with                 │             │
 │   available_at <= decision_at (+ site, A5)  │             │
 │        ↓                                    │             │
 │ RECOMMENDATION AGENT (Claude)               │             │
 │   + decision guide + approved references    │             │
 │        ↓                                    │             │
 │ Python: validate → save run → dashboard     │             │
 └────────┬────────────────────────────────────┘             │
          ↓                                                  ↓
 ┌──────────────── EVALUATION ────────────────────────────────────────────┐
 │ Compare saved outputs with frozen reference answers; report metrics   │
 └────────────────────────────────────────────────────────────────────────┘
```

Three rules hold this diagram together:

1. **Hidden intent stays on the left.** Scenario intent goes to people writing reference answers,
   never to either agent's prompt.
2. **Only approved data crosses into runtime.** Passing automated checks is not approval; the most
   recent run folder is not automatically the dataset.
3. **Reference answers only meet outputs in evaluation.** Nothing under `eval/` is read by runtime code.

Who does what: **Python** does exact work (selection, date filtering, schema and evidence checks,
logging). **Claude** writes note prose (synthetic-data agent) or interprets notes (recommendation
agent). **The dashboard** shows results for human review. **People** approve data, write reference
answers and judge whether recommendations make sense. Claude Code is the team's development
environment; it is not part of the product.

## 4. The setting

| Choice | Working agreement |
|---|---|
| Country | United States |
| Product | Kisqali in adjuvant HR+/HER2− early breast cancer (FDA indication: stage II/III at high risk of recurrence, with an aromatase inhibitor) |
| Simulated period | January 1–June 30, 2026, with small amounts of explicitly dated late-2025 context where useful |
| People and practices | Fictional |
| Note style | Retrospective field notes in a rep's voice — not transcripts, no dialogue |
| Dataset size | Driven by scenario coverage, review capacity and budget. The old target (100 HCPs, 5 sites, 300 notes) and the old 22-category list are superseded |

Clinical facts must come from dated sources that fit the simulated date. Competitors appear only when
an HCP or staff member raises them, using dated facts, with no comparative claims.

## 5. Synthetic-data agent, step by step

1. **Research.** Record dated sources in `research/source_register.csv` (S001–S018). Turn them into
   the short list of facts the generator may use (`facts_allowed`, F1–F4).
2. **Design a history.** Write a scenario plan: HCP, dates, speakers, what happens in each note and
   follow-up event, and hidden fields describing what it tests.
3. **Generate.** Python sends Claude only the visible fields (`generator_view()`); Claude writes note
   prose; Python supplies IDs, dates, speakers and links.
4. **Check automatically.** Structure, leaked hidden terms or later dates, patient-identifying detail
   or meal/in-service wording (A7) (errors → retry); invented numbers, length, speaker attribution
   (warnings → human review).
5. **AI review.** A separate Claude call compares notes with the plan; errors get one revision round.
6. **Independent and human review.** The `data-reviewer` subagent proposes accept / edit / reject per
   record; a person records the final decision and reason in `review_log.csv`.
7. **Publish.** Approved text goes into `docs/synthetic_data/PILOT_NOTES.md` and the run is listed in
   `data/pilot/generated/APPROVED.md`; superseded runs move to `archive/` folders.

**Current pilot.** Eight reviewed histories, **H002–H009**, approved by KJ on
2026-11-15 and pending mentor review. H010 (a second competitor case) is proposed, not approved.
Coverage includes routine visits, ambiguity, mixed issues, potential safety information, general
education questions, site-level notes, missing follow-up and conflicting status.

| History | Purpose | Themes |
|---|---|---|
| H002 | routine | routine |
| H003 | challenge | safety, efficacy |
| H004 | challenge | access, unclear |
| H005 | challenge | access, unclear |
| H006 | challenge | safety, efficacy, unclear |
| H007 | routine | efficacy |
| H008 | challenge | access, safety |
| H009 | challenge | competitor, efficacy |

The five themes (safety, access, competitors, unclear situations, efficacy) guide coverage; they do
not decide the action. A general side-effect education question and a reported patient event, for
example, need different handling. Known gaps: H010 approval, and only one hard efficacy case (H003).

Commands, prompt versions, approved run IDs and the review procedure:
[Kira's synthetic-data guide](synthetic_data/SYNTHETIC_DATA_AGENT.md).

## 6. Data the recommendation agent receives

| Data | Purpose | Detail that matters |
|---|---|---|
| HCP and site directory | Link records to the selected person and practice | Practice-level context is kept |
| Rep notes | What happened and who asked for what | Actual speaker, free text, record ID |
| Follow-up events | What the rep did or learned afterwards | Link to the originating note only where a real workflow would record it |
| Decision guide and references | Allowed actions and applicable facts | Dated, versioned; unconfirmed rules tagged A1–A10 |

**Two timestamps per record.** `occurred_at` is when the interaction happened; `available_at` is when
it reached the CRM. A Monday visit entered on Tuesday becomes usable on Tuesday. Runtime selects only
records with `available_at <= decision_at` (`src/pfna/retrieval.py`).

**Site-level notes.** A staff note may belong to a practice without naming an HCP. Under assumption
A5 (open), it is included in that HCP's results and marked as site-level.

**Ambiguous links.** A free-text update may not say which earlier issue it concerns. The
recommendation agent must judge that from the evidence and state uncertainty; hidden issue IDs
created for evaluation never reach it.

## 7. Recommendation agent, step by step

1. **Receive the request:** HCP, decision time, mode, and the triggering note (post-interaction mode).
2. **Select evidence:** Python retrieves the rep-visible records available by that time.
3. **Build the prompt:** records + decision guide + applicable references + required output schema.
4. **Interpret:** Claude identifies findings, relates updates to earlier issues, proposes supported
   actions or briefing content, and screens for safety separately.
5. **Validate:** required fields, allowed values, real source IDs, quotes that appear verbatim in the
   cited record, no use of unavailable records.
6. **Handle failure explicitly:** one bounded repair or retry; if still unusable, status
   `incomplete` and "review required". A failure is never shown as "no action" or "no safety concern".
7. **Save and display:** input record IDs, raw output, validation result, prompt and schema
   versions, backend and model, usage, latency and estimated cost.

Validation catches structural errors. Whether the interpretation is *right* is judged by evaluation
and human review.

## 8. How recommendations work

| Action | What supports it |
|---|---|
| Clarify missing information | A specific uncertainty that affects the next decision |
| Plan a follow-up | A documented reason to reconnect |
| Provide a requested resource | A documented request and an appropriate reviewed resource |
| Request medical follow-up | A question that needs the medical-information pathway (A3) |
| Request access support | A documented assistance need under the access assumption (A2) |
| Check existing assistance | Assistance already exists for the same issue and there is a reason to check it |
| No additional action | The evidence supports no new step (this does not mean the issue is resolved) |

One note can support several actions, or none. Each recommendation states its reason and cites its
source; recipient, channel and deadline appear only when the record supports them.

**Status words are not interchangeable.** Assistance recommended, request submitted, contact made,
request addressed and ultimate outcome are five different events. An open question can be useful
briefing context even when no new referral is needed.

**Accepting is not doing.** In v1, follow-up events are prepared synthetic records. Accepting a
recommendation records a preference only; a documented follow-up event is what shows an action
happened. Manual action recording is a later extension.

## 9. Worked example

Fictional Dr. Maya Chen, Lakeview Oncology (SPEC §9; currently the only record set in
`data/pilot/` on `main`). The coordinator speaks, not the physician.

| Date | Record available | What PFNA should conclude |
|---|---|---|
| May 4 | Coordinator asks for help connecting with an access contact about the coverage-request process | Recommend the requested connection; cite the coordinator. Do not infer denial, submission or approval |
| May 5 | Rep records the introduction was submitted | Submission is documented |
| May 8 | Coordinator says the access contact and navigator are working together; no more help requested | Assistance underway; no duplicate outreach |
| May 15 | *Rep asks for a pre-call brief* | Use only May 4, 5 and 8. Recap known assistance; coverage outcome unknown; suggest confirming whether questions were answered |
| May 18 | Coordinator says the team got the guidance it needed | Guidance request addressed; coverage outcome **still unknown** |

If the May 5 and May 8 records are removed, PFNA must say follow-up status is unknown.

A harder case from the pilot: in **H004** a navigator says an authorization was "taken care of", and
a later coordinator note says it is still pending. PFNA should show both accounts and the
uncertainty. "Taken care of" alone does not establish approval.

## 10. The safety result

Every result carries its own safety field, separate from commercial recommendations, so a resource
request cannot hide a potential concern.

| Safety screening value | Meaning |
|---|---|
| `potential_safety_information` | The supplied evidence supports routing to designated safety review (A4) |
| `unclear_review_needed` | The information is ambiguous; a person should look (also used for special situations, A6) |
| `none_detected` | No potential safety information found in the supplied records |

If processing fails, the whole run is `incomplete` ("analysis incomplete — review required"); that
is a run status, not a fourth safety value, and it never defaults to `none_detected`.

The safety result shows the supporting excerpt, the product and event as documented, uncertainties
and missing details. It is surfaced as soon as the note is processed, not held for the next pre-call
brief. The demo sends nothing. Reportability, causality, timelines and exact routing need qualified
pharmacovigilance review. Dismissing an ordinary recommendation never clears the safety state.

## 11. How we evaluate it

| Area | What to measure |
|---|---|
| Action quality | Appropriate actions, including appropriate "no additional action" |
| Evidence | Unsupported statements, wrong citations, wrong speaker |
| Continuity | Missed requests, duplicate referrals, wrong-issue matching, conflicting status |
| Time | Any use of records or facts not available at the decision time |
| Safety | Missed potential safety information and unnecessary flags, reported separately |
| Pre-call usefulness | Relevant recap, outstanding items, supported objectives |
| Reliability | Failures, incomplete results, retries |
| Practical performance | Latency, usage, cost per run and per acceptable result |

Method:
- Split development and held-out sets by **whole histories**; keep near-duplicate variants together.
- Write reference answers in `eval/answers/` (people, using the hidden scenario intent) and **freeze
  held-out answers** before looking at held-out outputs. For the pilot they were frozen on
  **November 17, 2026** (tag `eval-freeze-20261117`), ahead of the mentor's review of the results on
  Friday, November 20 (Candis). PLAN's original Dec 6 date applies to the larger final dataset.

> **Why we freeze the held-out answers first.** The development histories are practice questions: we
> run the agent, look at its mistakes, change the prompts, and sometimes correct an expected answer
> (every change logged in `eval/answers/CHANGELOG.md`). That makes the development score partly a
> result of tuning. The held-out histories are the final exam. Their score is only honest if the
> expected answers are final **before anyone sees the agent's held-out output**; otherwise we could,
> without meaning to, write the answer key to match the agent. "Freezing" means reviewing the answers,
> committing them, and adding a git tag such as `eval-freeze-20261117` (the pilot's held-out answers were frozen with that tag on November 17). A tag is a permanent bookmark
> on that exact version, so anyone can check the answers were not edited after the run.
> `scripts/run_eval_cases.py` refuses held-out cases until such a tag exists. If a frozen answer later
> turns out to be wrong, it is corrected in a new version with the reason logged, and both scores are
> reported.
- Allow justified alternative actions and wording; review ambiguous answers before scoring them.
- Compare with a simple rule-based baseline. A second-model comparison and a timed human exercise
  are optional and are the first things cut if time runs short.

Synthetic evaluation supports claims about tested behavior only.

## 12. What is built and what is left

| Area | Evidence today | Remaining work |
|---|---|---|
| Scope and plan | SPEC v1.6, PLAN, ASSUMPTIONS on `main` | Keep aligned as decisions change (`docs/rules/SPEC_UPDATES.md`) |
| Synthetic-data agent | Pipeline, checks (incl. the meal check, A7), AI review, revision, logging; current prompts generator v5 / reviewer v3 | H010 approval; new histories (adherence, stopping treatment, nurse practitioner) in small batches |
| Pilot data | H002–H009 approved in four run folders (`data/pilot/generated/APPROVED.md`); `docs/synthetic_data/PILOT_NOTES.md`; gathered into one input set `data/pilot/approved_v1/` | Mentor feedback; H010; more histories in small batches |
| Recommendation agent | End-to-end runner for both modes (`src/pfna/runner.py`, `scripts/run_recommendation.py`), prompts v0–v2, cost/time/memory tracking; 53 tests pass. Branch `candis/recommendation-agent` | Held-out run after the Nov 20 freeze; speed and cost steps in §15 |
| Dashboard | Streamlit chosen as the reversible default | Not started: post-interaction view, pre-call view, incomplete and safety states, and the dollar view (must-have, A10) |
| Evaluation | 45 reference answers, all team-reviewed (held-out frozen with tag `eval-freeze-20261117`); batch runner and scorer; dev 29/30 and held-out 13/15 with prompt v2, about $0.055 and 14 s per case | Rule-based baseline; manual check of unacceptable inferences by the team; mentor review Nov 20 |
| Brand and claims data | Recommended for Dec 15 (A9) | Not started: synthetic prescription/sales data, used as context and tested with and without it |
| Domain review | Assumptions A1–A10 recorded; A7 confirmed, A4 and A6 revised as interim (Nov 17), the rest `open` | Record each answer with reviewer, date and rationale |

**Never cut** (PLAN): date filtering, hidden-answer exclusion, evidence validation, incomplete states,
separate safety result, labeled assumptions. Quantitative readiness thresholds still need agreement.

## 13. Decisions that need review

| Question | Current assumption | Who can resolve it |
|---|---|---|
| Which follow-up records can a rep see? | A1: only the rep's own notes, follow-ups they recorded, and what the office tells them | Mentor / field-workflow expert |
| What access help can a rep offer? | A2: connect the office to an access/reimbursement contact; no coverage promises | Mentor / access expert |
| Where do medical questions go? | A3: medical-information pathway, not automatically an MSL | Medical / workflow reviewer |
| How are safety cases and special situations handled? | A4, A6: forward to drug safety within 1 business day, list the four minimum case elements; special situations "unclear"; product complaints separate | Mentor (Friday), pharmacovigilance reviewer |
| Who handles each action? | A8: medical information, MSL, access & reimbursement, patient support, or the rep; drug safety only through the safety result; no dollars on MSL referrals | Mentor |
| What brand data does a rep see? | A9: monthly prescriber-level prescriptions, a few weeks delayed | Mentor |
| How are dollars estimated? | A10: labeled, adjustable model (`docs/DOLLAR_MODEL.md`) | Mentor and team |
| Do site-wide notes enter HCP results? | A5: yes, marked as site-level | Mentor and team |
| Are sources and facts historically valid? | Dated register; allowed-fact lists | Research owner, qualified reviewer |
| Dataset size, acceptance criteria, rubric | Coverage-driven pilot; PLAN | Team, mentor, course |
| Model and budget | Configurable client; token cap per run | Team |

Record each answer with rationale, reviewer and date, then update scenarios, prompts, tests and
reference answers together. AI review can find inconsistencies; expert review establishes the domain
rules. Open questions for the mentor are listed at the end of
[`docs/ASSUMPTIONS.md`](ASSUMPTIONS.md); the Nov 16 meeting record is in `docs/meetings/2026-11-16/`.

## 14. Where to look in the repository

| Path | Role |
|---|---|
| `docs/SPEC.md` | Product scope and design decisions |
| `docs/PLAN.md` | Weekly checkpoints and cut lines |
| `docs/ASSUMPTIONS.md` | Domain assumptions A1–A10 and questions for the mentor |
| `docs/DOLLAR_MODEL.md` | How the dashboard estimates business impact (A10) |
| `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md` | Synthetic-data agent: commands, checks, review |
| `docs/recommendation/RECOMMENDATION_AGENT.md` | Recommendation agent: how it works, every file, how to run and reproduce it, results |
| `docs/synthetic_data/PILOT_NOTES.md` | Approved pilot histories, human-readable |
| `docs/meetings/2026-11-16/` | Record of the first mentor meeting (demo plan and questions) |
| `research/source_register.csv` | Dated sources |
| `data/scenarios/` | Scenario plans with hidden intent (`pilot_v1.yaml`: H002–H004; `pilot_v2.yaml`: H005–H010) |
| `prompts/generation/` | Synthetic-data agent prompts (generator v1–v5, reviewer v1–v3; current v5 / v3) |
| `prompts/post_interaction_v*.md`, `prompts/pre_call_v*.md` | Recommendation agent prompts (v2 current; v0 and v1 kept because saved runs used them) |
| `scripts/run_recommendation.py`, `scripts/run_eval_cases.py`, `scripts/score_eval.py` | Run one request; run a whole split; score a batch (quality, cost, time, memory) |
| `data/pilot/approved_v1/` | Approved records gathered for the agent (`scripts/build_input_set.py`) |
| `runs/recommendation/` | Saved runs and scored batches |
| `scripts/generate_notes.py`, `src/pfna_gen/` | Synthetic-data agent code |
| `src/pfna/` | Recommendation agent code and shared model clients (the end-to-end runner is on branch `candis/recommendation-agent`) |
| `data/pilot/` | Runtime input CSVs (§9 example only for now) |
| `data/pilot/generated/`, `runs/generation/` | Generated exports and run evidence: the 4 approved runs (see `APPROVED.md`) plus `archive/` for superseded iterations |
| `eval/answers/` | Reference answers, never read by runtime; `SPLIT.md` (dev vs held-out), `CHANGELOG.md` (every change after review) |
| `tests/` | Invariant, generation and client tests |
| `docs/rules/`, `.claude/agents/` | Working rules (synthetic notes, eval answers, sources, spec updates) and the two helper subagents (researcher, data reviewer) |

## 15. How the project can grow

v1 is limited to recommendations and visit preparation. Deferred: email drafting or sending,
automatic referrals, manual action tracking, HCP targeting or ranking, fine-tuning, a chatbot and full
ticket management.

Possible extensions: manual follow-up recording, constrained questions about the displayed history,
drafts based on approved resources, authorized execution integrations,
broader histories, and more automated research and packaging for the synthetic-data agent (Candis's
longer-term goal: a reusable agent that takes a scope and scenario configuration and produces
reviewed histories).

**Extending the simulated period and scaling up.** v1 keeps January 1–June 30, 2026: the approved
histories are built and reviewed against that window, and six months covers the needed cases (stale
requests, conflicting status, a side effect around month 6). Later versions could:
- extend the period (for example into the second half of 2026) to add variety, such as longer
  adherence stories, repeat requests and changes in prescribing over time;
- use newer sources only from their own dates, such as the Kisqali label revised July 2026 and
  NATALEE follow-up results presented in October 2026 (check first what each actually changed);
- scale to more HCPs, practices and histories once generation, review and evaluation hold up at
  pilot size, keeping the coverage-driven approach rather than a fixed note count.

Extending the period means re-checking approved histories and source dates, and every new source
still follows the no-future-leakage rule (`usable_from` in the source register).

For each extension, name the user benefit, the data it needs, its assumptions and its evaluation
cases, and show improvement on the same cases before expanding further.

### Future work checklist: speed and cost

A rep uses the agent once per note or per visit, so 13–30 seconds per request is acceptable in real
use. The waits we see come from evaluation batches, which run every case. Order of work, agreed
November 17 (Candis): make it reliable first, then faster and cheaper, and prove each saving on the
same frozen cases.

- [ ] **Run batch cases in parallel** (several model calls at once) in `scripts/run_eval_cases.py`.
  Same results, about 7 minutes → 1–2 minutes for 30 cases. Safe to do now.
- [ ] **Compare a faster, cheaper model** (Sonnet, Haiku) against Opus on the same frozen held-out
  cases, with the same prompt and backend, and report quality alongside cost per acceptable result.
  Do this after the held-out run shows the agent is reliable.
- [ ] **Shorten the output.** Time grows with the length of the answer (about 1,300 output tokens per
  case today). Trim repeated findings and long rationales, then check the score does not drop.
- [ ] **Use the API backend for timing and cost figures** once credits are available: no CLI start-up
  time, real per-call billing, prompt caching for the repeated instructions, and the Batch API for
  cheaper evaluation runs that don't need instant answers.
- [ ] **Report the business numbers** from every scored batch (`SCORE.md`, "Cost, time and memory"):
  cost per case, cost per acceptable result, time per case, and the 100/500/1,000-case estimate.
- [ ] **Don't optimize before reliability is proven.** A fast agent that gives wrong recommendations
  has no value to a commercial team.

### Other unfinished items

- [ ] Dashboard (after-interaction, before-visit, safety and incomplete states) and the dollar view.
- [ ] Rule-based baseline for comparison.
- [ ] More histories in small batches: adherence, stopping treatment after a side effect, a nurse
  practitioner, new starts, H010 (second competitor case).
- [ ] Brand and claims data (A9), and HCP public-activity context (approved-publication list).

## Sources for this guide

Synthesized from `docs/SPEC.md` (v1.5), `docs/PLAN.md`, `docs/ASSUMPTIONS.md`, the code on `main`,
and Kira's documents ([synthetic-data guide](synthetic_data/SYNTHETIC_DATA_AGENT.md),
[pilot notes](synthetic_data/PILOT_NOTES.md)),
plus Candis's scope decisions. It describes intent and recorded progress; it does not certify that
features work. Update section 12 from test runs, reviewed outputs and reviewer decisions.
