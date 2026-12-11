# Budget controls for paid Claude API calls

Status: November 22, 2026 · branch `candis/budget-controls` · **paid calls are OFF** until the
project owner sets an allocation in `config/budget.yaml`.

This covers every call made with `--backend api` (synthetic-data generation, its model review, and
the recommendation agent). The `claude-code` backend runs on the Claude subscription, not API credits,
and is not counted here; `mock` is free.

## The rules, in one minute

| Rule | How it is enforced |
|---|---|
| No allocation set → no paid calls | `allocation_usd: null` in `config/budget.yaml`; every reservation is refused |
| Reserve before every request | upper bound = input estimate × input price + `max_tokens` × output price + paid tools (none enabled). Opus 5.5 thinking is billed as output and counts toward `max_tokens` |
| Refuse if it would exceed a limit | per run, per phase, total allocation, and protected reserves for other phases (e.g. recommendation-agent evaluation) |
| Settle with real usage | uncached input, cache writes (5 min / 1 h), cache reads, output and web searches each priced once, at the pricing version recorded with the entry |
| No hidden retries | the SDK is created with `max_retries=0`; the app retries only when the API says it did not process the request (rate limit with `retry-after`, 529 overloaded), at most 2 times, each with a new reservation |
| Uncertain = stop | a timeout, connection error or other 5xx keeps its reservation held, stops the run, and blocks all new paid calls until a person reconciles it |
| Spend-limit errors stop the run | organization/workspace limits you set (HTTP 400) and tier caps (HTTP 429 without `retry-after`) |
| Sequential only | `--workers` is ignored for `--backend api` |
| Bounded work | at most 2 generation attempts × 2 review rounds per history; at most 1 repair per recommendation case; all counted in the same phase |
| No model switching | no `fallbacks` parameter (a refusal never moves the call to another, possibly pricier, model); no `temperature` (Opus 5.5 rejects it) |
| Resume without regenerating | each finished history is checkpointed (`result.json`); `--run-id X --resume` skips it |
| Old unbudgeted client retired | `pfna.model_client.AnthropicClient` now refuses to construct |

## Live demo phase (SPEC v1.15)

`live_demo`: **$50.00**, raised by Candis on 2026-12-11 (was $1.00, set 2026-12-04 inside the $5 allocation). The allocation rose by the same amount, from $5 to **$55**, so data generation keeps its own limits.
Used only by the Rep Assistant's "Write a note" (`src/pfna/live.py`): per note one Opus call (next steps,
`recommendation`), one Haiku call (`safety_screen`) and one Sonnet call (`insight_tags`), plus at most one repair
each. Measured about $0.04–0.08 per note, so the phase covers several hundred demo notes. Reservations are released as
each call settles. The allocation is a **lifetime** cap for this app, not a monthly or daily one; the Console's
organization spend limit (below) is the monthly one.

## Files

| Path | What it is |
|---|---|
| `config/budget.yaml` | Allocation, phase limits, protected reserve, run limit, per-call model / `max_tokens` / effort. Committed; no secrets |
| `config/pricing.yaml` | List prices from the official pricing page, versioned by date |
| `runs/budget/ledger.jsonl` | Append-only ledger: `reserve`, `settle`, `release`, `uncertain`, `reconcile`, `provider_total` events. Commit it as spend evidence |
| `src/pfna/budget.py` | Pricing, config, ledger (file-locked), `BudgetGuard`, `reconcile` |
| `src/pfna/budgeted_client.py` | The only paid API client: reserve → call → settle / release / mark uncertain |
| `scripts/budget.py` | `estimate`, `status`, `report`, `reconcile`, `provider-total` (none of these call the API) |
| `tests/test_budget.py` | 27 tests with a fake API client; no paid calls |

Every ledger entry records run, phase, stage, case label, model, time, reservation, input upper
bound, `max_tokens`, pricing version, and on settle the request ID, usage (with cache tokens),
latency, stop reason and actual cost.

## A $5 cap for everyone, from anywhere (set in the Console)

The app's ledger (`config/budget.yaml`, $5 total) only sees calls made through this repo on one
machine. To cap **every** API call in the organization (every teammate, every API key, every machine,
the Console playground, Claude Code signed in with a Console account) the limit has to be set on
Anthropic's side. Only an organization admin can do this, in the Console:

