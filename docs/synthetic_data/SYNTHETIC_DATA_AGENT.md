# The synthetic data agent: how it works

This explains how PFNA produces its fictional Kisqali rep notes: what each part does, where its
instructions live, how to run it, and how to change it safely. Read this before touching anything
under `prompts/generation/`, `data/scenarios/` or `src/pfna_gen/`.

Status: as of Nov 22, 2026, branch `candis/budget-controls`. Current prompts: generator **v8**, reviewer **v5** (mentor feedback Nov 20 and Dec 2; SPEC v1.18). Paid API runs are budget-controlled: see `docs/BUDGET.md`.
Brand data: built on top of the notes (research → anchors → build, §13); not yet used by the recommendation agent.

---

## 1. Why it exists

PFNA is two apps on one shared data spine (SPEC v1.12): the **Rep Assistant** (front office) turns a
rep's own notes into follow-up suggestions and visit prep, and the **Command Center** (back office)
aggregates the same records for brand, field leadership, drug safety and AI operations. Both need
notes, and there is no public collection of real Kisqali rep notes. So we **generate research-informed
fictional notes** from scenario plans we write ourselves, where we already know what each note is
meant to test.

The app is only as good as this data. That is why the pipeline has several layers of checking
before a note counts as usable.

## Who uses this data (two apps, one data spine)

Added 2026-12-04. Screens are from SPEC v1.12–v1.14 and `docs/ROADMAP_V2.md`; the mini-CRM and the
Field data review role are new (Dec 4, not yet in SPEC). Rules below marked **Proposed** are not
agreed yet.

Generated data the apps read: `notes.csv` (note_id, hcp_id, site_id, rep_id, speaker_role,
occurred_at, available_at, channel, text), `followup_events.csv` (event_id, originating_record_id,
description, status_level, occurred_at, available_at), `hcps.csv`, the context set `ctx_v1`
(calls, call plan, territories, goals, forecast, payers, formulary policies) and brand data
(`brand_v3`, NBRx/NRx/TRx). The mini-CRM (stand-in for Veeva/Salesforce plus a warehouse) loads these;
existing approved notes enter as "historical, already reviewed".

| App / screen | Who | Reads | What it implies for generation |
|---|---|---|---|
| Rep Assistant: **Today's follow-ups** | Rep (own call plan only) | open items from notes + follow-up events, call plan | Open items need dated evidence in a note or event; safety items show as a banner, not a to-do (v1.13). |
| Rep Assistant: **Visit prep** | Rep | that HCP's earlier notes, events, ctx_v1, brand trend | Histories need several notes over months so a brief has something to summarize; missing history stays unknown. |
| Rep Assistant: **Log a call / write a note** (new) | Rep types a note; AI returns private suggestions the rep rates up/down; safety flags go to the safety queue | the typed note + that HCP's history | Generated notes are the reference for what a typed note looks like, so they must read like real CRM notes in a rep's own voice. |
| Rep Assistant: **My territory** | Rep | ctx_v1 territory, call plan, goals; brand data | Every note's HCP must be aligned to the rep's territory in ctx_v1. |
| **Field data review** (new) | Reviewer; does not see the rep's name (a project privacy choice by Candis, not an industry standard) | note text + the AI's proposed speaker, theme, topic, access issue | Speaker must be exact and stated in the text, because the reviewer checks it against the text. Theme/topic must be readable from what happened, never from labels in the text. |
| Command Center: **Brand insights** | Brand team (no note text) | reviewed themes/topics, aggregated | A14: a cell shows only with >= 5 notes from >= 3 reps (A18: per topic × month and topic × region). Topics need enough notes spread across R01–R03. |
| Command Center: **Field leadership** | Field leaders | reviewed open access issues per territory vs goal gap; follow-through time; A10/A19 dollar estimate | An access issue's status (open / resolved / unknown) comes only from later office statements or follow-up events. Follow-through time = note date to the follow-up event date, so events need realistic dates. |
| Command Center: **Safety queue** | Drug safety | safety flags, forwarding records, minimum case elements (A4) | Safety items must be realistic and not in every note; some should lack case elements, and forwarding records allow the 1-business-day check (A4). |
| Command Center: **AI operations** | AI/analytics owner | runs, cost, quality, eval gate | Volume and variety matter more than any single note; eval answers stay in `eval/` and never shape note text. |

