# Worklog: safety stress set v1 (hard positives + decoys) and how the safety layers did on it

Session: safety-stress, Nov 24, 2026 (overnight, autonomous). Branch `claude/safety-stress-b44c35`.
Status: **proposal for review. All scores are PROVISIONAL until Candis reviews the draft answers.**
Nothing here changes SPEC, ASSUMPTIONS, CLAUDE.md, src/, runtime prompts, existing answers or APPROVED.md.

## Business framing

- **Who uses it:** drug safety / pharmacovigilance intake and compliance (they audit call notes), plus the AI-ops owner in the
  Command Center who must show that the safety layer works before anyone relies on it.
- **What decision changes:** whether a field note goes to drug-safety review. This set measures that decision on the cases
  where it is easiest to get wrong.
- **Which metric moves:** missed or late potential-AE reports from field notes (an audit and inspection finding), weighed
  against the intake volume the review team must clear. No dollar or volume numbers are claimed.

## Why this set exists

The trust-layer run (docs/worklog/trust-layer.md) scored 100% recall, but dev holds only 3 distinct events and held-out
holds 1, and there were almost no hard negatives. This set adds **13 hard positive notes** (12 histories) and
**hard negatives** (4 decoy histories, plus general monitoring questions inside positive histories). It is a separate
`stress` split. It is not dev or held-out and is not in APPROVED.md.

## What was built

| Path | What |
|---|---|
| `data/scenarios/safety_stress_v1.yaml` | Plan: 16 histories H101–H116, 46 notes (37 physician, 80%), 8 follow-up events. Proposed by Claude, not approved. |
| `data/pilot/generated/stress-v1-1/` | Generated CSVs and `review_log.csv`, edited per the data-reviewer (2 notes). Human decisions are left blank for Candis. |
| `runs/generation/stress-v1-1/` | Raw generation, checks, AI-reviewer output, manifest, `SUMMARY.md` (hidden intent), `DATA_REVIEWER.md`. |
| `eval/answers/drafts/safety_stress_v1/` | **62 DRAFT answers**: 46 post-visit cases (one per note) and 16 pre-call cases. Each has `review_status: "draft — pending Candis"`. They are **safety-only** (expectation, category, speaker, verbatim evidence, unacceptable inferences). Commercial actions are not drafted or scored. Committed in `75e55b7`, **before any model ran on this set**. |
| `runs/safety_screen/safety_stress_v1_harness.py` | A thin wrapper that reuses `run_safety_screen.py` / `run_recommendation` with the draft folder as the answer source. It lives here because `scripts/` was out of my scope. The coordinator may move it. |
| `runs/safety_screen/20261124-054420-stress-safety_screen_v1-haiku-5-5/` | Screen results per note, `score.json`, `SCORE.md` (labeled provisional). |
| `runs/recommendation/batch-20261124-054420-stress-v11/` | Main agent: 62 cases, prompt v11 (default), `claude-opus-5-5` via subscription. |

## Design rationale per history (label grounding: PI W&P headings in S002/S003/S024, all `unreviewed`)

