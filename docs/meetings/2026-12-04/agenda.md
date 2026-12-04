# Team + mentor meeting, Fri Dec 4: agenda

Kira · prepared Dec 3 · PR branch `kira/pilot-v5-feedback` · all data fictional

## 1. Where we are (2 min)

Since the professor's review on Dec 2:

- **Data:** every professor flag addressed (36 notes, 3 events edited); Candis's 6 review fixes applied; gen-v5-1
  approved; **approved_v3** = 36 doctors, 144 notes, 30 follow-ups (South included). **brand_v3** fixes the Rx
  mismatches the professor found.
- **Apps:** Candis's redesign merged with brand_v3. Click-through of both apps: 95 screens, 0 errors today; 158
  screens, 0 errors on approved_v3 for all three reps.
- **Answers:** 125 reference answers drafted before any agent run (60 dev, 65 held-out), checked and independently
  reviewed. **Not frozen yet.**
- **First dev results on approved_v3 (101 cases):** prompt v11 **101/101**, v12 100/101; **0 missed and 0
  unnecessary safety flags**. The second safety check (rules + Haiku) also catches every flag (recall 1.0).
- **Trust fixes:** the held-out lock now checks each answer against the freeze; scores no longer change when answers
  are added; the apps never mix runs from two data sets.

## 2. Decisions for Candis (10 min)

1. **Held-out answers:** review `eval/answers/REVIEW_DRAFTS_PILOT_V5_HELDOUT.md` (decisions at the top: H022
   ambiguous, H032 also accepts "potential", H027 status, MI-only routing, 12 pre-call dates). Approve → we freeze.
2. **Prompt for the single held-out run:** v11 (101/101 dev, current default) or v12 (brand pack, 100/101).
   *Kira leans v11.*
3. **Eval-gate thresholds (A29)** and a new baseline on approved_v3 (old one has different case counts).
4. **PR:** merge `kira/pilot-v5-feedback` after the freeze; close PR #16 (all items done in the redesign).
5. **Brand pack approved materials:** notes now mention approved brochures, dosing cards and monitoring calendars;
   add them as generic material types (new A#)?
6. **pilot_v6** (pharmacists, group visits, NP prescribers, metastatic patients, messy notes): build it, or present
   it as known limits?

## 3. Questions for the mentor (10 min)

- **Q24:** a doctor's patient stopped a *competitor's* CDK4/6 inhibitor for a side effect. Does a Novartis rep
  report it, refer it elsewhere, or neither? (H022, scored as ambiguous until answered)
- **Q25:** "In general I see a lot of fatigue with CDK4/6 inhibitors." Is that forwarded to drug safety? (H032)
- Still open from earlier: Q9–11, 13–14, 16–21 (safety routing details, $ per patient, access role title, calls per
  week, revenue-at-risk formula, who works "incomplete" safety results, A31–A34).
- Professor's [CHECK] items: NATALEE side-effect stop rate; account-level carton visibility; Novartis educator title.

## 4. Plan to Dec 15 (3 min)

| When | What |
|---|---|
| Fri Dec 4 (after meeting) | Freeze held-out answers (tag) → held-out run once → new eval-gate baseline → apps on approved_v3 (runbook: `docs/worklog/2026-12-04_freeze_runbook.md`) |
| Sat Dec 5 | Brand insights rerun; dashboard rebuilt from the new runs (`kira/dashboard-v1.3` + presenter's guide) |
| Sun Dec 6 | Held-out freeze deadline (roadmap) |
| Mon Dec 7 | Present the updated pilot |
| Dec 7–14 | Deploy both apps, demo script, 2 rehearsals, Q&A drill |
| Tue Dec 15 | Final presentation |