What this means for the notes (findings from `data/pilot/approved_v3`, 144 notes, 3 reps):
- **Dates across all months.** The period is Jan–Jun 2026, but June has only 5 of 144 notes (Jan 30,
  Feb 30, Mar 28, Apr 25, May 26). Month views and the latest visit prep look empty in June.
- **Reps are uneven.** R01 60, R02 52, R03 32 notes. A14 needs 3 reps per cell, so R03's thin share
  limits which cells can show.
- **Access status cannot resolve yet.** All 30 follow-up events are `rep_recorded` and 22 are
  `request_submitted` (8 blank); none records a later outcome. Field leadership can only show "open"
  or "unknown" unless later notes or events say otherwise.
- **Nothing in note text exists only to serve a dashboard.** Notes describe what happened in the
  call. Counts, themes, topics and statuses are derived later by the AI and the reviewer, not
  written into the text.

### Coverage checklist for the next batch (Proposed, for Candis's approval)

All items are proposals derived from the screens above; none is agreed yet.
1. **Proposed:** spread `occurred_at` across all six months, with June at roughly the same share as
   other months.
2. **Proposed:** balance notes across R01–R03 so each main topic has >= 5 notes from >= 3 reps
   (A14) in more than one month; a topic that cannot reach that is fine, but should be a choice.
3. **Proposed:** for access issues, plan a later note (office statement) or follow-up event in some
   histories that resolves the issue, in some that keeps it open, and leave some with no later
   record (status stays unknown). Never infer an outcome the plan doesn't state.
4. **Proposed:** give follow-up events realistic, varied gaps after their note so follow-through time
   is not constant.
5. **Proposed:** keep potential safety information in a minority of notes, mixed into calls about
   something else (v1.14), with some missing case elements (A4).
6. **Proposed:** keep speaker roles exact; include some staff speakers so the reviewer has real
   speaker checks, while staying physician-centered (mentor feedback, SPEC v1.8).
7. **Proposed:** every HCP in a new history must be aligned to a territory in the context set before
   generation, or ctx_v1 must be rebuilt.
8. Existing rules unchanged: no meals or in-service words (A7), oral therapy only, no invented company
   roles (A12), hidden intent never in notes, no Rx numbers or trends in notes (SPEC v1.11).

## 2. The big picture

```
 scenario plan (YAML)              you write this: who, when, what happens, what it tests
        │
        │  only the "safe" fields (no answers, no test intent)
        ▼
 ┌──────────────────┐
 │ Generator (Claude)│  writes the note text in a rep's voice
 └──────────────────┘
        │
        ▼
 Automatic checks (Python)        leaked labels, patient details, invented numbers/dates,
        │                         speaker, length, structure → errors trigger a retry
        ▼
 ┌──────────────────┐
 │ AI reviewer       │  separate Claude call; compares notes to the plan.
 │ (Claude)          │  If it finds errors, the generator gets one revision round.
 └──────────────────┘
        │
        ▼
 Exported CSVs + review log       data/pilot/generated/<run_id>/
        │
        ▼
 data-reviewer subagent           independent review in Claude Code (accept / edit / reject)
        │
        ▼
 Human review (you)               decisions recorded in review_log.csv → approved data
```

Key idea: **Python owns everything that must be exact** (IDs, dates, speakers, which note a
follow-up belongs to). **Claude only writes the prose.** So a model mistake can make a note read
badly, but it can't move a date or change who said something without a check catching it.

## 3. Where everything lives

### What the model is told

