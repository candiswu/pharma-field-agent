# Demo-readiness review (2026-12-11, evening; branch kira/demo-readiness)

Kira: "make sure the data generation step and agents are working correctly … pretend you are the professor or
mentor reviewing our project … fix any changes you need to make." Two passes: Claude ran everything live, and an
independent reviewer agent (no context on the work) checked every presentation claim against code and data.

## What was run, and the result
| Check | Result |
|---|---|
| `pytest -q` | 445 passed (new tests: live runs isolated, live client failure, fact numbers, two-digit assumption IDs) |
| `validate_data.py` | 6,056 checks, 0 errors, 2 explained warnings |
| `audit_flow.py` | 292/292 on all 10 stages |
| Generator `--dry-run --history H074` | model sees only the whitelist (`plan.generator_view`): allowed facts, note briefs, `must_not_state` |
| Generator `--backend mock` | 3 histories passed (free) |
| Generator `--backend claude-code --history H074` (subscription) | 1 attempt, reviewer "pass", stops at `needs_human_review` (never reaches the apps unreviewed). Test run moved out of the repo |
| Live demo flow (`live.process_note`, claude-code, throwaway CRM) on 3 typed notes | nurse side effect → potential safety, nurse credited, missing details listed, no commercial action; PA denial → access team ×2, no coverage promise; coordinator competitor + off-label question → Medical Information, competitor tagged neutrally, second check "unclear" (off-label = special situation) → a person decides. 16–21 s each |
| Rescore of the official held-out batch (copy) | 104/105 on today's keys = the documented rescore; official 100/105 stays (CHANGELOG 2026-12-10) |

## Fixed
1. **Tests wrote into `runs/live/`.** Every `pytest` left a failed mock run there (85 found, all `mock`/incomplete;
   moved out). `live.LIVE_RUNS` is now read at call time and `tests/conftest.py` points it at the throwaway dir;
   invariant test added.
2. **Live note lost if the AI client cannot start** (reviewer finding). `Pricing.load()`/`make_clients()` ran outside
   the try, so e.g. a missing `claude` binary saved no result and the note never reached drug safety. Now inside the
   try → incomplete, queued for drug safety. Test added (`test_crm.py`).
3. **Generation check false alarms.** "numbers not in plan" ignored the allowed facts the generator is shown
   ("grade 2", "28-day cycles"). Numbers in `facts_allowed` are now allowed; any other new number still warns. Test added.
4. **Assumption-ID leak check missed A10–A99** (`\bA[1-9]\b`). Widened; 0 hits on approved_v5. Test added.
5. **`score_eval.py --help` crashed** (read `--help` as a batch folder). Prints usage now.
6. **Presentation numbers refreshed from NUMBERS.md** (approved_v5, 9 reps): EXEC_MEMO (data paragraph, results
   table, limitations), FINAL_OUTLINE (impact table, evaluation section, Q&A, brand/segment talking points),
   one_slider.html, README, HOW_THE_DATA_WAS_MADE (106 sources, 40 assumptions, prompt v8 newest only). Talk track:
   merged `kira/talk-track-v5` (already refreshed).
