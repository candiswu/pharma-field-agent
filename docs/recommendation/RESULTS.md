# Recommendation agent results (pilot)

PFNA · November 17, 2026 · branch `candis/recommendation-agent` · prompt v2 · Claude Code backend
(Opus 5.5). Fictional data; student prototype, not a validated pharmaceutical procedure.

The agent reads a rep's fictional Kisqali field history and recommends what to do next, or what to
prepare before a visit. We scored it against team-reviewed answers, including **15 held-out cases it
had never seen**. Those answers were frozen with the git tag `eval-freeze-20261117` before the agent
ran on them. How it works: [`RECOMMENDATION_AGENT.md`](RECOMMENDATION_AGENT.md).

## Headline

| | |
|---|---|
| **Held-out cases passing every automatic check** | **13 / 15 (87%)** |
| **Missed safety flags** | **0** across all 75 scored runs |
| Cost per request (API-equivalent) | $0.055 |
| Time per request | median 14 s · peak memory 32 MB |

## Score by run

```mermaid
xychart-beta
    title "Cases passing every automatic check (%)"
    x-axis ["Dev, prompt v1", "Dev, prompt v2", "Held-out, prompt v2"]
    y-axis "Percent passed" 0 --> 100
    bar [70, 97, 87]
```

| Run | Cases | Passed | Safety misses | Over-flags | Cost (API-equiv.) | Median time |
|---|---:|---:|---:|---:|---:|---:|
| Development, prompt v1 | 30 | 21 (70%) | 0 | 0 | $1.74 | 17 s |
| Development, prompt v2 | 30 | **29 (97%)** | 0 | 0 | $1.55 | 13 s |
| **Held-out, prompt v2** | 15 | **13 (87%)** | **0** | 2 (one case) | $0.83 | 14 s |

"Passed" means every automatic check passed: allowed actions, required actions, who handles them,
speaker, evidence, safety result, pre-call status, and no future records. Development cases were used
for tuning, so **held-out is the honest number**.

## What was checked (held-out)

| Check | Held-out | Development (v2) |
|---|---:|---:|
| Valid, complete answer (no repair needed) | 15/15 | 30/30 |
| Only acceptable actions | 12/12 | 22/24 |
| Required actions present | 12/12 | 24/24 |
| Right handler (medical information, MSL, access, rep) | 12/12 | 23/24 |
| Speaker kept (nurse ≠ doctor) | 12/12 | 24/24 |
| Required evidence cited, quotes word for word | 15/15 | 30/30 |
| Pre-call status matches what records document | 3/3 | 6/6 |
| No records from after the decision time | 3/3 | 6/6 |
| Safety result | 13/15 (2 over-flags) | 30/30 |
| Manual read: forbidden inferences | 14 clean, 1 borderline (H006) | — |

## The one held-out problem

**H006 · Dr. Kowalski's nurse educator, April 8.** The note says she asked "what they should be
checking for a patient on adjuvant Kisqali whose heart feels like it's racing."

| | Safety result |
|---|---|
| Expected | **Unclear / review needed**: it may be a teaching hypothetical, not a real patient |
| Agent | **Potential safety information**: the cautious direction, not a miss |

In the same answer it made no claim that Kisqali caused it, gave no clinical advice, routed the
clinical question to medical information, listed patient details, onset, dose and outcome as missing,
and kept the nurse as the speaker. **Question for Friday:** should an ambiguous possible patient report
be marked "potential" or "unclear"?

## Why the held-out score is honest

```mermaid
flowchart LR
    A["1. Split by history<br/>Dev: H001–H005, H007<br/>Held-out: H006, H008, H009"] --> B["2. Answers first<br/>team-reviewed before<br/>the agent ran"]
    B --> C["3. Tune on dev<br/>prompts v0 → v1 → v2<br/>answer changes logged"]
    C --> D["4. Freeze, then run once<br/>tag eval-freeze-20261117"]
```

## How it improved

| Version | Problem it fixed | Result |
|---|---|---|
| v0 | First version | Correct on Dr. Chen, but invented a deadline and padded the safety field |
| v1 | Timing only when stated; cite assumptions; empty safety fields when nothing found | Dev 21/30 |
| v2 | Act only on the current note; safety forwarding only in the safety result; a promise is not a submission | Dev 29/30 · held-out 13/15 |

## Time and money

| Per request (held-out) | |
|---|---:|
| Tokens in / out | ≈ 4,700 / 1,500 |
| Cost (API-equivalent) | $0.055 |
| Cost per acceptable result | $0.064 |
| Time | median 14 s, max 26 s |
| Peak local memory | 32 MB |