| File | What it is |
|---|---|
| `prompts/generation/generate_history_v6.md` | **Generator system prompt.** How notes must read, what never to write, output JSON format. Currently used: v6 (v5 added the no-meals rule, A7; v6 adds the mentor's Nov 20 rules: oral therapy only, no invented company roles or programs, practical questions recorded without patient-specific advice, cost raised in plain words). |
| `prompts/generation/generate_history_v7.md` | **Proposed, not used** (2026-12-04): v6 plus one paragraph saying the notes are later read by the rep, a reviewer and back-office views, so they must read like real CRM notes (no counts, theme labels or status tags). Switch only after Candis approves, and delete its header comment then (the pipeline sends the file as-is). |
| `prompts/generation/review_history_v4.md` | **AI reviewer system prompt.** Issue types and when something is an error vs. a warning. v4 adds `oral_route`, `invented_role`, `treatment_advice`, `financial_detail` (all errors). |
| `data/scenarios/pilot_v1.yaml` | Scenario plan for H002–H004 (approved). |
| `data/scenarios/pilot_v2.yaml` | Scenario plan for H005–H010 (H005–H009 approved; H010 proposed, not yet approved). Renamed from `pilot_v2_draft.yaml` on Nov 17. |
| `data/scenarios/pilot_v3.yaml` | **Approved for generation by Kira Nov 18; generated (run `20261118-091800`), human review pending**: H011–H012, test histories for A11 (forwarded safety report; drug safety asking the rep for follow-up). Review before generating. |
| `data/scenarios/pilot_v4.yaml` | **Approved for generation by Candis Nov 22, not generated yet**: H013–H014 for the paid smoke test, written for the mentor's feedback (physician-centered; financial need → access; practical education vs a scientific question; a financial request and an incidental side effect in one call). |

Older prompt versions (generator v1–v4, reviewer v1–v2) are kept unchanged, because each run records which version it used. The approved pilot runs were made with generator v2/v3 and reviewer v2 (see `data/pilot/generated/APPROVED.md`).

### Rules for whoever designs scenarios (people, or Claude in a chat)

| File | What it is |
|---|---|
| `.claude/skills/write-synthetic-notes/SKILL.md` | **The rulebook.** Order of work, note content rules, required coverage, the five use-case themes, competitor rules. Claude must load it before changing scenarios or prompts. |
| `CLAUDE.md` | Project-wide non-negotiable rules (no future leakage, keep the real speaker, etc.). |
| `docs/SPEC.md` §3, §5, §7, §8 | Agreed scope, data contracts, safety boundary, realism requirements. |
| `docs/ASSUMPTIONS.md` | Prototype assumptions A1–A10 (not company policy) that scenarios reference. |
| `research/source_register.csv` | Every clinical fact must trace to a dated source here. |

### Code

| File | What it does |
|---|---|
| `scripts/generate_notes.py` | The command you run. Chooses the backend, loads the plan, prints results. |
| `src/pfna_gen/plan.py` | Loads and validates plans; `generator_view()` decides **exactly** which fields the model sees. |
| `src/pfna_gen/checks.py` | The automatic checks. |
| `src/pfna_gen/pipeline.py` | Runs generate → check → retry → review → revise → export, and logs everything. |
| `src/pfna/claude_code_client.py` | Calls Claude through `claude -p` (your subscription). |
| `src/pfna/model_client.py` | Calls Claude through the API (needs API credits). |

### Reviewers and helpers

| File | What it is |
|---|---|
| `.claude/agents/data-reviewer.md` | Independent review subagent. It hasn't seen how the data was made. |
| `.claude/agents/researcher.md` | Web research subagent for finding dated sources. |
| `.claude/hooks/check_invariants.py` | Runs the invariant tests whenever Claude finishes a turn. |

### Outputs

| Folder | Contents | Read by the app? |
|---|---|---|
| `data/pilot/generated/<run_id>/` | `notes.csv`, `followup_events.csv`, `hcps.csv`, `review_log.csv`. Approved runs are listed in `APPROVED.md`; superseded runs are in `archive/` | **Yes** (the CSVs of approved runs) |
| `runs/generation/<run_id>/` (superseded runs in `archive/`) | `manifest.json` (model, prompt versions, tokens), raw model output per attempt, check results, reviewer output, `SUMMARY.md` | **Never** |
| `docs/synthetic_data/PILOT_NOTES.md` | Final approved text of all reviewed histories, for people to read | Never |

`SUMMARY.md` shows each history's hidden test intent, so it deliberately lives in `runs/`, not
next to the CSVs the app reads.

## 4. Anatomy of a scenario plan

Each plan file has shared settings and then a list of **histories**. A history is the record of
one doctor's office over time.

```yaml
- history_id: H003
  purpose: challenge              # routine or challenge
  use_cases: [safety, efficacy]   # HIDDEN: which of the 5 themes it covers
  hcp: {hcp_id: H003, hcp_name: Dr. Lena Okafor, ...}
  evaluation_focus: >-            # HIDDEN: what it tests and the right behavior
  hidden_terms: [...]             # HIDDEN: words that must never appear in a note
  why_rep_knows: >-               # HIDDEN: why this info plausibly reached the rep
  notes:
    - id: H003-N03                # N = note the rep wrote after an interaction
      occurred_at: "2026-04-09T16:10"
      available_lag_hours: 2      # when it lands in the CRM (the app can't see it before then)
      speaker_role: nurse         # who actually said it
      length: medium              # terse / short / medium / long
      design: >-                  # what the note should contain
      must_not_state: [...]       # what the note must avoid
  followup_events:
    - id: H003-E02                # E = something the rep did afterwards
      originating_record_id: H003-N03
      status_level: null
```

**N vs E:** a note (`N`) records what someone said or asked. A follow-up event (`E`) records what
the rep did about it. The app needs both to tell whether a request is still open.

**Hidden vs. visible:** the model only sees what `generator_view()` passes: dates, speaker,
channel, length, `design`, `must_not_state` and the allowed facts. A test fails if any hidden field
ever reaches it.

**Shared settings at the top of a plan:**
- `facts_allowed`: the **only** product facts the model may use (F1–F4), each with source IDs.
- `global_hidden_terms`: words that must never appear in any note.
- `length_words`: word ranges for each length.
- `period`: the simulated time window (Jan–Jun 2026).

## 5. What the generator is told (summary of v6)

- Write retrospective rep documentation in the rep's own voice: not a transcript, no dialogue.
- Name the real speaker; never put staff words in the physician's mouth.
- Stay within the plan: no new requests, outcomes, dates or numbers; facts only from `facts_allowed`.
- `facts_allowed` is a **limit, not a checklist**: most notes contain no product facts.
- **Write what happened, not what it means.** Never:
  - clarify who said it ("To be clear, the nurse asked…")
  - classify the note ("This applies to the whole practice")
  - point out conflicts ("This differs from March…")
  - describe a company process ("forwarding per process")
  - add next steps the plan doesn't contain
  - describe the rep's own compliance ("Kept to the indication")
  - restate what didn't happen ("No questions from him")
  - pad to reach a word count
- Vary how notes end; don't close most notes with "No requests".
- Record the substance of the visit, not the hospitality: never mention lunches, meals, food,
  coffee, catering or in-service/lunch-and-learn events (reps log meals in CRM expense fields; A7,
  added in v5).

These rules exist because earlier versions did each of these things, and each one would give away
the answer the app is supposed to work out.

## 6. The checks

### Automatic (`checks.py`), on every attempt

| Check | Severity | Catches |
|---|---|---|
| Structure | error | missing, extra or empty records; bad JSON |
| Leakage | error | hidden terms, assumption IDs (A1…), or the date of a *later* record |
| Privacy | error | patient ages, "Mrs. X"-style names |
| Invented detail | warning | numbers not in the plan; dates not matching an earlier record in the history |
| Length | warning | outside the planned word range |
| Speaker | warning | staff words attributed to the physician |
| Meal / in-service | error | lunches, meals, food, catering, in-service or lunch-and-learn wording (`MEAL`, A7) |
| Infusion / administration | error | infusion, IV line/bag/drip, injection, chair time (`INFUSION`; Kisqali is oral; mentor, Nov 20) |
| Company role or program | warning | a company educator, reimbursement manager, co-pay or bridge program, foundation that the note's design doesn't name (`COMPANY_ROLE`; A12 is hypothetical) |

Errors cause an automatic retry (up to 2 attempts per round). Warnings go to human review. A cut-off answer
(the model hit its output limit) is reported as "output truncated" and retried, instead of a confusing
"invalid JSON" error (Nov 17). If a history keeps getting truncated, it is too long for one call: split it
or raise the generator's `max_tokens`.

### Plan validation (`plan.py`), before any model call

- Notes are in date order and inside the simulated period.
- A follow-up can't happen, or become visible, before its note.
- IDs are unique, and `use_cases` tags are valid.
- The script prints a warning if a plan doesn't cover all five use cases.
- A design that mentions meals or infusion/administration is rejected (the generator copies designs).
- `plan_warnings()` prints a warning when under half of a history's (or the plan's) notes have the physician as speaker (mentor, Nov 20: keep physician interactions prominent).

