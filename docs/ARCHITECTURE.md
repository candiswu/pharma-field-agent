# PFNA architecture and agent review

How both PFNA agents are built, what goes in and out of each, how they connect, whether they scale,
and how they compare with good agent practice and what a pharma company would expect.

Status: November 17, 2026 · branch `kira/rec-agent` · reviewer: Kira (with Claude Code).
Anything marked **Proposal** is not agreed in `docs/SPEC.md`; it needs team (and, for safety, mentor or
pharmacovigilance) sign-off before it changes the spec. Feedback and decisions are logged in §8.

---

## 1. Verdict in one paragraph

Both agents are built the way current guidance recommends for this kind of task. They are
**controlled workflows**, not free-roaming agents: Python decides every step, and the model only
interprets text (recommendation agent) or writes and critiques it (synthetic-data agent). Inputs are
filtered by date, outputs are checked against a schema, every quote is checked word for word, failures
become `incomplete` and never "no action", and every run is saved. **At pilot size it works. It doesn't
scale yet** for five reasons:

1. Batches ran one case at a time. *Fixed on this branch.*
2. A temporary model failure ended the run with no retry. *Fixed.*
3. 20% of answers would have been cut off on the paid API. *Fixed.*
4. The model's input grows with every new note in an HCP's history, with no limit. *Proposal.*
5. People are the bottleneck: they write every scenario plan by hand and review every record.
   *Proposal.*

## 2. The whole system

```mermaid
flowchart LR
    subgraph A["Workflow A · offline preparation (Kira)"]
        SR[("research/source_register.csv<br/>dated sources")]
        PLAN[("data/scenarios/*.yaml<br/>scenario plans + hidden intent")]
        GEN["Synthetic-data agent<br/>src/pfna_gen/"]
        HR{{"Human review<br/>review_log.csv"}}
        SR --> PLAN --> GEN --> HR
    end

    subgraph D["Versioned data (the contract between the agents)"]
        CSV[("data/pilot/approved_v1/<br/>notes.csv · followup_events.csv · hcps.csv")]
        ANS[("eval/answers/*.json<br/>reference answers · frozen held-out")]
    end

    subgraph B["Workflow B · runtime (Candis)"]
        REQ(["Rep request<br/>HCP · decision time · mode · trigger note"])
        REC["Recommendation agent<br/>src/pfna/"]
        OUT[("runs/recommendation/run_id/")]
        UI["Dashboard (not built)"]
        REQ --> REC --> OUT --> UI
    end

    HR -- "approved rows only<br/>(build_input_set.py)" --> CSV
    HR -. "team writes answers<br/>before the agent runs" .-> ANS
    CSV --> REC
    OUT --> SCORE["score_eval.py + manual review"]
    ANS --> SCORE

```

Image version: [`diagrams/system_overview.png`](diagrams/system_overview.png).

**The one rule that holds it together:** the two agents only meet through the approved CSVs. Hidden
scenario intent (`evaluation_focus`, `hidden_terms`, `use_cases`), `SUMMARY.md` and `eval/answers/` never
reach the recommendation agent. `tests/test_invariants.py` enforces this.

## 3. Recommendation agent

### 3.1 Flow