1. **Organization spend limit: $5.** Console → Settings → Spend limits
   (`platform.claude.com/settings/spend-limits`) → Monthly spend limit → Set limit → `5`.
   When usage reaches it, every API request in the organization returns HTTP 400 ("You have reached
   your specified API usage limits") until the limit is raised or the month ends.
2. **Auto-reload off** (Console → Billing). With prepaid credits and no auto-reload, the credit
   balance is a second ceiling.
3. **Only the people and keys that need it.** Console → API keys: remove keys nobody uses; each
   teammate who makes paid calls uses a key in this organization (keys in someone's *personal*
   organization are billed and capped there, not here).
4. Optional: a dedicated workspace for this project with its own spend limit, for per-project
   tracking. The organization limit above still applies to everything.

What it does **not** cover, and why that's fine or needs care:
- **It's a monthly limit.** It resets at 00:00 UTC on the 1st, so on December 1 another $5 becomes
  available. Lower or remove it then if the project shouldn't spend more.
- **The Claude subscription** (`--backend claude-code`, claude.ai) is billed separately and costs no
  API credits; the API limit doesn't apply to it.
- **Other organizations.** A teammate using their own Anthropic account is capped by their own
  account's settings, not this one.
- **Timing.** The docs don't say how quickly a spend limit is enforced relative to in-flight requests,
  so treat it as the backstop and keep the app's own cap (`config/budget.yaml`), which reserves each
  call's worst case before sending it, as the first layer.

## Before any paid run

1. **Confirm the real remaining allocation** in the Console (Billing). The advertised credit amount
   is not the remaining balance.
2. **Know who shares the credit pool.** Every API key in the organization, the Console playground,
   and Claude Code signed in with a Console account (or run with `ANTHROPIC_API_KEY` exported) draw
   from the same pool. The local ledger only sees calls made through this app.
3. **Set the second layer in the Console:** a dedicated workspace for this project with its own API
   key and a workspace spend limit (a limit on the *default* workspace may not stop playground or
   Claude Code usage), an organization spend limit set low, and **auto-reload off** on the Billing page.
4. **Fill in `config/budget.yaml`** with the approved numbers (allocation, phase limit, run limit,
   protected reserve) and commit that change, so the decision is recorded.
5. **Estimate:** `python scripts/budget.py estimate generation --plan data/scenarios/<plan>.yaml --history ...`
   Shows calls, input upper bounds, output caps, worst-case reservation and a "likely" figure.

## Running and resuming

```bash
python scripts/generate_notes.py --backend api --phase generation_smoke \
    --plan data/scenarios/<plan>.yaml --run-id smoke-1
python scripts/budget.py status
python scripts/generate_notes.py --backend api --phase generation_smoke --plan ... --run-id smoke-1 --resume
python scripts/run_eval_cases.py --split dev --backend api --phase recommendation_eval
```

Exit code 2 means the budget controls stopped the run; finished work is saved.

## When a call is uncertain

1. `python scripts/budget.py status` lists the unresolved reservation.
2. Check the Console Usage page (data can lag by minutes to hours) for a request at that time.
3. Record what you found:
   `python scripts/budget.py reconcile --reservation r-... --not-billed --note "..." --by <name>` or
   `... --actual-usd 0.031 --note "..." --by <name>`.
4. Rerun with `--resume`. Nothing is rerun automatically.

## Report and reconciliation

`python scripts/budget.py report --run smoke-1 --next-histories 6` writes
`runs/generation/smoke-1/COST_REPORT.md`: histories attempted / completed / passing checks, records
accepted by a person, spend by generation / research / validation / repair, cost per completed
history and per accepted note, remaining phase budget, unresolved or over-reservation entries, and a
revised estimate for the next batch.

The ledger shows **gross list-price cost**. Record what the provider reports with
`python scripts/budget.py provider-total --run smoke-1 --gross-usd ... --credits-usd ... --cash-usd ... --by <name>`
so the report separates gross usage, promotional credits consumed and cash charged, and shows the
difference from the ledger.

## Known limits

- The input estimate is a deliberate overestimate (2 bytes per token), so reservations err high.
- The ledger is per clone: two teammates running paid calls from different machines each see only
  their own entries. Run paid calls from one place, or rely on the Console workspace limit.
- Prices change; add a new version in `config/pricing.yaml` rather than editing an old one.
