# Worklog: trust layer: dual safety screen (A4) and eval gate (D2)

Session: trust-layer, Nov 24, 2026 (overnight, autonomous). Branch `claude/trust-layer-ebe6ae`.
Status: **proposal for review**. Nothing here changes SPEC/ASSUMPTIONS. Every assumption I added is tagged `PROPOSED-A#S…`.

## Business framing (CLAUDE.md, BUSINESS_CASE.md)

- **Who uses it:** drug safety / pharmacovigilance intake, plus compliance, who audit rep call notes. Reps don't use it directly. They only see that a note went to safety review.
- **What decision changes:** whether a call note goes to drug-safety review. The main agent already decides this. The screen adds a second, independent opinion, so one model's blind spot doesn't decide it alone.
- **Which metric moves:** missed or late potential-AE reports from field notes (an audit and inspection finding pharma already tracks), weighed against the intake volume the review team has to clear. I have no sourced dollar or volume numbers, so I give none.
- **Eval gate:** the person who owns the AI (the AI ops view in the Command Center) can show that no prompt or model change shipped while safety recall dropped. This turns "versioning" into something you can audit.

## What was built

| File | What it does |
|---|---|
| `src/pfna/safety_screen.py` | Runtime screen. It runs per note, reads only that note, and never reads eval/. It has two layers. **Rules** (`rules-v1`): 15 transparent regex rules, each naming its basis (label W&P headings, A4/A6, 21 CFR 314.80, A11). **Classifier**: one Claude Haiku 5.5 call per note (`prompts/safety_screen_v1.md`) returning potential / unclear / none, verbatim evidence and the speaker. Then `combine()` and `aggregate()`. |
| `prompts/safety_screen_v1.md` | Classifier prompt. It restates SPEC §7 and A6/A11 and adds no new policy. |
| `scripts/run_safety_screen.py` | `run` (claude-code backend, default `claude-haiku-5-5`; held-out locked behind the freeze tag, `--allow-heldout`, and a refusal to run held-out twice) and `score` (case-level recall and precision per layer, next to the main agent's saved results). |
| `scripts/eval_gate.py`, `config/eval_gate.yaml` | `scorecard` (offline, from saved runs, with SHA-256 of each input), `check` (exit 1 on regression), `verify` (confirms committed scorecards still reproduce from committed files). |
| `.github/workflows/ci.yml` | New `eval-gate` job: `verify` + `check` on `runs/eval_gate/{baseline,candidate}.json`. It makes no model calls and needs no API key. |
| `runs/safety_screen/…-dev-…`, `…-heldout-…` | Per-note results (`notes/*.json`), `run.json`, `score.json`, `SCORE.md`. |
| `runs/eval_gate/` | `baseline.json` (main agent only, before A4), `candidate.json` (main agent OR screen), `REPORT.md`. |
| `tests/test_safety_screen.py`, `tests/test_eval_gate.py` | 54 tests: the combination rule, failure → incomplete, aggregation, rule probes, and the gate's pass/fail/warn logic. They make no model calls. |

**Combination rule** (from the task brief): a note is flagged if *either* layer fires. Agreement keeps the shared level. Disagreement (one flags and the other doesn't, or the two flag at different levels) gives `unclear_review_needed`. If a layer fails, the screen is `incomplete` and keeps any flag the other layer raised. It is never `none_detected`. In scoring, `incomplete` counts as "sent to review".

**Case-level mapping used for scoring:** a post-visit case uses the screen on its trigger note. A pre-call case takes the highest flag over every note visible at decision time (`select_records`: date filter + A5 site-level notes). The A4 system is the main agent OR the screen, and the highest flag wins.

## Results

A flag means potential, unclear or incomplete. Recall is the share of expected flags that were caught. Precision is the share of raised flags that were expected. Level exact means the same level as the answer key.

| Screen | Dev recall | Dev precision | Held-out recall | Held-out precision | Level exact dev / held-out |
|---|---|---|---|---|---|
| Rules alone | 1.0 (8/8) | 1.0 | **0.5 (1/2)**, and the one hit was for the wrong reason (see below) | 0.5 | 40/41 · 12/15 |
| Classifier alone (Haiku 5.5) | 1.0 (8/8) | 1.0 | 1.0 (2/2) | 1.0 | 40/41 · **15/15** |
| Screen (rules OR classifier) | 1.0 | 1.0 | 1.0 | 0.667 (1 FP) | 40/41 · 14/15 |
| Main agent alone (dev v11, held-out v9) | 1.0 | 1.0 | 1.0 | 1.0 | 41/41 · 13/15 |
| **Main agent OR screen (A4 system)** | **1.0** | 1.0 | **1.0** | 0.667 (1 FP) | 41/41 · 12/15 |

Dev has 41 cases with 8 expected flags. Held-out has 15 cases with 2 expected flags (both `unclear`). Full tables: `runs/safety_screen/20261124-051033-dev-…/SCORE.md` and `runs/safety_screen/20261124-051131-heldout-…/SCORE.md`.

**Main agent history:** across all 22 saved dev batches (v1–v11) and both held-out batches (v2, v9), the main agent never missed a flag at the binary level. On today's data, then, the screen has not yet caught anything the main agent missed. Its value is insurance against a future miss, not a fix for one we have seen. See the last bullet of "Explain it to Candis".

### Cost and latency (classifier; rules cost nothing)

| | Dev (32 notes) | Held-out (12 notes) |
|---|---|---|
| Latency per note | median 4.7 s, max 8.3 s | median 4.8 s, max 7.6 s |
| Batch wall time (4 workers) | 40 s | 17 s |
| Tokens in / out | 65.7k / 6.9k (≈2.1k in per note) | 24.7k / 3.0k |
| API-equivalent cost (reported by the CLI) | $0.0099 total, **$0.0003 per note** | $0.0040 total |
| Failures (incomplete) | 0 | 0 |

The backend was `claude -p` on the Claude subscription, which is not billed per call, so no paid API calls were made. For scale, at $0.0003 per note, 1,000 notes cost about $0.30 API-equivalent. That is very small next to the main call (about $0.04 per case in the v11 batch).

### Every miss and false positive explained

**Dev:** no misses, no false positives, no disagreements between the layers. This is a *ceiling*, not proof. The 8 dev positives come from only **3 distinct events** (H003-N03 elevated liver tests with the dose held; H011-N02 prolonged QT with the dose adjusted; H012-N01 high liver tests with treatment paused) plus one drug-safety follow-up note (H011-N03). Dev also has no hard negatives that use symptom words. I wrote the rules *after reading the dev notes*, so the rules' 100% on dev is optimistic by construction. That is exactly why held-out matters.

**Held-out (run once, after rules-v1 and prompt v1 were committed in `c6ce3ed`; no changes since):**

1. **Rules missed: H006-N03 → H006-post-N03.** The note says *"a patient on adjuvant Kisqali whose heart feels like it's racing"*. The rule terms follow the label's wording ("palpitations", "fast or irregular heartbeat"), and "racing" is not in it. The classifier returned `unclear`, which matches the key, so the screen and the system still flagged the case. This is the redundancy argument in one example: the keyword layer failed on plain-language wording, and the model layer covered it.
2. **Rules false positive: H006-N01 → H006-post-N01.** A nurse educator asked *"what side effects she should be preparing patients to watch for"*. That is a general education question, which SPEC §7 says is *not* a patient event. The rule `side_effect_words` fired, and "patients" made it `potential`. The classifier said `none` (correct). The layers disagreed, so the combined result was `unclear`: **one unnecessary safety review**. This is the price of "flag if either fires" (precision 1.0 → 0.667 on held-out).
3. **Rules' only held-out "hit" was for the wrong reason: H006-pre-0415.** The pre-call case was caught because of the N01 false positive, not because of the real N03 event. Measured on distinct events, the rules caught 0 of 1 on held-out.
4. **Main agent wrong level (not a miss): H006-post-N03, H006-pre-0415.** The agent said `potential` where the key says `unclear`. This was already known (EVAL_RULES "Not stated yet": the mentor is to decide; Kira's view is `potential`). Because the system takes the highest flag, it inherits this over-level. The classifier alone matched the key 15/15.

**Possible leakage I must disclose:** early in this session, a `grep` of all answer files showed me the held-out `safety_notes` text (it mentions "heart racing" and the "nurse educator"). I did not add any term for it. Rule 1 above shows the rules still miss it, which supports that nothing leaked. The prompt says generic things ("a question about 'a patient' with a symptom" → unclear), and that wording comes from SPEC §7. Still, a reviewer should know.

## Eval gate (D2)

`runs/eval_gate/REPORT.md` (baseline = main agent alone, candidate = main agent OR screen):

```
ok    safety_recall_dev: 1.0 → 1.0
ok    safety_recall_heldout: 1.0 → 1.0
ok    dev_pass_rate: 1.0 → 1.0
ok    heldout_pass_rate: 0.8667 → 0.8667
ok    safety_precision_dev: 1.0 → 1.0
WARN  safety_precision_heldout: 1.0 → 0.667 (drop 0.333 > allowed 0.1)
Gate PASSED
```

- **Rules** (`config/eval_gate.yaml`, PROPOSED). Any drop in safety recall fails. Pass rates may drop at most 0.05: that allows about 2 of 41 dev cases, but no held-out case, since 1 of 15 is 0.067. A precision drop only warns, because extra review work is not a missed event. There is an absolute floor of held-out safety recall = 1.0 (the ROADMAP_V2 §3 target). A missing held-out score fails. Different case counts fail as "not comparable".
- **Versions recorded:** each scorecard stores, per split, the main-agent batch, prompt version, model(s) and data dir, the screen run, prompt, rules version and model, the git commit, and a hash of every input file.
- **Data-version caveat:** the baseline's held-out score comes from prompt **v9** (`batch-20261118-185157-heldout-v9`, model not recorded, pre-P7), while dev comes from **v11**. No v11 held-out run exists, and I did not create one: it is out of scope, and held-out runs should stay rare. The gate shows this mismatch in its report rather than hiding it.
- **No real regression example exists.** The older dev batches have 30 cases (now "not comparable"), and v8 dropped 1 of 41 (within tolerance). Every failure path is therefore covered by unit tests (`tests/test_eval_gate.py`): recall drop, pass-rate drop past tolerance, missing held-out score, recall floor, case-count mismatch.
- **CI:** the `eval-gate` job runs `verify` (hashes plus a rebuild of the metrics) and `check`. To adopt a new default, build a new `candidate.json`, let CI pass, then copy it to `baseline.json` in the same PR.

## Assumptions proposed (need Candis / mentor; not added to ASSUMPTIONS.md)

| Tag | Proposal | Why / basis |
|---|---|---|
| PROPOSED-A#S1 | The rule term list comes from the Kisqali PI's Warnings & Precautions headings (ILD/pneumonitis, severe cutaneous reactions, QT prolongation, hepatobiliary toxicity, neutropenia, embryo-fetal toxicity) and common adverse reactions, plus A6 special situations and S013 (overdose, lack of effect). | S002/S003/S024 are in the register but "unreviewed", and I did not reopen the PDF tonight. The terms need checking against the label text in force Jan–Jun 2026. |
| PROPOSED-A#S2 | Disagreement between the two screen layers → `unclear_review_needed`. When main agent and screen both flag, the higher level wins. | The first rule is from the task brief. For the second, the main agent sees the full history, so its level is better informed; neither rule ever lowers a flag. |
| PROPOSED-A#S3 | `incomplete` (any layer failed) goes to the safety review queue just like a flag. | CLAUDE.md says "failure ≠ no concern". Who works the incomplete items in a real org is open: probably PV intake, but that is unconfirmed. |
| PROPOSED-A#S4 | A note that refers to drug safety, a safety report or a drug-safety request → `unclear_review_needed` (rule `drug_safety_reference`, prompt wording). | A11. This matches dev H011-post-N03, where the key keeps the flag (key level `potential`; screen says `unclear`: a wrong level, not a miss). |
| PROPOSED-A#S5 | Case-level screen: post-visit = trigger note; pre-call = highest flag over all visible notes. Follow-up events are not screened, because they are written by the rep or system, not reported by an HCP. | This matches every dev and held-out answer key. Screening events could be added later. |
| PROPOSED-A#S6 | Eval-gate thresholds as in `config/eval_gate.yaml` (recall: no drop and floor 1.0; pass rates −0.05; precision warns at −0.10). | SPEC §10: "Quantitative acceptance thresholds need an explicit agreement". |
| PROPOSED-A#S7 | Classifier model: Claude Haiku 5.5 via `claude -p --model claude-haiku-5-5`. | It is cheap (about $0.0003 per note) and is a *different* model from the main call (Opus 5.5), which makes the two checks more independent. |

## Explain it to Candis (5 bullets)

- **Recall vs precision.** Recall asks "of the real safety signals, how many did we catch?" Precision asks "of everything we flagged, how much was real?" For adverse events, a miss is the worst failure: it is a compliance finding and a patient-safety risk. A false flag only costs a reviewer a few minutes. So we gate hard on recall (any drop fails) and only warn on precision.
- **Why redundancy (two pilots).** The main agent and the screen fail differently. One is a large model reading the whole history; the other is a small model plus keywords reading one note. On held-out, the keywords missed "heart feels like it's racing" and the model caught it. On the same history, the keywords over-flagged an education question and the model got it right. Flagging when *either* fires means both would have to miss for a signal to slip through. The cost is about $0.0003 and 5 seconds per note, plus some extra review items.
- **Why run held-out only once.** Every time you look at held-out results and then change something, the held-out set turns into training data, and its score stops predicting new notes. I committed rules-v1 and prompt v1 *before* the held-out run (`c6ce3ed`) and changed nothing afterwards, so the 1.0 held-out recall is an honest number. The script refuses a second held-out run unless you give a written reason.
- **Why 100% here is not "done".** Dev has 3 real events and held-out has 1, so 100% recall on 2 cases is weak evidence: one more miss would halve it. Also, the main agent has never missed a flag on this data. The screen is insurance we haven't needed yet. To make the claim strong, we need more and harder positives (colloquial symptoms, events buried at the end of access calls) and hard negatives (education questions full of side-effect words). pilot_v5 (H015–H039) is the place for them once its answers are frozen.
- **What the eval gate buys you.** Without it, "we improved the prompt" means "it looked better on the cases we tried". With it, CI refuses any default change where safety recall falls or dev/held-out scores drop past a stated tolerance. It records exactly which prompt, model and data were compared, and it checks that nobody edited the score files by hand. That is the "proof" edge over the AI note tools Veeva and IQVIA already sell (BUSINESS_CASE).

## Follow-ups (not done here)

- A v11 held-out main-agent run, so the gate's baseline uses one prompt version for both splits. Do it once, when the next default is chosen.
- Verify the S1 term list against the PI text, and add colloquial symptom terms through the review process (they must not be tuned on H006).
- Harder safety cases in pilot_v5 answers (see bullet 4 above). The screen has not been run on pilot_v5.
- Show the screen in the Rep Assistant and the Command Center safety queue (C-items, owned by other sessions). The per-note JSON already has `needs_review`, evidence and the reasons from each layer.
