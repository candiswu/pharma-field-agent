# The recommendation agent: how it works, how to run it, and what it scored

This is the guide to the part of PFNA that reads a rep's field history and recommends what to do
next. It explains what the agent does, every file involved, how to run and reproduce it, and the
results so far.

> **On branch `kira/rec-agent`:** Kira's investigation and prompt v3–v7 proposals. Candis, start with
> [`FOR_CANDIS`](../history/2026-11-17_kira_handoff_FOR_CANDIS.md) (archived): it lists what needs your decision (held-out run with v7, R6).

Status: November 17, 2026 · branch `candis/recommendation-agent` (not yet merged into `main`) ·
built by Candis with Claude Code · prompt **v2** is current.

---

## 1. What it is, in one minute

PFNA has **two separate agents**:

| | Synthetic-data agent (Kira, on `main`) | Recommendation agent (this guide) |
|---|---|---|
| Job | Write realistic fictional rep notes to build and test with | Read a history and recommend what the rep should do or prepare |
| When it runs | Offline, during preparation | Each time a rep asks |
| Code | `src/pfna_gen/`, `scripts/generate_notes.py` | `src/pfna/`, `scripts/run_recommendation.py` |
| Never sees | Hidden test intent | Scenario plans, hidden intent, reference answers, future records |

The recommendation agent has **two modes**:

- **After an interaction** (`post_interaction`): a new note arrives → findings, proposed actions,
  missing information, and a separate safety result.
- **Before a visit** (`pre_call`): the rep picks an HCP and a time → recap, outstanding items with their
  documented status, up to three discussion objectives, clarification questions, and a safety result.

It is a **controlled workflow**, not a free-roaming agent: Python decides exactly which records Claude
sees, Claude interprets them in **one call**, and Python checks the answer before anyone sees it.

## 2. Quick start

One-time setup (same as the rest of the repo): activate `.venv`, `pip install -e ".[dev]"`, and log in to
the `claude` CLI once (Claude Code headless mode bills your Claude subscription, not API credits).

```bash
# Free plumbing test (canned answer, no model call)
python scripts/run_recommendation.py --backend mock --mode post_interaction --hcp H001 \
    --decision-at 2026-05-04T16:00 --trigger N01

# Real call through your Claude subscription: after-interaction mode
python scripts/run_recommendation.py --backend claude-code --mode post_interaction --hcp H003 \
    --decision-at 2026-04-09T18:10 --trigger H003-N03 --data-dir data/pilot/approved_v1

# Real call: before-visit brief
python scripts/run_recommendation.py --backend claude-code --mode pre_call --hcp H001 \
    --decision-at 2026-05-15T08:00

# Whole evaluation split, then score it
python scripts/run_eval_cases.py --split dev --backend claude-code --workers 4   # 4 cases at once
python scripts/score_eval.py runs/recommendation/<batch_id>

# Tests (53, no model calls)
pytest -q
```

Backends: `mock` (free), `claude-code` (subscription), `api` (needs API credits and `PFNA_MODEL` in
`.env`; ask before paid runs). Set `PFNA_CC_MODEL` (e.g. `sonnet`) to choose the Claude Code model; blank
uses Claude Code's default (Opus 5.5 in our runs).

## 3. What happens in one run

Mermaid diagrams of this flow, the synthetic-data agent and how they connect, plus a scalability
review, are in [`docs/ARCHITECTURE.md`](../ARCHITECTURE.md) (Kira, Nov 17).

```text
 Rep request: HCP + decision time + mode (+ triggering note)
        │
        ▼
 1. Select records      src/pfna/retrieval.py   only this HCP (+ marked site-level notes, A5)
        │                                       and only available_at <= decision time
        ▼
 2. Build prompt        src/pfna/prompting.py   records + rules (prompts/<mode>_v2.md)
        │                                       + the required JSON shape (src/pfna/schemas.py)
        ▼
 3. Call Claude         src/pfna/model_client.py / claude_code_client.py   (one call)
        │
        ▼
 4. Validate            src/pfna/validation.py  valid JSON and values? every quote word-for-word
        │                                       in the cited record? no record from the future?
        │   (a call that fails outright, e.g. timeout, is re-sent up to 2× first: --retries)
        ├── fails → 5. One repair try: send back the problems, ask again
        │              still fails → status "incomplete" (never "no action")
        ▼
 6. Save                src/pfna/runner.py      runs/recommendation/<run_id>/
                                                input.json · attempts.json · run.json
```

