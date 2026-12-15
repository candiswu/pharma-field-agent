# Scaling the pilot from 3 to 9 reps (Dec 11, 2026)

**Status: plan approved by Kira 2026-12-11; generation next.** Branch `kira/scale-reps` (worktree
`../pharma-field-agent-scale-reps`). Candis should know before it merges, because the headline counts change (notes,
doctors, dollars at risk).

## Why
Brand insights hides most field themes under the privacy minimum (A14: at least 5 notes from 3 reps about
3 doctors). On the approved_v4 notes (latest insights run, 184 notes, 3 reps):

| What the brand team should see | Notes | Reps who logged it | Shown? |
|---|---|---|---|
| Prior authorization (top access barrier) | 11 | 2 (R01, R02) | hidden |
| Coverage process | 9 | 2 | hidden |
| Every objection topic (monitoring burden, prefers competitor, ...) | 1-4 each | 1 each | hidden |
| Topics overall | | | 6 of 28 shown |
| By territory | | 1 rep per territory | 0 of 17, at any setting |

The rule is right: with 3 reps, a topic must be heard by all of them, and a territory view is one rep's work.
The data is too small, not the rule too strict. A real district has more reps.

## Structure (proposed A39)
One district, 9 territories, one rep per territory. New territories sit inside the existing payer regions, so
they reuse the existing payer mix in `config/formulary_rules.yaml` (nothing invented):

| Region | Territories (rep) |
|---|---|
| North | T01 North (R01), T04 North Ridge (R04), T05 North Valley (R05) |
| Central | T02 Central (R02), T06 Central Plains (R06), T07 Central Lakes (R07) |
| South | T03 South (R03), T08 South Coast (R08), T09 South Bay (R09) |

Why one district of 9 rather than three districts: the sources found give about 9-10 reps per district manager
in pharma and 8.5 across B2B sales, so 9 territories in one district is in range, and the single-district goal
model (`territory_rules.yaml`, Field leadership) keeps working without a code change. A region view (3 reps each)
can then pass the privacy minimum; a territory view never can, by design.

Sources (researcher, 2026-12-11; registered as S099 and S100):
- Best Practices, LLC, "PSM 247: Trends and future directions for the high-performing district sales manager",
  slides on SlideShare: "the average number of sales reps per District Manager was 9.3" (2007 survey) and "The
  span of control for DMs has increased slightly, from 9.3 to 10, since 2007". Release date not stated; pharma and
  biotech, not oncology-specific. Medium confidence for the number, low for how current it is.
- Alexander Group, "What is the right span of control for first-line sales managers": "The average FLSM has 8 ½
  direct reports", range 2 to 38. Undated, cross-industry, not pharma.
- Not usable yet: a specialty figure of 6-8 reps (Axtria / Journal of PMSA PDF, snippet only, unread) and "6 to 10
  reps per district" attributed to Blue Matter (not on the page). No opened source states one rep per territory
  or districts per region: those stay assumptions.
- Supporting context: oncology is the most access-restricted specialty with the fewest calls a day (ZS, already
  S044/S056); field reimbursement roles are most often sized one per sales district (ZS via BioPharma Dive, 2019),
  consistent with one access contact for the district (A2).

Mentor question: is one district of about 9 territories realistic for a US oncology launch team, and
does a territory normally have one rep?

## The new notes (`data/scenarios/pilot_v7.yaml`)
24 histories (H050-H073), 96 notes (3-5 per doctor, 15-17 per rep), 17 follow-up events, Jan-Jun 2026 with every
rep active in June. About 1 in 5 notes is a group conversation (mentor, S059), each person's words attributed. New doctors only, so no existing history, eval case or frozen answer changes.

Drug accuracy: the generator may use only facts F1-F7. F1-F5 are the same as pilot_v6: the US adjuvant indication (S001),
ECG and liver test monitoring warnings (S002, S003), NATALEE (S001), 400 mg once daily, 21 days on / 7 off with an
aromatase inhibitor (S024), and abemaciclib's node-positive adjuvant approval as something only a doctor or staff
mentions (S007, S008). New: F6, who NATALEE enrolled (stage IIB-III, or stage IIA node-positive, or node-negative
with grade 3 or grade 2 plus high-risk features), and F7, treatment for 3 years or until recurrence or unacceptable
toxicity. F5, F6 and F7 were checked word for word on 2026-12-11 against the label in force during the pilot period
(S024, FDA SPL version 27, effective 2025-12-15, sections 2 and 14.1) and are identical in the 7/2026 revision (S074,
which postdates the notes and is a cross-check only, so no future leakage). The rep never compares the two drugs; comparison and patient-specific questions go to
medical information.

