# Plan to December 15 (both modes + held-out eval)

> **Superseded on 2026-11-24 by `docs/ROADMAP_V2.md` (SPEC v1.12).** Kept as the record of the original plan.

Written Sun Nov 15, 2026; status updated Tue Nov 17. Presentation: Tue Dec 15, noon. About 4 weeks, with Thanksgiving (Nov 26) in week 2.
This is tight, so every week ends with a **demo-able checkpoint**, and cut lines are decided now.

**Status, Nov 17.** Week-1 and week-2 data work is done early: 8 pilot histories (H002–H009) are
generated, reviewed and approved, and the first mentor meeting happened Nov 16. The recommendation
agent runs end to end on branch `candis/recommendation-agent` (dev and held-out evaluation done there).
Model calls use Claude Code headless mode on the subscription until API credits exist (SPEC v1.3).
Scope added Nov 17 (SPEC v1.5): a **dollar dashboard** is required and **brand/claims data** is
recommended.

Suggested owners for a team of four: **R** research & data · **B** backend/validation · **D** dashboard · **E** evaluation.

| Week | Goal | Checkpoint (done = ...) |
|---|---|---|
| 1 · Nov 16–22 | Unblock + one real call | Mentor questions sent Mon (R). Source register with dated rows (R, `researcher` subagent). Coverage proposal: ~8–10 HCP histories × 3–6 notes (R+E). Schemas frozen from worked example (B). Post-interaction prompt v0 runs on the §9 example through the API, validated and saved to `runs/` (B). |
| 2 · Nov 23–29 | Pilot data + first screen | `scripts/generate_notes.py` produces pilot histories with full logging (R+B). `data-reviewer` subagent + human review of every pilot note (R+E). Dev-split eval answers written (E). Streamlit post-interaction view showing findings, evidence, safety, incomplete states (D). |
| 3 · Nov 30–Dec 6 | Pre-call mode + baseline | Pre-call brief from the same records, ≤3 objectives (B+D). Rule-based baseline (E). Iterate on dev cases. **Freeze held-out answers by Sun Dec 6** before looking at test outputs (E). *Pilot: held-out answers for H006, H008, H009 frozen Nov 17 (tag `eval-freeze-20261117`) for the Fri Nov 20 mentor review; Dec 6 applies to the final dataset.* |
| + (from v1.5) | Dollar dashboard + brand data | Dollar view on the dashboard from a labeled, adjustable model (`docs/DOLLAR_MODEL.md`, A10) (D+E). Synthetic brand/claims data (A9) if time allows, evaluated with and without it (R+B). |
| 4 · Dec 7–13 | Evaluate + demo | Held-out run; metrics from SPEC §10; cost/latency per result (E). Optional 2-model comparison under the spend cap (B). Demo script + mentor overview (all). Dec 14: buffer. |

## Cut lines (drop in this order if behind)
1. Brand/claims data (A9) → describe as future work (recommended, not required).
2. Second-model comparison → report one model.
3. Timed human exercise → describe as future work.
4. Pre-call clarification questions → keep recap + outstanding items + objectives.
5. Pilot size → fewer histories, but keep at least one each of: routine, ambiguous, mixed-issue, safety, stale/conflicting status.

## Never cut
Date filtering, hidden-answer exclusion, evidence validation, incomplete states, separate safety result,
labeled assumptions. These are what make the demo credible.