Every run is saved, including failures, with the records it was given, the exact prompts, every raw
answer, validation errors, prompt version, model, tokens, cost, time and memory.

## 4. Every file and what it does

### Code (`src/pfna/`, the runtime)

| File | What it does |
|---|---|
| `schemas.py` | The data contract: what a note, follow-up, finding, action and safety result look like. Fixed lists of allowed values (7 actions, who handles them, status levels, safety results, minimum safety-case elements) |
| `retrieval.py` | Loads the CSVs and selects the records a rep could see at the decision time. No inference: missing history stays missing |
| `prompting.py` | Builds the system prompt (from `prompts/`) and the user message (records + JSON shape) |
| `model_client.py` | API client and a mock client; one interface so backends can be swapped |
| `claude_code_client.py` | Calls Claude through `claude -p` on the subscription, with tools and repo context disabled |
| `validation.py` | Checks the answer: JSON shape, allowed values, real record IDs, verbatim quotes, no future records. Failure → `incomplete` |
| `runner.py` | Runs steps 1–6 above, including the one repair attempt and saving |
| `fixtures/mock_*.json` | Canned answers for the mock backend (Dr. Chen example) |

### Prompts (`prompts/`)

| File | What it is |
|---|---|
| `post_interaction_v2.md`, `pre_call_v2.md` | **Current** instructions for each mode |
| `*_v0.md`, `*_v1.md` | Earlier versions, kept unchanged because saved runs used them (see §7) |

### Scripts (`scripts/`)

| File | What it does |
|---|---|
| `run_recommendation.py` | Run one request from the command line |
| `build_input_set.py` | Gather Kira's human-approved records into `data/pilot/approved_v1/` (copies only accepted/edited rows; her run folders are untouched) |
| `run_eval_cases.py` | Run every case of a split. Reads only each case's HCP, time, mode and trigger from `eval/answers/`, never the answer. Refuses held-out cases until a freeze tag exists |
| `score_eval.py` | Compare a batch with the reference answers; writes `SCORE.md` and `score.csv` |

### Data, answers and results

| Path | What it holds |
|---|---|
| `data/pilot/` | Dr. Chen worked example (SPEC §9), the default input |
| `data/pilot/approved_v1/` | All approved histories in one place (H001–H009: 36 notes, 8 follow-ups) + `MANIFEST.md` |
| `eval/answers/*.json` | 45 reference answers (30 dev, 15 held-out), one per case |
| `eval/answers/SPLIT.md` | Which histories are dev and which are held out |
| `eval/answers/CHANGELOG.md` | Every change made to an answer after review, with the reason |
| `runs/recommendation/<run_id>/` | Single runs (8 Dr. Chen runs with v0 and v1) |
| `runs/recommendation/batch-*/` | Batches: one folder per case + `batch.json`, `SCORE.md`, `score.csv` (+ `MANUAL_REVIEW.md` for held-out) |

### Tests (`tests/`)

| File | What it checks |
|---|---|
| `test_invariants.py` | The project's non-negotiable rules: no future records, runtime never reads `eval/` or scenario plans, failures are `incomplete`, invented quotes are caught, safety flags need evidence, at most 3 objectives, allowed handlers and safety elements |
| `test_runner.py` | The runner end to end with fake models: repair works, failures stay incomplete, a crash is saved, repair prompts add no future records, cost/time/memory recorded, prompt versions carry their fixes |

## 5. What it outputs

**After an interaction**