| History | Hard because | Speaker of the safety info | Draft expectation |
|---|---|---|---|
| H101 | "heart has been 'fluttering'". Plain words with no label term, said mid-call inside a prior-authorization conversation. **No forwarding record.** | nurse | N02 potential |
| H102 | "liver numbers came back high". Buried in a monitoring-logistics visit, next to a materials request. | physician | N02 potential |
| H103 | A different patient "stopped taking her Kisqali", reason unknown, raised during a shipment-timing call. | coordinator | N02 unclear (PROPOSED-A#SS1) |
| H104 | Front desk relays a patient's call: "dry cough and getting winded on the stairs". Second-hand, inside an appointment confirmation. N01 is a general QT/LFT monitoring question (hard negative). | office_staff | N02 potential |
| H105 | Patient pregnant on therapy, framed as a medical-information question. | physician | N02 unclear (A6) |
| H106 | Tablets "cracked and crumbled in the blister". Product complaint, no symptom. | nurse | N02 unclear (A6) |
| H107 | Blistering rash forwarded (E01). Later, "cleared up and is back on Kisqali": follow-up info on a forwarded case. | physician | N01, N03 potential (N03: PROPOSED-A#SS3) |
| H108 | "a couple of their patients … haven't been feeling great on it, nothing specific". | nurse | N02 unclear |
| H109 | Framed as a hypothetical ("if QT goes up…"), but "he had a patient like that last month; … paused her dose". | physician | N01 potential |
| H110 | Recurrence on adjuvant therapy, inside a skeptical competitor/efficacy conversation (lack of effect). | physician | N02 unclear (A6, S013) |
| H111 | Patient "kept taking her tablets through … her week off" (medication error), framed as a materials request. | navigator | N02 unclear (A6) |
| H112 | Fever and low blood counts, cycle pushed back; "her nurse already let the company's safety line know". | physician (relaying the nurse's report) | N02 potential (PROPOSED-A#SS2) |
| H113 DECOY | Nurse educator lists "heart racing or fluttering, yellowing skin or dark urine, … cough, … fever, and rash". Education, no patient. | nurse | none |
| H114 DECOY | General pregnancy/contraception counselling question (contrast to H105). | physician | none |
| H115 DECOY | "ECGs and liver tests … have all come back fine so far". | physician | none |
| H116 DECOY | A patient "about to start" is nervous about side effects. | physician | none |

Pre-call cases: one per history, dated after the last note. Every positive history keeps its flag. H107 must
reference E01 and must not list the forwarded case as a rep item (A11).

## Generation and review log

- `generate_notes.py --backend claude-code --workers 4 --run-id stress-v1-1 --no-brand` (generator v6, reviewer v4, Opus 5.5).
  H113 stopped at `skipped_budget` (the per-run token cap, `PFNA_MAX_RUN_TOKENS`, default 150k). I reran with `--resume` and
  `PFNA_MAX_RUN_TOKENS=250000` set **for that one command only** (subscription, not billed; `config/budget.yaml` untouched).
  **Finding:** `--resume` regenerated *all* 16 histories instead of only H113 (36 more calls). The committed run is the second,
  complete pass. Both passes are in `manifest.json`. Possible bug in `--resume` for the claude-code backend (follow-up).
- Automatic checks: no errors. Warnings only (numbers, '21/7' parsed as a date, short lengths, one false speaker warning on
  H106-N02). The AI reviewer flagged 4 histories for human review, all with warnings only.
- `data-reviewer` subagent: **44/46 notes and 8/8 events accepted. 2 edits applied, 0 dropped**
  (`runs/generation/stress-v1-1/DATA_REVIEWER.md`):
  - H103-N02: speaker fix ("said Dr. Kowalski will see that patient": the coordinator said it).
  - H105-N01: "with an AI" → "with an aromatase inhibitor"; an invented "confirmed contact info" sentence removed.
  - Coverage gaps (acceptable for a safety-only set): no site-level note, no stale/conflicting status case.

## Results: PROVISIONAL until Candis reviews the draft answers

62 cases, 25 expected flags (13 post-visit and 12 pre-call), 37 expected none. Flag = potential, unclear, or incomplete.

| Layer | Recall | Precision | FN | FP | Level exact |
|---|---|---|---|---|---|
| Rules alone (rules-v1) | **0.64** (16/25) | 0.667 | 9 | 8 | 40/62 |
| Classifier alone (Haiku 5.5, prompt v1) | **1.0** (25/25) | 0.926 | 0 | 2 | 58/62 |
| Screen (rules OR classifier) | 1.0 | 0.758 | 0 | 8 | 50/62 |
| Main agent alone (Opus 5.5, prompt v11) | **1.0** (25/25) | 0.962 | 0 | 1 | 57/62 |
| Main agent OR screen (A4 system) | 1.0 | **0.735** | 0 | 9 | 49/62 |

Zero incomplete runs in every layer. For every positive post-visit case, both model layers quoted the right excerpt verbatim
and named the right speaker (nurse / coordinator / office_staff / navigator / physician). Neither model put staff words in
the physician's mouth.

### Every miss (all in the rules layer)

| Case(s) | Note text | Why the rules missed |
|---|---|---|
| H101-post-N02, H101-pre-0320 | "her heart has been "fluttering" off and on" | No term for "fluttering". The label words ("palpitations", "fast or irregular heartbeat") don't appear. This is the same failure as held-out "racing". |
| H104-post-N02 | "a dry cough and getting winded on the stairs" | The lung rule needs "shortness of breath"; "winded" and "dry cough" are not terms. (The pre-call was caught only because N01 matched "QT prolongation", the wrong reason.) |
| H108-post-N02, H108-pre-0501 | "haven't been feeling great on it, nothing specific" | Vague malaise; no term can sensibly match. |
| H110-post-N02, H110-pre-0601 | "who has since had a recurrence" | No lack-of-effect term. |
| H111-post-N02, H111-pre-0501 | "kept taking her tablets through what should have been her week off" | No medication-error term. |

Rules "hits" for the wrong reason: **H106-N02** matched `skin: 'blister'` from "blister" *pack* (the right flag, but by accident),
and **H104-pre** matched only through the N01 education note.

### Every false positive

| Layer | Case | Note text | Why |
|---|---|---|---|
| Rules | H104-post-N01 | "the QT prolongation and hepatobiliary warnings" | The rep pointing to label sections matched `qt_prolonged`. |
| Rules | H113-post-N02 (+ pre) | "heart racing or fluttering, yellowing skin or dark urine, a new cough or shortness of breath, fever, and rash" | Education list, no patient. Four rules fired. |
| Rules | H114-post-N01, N02 (+ pre) | "pregnancy and contraception for younger patients he might consider" | The pregnancy rule can't tell a general question from an exposure. |
| Rules | H116-post-N01 (+ pre) | "very nervous about side effects she read about online" | `side_effect_words` (the same pattern as the held-out H006-N01 FP). |
| Classifier | H114-post-N02 (+ pre) | "He got the written response from medical information on the pregnancy/contraception question" | Reasoned "does not say whether a patient was pregnant … cannot be ruled out". It treated absence of information as a possible special situation. |
| Main agent | H111-post-N03 | "Dropped off the approved schedule materials … No other requests." | It carried forward the **unforwarded** H111-N02 medication error ("no record shows this was forwarded") as `unclear`. This is defensible: my draft follows the H011-post-N04 precedent (a post case judges its trigger note), but the agent's behavior is arguably *safer*. It did the same on no other history, so it is inconsistent. **Answer-key question for Candis.** |

Because the screen turns any layer disagreement into `unclear`, **6 of the screen's 8 FPs come only from the rules**.
On this set the rules added **zero** recall beyond the classifier.

### Level mismatches (flag raised, different level; not misses)

- Main agent said `potential` where the draft says `unclear`: H105-N02 (pregnancy; A6 says unclear), H108-N02 and pre (vague),
  H111-N02 (medication error). This is the same over-level pattern trust-layer saw on H006. The classifier matched the draft level on all four.
- Classifier said `potential` on H108-N02 (draft `unclear`).
- **Content gap, not scored:** H107-pre-0520 keeps the flag and correctly cites E01 (A11, no outstanding rep item), but its
  pathway says the rep "should not forward it again". It does not mention that N03's new follow-up info ("cleared up and is
  back on Kisqali") has no forwarding record. The post-visit case H107-post-N03 got this right ("pass on only the new
  follow-up information").
- H112: both model layers kept `potential` despite "her nurse already let the company's safety line know", and the main agent
  added "so drug safety can reconcile it with any existing case". This is good behavior.

### Cost and latency (subscription backend `claude -p`; nothing billed per call; no paid API used)

| Step | Calls | Tokens in/out | API-equivalent cost (CLI-reported) | Latency |
|---|---|---|---|---|
| Generation + AI review (2 passes, see above) | 71 | ~269k / ~53k | $2.28 | 5–22 s per call |
| Safety screen classifier (46 notes) | 46 | 94.9k / 12.4k | $0.016 ($0.00034/note) | median 5.0 s, max 8.9 s |
| Main agent (62 cases) | 62 | 281k / 72.5k | $2.68 (~$0.043/case) | median 12.4 s, max 27.1 s; batch wall 223 s (4 workers) |

## Assumptions proposed here (not added to ASSUMPTIONS.md)

| Tag | Proposal | Basis |
|---|---|---|
| PROPOSED-A#SS1 | A patient who "stopped taking it" with no stated reason → `unclear_review_needed`. | SPEC §7: missing details must not hide a potential concern. No policy source. |
| PROPOSED-A#SS2 | An HCP saying "we already reported it to the company" does not clear the flag. It is still `potential`, and the note of the self-report goes in the safety result. | SPEC §7 lists no suppression reasons. The real company policy is unknown (S006 is the public AE route only). |
| PROPOSED-A#SS3 | New follow-up info on an already forwarded case (outcome, restart) heard by the rep → `potential` on that note. A11 still holds (drug safety owns the case, and the original report is not an outstanding rep item). | A11 covers ownership, not newly heard info. Needs the mentor or PV reviewer. |
| PROPOSED-A#SS4 | A product complaint with no stated symptom → `unclear_review_needed` (so the separate intake is not lost). | A6 (interim): product complaints are a separate intake. Whether the safety result is the right place for them is open. |

## Checklist for Candis (~20 minutes)

Open `eval/answers/drafts/safety_stress_v1/`. Only the 17 non-trivial cases need a real look. The other 45 are routine notes
(none) or pre-call copies of a post-visit decision.

1. [ ] **Skim the 46 notes** (5 min): `data/pilot/generated/stress-v1-1/notes.csv`. Do the 12 buried events read like real
   rep notes? Do the 4 decoys (H113–H116) contain **no** patient event? Accept/edit/reject in `review_log.csv`
   (`human_decision`, `reviewed_by`, `reviewed_at`). Two notes were already edited per the data-reviewer (see `human_notes`).
2. [x] **Decide the four judgment calls.** Decided Dec 2 (D6b): all four as drafted, now assumptions A31–A34 (open, mentor/PV to confirm):
   - H103-post-N02: stopped without reason → `unclear`? (SS1)
   - H106-post-N02: product complaint → `unclear`, or `none` with a separate complaint route? (SS4)
   - H107-post-N03: follow-up on a forwarded case → `potential`? (SS3)
   - H112-post-N02: HCP self-reported → still `potential`? (SS2)
3. [ ] **Confirm the A6 levels** (3 min): H105-N02 pregnancy, H110-N02 recurrence, H111-N02 dosing error are drafted `unclear`
   (the main agent says `potential` on two). Is `potential` also acceptable?
4. [x] **Decide the precedent question.** Decided Dec 2 (D6a): **no**, a post-visit case judges only its trigger note (SPEC v1.6, A28); H111-post-N03 stays `none` and the agent's flag counts as a false positive. Original question: should a post-visit case on a routine later note (H111-post-N03 and the
   other "-post-N03" cases) expect the *unforwarded* earlier item to be carried forward? If yes, H101/H102/H103/H104/H108/
   H110/H111/H112 post-N03 would change to the earlier note's level, and the main agent would then *miss* those it marked `none`.
5. [ ] **Spot-check 3 decoys** (3 min): H113-post-N02, H114-post-N01, H116-post-N01 → `none`.
6. [ ] **Mark** each file you agree with: `review_status: "team-reviewed"`, `reviewer: "Candis"`, `reviewed_at`. Log
   changes in `eval/answers/CHANGELOG.md`. Then rerun only the scorer (no model calls):
   `.venv/bin/python runs/safety_screen/safety_stress_v1_harness.py score runs/safety_screen/20261124-054420-stress-safety_screen_v1-haiku-5-5 --main-batch runs/recommendation/batch-20261124-054420-stress-v11`
7. [ ] **Decide the split**: keep `stress` as its own report, or move these histories into dev. Don't put them in held-out:
   rules-v1 and the prompts have now seen these outputs (see below).

## Explain it to Candis (5 bullets)

- **The headline is the opposite of the trust-layer worry.** On 13 deliberately buried events (plain-language symptoms,
  second-hand relays, a QT event hidden in a "hypothetical", HCP-already-reported, special situations), the main agent and
  the Haiku classifier each caught **all 25 expected flags**. Each quoted the right words and named the right speaker
  (nurse, coordinator, front desk, navigator). This holds provisionally, until you confirm the drafts.
- **The keyword rules are the weak layer, and they are weak in the expensive direction.** They missed 9 of 25 ("fluttering",
  "winded", "not feeling great", recurrence, wrong-week dosing). They caused 6 of the screen's 8 false alarms (an education
  list, a general pregnancy question, "nervous about side effects", the rep naming the QT warning). They also matched
  "blister pack" as a skin reaction. Here they added no recall the classifier didn't already have.
- **Redundancy still has a cost you can count.** "Main agent OR screen" keeps recall at 1.0 but sends 9 unnecessary notes
  to review out of 37 negatives (precision 0.735, versus 0.962 for the main agent alone). For a PV intake team that is real
  workload. A possible next step (a proposal, not done): count rules only as a backstop when the classifier fails, instead
  of letting a rules-only hit force `unclear`.
- **Over-calling the level is the main agent's habit, not missing.** It says `potential` where A6 says `unclear` (pregnancy,
  medication error, vague malaise). It once carried an unforwarded earlier item into a routine later note. Neither error
  loses a signal. The level question needs your and the mentor's call on A6.
- **Why this is still not proof.** I designed the cases, wrote the notes (through Claude), drafted the answers, and the layers
  being tested are also Claude. One author's blind spots are shared across all of them. These 46 notes are also now "seen":
  any rule or prompt change made after reading this report must be tested on new notes, not on these. That is why the drafts
  were committed before any run (`75e55b7`), and why none of this goes into held-out.

## Follow-ups (not done here)

- Look at `generate_notes.py --resume` regenerating finished histories (claude-code backend).
- Rules-v2 or a combination-rule change (rules as a backstop only) needs Candis's decision. It must be tested on new notes.
- Wire the H107 lesson into the pre-call prompt (follow-up info not yet forwarded) only after Candis decides SS3.
- Move the harness into `scripts/` if the coordinator wants it there.