### AI reviewer

A separate Claude call that sees the plan view and the output (never the generator prompt). Issue
types: `plan_mismatch`, `speaker`, `forbidden`, `unsupported_fact`, `leakage`, `privacy`,
`realism`. If it reports errors, the generator gets **one revision round** with the reviewer's
feedback. This is safe because the reviewer only ever saw what the generator saw.

### Statuses you'll see

| Status | Meaning |
|---|---|
| `passed` | No errors, no warnings, reviewer says pass. Still needs a human look. |
| `needs_human_review` | Usable, but has warnings or reviewer concerns. Normal. |
| `failed_checks` | Still had errors after retries; not exported. Rerun that history. |
| `model_error` | The Claude call failed (login, timeout). Never treated as a pass. |
| `skipped_budget` | The run hit the token cap. |

## 7. Coverage requirements

From the skill. Check these before generating more data.

**Structural cases (at least one each):** routine / no action, ambiguous speaker or issue, mixed
issues in one note, potential safety information, general side-effect question (not an event),
stale or conflicting status, site-level note, missing follow-up history.

**Five use-case themes** (team feedback, Nov 15). Each must appear in more than one history, in easy
and hard forms:

| Key | Theme | Current histories |
|---|---|---|
| `safety` | Adverse events and safety | H003, H006, H008, H010* |
| `access` | Reimbursement and access barriers | H004, H005, H008, H010* |
| `competitor` | Competitors | H009, H010* |
| `unclear` | Unclear / needs more details | H004, H005, H006, H010* |
| `efficacy` | Efficacy and treatment options | H003, H006, H007, H009 |