Real-world basis (each history lists its sources in the hidden field `realism_basis`):

| Pattern in the notes | Source |
|---|---|
| New oral cancer prescriptions often need prior authorization, which delays the first fill | S041 |
| A payer's Kisqali criteria: node involvement or high-risk node-negative features; 12-month initial authorization, then reauthorization | S039 |
| Manufacturer hub help: benefits check, PA and appeal; copay help for commercial insurance only, not Medicare | S040 |
| Kisqali's limited specialty pharmacy network; fills can stall at the pharmacy | S030 |
| Cost drives abandonment of oral cancer prescriptions | S066 |
| Doctors weigh ribociclib's ECG and liver test monitoring and NATALEE's node-negative population against abemaciclib | S034 |
| Oncologists restrict rep access: drop-offs, appointment-only, virtual visits | S044, S056 |
| Reimbursement specialists sit between offices, pharmacies and payers (the access contact) | S018 |
| Rep records own on-label message; varied approved materials; safety surfaces inside other business | S059 |

Safety realism: 2 notes with potential safety information (one forwarded, one hidden plural mention) plus 2 general
side-effect questions (about 2% of the new notes), closer to the ~1% of real notes (A35) than the earlier sets, which carry more on purpose.

## Review so far
- Plan validator, invariant and generation tests (45), dry-run of all 24 histories: pass; no hidden field reaches the
  note writer; no visit on a weekend or federal holiday.
- Independent `data-reviewer` agent (2026-12-11): no drug-fact or compliance errors. Fixed after its review: a hidden
  label that also appeared in two designs (would have failed the leakage check; all hidden terms are now pure labels);
  an implausible 3-month pending appeal (now denial -> peer-to-peer -> written appeal); two access statuses that broke
  A20 (H054 is open, H062 is now a real conflict between two staff members); follow-up calls now ask at office level,
  not about one patient's authorization; a payer-mandated pharmacy story with no source (now a benefits check, S040);
  the node-negative question now gets the on-label answer (F6) instead of a deflection; duplicated objections swapped
  for a treatment-length objection (F7), a tumor board and a treatment pathway; stock phrases varied; group visits
  raised from 2% to about 1 in 5.
- Done 2026-12-11: span-of-control sources registered (S099, S100); A39 (proposed) in ASSUMPTIONS.md; SPEC v1.24.

**Honesty note for the presentation:** topics will pass the privacy minimum partly because this synthetic plan spreads
realistic topics across reps on purpose. That shows the privacy mechanism working at district scale; it is not a field
finding.

## Generation and review (done 2026-12-11)
- gen-v7-1 (H050-H062) and gen-v7-2 (H063-H073): 96 notes, 17 events, R04-R09 15-17 notes each, physician speaker 62%.
  Two runs because the first hit the per-run token cap at H063; that partial H063 was dropped (gen-v7-2 has it whole).