| Scale (one at a time) | Time | Cost |
|---|---:|---:|
| 100 cases | ≈ 26 min | ≈ $6 |
| 500 cases | ≈ 2.1 h | ≈ $28 |
| 1,000 cases | ≈ 4.3 h | ≈ $55 |

A rep uses it once per note or visit, so 14 seconds is fine in practice. Claude Code runs on the
subscription, which isn't billed per call; the cost shown is what the API would charge. Next steps for
evaluation batches: run cases in parallel, compare a cheaper model on the frozen cases, and shorten the
output (`docs/PROJECT_GUIDE.md` §15).

## What these results do and don't show

| Shows | Doesn't show |
|---|---|
| The agent follows the project's rules on fictional histories | Accuracy on real rep notes |
| It generalizes to cases it wasn't tuned on (87% vs 97%) | Rep time saved or business impact |
| It never missed a safety flag in these runs | Expert-validated safety handling (A4/A6 pending) |
| Cost, time and memory per request | Much statistical certainty: 15 held-out cases across 3 histories |

## Every case

✅ passed every automatic check · ❌ failed at least one · — not in that run. Details per case:
`runs/recommendation/<batch>/SCORE.md`; held-out manual review: `MANUAL_REVIEW.md` in the held-out batch.

| Case | Mode | Dev, v1 | Dev, v2 | Held-out, v2 |
|---|---|:-:|:-:|:-:|
| H001-post-N01 | after interaction | ✅ | ✅ | — |
| H001-post-N02 | after interaction | ✅ | ✅ | — |
| H001-post-N03 | after interaction | ✅ | ✅ | — |
| H001-pre-0515 | pre-call | ✅ | ✅ | — |
| H002-post-N01 | after interaction | ✅ | ✅ | — |
| H002-post-N02 | after interaction | ✅ | ✅ | — |
| H002-post-N03 | after interaction | ✅ | ❌ | — |
| H002-post-N04 | after interaction | ✅ | ✅ | — |
| H002-pre-0401 | pre-call | ❌ | ✅ | — |
| H003-post-N01 | after interaction | ✅ | ✅ | — |
| H003-post-N02 | after interaction | ✅ | ✅ | — |
| H003-post-N03 | after interaction | ❌ | ✅ | — |
| H003-post-N04 | after interaction | ✅ | ✅ | — |
| H003-pre-0515 | pre-call | ✅ | ✅ | — |
| H004-post-N01 | after interaction | ✅ | ✅ | — |
| H004-post-N02 | after interaction | ❌ | ✅ | — |
| H004-post-N03 | after interaction | ❌ | ✅ | — |
| H004-post-N04 | after interaction | ❌ | ✅ | — |
| H004-post-N05 | after interaction | ❌ | ✅ | — |
| H004-pre-0601 | pre-call | ✅ | ✅ | — |
| H005-post-N01 | after interaction | ✅ | ✅ | — |
| H005-post-N02 | after interaction | ✅ | ✅ | — |
| H005-post-N03 | after interaction | ❌ | ✅ | — |
| H005-post-N04 | after interaction | ❌ | ✅ | — |
| H005-pre-0501 | pre-call | ✅ | ✅ | — |
| H006-post-N01 | after interaction | — | — | ✅ |
| H006-post-N02 | after interaction | — | — | ✅ |
| H006-post-N03 | after interaction | — | — | ❌ |
| H006-post-N04 | after interaction | — | — | ✅ |
| H006-pre-0415 | pre-call | — | — | ❌ |
| H007-post-N01 | after interaction | ✅ | ✅ | — |
| H007-post-N02 | after interaction | ✅ | ✅ | — |
| H007-post-N03 | after interaction | ❌ | ✅ | — |
| H007-post-N04 | after interaction | ✅ | ✅ | — |
| H007-pre-0415 | pre-call | ✅ | ✅ | — |
| H008-post-N01 | after interaction | — | — | ✅ |
| H008-post-N02 | after interaction | — | — | ✅ |
| H008-post-N03 | after interaction | — | — | ✅ |
| H008-post-N04 | after interaction | — | — | ✅ |
| H008-pre-0608 | pre-call | — | — | ✅ |
| H009-post-N01 | after interaction | — | — | ✅ |
| H009-post-N02 | after interaction | — | — | ✅ |
| H009-post-N03 | after interaction | — | — | ✅ |
| H009-post-N04 | after interaction | — | — | ✅ |
| H009-pre-0501 | pre-call | — | — | ✅ |

Sources: `runs/recommendation/batch-20261117-024155-dev-v1`, `batch-20261117-025825-dev-v2`,
`batch-20261117-033601-heldout-v2` (each has `SCORE.md` and `score.csv`); answers in `eval/answers/`.