7. **Evaluation honesty.** The memo and outline gave 102/105 (v15) as the headline, against NUMBERS.md's own rule.
   Now: official **100/105** (first run, frozen keys); v15 102/105 on corrected keys is stated as **not blind** (its
   safety fix was prompted by the held-out H032 miss; all 4 key corrections went the model's way). "Never tuned on" /
   "run once" wording removed. 16/16 safety recall now carries the A24 caveat (some keyword rules written after the
   miss) and the 81% lower bound. Speaker preservation is described as checked in evaluation + confirmed by the rep,
   not "enforced by tests". New limitations: same model family writes, reviews and is graded; resolved issues and
   safety forwards are designed into the scenarios; insights rerun moved revenue at risk ~25%.
8. **Notebook** pointed at approved_v5 / ctx_v3 / brand_v5 (was approved_v4 / ctx_v2 / brand_v4, which still showed
   H013/H014 from the removed smoke-1 run), stale text cells updated, re-executed: 0 errors.

## Second round (Kira: "i want everything done")
9. **Cautious rule for office status notes (Kira chose it over an AI rerun; A19 revised, SPEC v1.31 (renumbered at merge, was v1.26), Candis to
   confirm).** An office "resolved" note never resolves open issues with different topics at the same HCP/site; they
   show "Office update, topic unclear" and stay open. Exactly 4 issues moved (H039-N01/N02 via H039-N03, H050-N02/N03
   via H050-N04). Headline: **30 open, 8 resolved, revenue at risk $2,095,200, value protected $558,720** ($540,000 /
   $144,000 at $100k); Mar 31: 23 open, $1,606,320. Tests added. Brand insights, safety, eval scores, NBRx and Rx tiles
   unchanged (they don't use this rule). Memo, outline, talk track, one-slider, README, notebook, data write-up and the
   app's own explanations updated; NUMBERS.md regenerated.
10. **Drug-safety routing confirmed:** only flagged, unclear or failed live notes reach drug safety; a note both checks
    cleared never does (checked on tonight's live notes; new test).
11. **Data check re-runs every blocking generation rule on the final set** (infusion wording, patient identifiers,
    assumption IDs, each scenario's hidden labels: 723 labels for 76 histories): 7,811 checks, 0 errors; a test plants
    each problem and expects it caught.
12. **Visit prep for the 28 newest doctors.** `run_eval_cases.py --split field --field-mode pre_call`: one brief at 8:00
    on each visit day with earlier records. Batch `batch-20261211-205000-field-v15`: 80/80 complete (subscription),
    safety flagged only for H053 (after its liver-test note) and H069 (after its ECG note); 77 clean. The Rep Assistant
    loads them (checked). Never scored.
13. **Wording:** "word for word" → "found in the cited note (ignoring capitals and spacing); proves the quote exists,
    not that it supports the finding". APPROVED.md lists all ten approved runs (gen-v6-1 was missing; smoke-1 and
    stress-v1-1 named as test runs). Talk track titled Field Insights Hub. Notebook formatting fixed.
14. **Brand insights privacy note** said "the pilot has only 3 reps"; it now counts reps from the data (9 today).
    "Too few yet" cells are the A14 minimum on thin topics/months (8/23 topics, 14/29 months hidden; demo rule 2/8),
    not stale data: the Hub reads insights run 20261211-160656 (all 292 approved_v5 notes). Same stale line is on
    `candis/demo-day`; this change touches only that line, so it should merge cleanly.

Final state: 449 tests pass, ruff clean, data check 7,811 / 0 errors, audit 292/292, notebook 0 errors.

## Third round: merged main (Candis's PR #25, demo-day) and a full pass
- Conflicts: conftest (kept both env lines), test_crm (kept both test sets), SPEC (mine renumbered v1.31, above
  Candis's v1.26-v1.30).
- Candis removed Field data review, Cost and scale, Quality, Lineage and About (A36: the rep's confirmation is final;
  no 1-in-10 audit). Fixed claims that contradicted that: memo (review routing, "a person reviews the tags"), outline
  (compliance section, Q&A, cost "on the AI operations page"), talk track (platform section). Outline now points to
  Candis's script `docs/worklog/2026-12-11_demo_script.md` as the one to present.
- Her script: "North had eight, now nine" -> **ten, now eleven** (H039 is in North; the cautious rule keeps its two
  issues open), both script files; data-check count 6,056 -> 7,811.
- **Rehearsal of her live call on the merged code** (claude-code, throwaway CRM): complete in 24 s; low white count
  flagged as potential safety information, attributed to the physician, in the drug-safety queue; appeal ->
  access & reimbursement; denial attributed to the coordinator; the Medical Information question recognised as
  answered; after the rep confirms, North 10 -> 11 open (31 in all).
- Both apps start on fresh ports with no errors; 461 tests pass; ruff clean; data check 7,811 / 0 errors; audit
  292/292; notebook 0 errors; NUMBERS.md unchanged except its timestamp.
- Candis's demo-morning prep (all 74 doctors, Jun 29) and my per-visit field briefs (H050-H077) coexist: the app shows
  the newest brief on or before the demo date.

## Still open
- Restart any app already running (e.g. port 8502) and reset the demo CRM (`python scripts/reset_demo.py`) before
  rehearsing, so the screens use the merged code and a clean start.
- Published one-slider artifact (claude.ai) shows the old KPIs until republished.