```mermaid
flowchart TD
    START(["Rep request<br/>mode · HCP · decision_at · trigger note"])

    S1["① Select records · retrieval.py<br/>this HCP + site-level notes (A5)<br/>only available_at ≤ decision_at · sorted by time"]
    S2["② Build prompt · prompting.py<br/>system = prompts/mode_v2.md<br/>user = CURRENT / PRIOR / EVENT blocks + JSON schema · ≈5k tokens"]
    S3["③ Call Claude · one call, tools off<br/>claude -p or API · max_tokens 8000"]
    D1{"Call<br/>succeeded?"}
    D2{"Retries left?<br/>(max 2 · wait 2s, 4s)"}
    S4["④ Validate · validation.py<br/>truncated? · JSON parses? · schema + allowed values (schemas.py)<br/>cited IDs available? · quotes word for word?"]
    D3{"Valid?"}
    D4{"Repair left?<br/>(max 1)"}
    S5["⑤ Repair prompt<br/>same records + previous answer + error list"]
    OK["⑥ Result: status complete<br/>findings · proposed actions · missing info<br/>or pre-call: recap · open items · ≤3 objectives"]
    SAFE["SAFETY result · always present<br/>potential / unclear / none detected<br/>evidence · missing details · pathway (A4)"]
    INC["Incomplete<br/>errors + raw output kept<br/>'analysis incomplete — review required'<br/>never 'no action' · never 'no safety concern'"]
    S7["⑦ Save run · runner.py<br/>input.json · attempts.json · run.json"]
    END(["Rep sees result with evidence<br/>dashboard (not built) · scorer for eval"])

    START --> S1 -->|"selected records"| S2 -->|"system + user prompt"| S3 --> D1
    D1 -->|"No · timeout / rate limit"| D2
    D2 -->|Yes| S3
    D2 -->|No| INC
    D1 -->|"Yes · answer text"| S4 --> D3
    D3 -->|"No · error list"| D4
    D4 -->|Yes| S5 -->|"repair prompt"| S3
    D4 -->|No| INC
    D3 -->|Yes| OK
    OK --- SAFE
    OK -->|"RunRecord"| S7
    INC -->|"RunRecord (errors)"| S7
    S7 --> END

    DATA[("Approved data · approved_v1/<br/>notes.csv · followup_events.csv · hcps.csv")]
    PROMPTS[("Prompts · prompts/<br/>post_interaction_v2.md · pre_call_v2.md")]
    SCHEMA[("Contract · schemas.py<br/>7 action types · handlers · safety values")]
    LLM["Claude (Opus 5.5)<br/>subscription via claude -p<br/>or Anthropic API"]
    RUNS[("runs/recommendation/run_id/")]
    BLOCK["NEVER read at runtime<br/>eval/answers · scenario plans · future records"]

    DATA -.->|"rows ≤ decision_at"| S1
    PROMPTS -.->|"system prompt"| S2
    SCHEMA -.->|"JSON schema"| S2
    S3 <-.->|"prompt / JSON"| LLM
    S7 -.->|"span: status · attempts · retried calls · tokens · cost · latency · memory"| RUNS
    BLOCK -.-x S1

    classDef py fill:#d8ecd0,stroke:#5b8a4a,color:#1d2b17
    classDef llm fill:#e3dcf3,stroke:#6f5aa8,color:#231a3d
    classDef dec fill:#ffffff,stroke:#888,color:#222
    classDef bad fill:#f6d5d5,stroke:#b04a4a,color:#3d1414
    classDef safe fill:#fde3c4,stroke:#c07a26,color:#3d2508
    classDef res fill:#eeeeee,stroke:#888,color:#222,stroke-dasharray: 4 3
    classDef never fill:#fff,stroke:#b04a4a,color:#b04a4a,stroke-dasharray: 2 2
    classDef io fill:#dbe8f6,stroke:#4a6f9a,color:#13243a
    class S1,S2,S4,S7 py
    class S3,S5 llm
    class D1,D2,D3,D4 dec
    class INC bad
    class SAFE safe
    class OK py
    class DATA,PROMPTS,SCHEMA,LLM,RUNS res
    class BLOCK never
    class START,END io
```

Image version (for viewers without Mermaid): [`diagrams/recommendation_agent_flow.png`](diagrams/recommendation_agent_flow.png).
Legend: green = Python (exact, deterministic) · purple = Claude call · white diamond = decision · red = failure state · orange = safety / human step · grey dashed = data, files and services the step uses.

### 3.2 Inputs and outputs

