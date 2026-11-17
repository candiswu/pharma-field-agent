# Plan to December 15 (both modes + held-out eval)

Today: Sun Nov 15, 2026. Presentation: Tue Dec 15, noon. About 4 weeks, with Thanksgiving (Nov 26) in week 2.
This is tight, so every week ends with a **demo-able checkpoint**, and cut lines are decided now.

Suggested owners for a team of four: **R** research & data · **B** backend/validation · **D** dashboard · **E** evaluation.

| Week | Goal | Checkpoint (done = ...) |
|---|---|---|
| 1 · Nov 16–22 | Unblock + one real call | Mentor questions sent Mon (R). Source register with dated rows (R, `researcher` subagent). Coverage proposal: ~8–10 HCP histories × 3–6 notes (R+E). Schemas frozen from worked example (B). Post-interaction prompt v0 runs on the §9 example through the API, validated and saved to `runs/` (B). |
| 2 · Nov 23–29 | Pilot data + first screen | `scripts/generate_notes.py` produces pilot histories with full logging (R+B). `data-reviewer` subagent + human review of every pilot note (R+E). Dev-split eval answers written (E). Streamlit post-interaction view showing findings, evidence, safety, incomplete states (D). |
| 3 · Nov 30–Dec 6 | Pre-call mode + baseline | Pre-call brief from the same records, ≤3 objectives (B+D). Rule-based baseline (E). Iterate on dev cases. **Freeze held-out answers by Sun Dec 6** before looking at test outputs (E). *Pilot: held-out answers for H006, H008, H009 frozen Nov 17 (tag `eval-freeze-20261117`) for the Fri Nov 20 mentor review; Dec 6 applies to the final dataset.* |
| 4 · Dec 7–13 | Evaluate + demo | Held-out run; metrics from SPEC §10; cost/latency per result (E). Optional 2-model comparison under the spend cap (B). Demo script + mentor overview (all). Dec 14: buffer. |

## Cut lines (drop in this order if behind)
1. Second-model comparison → report one model.
2. Timed human exercise → describe as future work.
3. Pre-call clarification questions → keep recap + outstanding items + objectives.
4. Pilot size → fewer histories, but keep at least one each of: routine, ambiguous, mixed-issue, safety, stale/conflicting status.

## Never cut
Date filtering, hidden-answer exclusion, evidence validation, incomplete states, separate safety result,
labeled assumptions. These are what make the demo credible.
