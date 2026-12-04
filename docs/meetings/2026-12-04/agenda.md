# Team + mentor meeting, Fri Dec 4: agenda

Kira · prepared Dec 3 · PR branch `kira/pilot-v5-feedback` · all data fictional
Candis · additions Dec 4, marked **(Candis)**; Kira's sections are unchanged · branch `candis/mini-crm`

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

## 1b. Live demo: the two apps are now connected (Candis, 5 min)

New since Dec 3 (SPEC v1.15, branch `candis/mini-crm`, built on top of `kira/pilot-v5-feedback`). One note, end to
end, on the laptop (script: `docs/worklog/2026-12-04_demo_walkthrough.md`):

1. **Rep writes a note** in the Rep Assistant (Log a call → Write a note). It is saved in a shared demo CRM exactly
   as written; reps submit, they don't edit the AI's output.
2. **The AI processes it live on the Claude API** in ~15–20 s, about $0.05 per note (Opus next steps, Haiku second
   safety check, Sonnet tags), with a hard **$1.00 demo cap inside our $5 allocation**.
3. **The rep's next steps are private**; the rep rates each one 👍/👎 with a reason. AI operations sees totals only.
4. **Safety never waits:** a flag is in the drug-safety queue at once.
5. **Field data review (new back-office role):** an insights analyst approves, corrects or rejects the AI's
   speaker, theme, topic and access status before the note reaches Brand insights or Field leadership. The reviewer
   sees the territory, **not the rep's name** (our privacy choice), and does not touch safety.
6. **Then the numbers move:** Field leadership's open access issues go up by one; Cost and scale and Quality show
   live cost, ratings and corrections.

Also: Today's Done / Handed off marks are saved as the rep's follow-up records; the demo database is copied from the
golden data and resets to the same start (golden data never changes). The generator brief now explains what each
app needs from the notes; generator prompt v7 is proposed, not active. Apps stay on `approved_v2` until the freeze.

**Housekeeping done (Candis, Dec 4):** repo down to 4 branches (`main`, `kira/pilot-v5-feedback`,
`kira/dashboard-v1.3`, `candis/mini-crm`); PRs #16 and #18 closed as replaced by #17 (#16's commit kept as tag
`archive/kira-app-feedback`); "Co-Authored-By: Claude" lines removed from all history (files, authors and dates
unchanged; backup kept). **Kira: re-download the repo before your next push.**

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

**Status (Candis):** item 4: PR #16 is already closed. Item 1: held-out review in progress, done before the
Sun Dec 6 deadline.

## 3. Questions for the mentor (10 min)

- **Q24:** a doctor's patient stopped a *competitor's* CDK4/6 inhibitor for a side effect. Does a Novartis rep
  report it, refer it elsewhere, or neither? (H022, scored as ambiguous until answered)
- **Q25:** "In general I see a lot of fatigue with CDK4/6 inhibitors." Is that forwarded to drug safety? (H032)
- Still open from earlier: Q9–11, 13–14, 16–21 (safety routing details, $ per patient, access role title, calls per
  week, revenue-at-risk formula, who works "incomplete" safety results, A31–A34).
- Professor's [CHECK] items: NATALEE side-effect stop rate; account-level carton visibility; Novartis educator title.

**Added (Candis), from the live demo:**

- **Reviewer privacy:** we hide the rep's name from the people who review notes so reps keep writing honest notes.
  Is that reasonable at a US company, or would data reviewers always see it?
- **Review rate:** the pilot reviews 100% of new notes. What rate would compliance accept later (e.g. only
  disagreements plus a sample)?
- **Live AI on the API:** each note runs on the Claude API with a hard cost cap and an audit ledger. Is that how a
  company would run it (vs. a vendor platform inside the CRM)?

## 4. Plan to Dec 15 (3 min)

| When | What |
|---|---|
| Fri Dec 4 (after meeting) | Freeze held-out answers (tag) → held-out run once → new eval-gate baseline → apps on approved_v3 (runbook: `docs/worklog/2026-12-04_freeze_runbook.md`) |
| Sat Dec 5 | Brand insights rerun; dashboard rebuilt from the new runs (`kira/dashboard-v1.3` + presenter's guide) |
| Sun Dec 6 | Held-out freeze deadline (roadmap) |
| Mon Dec 7 | Present the updated pilot |
| Dec 7–14 | Deploy both apps, demo script, 2 rehearsals, Q&A drill |
| Tue Dec 15 | Final presentation |

**Additions (Candis):** when the apps switch to `approved_v3` (Fri), the demo CRM switches with them (one line in
`src/pfna/crm.py`), so South / rep 3 appears in the live demo too. After #17 is merged, open a PR for
`candis/mini-crm` (its own 4 commits only). Multi-brand scoping and a hosted database are not built (known limits).