| Field | Contents |
|---|---|
| `findings` | What happened, each with the **actual speaker** and verbatim evidence |
| `proposed_actions` | ≥1 of: clarify missing information · plan a follow-up · provide a requested resource · request medical follow-up · request access support · check existing assistance · no additional action. Each has a reason, evidence, assumptions (A#), and who handles it (rep, medical information, MSL, access & reimbursement, patient support). Recipient and timing only when a record states them |
| `missing_information` | What is unknown and would change the next step |
| `safety` | Always present: `potential_safety_information` / `unclear_review_needed` / `none_detected`, with evidence, minimum case elements documented vs missing, and the pathway "forward to drug safety within 1 business day (A4)" |

**Before a visit**: `recap`, `outstanding_items` (each with its *documented* status or unknown),
`discussion_objectives` (max 3), `clarification_questions`, `safety`.

If the answer is unusable after one repair, the run is `incomplete` and shows "analysis incomplete,
review required". It never turns into "no action" or "no safety concern".

## 6. Rules the agent follows (and why)

| Rule | Why | Where enforced |
|---|---|---|
| Only records available at the decision time | No hindsight; a Tuesday brief can't use Wednesday's note | `retrieval.py`, `validation.py`, tests |
| Every quote must appear word for word | Evidence must be real | `validation.py` |
| Keep the real speaker | A coordinator's request is not the doctor's | prompt + scorer |
| Unknown stays unknown; a rep's promise is not a submission | No invented approvals, denials or progress | prompt v2 + answers |
| After an interaction, act only on what the current note raises | Older open items go in the pre-call brief, not repeated after every note (decision, Nov 17) | prompt v2 |
| Safety is separate; forwarding appears only in the safety result | A commercial action can never hide a safety concern (decision, Nov 17) | schema + prompt v2 |
| No treatment advice, coverage promises, comparative claims, or invented deadlines | Compliance boundaries for a commercial rep | prompt + answers |

Domain rules not yet confirmed by the mentor are labeled A1–A10 (`docs/ASSUMPTIONS.md`).

## 7. How the prompts improved

| Version | What changed | Why (what went wrong before) | Result |
|---|---|---|---|
| v0 | First version | — | Dr. Chen example correct, but invented a deadline ("next business day"), skipped A2, padded the safety field |
| v1 | Recipient/timing only when stated; cite A2/A8 etc.; empty safety fields when nothing found; pre-call states the safety rules | Fixes for those three problems | Dr. Chen clean; dev 21/30 |
| v2 | After-interaction covers only the current note; safety forwarding only in the safety result; a promise is not a submission | Dev run showed repeated old items, a misused action for safety, and an inflated status | **dev 29/30, held-out 13/15** |

Old versions are kept because saved runs record which version they used; renaming would make those
results impossible to reproduce.

## 8. How it is evaluated

1. **Split by whole history** (`eval/answers/SPLIT.md`): development = H001 (Dr. Chen), H002, H003,
   H004, H005, H007; held-out = H006, H008, H009.
2. **Reference answers first.** For each case (one per note, plus one pre-call brief per history) a
   person-reviewed answer lists acceptable actions (often more than one), required actions, acceptable
   handlers, required evidence, the expected safety result, and mistakes that fail the case. Written
   before the agent ran on that case.
3. **Develop on dev.** Run, look at failures, fix the prompt or (with a logged reason) the answer.
4. **Freeze the held-out answers, then run them once.** The held-out histories are the "final exam".
   Their answers were reviewed by Candis and locked with the git tag `eval-freeze-20261117` before the
   agent ever saw those histories, so the held-out score can't have been tuned. The batch script
   refuses held-out cases without a freeze tag.
5. **Score.** `score_eval.py` checks what code can check exactly. A person reads each output against
   its "mistakes that fail" list (`MANUAL_REVIEW.md`).

## 9. Results

Visual version for the mentor and team, with charts and every case: [`RESULTS.md`](RESULTS.md).

| Run | Cases | Passed every automatic check | Safety misses | Over-flags | Cost (API-equiv.) | Median time |
|---|---|---|---|---|---|---|
| Dev, prompt v1 | 30 | 21 (70%) | 0 | 0 | $1.74 | 17 s |
| Dev, prompt v2 | 30 | **29 (97%)** | 0 | 0 | $1.55 | 13 s |
| **Held-out, prompt v2** | 15 | **13 (87%)** | **0** | 2 (one case) | $0.83 | 14 s |

Held-out detail (v2): valid answer 15/15 · acceptable actions 12/12 · required actions 12/12 · right
handler 12/12 · speaker 12/12 · evidence 15/15 · pre-call status 3/3 · no future records 3/3 ·
safety 13/15 · no repair attempts needed · peak memory 32 MB.

**The one held-out problem.** H006: a nurse educator asks what to check "for a patient on adjuvant
Kisqali whose heart feels like it's racing". Expected `unclear_review_needed` (it may be hypothetical);
the agent flagged `potential_safety_information`, in both the after-interaction case and the pre-call
brief. It erred on the cautious side, made no causality claim, gave no clinical advice, routed the
question to medical information and listed the patient details as missing. Question for the mentor:
should an ambiguous possible patient report be "potential" or "unclear"?

**Manual review (held-out):** 14 clean, 1 borderline (the same H006 case). No comparative claims, no
dose advice, no wrong speakers, every stated timing was in the note.

**What these numbers do and don't show.** They show the agent follows the rules and handles the tested
situations on fictional data, including cases it was not tuned on. They don't show real-world
accuracy, rep time saved, or business impact; the held-out set is small (15 cases, 3 histories), and the
answers were written by the team and are not expert-validated yet.

## 10. Cost, time and memory

| Measure | Value (held-out, v2) |
|---|---|
| Tokens per case | ≈ 4,700 in / 1,500 out |
| Cost per case | ≈ $0.055 API-equivalent (subscription calls are not billed per call) |
| Cost per acceptable result | $0.064 |
| Time per case | median 14 s, max 26 s |
| Peak memory | 32 MB (the model runs on Anthropic's servers) |
| Estimate | 100 cases ≈ 26 min, $6 · 1,000 cases ≈ 4 h, $55 (one at a time) |

A rep uses it once per note or visit, so 14 s per request is acceptable. Batch evaluation is the slow
part; the speed and cost plan is the checklist in `docs/PROJECT_GUIDE.md` §15 (parallel batches first,
then a cheaper-model comparison on the frozen cases, shorter output, API backend).

## 11. How to reproduce the results

```bash
git checkout candis/recommendation-agent
python scripts/build_input_set.py                       # rebuilds data/pilot/approved_v1 (same rows)
python scripts/run_eval_cases.py --split dev --backend claude-code --prompt-version v2
python scripts/run_eval_cases.py --split heldout --backend claude-code --allow-heldout
python scripts/score_eval.py runs/recommendation/<new batch_id>
git show eval-freeze-20261117 --stat                     # proof of the held-out freeze
```

Model output is not byte-for-byte reproducible, so a rerun can differ slightly. That is why every
original run is saved with its raw output, prompts and model ID.

## 12. How to change things safely

| You want to… | Do this |
|---|---|
| Change how it reasons | Copy the current prompt to the next version (`*_v3.md`), edit, run dev, compare scores. Never edit a version that runs used |
| Add an output field | Change `schemas.py`, the prompt, and the invariant tests together |
| Add a test case | Write its answer in `eval/answers/` before running the agent on it; assign it to dev or held-out in `SPLIT.md` first |
| Correct a reviewed answer | Edit it and log the reason in `eval/answers/CHANGELOG.md`; for a frozen held-out answer, report both scores |
| Add new histories | Generate and approve them with the synthetic-data agent, add the approved run to `APPROVED_RUNS` in `build_input_set.py`, rebuild |

After any change: `pytest -q` and `ruff check .`.

## 13. Open questions for Friday's mentor review

1. H006: ambiguous possible patient report → "potential" or "unclear"? (A4, A6)
2. Is "forward to drug safety within 1 business day, listing the four minimum elements" right? (A4)
3. Is the handler routing (medical information, MSL, access & reimbursement) realistic? (A8)
4. Which outputs would a rep actually find useful, and which are filler?

## 14. Glossary

| Term | Meaning |
|---|---|
| Decision time | The moment the rep asks; only records available by then are used |
| Trigger note | The new note in after-interaction mode |
| Dev / held-out | Practice cases we tune on / final-exam cases we don't |
| Freeze tag | A git tag locking the held-out answers before the agent runs on them |
| Incomplete | The answer failed validation after one repair; shown as "review required" |
| A1–A10 | Prototype assumptions awaiting mentor confirmation (`docs/ASSUMPTIONS.md`) |
| MI / MSL / FRM | Medical information / medical science liaison / field reimbursement manager (access & reimbursement) |
