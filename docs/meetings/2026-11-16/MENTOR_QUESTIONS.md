# Mentor questions — Mon Nov 16

> **Archived record of the Nov 16, 2026 mentor meeting.** Kept as written; parts are out of date
> (e.g. prompt versions and test counts). Current docs: `docs/PROJECT_GUIDE.md` and
> `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`. Open questions now live in `docs/ASSUMPTIONS.md`.


Goal: get answers we can act on this week. Each question points at a real output to show, so the
mentor judges something concrete instead of answering in general. Write the answer next to each
question during the meeting; we'll turn answers into spec/assumption updates afterwards.

**If time is short, ask the five ★ questions first.**

## What to show first (1 min)
- Open **`docs/synthetic_data/PILOT_NOTES.md`**: all approved notes in one place (final text after human review).
- Where we are: 8 histories (H002–H009, 40 notes and follow-ups) generated, checked by an AI
  reviewer and an independent review agent, and human-approved. All five use-case themes are
  covered (safety, access, competitors, unclear, efficacy). H010 (a second competitor case) is drafted.

## 1. Do the notes look real?
1. ★ **[Show H003-N01 to N04]** "If a rep handed you these notes, would anything make you think they
   weren't written by a rep? What's the first thing that looks off?"
2. "Are they the right length and detail? Do real reps write less (fragments, abbreviations) or more?"
3. "Do reps actually write down who said it (nurse vs. physician vs. coordinator), or do they
   usually just write 'Dr. X's office'?"
4. "Would a rep record a follow-up like H003-E02 ('forwarded to the safety review route') as its
   own CRM entry, or only mention it inside the note?"

## 2. What can a rep see and do? (assumptions A1, A2)
5. ★ **[Show docs/ASSUMPTIONS.md A1]** "Is it right that a rep sees only their own notes, their own
   follow-ups, and what the office tells them — not patient-support or medical-team records?"
6. **[Show H004-N03 vs N04: navigator says 'taken care of', coordinator says 'still waiting']** "When
   staff contradict each other like this, what would a good rep do next — ask, check with the access
   contact, or wait?"
7. "When an access request goes quiet for months (H008), is checking on it a reasonable
   recommendation, or would that be overstepping?"
8. "What must a rep never say about coverage or cost? Any exact phrases to avoid?"

## 3. Medical questions and safety (A3, A4, A6)
9. ★ **[Show H003-N03: nurse mentions a patient's elevated liver tests in passing]** "Is
   'surface it immediately and route to the designated safety review' the right behavior? What
   details would the safety team need that our output should list as missing?"
10. **[Show H006-N03: unclear if the nurse means a real patient]** "Should an *unclear* case be
    treated the same as a clear one, or labeled differently?"
11. "Is a medical-information request the right path for an off-scope question (H003-N02), or would
    some go to an MSL? Where's the line?"
12. "Is there a pharmacovigilance reviewer who could check our safety cases? If not, is it OK to
    report safety results as 'not expert-validated'?"

## 4. Competitors (new)
13. ★ **[Show H009-N01 to N04]** "When a doctor says she mostly uses abemaciclib, what would a rep
    realistically do — nothing, plan a follow-up, or something else? What should our tool never
    suggest?"
14. "Is a manufacturer source acceptable for 'there are two approved adjuvant options', or do we
    need a neutral one? Should competitor notes avoid all safety language?"

## 5. How to judge the output
15. ★ "For one note, what would make a recommendation *useful* to a rep, versus just correct?
    (e.g. saves time before a call, catches a missed request, catches safety info)"
16. "Which mistake is worst: a missed safety item, a wrong speaker, a made-up outcome, or a useless
    recommendation? We'll weight our evaluation that way."
17. "Would you be willing to review ~10 held-out answers before Dec 6 so our evaluation isn't graded
    only by us?"

## 6. Progress and scope
18. "Is a 'pre-call brief' (what to know before the next visit) as valuable as the after-visit
    recommendations, or should we focus on one for Dec 15?"
19. "What would you need to see on Dec 15 to call this a success?"
20. "Is there anything in scope we should cut, or anything missing that a reviewer would expect?"

## After the meeting
- Assumption answers (A1–A6 at the time; now A1–A10) → `docs/rules/SPEC_UPDATES.md`: bump the spec version and mark each `confirmed`/`revised`.
- Realism feedback → edits to `data/scenarios/*.yaml` designs and the generator prompt.
- Answers to 15–17 → evaluation metrics in SPEC §10.