\* H010 is proposed, not yet approved. Known gap: a hard efficacy case currently exists only in H003.

**Competitor rules:** a competitor is only mentioned by the HCP or staff, and only using dated
facts (F4, from S007/S008). No comparative claims, market share or pricing.

## 8. How to run it

One-time setup: activate `.venv`; the `claude` CLI must be installed and logged in (see
`README.md`).

```bash
python scripts/generate_notes.py --backend mock                     # free plumbing test (H002–H004 only)
python scripts/generate_notes.py --dry-run --history H003           # show exactly what the model sees
python scripts/generate_notes.py --backend claude-code --history H003   # one history
python scripts/generate_notes.py --backend claude-code --workers 3       # several histories at once
python scripts/generate_notes.py --backend claude-code              # all of pilot_v1
python scripts/generate_notes.py --backend claude-code \
    --plan data/scenarios/pilot_v2.yaml --history H010               # one history from another plan
```

- **Backends:** `claude-code` uses your Claude subscription. `api` needs API credits and asks for
  approval (check the `runs/` cost logs first). `mock` is free.
- **Cost:** about 7k input tokens per call; 2–4 calls per history.
- **Budget cap:** `PFNA_MAX_RUN_TOKENS` in `.env` (default 150,000).
- **Parallel (`--workers N`, Nov 17):** histories are independent, so N of them run at once (results keep plan
  order; same output as one at a time, tested). The budget cap is checked before each call, so with N workers
  a run can overshoot it by up to N calls.
- **Model:** set `PFNA_CC_MODEL` (for example `sonnet` or `opus`); blank uses Claude Code's default.

## 9. The review workflow

1. **Generate** one or a few histories.
2. **Read** `runs/generation/<run_id>/SUMMARY.md`: notes, flags, and reviewer verdicts.
3. **Independent review:** ask Claude to run the `data-reviewer` subagent on the run. It returns
   accept / edit / reject for every record, with replacement text.
