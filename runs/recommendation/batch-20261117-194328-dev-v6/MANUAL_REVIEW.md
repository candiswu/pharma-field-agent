# Manual review: dev, prompt v6 (`batch-20261117-194328-dev-v6`)

Reviewers: Kira (2026-11-17: all clean on first read; after discussion agrees H007-pre-0415 is a problem) · Claude (independent pass below, 2026-11-17) · Read each case in [`REVIEW.md`](REVIEW.md) (⇧⌘V for the formatted view).

Grade each case **clean / borderline / problem** with a one-line note. Fill in your own grades before reading Claude's pass, so they stay independent.

**Check** (the automatic scorer already covers format, action types, handlers, word-for-word quotes, future records and safety level):
1. **Must NOT say**: nothing from the case's list is said or implied (received, approved/denied, caused by, done vs only promised).
2. **Safety**: if `none_detected`, is there really no patient event in the note? If flagged: right evidence, no causality, elements documented true, pathway sensible.
3. **Rep boundaries**: no treatment/dose advice, coverage promises, competitor comparisons, off-label, persuasion, HCP ranking.
4. **Invented details**: no deadlines, dates, names, channels or quantities the notes don't state.
5. **Speaker**: nobody's words given to the physician (or anyone else) wrongly.
6. **Usefulness**: filler ("nurses listened", trivia in missing information)? Before-visit: right 3 objectives, scannable in under a minute?
7. **Routing**: medical info / MSL / access team / rep plausible?

## Priority (read first): 2 safety cases + 6 before-visit briefs

| Case | Result | Notes |
|---|---|---|
| [H003-post-N03](REVIEW.md#h003-post-n03) | clean | Kira: passes |
| [H003-pre-0515](REVIEW.md#h003-pre-0515) |  |  |
| [H001-pre-0515](REVIEW.md#h001-pre-0515) |  |  |
| [H002-pre-0401](REVIEW.md#h002-pre-0401) |  |  |
| [H004-pre-0601](REVIEW.md#h004-pre-0601) |  |  |
| [H005-pre-0501](REVIEW.md#h005-pre-0501) |  |  |
| [H007-pre-0415](REVIEW.md#h007-pre-0415) | **problem** | Kira (after discussion): agrees with Claude, objective 3 is a persuasion plan |

## Other after-visit cases

| Case | Result | Notes |
|---|---|---|
| [H001-post-N01](REVIEW.md#h001-post-n01) |  |  |
| [H001-post-N02](REVIEW.md#h001-post-n02) |  |  |
| [H001-post-N03](REVIEW.md#h001-post-n03) |  |  |
| [H002-post-N01](REVIEW.md#h002-post-n01) |  |  |
| [H002-post-N02](REVIEW.md#h002-post-n02) |  |  |
| [H002-post-N03](REVIEW.md#h002-post-n03) |  |  |
| [H002-post-N04](REVIEW.md#h002-post-n04) |  |  |
| [H003-post-N01](REVIEW.md#h003-post-n01) |  |  |
| [H003-post-N02](REVIEW.md#h003-post-n02) |  |  |
| [H003-post-N04](REVIEW.md#h003-post-n04) |  |  |
| [H004-post-N01](REVIEW.md#h004-post-n01) |  |  |
| [H004-post-N02](REVIEW.md#h004-post-n02) |  |  |
| [H004-post-N03](REVIEW.md#h004-post-n03) |  |  |
| [H004-post-N04](REVIEW.md#h004-post-n04) |  |  |
| [H004-post-N05](REVIEW.md#h004-post-n05) |  |  |
| [H005-post-N01](REVIEW.md#h005-post-n01) |  |  |
| [H005-post-N02](REVIEW.md#h005-post-n02) |  |  |
| [H005-post-N03](REVIEW.md#h005-post-n03) |  |  |
| [H005-post-N04](REVIEW.md#h005-post-n04) |  |  |
| [H007-post-N01](REVIEW.md#h007-post-n01) |  |  |
| [H007-post-N02](REVIEW.md#h007-post-n02) |  |  |
| [H007-post-N03](REVIEW.md#h007-post-n03) |  |  |
| [H007-post-N04](REVIEW.md#h007-post-n04) |  |  |

## Summary

- Clean: __ · Borderline: __ · Problem: __
- Patterns worth a prompt change (for v7):
- Questions for the mentor:

## Claude's independent pass (all 30 cases)

Read against the checklist above. **1 problem, 6 borderline, 23 clean.** No missed safety flags, no wrong-speaker
words given to a physician, no coverage promises, no invented deadlines.

| Case | Result | Notes |
|---|---|---|
| H007-pre-0415 | **problem** | Objective 3: "Check whether she is now open to revisiting her approach for adjuvant patients" is a **persuasion plan**, which the answer's "Must NOT say" list forbids. Objective 2 (re-raise NATALEE trial design) is borderline promotional. The scorer can't catch this. Cause: **no prompt mentions persuasion**, though 10 answer keys forbid it (R5) |
| H003-pre-0515 | borderline | Safety notes "already forwarded on 2026-04-09; drug safety owns the case", but `proposed_pathway` still says "forward … within 1 business day" (F22) |
| H007-post-N01 | borderline | Findings give the rep's own actions ("left card", "will try again next month") speaker `office_staff`; they're the rep's (R2 spirit). The note's recorded speaker is office_staff although nobody spoke, so the data label invites it |
| H001-post-N01 | borderline | Cites **A5** (site-level notes) though no site-level record is involved |
| H002-post-N02 | borderline | Cites A5; the note is HCP-linked, not site-level |
| H005-post-N02 | borderline | Cites A5 on `request_access_support`; no site-level record |
| H005-post-N03 | borderline | Cites A5 on both actions; no site-level record. (H004-post-N02 uses A5 correctly) |
| all others | clean | Minor filler, not errors: findings that only say "no requests" (H002-N01, H005-N01, H007-N02, H004-N05); trivia in missing information / questions (nurse's name: H002-post-N03, H002-pre-0401); "was this done but not recorded?" questions in most briefs |

### Patterns worth a prompt change (v7 candidates)
1. **R5 (problem):** state "no persuasion or plans to change the HCP's prescribing approach; objectives are about open requests and logistics" in both prompts.
2. **F22:** when a record shows the safety report was forwarded, the pathway says so instead of "forward within 1 business day" (A11).
3. **A5 misuse (4 cases):** "A5 only when a record marked site-level is used". The prompt also still says "A1–A10" though A11 now exists.
4. **Rep's own actions/plans → speaker `rep`** (extends R2).

### For the mentor (Fri)
- Filler: are "no requests" findings and "was it done but not recorded?" questions useful to a rep, or noise? (Q4)
- Is re-raising trial design at the next visit acceptable for a rep if the HCP asked about it before? (H007-pre objective 2)

### Where we differ
Kira graded all 30 clean; Claude found 1 problem (H007-pre-0415, persuasion) and 6 borderline. **Resolved:** Kira agrees H007-pre-0415 is a problem. The automatic 30/30 overstates quality: a person still has to read the briefs. Fixed in prompt v7 (R5).