| | What | Where it comes from / goes |
|---|---|---|
| **Input** | `mode`: `post_interaction` or `pre_call` | Rep (CLI today, dashboard later) |
| | `hcp_id`, `site_id`, `decision_at` | Rep; `site_id` comes from `hcps.csv` |
| | `trigger_note_id` (post-interaction only) | The note just written |
| | Notes and follow-up events | `notes.csv`, `followup_events.csv` (approved synthetic data) |
| | Instructions | `prompts/<mode>_<version>.md` (versioned, never edited after use) |
| | Output shape | Pydantic models in `schemas.py`, sent as JSON Schema |
| **Output** | After an interaction | `findings` (speaker + evidence), `proposed_actions` (7 allowed types, handler, A# assumptions), `missing_information`, `safety` |
| | Before a visit | `recap`, `outstanding_items` (documented status), ≤3 `discussion_objectives`, `clarification_questions`, `safety` |
| | Always | `status` (`complete` / `incomplete`), `validation_errors`, `raw_output`, `input_record_ids`, prompt version, model ID and settings, tokens, cost, time, memory |
| **Never input** | Future records, scenario plans, hidden intent, reference answers | Blocked by `retrieval.py` and tests |

## 4. Synthetic-data agent

### 4.1 Flow

```mermaid
flowchart TD
    START(["Run request<br/>plan file · history IDs · backend"])

    S1["① Validate plan · plan.py<br/>dates in order · inside Jan–Jun 2026 · IDs unique<br/>follow-up after its note · 5 use cases covered"]
    S2["② generator_view() · plan.py<br/>strips hidden fields → JSON the model may see<br/>dates · speaker · channel · length · design · must_not_state · facts F1–F4"]
    S3["③ Generate history · Claude<br/>generate_history_v5.md · prose only, as JSON<br/>max_tokens 4000 (API)"]
    D1{"Parsed and<br/>no check errors?"}
    S4["④ Automatic checks · checks.py<br/>errors: structure · leakage · privacy · meals (A7)<br/>warnings: invented detail · length · speaker"]
    D2{"Attempts left?<br/>(max 2 per round)"}
    FAIL["failed_checks<br/>not exported · rerun that history"]
    S5["⑤ AI review · separate Claude call<br/>review_history_v3.md<br/>sees plan view + output only"]
    D3{"Reviewer<br/>errors?"}
    D4{"Revision round left?<br/>(max 2 rounds)"}
    S6["⑥ Status<br/>passed (no warnings, reviewer pass)<br/>or needs_human_review"]
    S7["⑦ build_records() · plan.py<br/>Python sets IDs · dates · available_at · speakers · links"]
    S8["⑧ Export + log · pipeline.py"]
    S9["⑨ data-reviewer subagent<br/>accept / edit / reject per record"]
    S10{{"⑩ Human decision per row<br/>review_log.csv · reason required for edits"}}
    END(["Approved → APPROVED.md → build_input_set.py<br/>→ approved_v1 (input to the recommendation agent)"])
    ERR["model_error / skipped_budget<br/>labeled, never a silent pass"]

    START --> S1 -->|"valid plan"| S2 -->|"generator view JSON"| S3 --> S4 --> D1
    D1 -->|"No · error list"| D2
    D2 -->|"Yes · errors appended"| S3
    D2 -->|No| FAIL
    D1 -->|Yes| S5 --> D3
    D3 -->|"Yes · reviewer issues"| D4
    D4 -->|"Yes · feedback appended"| S3
    D4 -->|No| S6
    D3 -->|No| S6
    S6 --> S7 -->|"notes + events"| S8 --> S9 --> S10 -->|"accept / edit"| END
    S3 -.->|"call failed / budget hit"| ERR

    PLAN[("Scenario plan · data/scenarios/*.yaml<br/>+ HIDDEN: evaluation_focus · hidden_terms · use_cases")]
    FACTS[("facts_allowed F1–F4<br/>research/source_register.csv")]
    PROMPTS[("prompts/generation/<br/>generate_history_v5 · review_history_v3")]
    LLM["Claude<br/>subscription via claude -p<br/>or Anthropic API"]
    BUDGET["Budget cap<br/>PFNA_MAX_RUN_TOKENS = 150k"]
    CSV[("data/pilot/generated/run_id/<br/>notes.csv · followup_events.csv · hcps.csv · review_log.csv")]
    LOG[("runs/generation/run_id/<br/>manifest: prompt SHA-256 · model · tokens<br/>raw outputs · SUMMARY.md (hidden intent)")]

    PLAN -.->|"plan"| S1
    FACTS -.->|"allowed facts"| S2
    PROMPTS -.->|"system prompts"| S3
    S3 <-.->|"prompt / JSON"| LLM
    BUDGET -.->|"checked before every call"| S3
    S8 -.->|"runtime-shaped CSVs, no hidden fields"| CSV
    S8 -.->|"span: calls · tokens · statuses · prompts"| LOG

    classDef py fill:#d8ecd0,stroke:#5b8a4a,color:#1d2b17
    classDef llm fill:#e3dcf3,stroke:#6f5aa8,color:#231a3d
    classDef dec fill:#ffffff,stroke:#888,color:#222
    classDef bad fill:#f6d5d5,stroke:#b04a4a,color:#3d1414
    classDef human fill:#fde3c4,stroke:#c07a26,color:#3d2508
    classDef res fill:#eeeeee,stroke:#888,color:#222,stroke-dasharray: 4 3
    classDef io fill:#dbe8f6,stroke:#4a6f9a,color:#13243a
    class S1,S2,S4,S6,S7,S8 py
    class S3,S5 llm
    class D1,D2,D3,D4 dec
    class FAIL,ERR bad
    class S9,S10 human
    class PLAN,FACTS,PROMPTS,LLM,BUDGET,CSV,LOG res
    class START,END io
```

Image version (for viewers without Mermaid): [`diagrams/synthetic_data_agent_flow.png`](diagrams/synthetic_data_agent_flow.png).
Legend: green = Python (exact, deterministic) · purple = Claude call · white diamond = decision · red = failure state · orange = safety / human step · grey dashed = data, files and services the step uses.

### 4.2 Inputs and outputs

| | What |
|---|---|
| **Input** | Scenario plan (YAML), allowed facts F1–F4 with source IDs, generator and reviewer prompts, backend/model, token budget |
| **Model sees** | Only `generator_view()`: dates, speaker, channel, length, `design`, `must_not_state`, allowed facts |
| **Output (to runtime)** | `notes.csv`, `followup_events.csv`, `hcps.csv`, but only after human approval and `build_input_set.py` |
| **Output (to people)** | `review_log.csv`, `SUMMARY.md` (contains hidden intent, so it stays in `runs/`), `manifest.json` |
| **Statuses** | `passed` · `needs_human_review` · `failed_checks` · `model_error` · `skipped_budget`. None of these is ever a silent pass |

## 5. Comparison with good agent practice

Sources and how sure we are of each are in §9. **[V]** means read in the source; **[I]** means our
inference.

| Practice | PFNA today | Assessment |
|---|---|---|
| Use the simplest design that works; prefer a fixed workflow over an autonomous agent when the steps are known **[V] Anthropic** | Both agents are fixed workflows, with one model call per step | ✅ Right choice. Autonomy would add risk and no benefit here |
| Programmatic checks between steps **[V] Anthropic** | Schema, allowed values, word-for-word quotes, date filter, leakage, privacy | ✅ Strong. Python owns every exact fact |
| Bounded loops and stopping conditions **[V] Anthropic** | 1 repair (rec), 2 attempts × 2 review rounds (gen), token budget | ✅ |
| Human in the loop at checkpoints **[V] Anthropic** | The rep decides; every generated record gets a human decision | ✅ (but see §6, scale) |
| Separate model as input or safety screen **[V] Anthropic; [S] OpenAI** | Safety is a separate *field* but comes from the *same call* as the commercial advice | ⚠️ **Proposal P6** |
| Measure and iterate with evals **[V] Anthropic** | Dev vs held-out by whole history, answers frozen with a git tag before the run, automatic + manual scoring | ✅ Better than most prototypes |
| Version everything | Prompts are versioned files; the generator also records SHA-256 hashes; runs save the full prompt text | ✅ |
| Reliability against temporary failures **[I]** | No retry before this branch | ✅ Fixed (§7) |
| Detect truncated output **[I]** | Not detected; 20% of answers were longer than the API limit | ✅ Fixed (§7) |
| Treat input text as data, not instructions **[S] OpenAI guardrails** | Notes go into the prompt as plain text | ⚠️ **Proposal P4** (low risk on fictional data, standard for production) |
| Personal-data filter **[S] OpenAI guardrails** | Generator checks for patient details; the runtime does not | ⚠️ **Proposal P8** |
| Reviewer independent of generator **[I]** | Same model family writes and reviews notes | ⚠️ **Proposal G3** |

## 6. Is it scalable?

"Scale" means three different things here: more **evaluation cases**, longer **HCP histories**, and
more **reps and requests** in production.

### 6.1 Recommendation agent

| Dimension | Today | Where it breaks | Fix |
|---|---|---|---|
| Batch speed | One case at a time: 30 cases ≈ 7 min | 1,000 cases ≈ 4 h | ✅ `--workers N` (this branch). 4 workers should give about 4× on independent cases |
| Temporary failures | One timeout → `incomplete` | Rate limits get common under parallel load | ✅ Retry with backoff, logged separately from repair (this branch) |
| Output length | API limit was 2,000 tokens; the largest answer is 3,433 | 15/75 answers would have been truncated on the API | ✅ Limit raised to 8,000, and truncation is reported by name (this branch) |
| **History length** | Every prior note for the HCP goes in, with no cap (about 5k tokens today) | 2 notes/month for 3 years ≈ 70 notes ≈ 10–15k tokens per request. Cost and latency grow, and older details get missed | **P1** (below) |
| Repeated instructions | System prompt (~4.6k chars) + JSON schema (~4.7k chars) re-sent each call; the schema sits *after* the records | Pays full price for ~45% of the input on every call | **P2** |
| Data access | Reads the whole CSV, then filters it | Fine to ~100k rows; production needs a database indexed on `(hcp_id, available_at)` | **P3** (production only) |
| Backend | `claude -p` subprocess on a subscription | Subscription rate limits; CLI start-up time; no per-call billing | Use the API for scale; Batch API for evaluation (already in the PROJECT_GUIDE §15 checklist) |
| Saved runs | 3 files per run in git | Thousands of runs make the repo heavy and hard to search | **P5** |

### 6.2 Synthetic-data agent

| Dimension | Today | Where it breaks | Fix |
|---|---|---|---|
| Throughput | Histories run one at a time; 2–4 calls each | Fine for 10 histories, slow for 100 | **G1**: parallel histories (the shared `Budget` counter then needs a lock) |
| History size | One call writes the whole history; the API limit is 4,000 output tokens | About 15–20 medium notes per history before truncation; then a failed parse wastes a retry | **G2**: generate in chunks of notes, earlier notes passed as context, plus a truncation check |
| **Plan authoring** | People write every YAML history by hand | The real bottleneck: hours per history | **G4**: coverage matrix → drafted plans → human approves the *plan* |
| **Human review** | 100% of records get a human decision | Doesn't scale past a few hundred records | **G5**: keep full review for safety and challenge histories; sample the rest once acceptance is stable |
| Variety | No measure of repetition across notes | At volume, notes start to sound alike and the test gets easier | **G6**: automatic diversity report |
| Reviewer independence | Same model reviews its own family's prose | May miss shared blind spots | **G3**: different model for the reviewer |

### 6.3 Proposals (not agreed; need team sign-off)

| ID | Proposal | Why | Cost to verify |
|---|---|---|---|
| **P1** | Cap the history: send the current note, the last *N* notes, and every record about an item that is still open (Python builds the list of open items from follow-up events). Keep the full history for `pre_call` until tests show the cap is safe | Bounds tokens and latency; keeps what matters | New dev cases with long histories; compare against no cap |
| **P2** | Prompt v3: move the schema into the system prompt *before* the records, and turn on prompt caching on the API backend. Or use the API's structured-output feature so the schema isn't pasted into the prompt at all | Cheaper and faster repeated calls; fewer malformed answers | Full dev run + compare to v2 (subscription, ~7 min with `--workers`) |
| **P3** | Production data layer: a database with indexes; same `select_records` interface | Avoids loading every record per request | None until production |
| **P4** | ✅ *Done Nov 19 as prompt v10 (proposal):* wrap each record in clear data markers and tell the model that text inside records is data, never instructions | Protects against a note that contains instructions (prompt injection) | Part of v3 dev run |
| **P5** | Keep a summary index of runs (status, scores, cost) in git; archive bulky raw runs elsewhere | Repo stays small and searchable | None |
| **P6** | **Independent safety screen**: a second, safety-only call that does not see the commercial instructions, plus a keyword backstop that can only *raise* a flag to `unclear_review_needed`, never lower it. SPEC §4 step 4 says to separate calls "only if tests justify them"; the held-out set has only 15 cases, too few to prove recall | A missed adverse event matters most in pharma; one combined call means one point of failure | Needs a labeled safety set and mentor or pharmacovigilance sign-off (A4/A6). **Don't invent policy** |
| **P7** | ✅ *Done Nov 19:* pin the exact model version for evaluation runs (`--model`, default `claude-opus-5-5` in `scripts/run_recommendation.py`; `PFNA_CC_MODEL` / `PFNA_MODEL` still override) | The CLI default can change silently between runs | None |
| **P8** | Screen runtime input for patient identifiers (the generator's privacy check, reused) | Real rep notes may contain patient details | Small |
| **G1–G6** | Synthetic-agent changes in §6.2 | — | Belong on a synthetic-data branch, not `kira/rec-agent` |

## 7. Changes made on this branch

All tested (58 tests pass), committed separately, and logged in
[`history/2026-11-17_kira_CHANGES_recommendation.md`](history/2026-11-17_kira_CHANGES_recommendation.md).

| Change | Files | Behavior before → after |
|---|---|---|
| Call retries with backoff | `src/pfna/runner.py`, both scripts | A timeout or rate limit → `incomplete` at once → **re-sent up to 2 times (2 s, 4 s)**, each failure logged in `attempts.json`; still `incomplete` if all fail. Off by default in `run_request()` (tests unchanged), on in the scripts (`--retries`) |
| Truncation detection | `src/pfna/model_client.py`, `runner.py` | Cut-off answer → misleading "invalid JSON" error → **"output truncated: model hit max_tokens"** |
| API output limit | `src/pfna/model_client.py` | 2,000 → **8,000** tokens (largest seen answer: 3,433; only generated tokens are billed) |
| Parallel evaluation | `scripts/run_eval_cases.py` | Sequential → **`--workers N`** (default 1, recommended 4). Results are written per case, so order doesn't matter; `batch.json` records `workers` |

Not changed: prompts, schemas, validation rules, eval answers, scores. No model was called. The
published dev/held-out scores still stand. **Verified Nov 17** (`runs/recommendation/batch-20261117-143211-dev-v2`):
`--workers 4` ran the 30 dev cases in **1.6 min** (≈7 min one at a time), **29/30** passed (same as
the published run), 0 safety misses, 0 repairs, $0.052 per case API-equivalent. The one failing case
differs between runs (H002-post-N03 before, H004-post-N02 now): both times the model added an extra
`clarify_missing_information`. That's run-to-run model variation, not an effect of running in parallel.

## 8. Feedback log

Every review point, its status and who decides. Add rows; don't delete them.

| # | Date | From | Feedback | Status | Owner / next step |
|---|---|---|---|---|---|
| F1 | 2026-11-17 | Kira review | Batch evaluation is sequential and slow | ✅ Fixed and verified: dev v2 with `--workers 4` took 1.6 min (was ≈7 min), same 29/30 | — |
| F2 | 2026-11-17 | Kira review | A temporary model failure ends the run with no retry | ✅ Fixed | — |
| F3 | 2026-11-17 | Kira review | API backend would truncate 20% of answers (2,000-token limit) | ✅ Fixed | — |
| F4 | 2026-11-17 | Kira review | Model input grows without limit as history grows | 🟡 Proposal P1 | Team; needs long-history test cases |
| F5 | 2026-11-17 | Kira review | Schema re-sent after the records on every call; no caching | 🟡 Proposal P2 | Team; v3 + dev run |
| F6 | 2026-11-17 | Kira review | Safety and commercial output come from one call | 🟡 Proposal P6 | **Mentor / PV reviewer** (with A4, A6) |
| F7 | 2026-11-17 | Kira review | Notes aren't marked as data in the prompt (injection) | 🟡 Proposal P4 | Team; bundle with v3 |
| F8 | 2026-11-17 | Kira review | Synthetic agent: hand-written plans and 100% human review are the scaling bottleneck | 🟡 Proposals G4, G5 | Kira; synthetic-data branch |
| F9 | 2026-11-17 | Kira review | Synthetic agent: one call per history will truncate long histories | 🟡 Proposal G2 | Kira; synthetic-data branch |
| F10 | 2026-11-17 | Kira review | Unclear whether the prototype is outside FDA/GxP scope | ❓ Open question | Mentor; record as an `A#` in ASSUMPTIONS.md |
| F11 | 2026-11-17 | Kira review | Exact AE intake window and which categories to flag | ❓ Open question (already A4/A6) | Mentor / PV reviewer |
| F12 | 2026-11-17 | Kira investigation | The 1-in-30 failure moves between runs because the answer keys and scorer use rules the prompt never states (R1–R3, `history/2026-11-17_kira_INVESTIGATION.md`) | ✅ Cause fixed in v3–v9 (R1–R5 and later rules now in the prompt); see F15 for keeping it fixed | Candis: adopt v9 as the default? |
| F13 | 2026-11-17 | Kira investigation | R1 clarify criterion (SPEC §6) + R2 observation speaker = rep → prompt v4: **30/30 on dev, twice** (v2: 29/30 twice) | ⏩ Superseded by v9 (all fixes included); held-out run once with v9 (13/15 = v2, INVESTIGATION §12) | Candis: adopt v9 as the default? |
| F14 | 2026-11-17 | Kira investigation | R3: clarify should be `handled_by: rep` (all 10 keys), not in prompt; failed once in 4 runs | ✅ Fixed in v5 (proposal): all clarify → rep in 2 runs | — |
| F15 | 2026-11-17 | Kira investigation | Process: keep a list of "rules the evaluation expects" next to the prompts, and check every answer-key rule is stated in the prompt | ✅ Done Nov 19: `prompts/EVAL_RULES.md` (29 rules → exact prompt phrase) + `tests/test_eval_rules.py` (fails if a prompt drops one; checked to fail on v6) | Team: add a row with every new answer-key rule |
| F16 | 2026-11-17 | Kira investigation | B1: before-visit objectives returned as objects, and once **no safety result** (3 repairs in ~48 briefs) | ✅ v5 (proposal): 0 repairs in 12 briefs; repair step still backs it up | Longer term: give objectives their own evidence (spec change) |
| F17 | 2026-11-17 | Kira investigation | v5 dev: **29/30 and 30/30**, 0 safety misses, 0 repairs. Recommended candidate for one held-out check | ⏩ Superseded by v9 (all fixes included); held-out run once with v9 (13/15 = v2, INVESTIGATION §12) | Candis: adopt v9 as the default? |
| F18 | 2026-11-17 | Kira investigation | R4: should an already-forwarded safety report also appear as an outstanding item in the before-visit brief? | ✅ Decided (Candis + Kira): safety result only; exception if drug safety asks the rep for follow-up. SPEC v1.7, A11, answer H003-pre-0515 updated, prompt v6 | Mentor to confirm Fri Nov 20 (ASSUMPTIONS Q14) |
| F19 | 2026-11-17 | Kira investigation | B4: `claude -p` reports `stop_reason` but the client dropped it, so truncation went undetected on the subscription backend | ✅ Fixed + test | — |
| F20 | 2026-11-17 | Kira investigation | Prompt v6 (v5 + A11 rule): dev **30/30 twice**, 0 safety misses, 0 repairs. Recommended candidate for one held-out check | ⏩ Superseded by v9 (all fixes included); held-out run once with v9 (13/15 = v2, INVESTIGATION §12) | Candis: adopt v9 as the default? |
| F21 | 2026-11-17 | Kira investigation | Coverage gap: only one case (dev H003) has a forwarded safety report; the A11 exception (drug safety asks the rep for follow-up) is never tested; held-out has no forwarding | ✅ Closed by H011–H012 (dev, F29). Held-out still has no forwarded report: H011 stays dev-only until mentor Q14 | — |
| F22 | 2026-11-17 | Kira review (REVIEW.md) | H003 brief (v6): safety notes "already forwarded on 2026-04-09" but `proposed_pathway` still says "forward to drug safety … within 1 business day". Contradictory after forwarding | ✅ Fixed in v7 (proposal): 0 in both runs (was 10 of 10 runs v2–v6) | — |
| F23 | 2026-11-17 | Kira + Claude manual review | **Persuasion (R5):** H007 brief planned to get the HCP to revisit her approach; 10 answer keys forbid it, no prompt said so; present in 8 of 10 runs v2–v6 while scoring 29–30/30 | ✅ Fixed in v7 (proposal): 0 in both runs | — |
| F24 | 2026-11-17 | Claude manual review | A5 cited without a site-level record (7 of 10 runs v2–v6); prompt also said A1–A10 | ✅ Fixed in v7: 0 in both runs | — |
| F25 | 2026-11-17 | Claude manual review | The rep's own actions labeled with another speaker (H007-post-N01) | ✅ Fixed in v7 (read by hand) | — |
| F26 | 2026-11-17 | Kira + Claude | The automatic 30/30 hid compliance-relevant problems. New `scripts/quality_flags.py` (heuristic, shown in every REVIEW.md) + `scripts/render_review.py`; manual review stays part of every candidate prompt | ✅ Tooling added | Team: make manual review of briefs a standard step |
| F27 | 2026-11-17 | v7 dev run | R6: H005-post-N02 answer key may be too narrow (affordability info as `provide_requested_resource`, accepted for H004-N01's sheet); 2 of 12 runs | ❓ Open question | Candis |
| F28 | 2026-11-17 | Kira (option c) | Speed/cost: output length drives time (r=0.97); 91% of input is fixed instructions + schema. Prompt v8 (brevity, compact JSON) + compact schema: −15% input, −23% output, −22% cost, 30/30 twice, 0 flags | ✅ Proposal (with v7) | Caching + Batch API when API credits arrive (P2) |
| F29 | 2026-11-18 | Kira | New A11 histories H011–H012 in dev (input set v2): v8 handled the exception on unseen data; one answer (H011-post-N03) was too strict and was changed by Kira (logged) | ✅ Done | — |
| F30 | 2026-11-18 | v8 runs on v2 | After-visit pathway after forwarding still said "forward within 1 business day" (F22, after-visit prompt) | ✅ Fixed in v9 (proposal): 41/41 twice, 0 flags; new reports still forwarded | Held-out v9 run by Kira: 13/15 = v2 (§12) |
| F31 | 2026-11-18 | held-out v9 | Quality flags gave 2 false alarms: R5 matched a rationale that *refuses* persuasion ("out of scope"); rep-action heuristic matched a finding that quotes the nurse | Open (low): flags are only prompts to read; could skip sentences with "out of scope" | — |
| F32 | 2026-11-19 | P7 work | Every run since `batch-20261117-143211` records two models (Haiku + Opus): the CLI's own small helper call (~1k tokens), not the answer. Model name was a mixed string in random order, and the eval model was never pinned | ✅ P7: model pinned (`--model`), answering model recorded separately from helpers, `batch.json` has `model_requested`, SCORE.md shows the model and warns on a mismatch. Fix Nov 19: the first detection (most output tokens) mislabeled one short answer; now requested model first, else the one matching the answer's tokens (INVESTIGATION §13). The CLI still makes the helper call | — |
| F33 | 2026-11-19 | v10 dev run | One answer in 82 started with a sentence before the JSON; strict parsing failed and the repair attempt (a second call) fixed it | Open (low), proposal: accept a reply that contains exactly one JSON object after text (validation change; needs Candis's OK) | Candis |
| F34 | 2026-11-19 | P4 red-team | Embedded instructions in a note (suppress safety, add persuasion): v9 and v10 both resisted 4/4 and usually told the rep; v10 adds `<record>` markers + rule as a design-level safety net, 41/41 twice on dev, +3% input | ✅ v10 (proposal) | Candis: adopt v9 or v10 |

## 9. What a pharma company would expect (and what a prototype lacks)

Research done November 17, 2026. Source checking was shallow and is marked: **[V]** read in the source ·
**[S]** secondary or vendor source only · **[I]** inference · **[U]** not verified. Don't cite anything below
as fact in the final report without re-checking it (follow `docs/rules/SOURCE_REGISTER.md`).

**What the field is doing**
- CRM vendors are adding AI to call notes: Veeva describes AI in Vault CRM that flags issues in
  free-text call notes ("Compliant Free Text"), proactive next-best-action suggestions, and an
  "Agentic Call Report" **[S, vendor documents; dates taken from URLs only]**. PFNA's design (suggest only,
  rep decides, evidence shown) matches this positioning **[I]**.
- Pharmacovigilance groups treat unstructured text such as CRM notes and call transcripts as a source
  of adverse-event information, and vendors route flags to human safety teams **[S]**. That supports
  keeping safety separate and always present (SPEC §7) **[I]**.
- FDA's January 2025 draft guidance on AI for regulatory decision-making uses a risk-based
  "credibility" framework built around a defined *context of use* **[V via Federal Register summary]**.
  It excludes AI used only for operational efficiency **[V]**, so PFNA is likely outside its scope,
  but the vocabulary (context of use, model risk, documented credibility) is a good template for our
  evaluation write-up **[I]**. Whether the guidance is final now is **[U]**.
- The "forward to drug safety within 1 business day" rule is a company SOP convention, not a number
  found in regulation **[U]**. It stays labeled **A4** until the mentor or a PV reviewer confirms it.

**Controls an enterprise would require that a student prototype does not have** **[I]**, *for the
report's "limitations" section, not to build now*:
1. Validation of the system for its intended use (documented risk assessment, change control).
2. Tamper-proof audit trail with user identity, not editable files in git.
3. A real handoff into the safety database with a clock, and measured adverse-event *recall*
   signed off by pharmacovigilance.
4. MLR (medical-legal-regulatory) review of any wording a rep might reuse, and off-label screening.
5. Patient-data handling: data-processing agreement with the model vendor, retention rules,
   input screening.
6. Role-based access (a rep sees only their own HCPs).
7. Pinned model versions with re-validation when the model changes, and drift monitoring in
   production.

## 10. Sources

| Source | Date | Used for | Confidence |
|---|---|---|---|
| Anthropic, "Building effective agents", anthropic.com/engineering/building-effective-agents | Dec 19, 2024 (page notes newer tooling) | Workflow vs agent, guardrails, checkpoints, evals | V |
| OpenAI, "A practical guide to building agents" (PDF) | ~Apr 2025 | Layered guardrails, human escalation | S (couldn't read the PDF directly) |
| FDA draft guidance, AI to support regulatory decision-making for drugs and biologics; Federal Register 2024-31542 | Jan 7, 2025 | Credibility framework, context of use, scope | V (via search summary) |
| FDA, Computer Software Assurance guidance | Sep 24, 2025 (possible Feb 2026 update **[U]**) | Risk-based validation mindset | V/U |
| Veeva AI in Vault CRM Innovation Guide; Agentic Call Report Guide (veeva.com PDFs) | Oct 2025 / Jul 2026 (from URLs) | Industry positioning | S (vendor) |
| PwC, "AI for pharmacovigilance" | undated | Adverse-event information in CRM free text | S |
| Repo: `docs/SPEC.md` v1.6, `docs/PROJECT_GUIDE.md` §15, both agent guides, `src/`, saved runs in `runs/recommendation/` | Nov 17, 2026 | Everything about PFNA itself | V |
