# Cost report: smoke-1

Phase `generation_smoke`, pricing 2026-11-22. Ledger: estimated **gross list-price** cost of calls made through this app.

## Work

- Histories attempted: 2; completed: 2; passing checks: 2
- Records exported for review: 12; accepted/edited by a person: 0; awaiting human review: 12
- Statuses: H013 needs_human_review, H014 passed

## Spend (gross, list price)

| Stage | USD |
|---|---|
| generation | $0.0825 |
| research | $0.0000 |
| validation | $0.0411 |
| repair | $0.0000 |
| **total** | **$0.1236** |

- Calls settled: 4; released (not processed): 0; uncertain: 0; still held: $0.0000
- Cost per completed history: $0.0618
- Cost per accepted note: not yet available (no human decisions recorded)
- Remaining in phase `generation_smoke`: $1.8764; allocation remaining: $4.8764

## Billing reconciliation

- **Not reconciled yet.** Compare with the Console Usage/Cost page (a few hours' delay), then `python scripts/budget.py provider-total --run ...`.

## Next batch estimate

- 6 histories at the observed $0.0618 per completed history: about $0.3709. Run `budget.py estimate generation` for the worst-case reservation, which is what the limits are checked against.