4. **Human review:** for every row in `data/pilot/generated/<run_id>/review_log.csv`, fill in
   `human_decision` (accept / edit / reject), `human_notes`, `reviewed_by` and `reviewed_at`.
   **Never edit note text without a `human_notes` entry saying why.**
5. If a whole history is weak, fix the plan or the prompt and regenerate, rather than hand-editing a lot.
6. Add the approved history to `docs/synthetic_data/PILOT_NOTES.md` and to
   `data/pilot/generated/APPROVED.md`, then commit the run folders. Move superseded iterations into
   the `archive/` folders.

Approved runs so far: H002 `20261115-162605`, H003 `20261115-162747`, H004 `20261115-165631`,
H005–H009 `20261115-170751` (generator v2/v3, reviewer v2; six notes reworded by hand on Nov 16
for A7). Earlier iterations are in `runs/generation/archive/` and `data/pilot/generated/archive/`.

## 10. How to change things

| You want to… | Do this |
|---|---|
| Change how notes *sound* | Copy the generator prompt to a new version (`generate_history_v6.md`), edit it, and point `GEN_PROMPT` in `pipeline.py` at it. Never edit a version that runs have already used. |
| Change *what happens* in a history | Edit its `design` / `must_not_state` in the scenario YAML, then regenerate that history. |
| Add a history | Add it to a scenario file with all hidden fields (`use_cases`, `evaluation_focus`, `hidden_terms`, `why_rep_knows`). Get it reviewed before generating. |
| Use a new clinical fact | Add a dated source with the `source-register` skill, then add the fact to `facts_allowed` with its source IDs. |
| Change the rules everyone follows | Edit the skill. If it's a project decision, also use the `update-spec` skill. |
| Add a new automatic check | Add it to `checks.py` with a test in `tests/test_generation.py`. |

After any change: `pytest -q` (all tests must pass) and `ruff check .`.

## 11. Safety rails that must never break

These are enforced by tests (`tests/test_invariants.py`, `tests/test_generation.py`):

- **Hidden intent never reaches the generator or the app's CSVs.** That covers `evaluation_focus`,
  `hidden_terms`, `use_cases`, `why_rep_knows` and `SUMMARY.md`.
- **No future leakage:** a follow-up can't be visible before its note, and a note can't mention a
  later record's date.
- **Nothing under `eval/` is read by the runtime.**
- **A failure is never a pass:** model errors and failed checks are labeled, never silently exported.
- **Every run is logged:** prompt versions (by hash), model ID, settings, raw output, tokens,
  timestamp.

## 12. Glossary

| Term | Meaning |
|---|---|
| HCP | Healthcare professional (here, the oncologist) |
| History | One doctor's office over the simulated period: several notes plus follow-ups |
| Note (N) | What the rep wrote after an interaction |
| Follow-up event (E) | What the rep did afterwards (e.g. submitted a medical information request) |
| `available_at` | When a record appears in the CRM; the app may only use records available at decision time |
| MI | Medical information request: the route for questions a rep can't answer |
| PI | Prescribing information (the label) |
| A1–A10 | Prototype assumptions in `docs/ASSUMPTIONS.md`, not company policy |
| F1–F4 | The only product facts the generator may use |
| S001–S018 | Sources in the research register |
| Subagent | A separate Claude helper with its own instructions (e.g. `data-reviewer`) |
| Skill | A rulebook Claude loads before a certain kind of task |
| Hook | A script Claude Code runs automatically (e.g. invariant tests at the end of a turn) |

---

## 13. Brand data (SPEC v1.11, built 2026-11-23)

Brand data is a **separate dataset built on top of the notes**. It never changes a note, and notes are
never regenerated for it. It is linked to the notes only by `hcp_id` and `site_id`.

```
0. Research (when the rules need updating)   researcher subagent -> research/brand_data/BRAND_DATA_RESEARCH.md
                                              + rows in research/source_register.csv -> config/brand_rules.yaml
1. Anchors (per HCP, reads the notes)        model or free rules -> checked anchors (quotes verbatim)
2. Build (no model)                          rules + anchors + seed -> brand_metrics.csv, alignment check
```