- Independent data-reviewer on each run: 87 accept, 23 edit, 0 reject. 21 records were edited with the reviewer's text
  (the other two edits were to gen-v7-1's dropped H063). The reasons are in `review_log.csv`. Plan designs H065-N02,
  H069-N03 and H073-N02 were fixed.
- F6/F7 re-cited to S024 (FDA label, 2025-12-15, verified word for word) instead of S074 (7/2026, after the notes).
- SPEC §8/§12 synced with A7 as revised in v1.18 (the call format may be named).
- **Mentor gaps closed (Kira: "close all gaps ... then proceed"):** H074-H077 (gen-v7-3, 12 notes, 1 event). Group
  presentation and practice nurse educator (H074; its two educator notes are site-level, SPEC §5); a doctor not on the
  target list (H075, **A40 proposed**); a call saved under the wrong doctor, corrected two days later (H076/H077). Sources
  S101-S105 registered (the researcher found no public page saying outright that reps log non-target calls: mentor
  question in A40). data-reviewer: 8 accept, 4 edit, 0 reject; edits applied.
- **Prepared for ctx_v3 / brand_v5 (no sign-off needed, nothing switched):**
  - `context_data.py` takes per-set territories, market-potential index and plan-only counts
    (`territories_by_set`, `market_potential_index_by_set`, `per_territory_by_set`), plus doctors with 0 planned calls
    (`non_target_hcps_by_set`, A40).
  - ctx_v1/ctx_v2 rebuild byte-identical; only the rules fingerprint line in their MANIFEST changes.
  - Market-potential index = target-doctor count (the rule ctx_v2's 40/36/24 already follows).
  - Plan-only targets: 3-4 per new territory, so trial cycle reach is 57-90% (median about 80%).
  - District forecast = ctx_v2's x 1.7702 (brand_v5 / brand_v4 NBRx, the same single-factor method as ctx_v2); 1.7545
    after the final review took smoke-1 out (see below).
  - Access-note classification and call anchors for the new notes are in `formulary_rules.yaml` and
    `calls_rules.yaml`, for Kira's review.
  - brand_v5 anchors were extracted (Claude subscription) into `data/pilot/brand/brand_v5/anchors/`.
  - A trial build of ctx_v3 + brand_v5 from the reviewed runs passes every check, including the sourced trend bands.
  - `validate_data.py` knows R01-R09; `build_input_set.py` defines set v5.
- **Waiting on Kira:** sign-off in `docs/worklog/gen-v7-signoff.md`.

## Done 2026-12-11 after Kira's sign-off ("i approve")
- Review logs filled (accept/edit, "Kira (approved all, 2026-12-11)"); APPROVED.md updated; `approved_v5` built (every
  approved_v4 row carried over unchanged); `ctx_v3` and `brand_v5` built (brand checks pass, 107/117 prescribers
  reported).
- Apps and scripts point at approved_v5 / ctx_v3 / brand_v5. The eval stays on approved_v4.
- `validate_data.py`: 0 errors. H055-N02's planned misspelling is now a warning, not an error.
- Insights run `20261211-151427-claude-code` (subscription, 292 notes, 0 incomplete): **17 of 28 topics meet A14
  (was 6 of 28)**.
- Safety screen `field` run on the 108 new notes: both real safety notes are flagged (H053-N02, H069-N03, the hidden
  form), none is missed, and 14 more go to human review because the two checks disagree (16 of 108).
- NUMBERS.md regenerated: 74 doctors, 292 notes, 46 safety queue items, 21 open/unknown access issues
  ($1,466,640 at risk), 14 resolved.
- Not done: the Rep Assistant demo sign-ins stay R01-R03 (the new reps feed the Hub's views). There are no new eval
  cases for H050-H077.
- **After merging into the main folder:** reset the demo CRM once (`python scripts/reset_demo.py`), because it was
  seeded from approved_v4. Tell Candis that the headline numbers changed.

## Finish steps after Kira's sign-off (in order, as planned)
1. Fill `human_decision` / `reviewed_by` / `reviewed_at` in the three gen-v7 `review_log.csv` files; add the runs to
   `data/pilot/generated/APPROVED.md`.
2. `python scripts/build_input_set.py --set v5`
3. `python scripts/generate_context_data.py --set ctx_v3 --notes data/pilot/approved_v5 data/pilot/generated/smoke-1`
4. `python scripts/generate_brand.py --set brand_v5 --stage build --notes data/pilot/approved_v5 --notes data/pilot/generated/smoke-1`
5. Re-run step 3 (its MANIFEST reports goal vs brand_v5 NBRx).
6. Point the apps and scripts at approved_v5 / ctx_v3 / brand_v5 (`src/pfna/followups.py`, `src/pfna/context.py`,
   `app/command_center/cc_data.py`, `scripts/validate_data.py`, `run_insights.py`, `run_safety_screen.py`,
   `numbers_sheet.py`, About page). Eval stays on approved_v4: `src/pfna/crm.py` SOURCE_DIR and the frozen held-out
   score do not move.
7. `python scripts/validate_data.py` (0 errors), `pytest -q`.
8. Model runs on the Claude subscription (no API credits): `run_insights.py --backend claude-code`, then the safety
   screen on the new notes; then `python scripts/numbers_sheet.py`.
9. Tell Candis: the headline numbers change (doctors, notes, themes shown, territories).

## Same flow for every note (done 2026-12-11, Kira: "everything had a flow to it")
- Recommendation agent run on the 108 new notes: `runs/recommendation/batch-20261211-152507-field-v15` (prompt v15,
  claude-opus-5-5, claude-code backend), 108/108 complete. Field split: shown in the apps, never scored.
  Spot check: H053-N02 and H069-N03 routed to drug safety; H075's returned PA to the access team; H077-N02 treats the
  wrong-account fix as record-keeping.
- `scripts/audit_flow.py` (saved files only) → `docs/DATA_FLOW_AUDIT.md`: 292/292 on all 10 stages. Gaps it found and
  fixed: F2 cited only undated sources (now also S024 §5.3, all 7 plans); 108 notes without an agent run.
- NUMBERS.md re-run: safety forwarded within 24 h is now 11 of 17 (the agent's two new safety findings). pytest 426 passed.
- Presentation write-up: `docs/presentation/HOW_THE_DATA_WAS_MADE.md`.

## Final review before merge (2026-12-11, Kira: "make sure no loopholes were made")
- Two independent reviewers. data-reviewer on all 108 final notes: no blockers; 2 minor, both fixed: H062-N05,
  H064-N04, H067-N04 retagged nurse / advanced_practice_provider / office_staff (staff did the talking); H067-N02 no
  longer names a "manufacturer's support program" (only source S040 is undated). Kira approved the fix ("ok fix the
  error", relayed from her other session). Review logs, plan and brand anchor updated; physician speaker 65 of 108.
- Loophole reviewer: no blockers; 4 should-fix, all done:
  1. ctx_v3 and brand_v5 no longer build on the unreviewed smoke-1 run (8 CRM calls, doctors H013/H014). ctx_v1/ctx_v2
     unchanged. Forecast refactored like for like: brand_v5 / brand_v4 NBRx without H013/H014 = 1.7545 -> 130/137/144;
     market-potential index T01 26, T02 25 (= target count). 115 prescribers, 105 reported.
  2. audit_flow.py now requires the latest run per note to be complete, on prompt v15, to have seen the current text
     and speaker and nothing after the decision time; the insights run must match the notes file's sha256 (new
     `notes_sha256` in run_insights manifests). Reverse checks: every CRM call and every aligned or prescribing doctor
     traces back to the set. Tested on the old runs: it flagged exactly the 4 changed notes.
  3. Sign-off described as what it was: one batch approval after the reviewer passes (gen-v7-signoff.md,
     build_input_set.py comment).
  4. The facts stage is worded as the plan's facts; "What this audit does not prove" section added.
- Reran on the final text (subscription): agent `batch-20261211-160553-field-v15` 108/108 complete (safety: H053-N02,
  H069-N03); safety screen `20261211-160553-field-…` (94 none, 14 unclear); insights `20261211-160656-claude-code`
  (16 of 27 topics meet A14). Audit 292/292 on all 10 stages, reverse checks clean; pytest 426 passed.
- **Run-to-run variation (say it):** the insights rerun changed access themes on 13 notes and topics on 41 of 292;
  open/unknown access 21 -> 26, resolved 14 -> 12, revenue at risk $1,466,640 -> $1,815,840 (NUMBERS.md re-run).
  Some changes look wrong (H067-N04, a general who-to-call question, is now read as a barrier; H045-N02's first fill
  is no longer read as resolved). Not fixed here: this is what the field data review step is for.

## Earlier plan (kept for the record)
 (steps 3-5, not started)
1. Generate with `--backend claude-code` (Claude subscription, no API credits); brand data builds automatically.
2. Review: `data-reviewer` agent, then Kira signs off every record in `review_log.csv`.
3. Context set `ctx_v3`: T04-T09 in `territory_rules.yaml` for ctx_v3 only (ctx_v1/ctx_v2 must rebuild
   unchanged), plan-only target doctors for the new territories, market-potential indices and a district forecast
   rescaled by the same single-factor method as ctx_v2 (A#T7). `scripts/validate_data.py` lists R01-R03 by hand
   and needs R04-R09.
4. Input set `approved_v5` (approved_v4 stays as the record behind the frozen Dec 10 scores); point the apps at
   approved_v5 / ctx_v3 / the new brand set.
5. Re-run insights, the safety screen and recommendations for the new notes, then `scripts/numbers_sheet.py`.
   Headline numbers in NUMBERS.md, the memo, slides, notebook and demo script change.
6. Record A39 and the SPEC change following `docs/rules/SPEC_UPDATES.md` once approved.
