---
name: update-spec
description: Record an agreed decision or answered open question in docs/SPEC.md and docs/ASSUMPTIONS.md with a version bump and change note. Use when Candis, the team, or the mentor settles something.
---

# Updating the spec

1. Confirm the decision is actually agreed (by Candis/team, or the mentor for domain rules). If it's only Claude's proposal, label it **Proposed** and don't change agreed sections.
2. Bump the version in the `### Change log` at the top of `docs/SPEC.md` (v1.1 → v1.2), dated, with who decided and what changed.
3. Edit the affected section(s) in place; keep the open-questions table (§12) in sync.
4. If an assumption `A#` was confirmed or revised, update its row in `docs/ASSUMPTIONS.md` (status, who, date) and search code/prompts/answers for that ID: `grep -rn "A#" src prompts eval`.
5. If schemas change, update `src/pfna/schemas.py` and the invariant tests in the same change.