**Running it.** `scripts/generate_notes.py` runs steps 1–2 automatically after every note run
(`--no-brand` to skip): notes first, then `data/pilot/brand/brand-<run_id>/` from that run's notes, with
the same backend (mock → free rules; claude-code → subscription; api → budget-controlled stage
`brand_anchors`). For notes that already exist: `python scripts/generate_brand.py --set <name>
--backend claude-code [--notes <dir> ...]`. The current set, `brand_v3` (2026-12-02; brand_v2 archived), covers every HCP in
`approved_v2`, `smoke-1` and `gen-v5-1`. Its anchors are brand_v2's (Claude Opus 5.5 via the subscription,
free) with 8 quotes updated by hand after the review edits; rebuild it with `--set brand_v3 --stage build`
(a full run would re-extract anchors). The build fails if any saved anchor no longer quotes the notes.

**Step 0, research.** The `researcher` subagent answers: what brand data a rep sees, definitions,
frequency, lag, specialty-pharmacy limits, account orders, claims/hub limits. Findings are dated and
registered (S024–S033). They change only `config/brand_rules.yaml`, where every rule names its source or
assumption (A9, A13). Research is not repeated on every run; rerun it when a rule is questioned (e.g. after
the mentor answers). Summary and rejected ideas: `research/brand_data/BRAND_DATA_RESEARCH.md`.

**Step 1, anchors** (`src/pfna_gen/brand_anchors.py`, prompt `prompts/generation/brand_anchors_v1.md`).
For each HCP, a model reads only that HCP's notes and follow-ups and lists statements about prescribing:
`has_patients_on_therapy`, `patient_on_therapy_event`, `patient_about_to_start`, `coverage_obtained`,
`mainly_uses_other_therapy`, `uses_both_options`, `not_yet_convinced`, each `stated` or `uncertain`
(hedged, secondhand or contradicted). Code rejects any anchor whose quote is not word for word in the
named record, whose record belongs to another HCP, or whose fact is not on the list. Saved per HCP in
`data/pilot/brand/<set>/anchors/`; raw model output in `runs/brand/<set>/`.

**Step 2, build** (`src/pfna_gen/brand.py`). For each prescriber, a seeded script picks a pattern
(occasional, steady, new writer, rising, declining, noisy, or not reported) that its **stated** anchors
allow, simulates patients on therapy, and writes the measures below. Uncertain anchors never constrain
anything, so deliberate ambiguities in the notes (e.g. conflicting coverage reports) stay unresolved.

| Anchor (stated) | Rule |
|---|---|
| has patients on therapy / a patient on therapy had an event | prescriber is reported, total prescriptions ≥ 1 that month (hard) |
| mainly uses another therapy | pattern occasional or new writer (hard) |
| not yet convinced | pattern occasional, new writer or rising (hard) |
| patient about to start / coverage came through | a new-to-brand patient soon after, if possible (soft: aggregate data never confirms one patient) |

An independent check re-reads the final rows; the build writes nothing if any hard rule is broken.

| Family | Measure | Entity | Unit | Meaning |
|---|---|---|---|---|
| B | `nbrx` | prescriber | patients | new-to-brand patients |
| B | `nrx` | prescriber | prescriptions | new scripts incl. renewals (not patient starts) |
| B | `trx` | prescriber | prescriptions | new prescriptions + refills |
| A | `account_cartons` | practice | cartons, by NDC | shipped to a practice's own pharmacy (in-office dispensing only); never split between prescribers |

Each month is available 14 days after month end (A13). A prescriber that is `not_reported` has no rows:
unknown, never zero. No dollars, market share, deciles, competitor volumes, claims or patient-level data.
Which pattern each HCP got, and why, is in `runs/brand/<set>/patterns.json` (hidden; never runtime input).

**Not built yet:** the recommendation agent does not read brand data. Next: a retrieval loader with the
`available_at` filter, a pre-call prompt v12 with an optional "Brand context" section, trends computed in
code (never by the model), and paired evaluation cases with and without brand context, including cases
where it should not change the answer (SPEC §11.8). Publications (family D) are a separate future dataset.
