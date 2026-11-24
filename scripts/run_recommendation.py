"""Run the recommendation agent once and save the run to runs/recommendation/<run_id>/.

Backends (choose with --backend, or set PFNA_BACKEND in .env):
  mock         free; returns a canned answer for the Dr. Chen worked example (plumbing test only)
  claude-code  real model call through `claude -p` on the Claude subscription (no API credits)
  api          Anthropic API (needs credits; check runs/ cost logs and get approval first)

Examples:
  python scripts/run_recommendation.py --backend mock --mode post_interaction --hcp H001 \
      --decision-at 2026-05-04T16:00 --trigger N01
  python scripts/run_recommendation.py --backend mock --mode pre_call --hcp H001 \
      --decision-at 2026-05-15T08:00
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.model_client import MockClient  # noqa: E402
from pfna.retrieval import load_events, load_notes  # noqa: E402
from pfna.runner import run_request  # noqa: E402

FIXTURES = ROOT / "src/pfna/fixtures"


# Pinned model for the subscription backend (P7): without --model the CLI uses its own default,
# which can change between runs and silently break comparisons. Change it on purpose, in one place.
DEFAULT_CC_MODEL = "claude-opus-5-5"


def build_client(backend: str, mode: str, model: str | None = None, guard=None):
    if backend == "mock":
        return MockClient((FIXTURES / f"mock_{mode}.json").read_text(encoding="utf-8"))
    if backend == "claude-code":
        from pfna.claude_code_client import ClaudeCodeClient

        return ClaudeCodeClient(model=model or os.environ.get("PFNA_CC_MODEL") or DEFAULT_CC_MODEL)
    if backend == "api":
        # Budget-controlled: reserved and logged in runs/budget/ledger.jsonl (docs/BUDGET.md).
        from pfna.budgeted_client import BudgetedAnthropicClient

        if guard is None:
            raise SystemExit("api backend needs a budget guard (run_id + phase)")
        return BudgetedAnthropicClient(guard, "recommendation", model=model)
    raise SystemExit(f"unknown backend {backend!r}")


def site_for(hcp_id: str, hcps_csv: Path) -> str:
    with hcps_csv.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["hcp_id"] == hcp_id:
                return row["site_id"]
    raise SystemExit(f"HCP {hcp_id} not found in {hcps_csv}")


def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--mode", required=True, choices=["post_interaction", "pre_call"])
    ap.add_argument("--hcp", required=True, help="HCP ID, e.g. H001")
    ap.add_argument("--decision-at", required=True, help="ISO time, e.g. 2026-05-04T16:00")
    ap.add_argument("--trigger", help="triggering note ID (post_interaction only)")
    ap.add_argument("--backend", choices=["mock", "claude-code", "api"],
                    default=os.environ.get("PFNA_BACKEND", "mock"))  # fmt: skip
    ap.add_argument("--data-dir", default=str(ROOT / "data/pilot"),
                    help="folder with notes.csv, followup_events.csv, hcps.csv")  # fmt: skip
    ap.add_argument("--prompt-version", default="v11")
    ap.add_argument("--max-attempts", type=int, default=2)
    ap.add_argument("--retries", type=int, default=2,
                    help="re-send a failed model call (timeout/rate limit) up to N times")  # fmt: skip
    ap.add_argument("--model", help=f"exact model ID (claude-code default: {DEFAULT_CC_MODEL}; "
                    "api default: config/budget.yaml calls.recommendation.model)")  # fmt: skip
    ap.add_argument("--phase", default="recommendation_eval",
                    help="budget phase in config/budget.yaml (api backend only)")  # fmt: skip
    args = ap.parse_args()

    from pfna.budget import BudgetGuard, BudgetStop

    guard = None
    if args.backend == "api":
        guard = BudgetGuard(f"single-{datetime.now():%Y%m%d-%H%M%S}", args.phase)
        args.retries = 0  # the budgeted client retries only "not processed" errors itself

    data = Path(args.data_dir)
    try:
        record = _run(args, data, guard)
    except BudgetStop as e:
        raise SystemExit(f"Stopped by the budget controls: {e}") from e
    return _report(record, args)


def _run(args, data: Path, guard):
    return run_request(
        mode=args.mode,
        hcp_id=args.hcp,
        site_id=site_for(args.hcp, data / "hcps.csv"),
        decision_at=datetime.fromisoformat(args.decision_at),
        notes=load_notes(data / "notes.csv"),
        events=load_events(data / "followup_events.csv"),
        client=build_client(args.backend, args.mode, args.model, guard),
        trigger_note_id=args.trigger,
        prompt_version=args.prompt_version,
        max_attempts=args.max_attempts,
        call_retries=args.retries,
        backend=args.backend,
        runs_dir=ROOT / "runs/recommendation",
    )


def _report(record, args) -> int:
    print(f"Run {record.run_id}: {record.status.value} "
          f"({record.usage.get('attempts')} attempt(s), backend {args.backend})")  # fmt: skip
    print(f"Inputs: {', '.join(record.input_record_ids) or '(none)'}")
    if record.validation_errors:
        print("Validation errors (shown as 'analysis incomplete - review required'):")
        for e in record.validation_errors:
            print(f"  - {e}")
    if record.result is not None:
        print(record.result.model_dump_json(indent=2, exclude_none=True))
    print(f"Saved to runs/recommendation/{record.run_id}/")
    return 0 if record.status.value == "complete" else 1


if __name__ == "__main__":
    raise SystemExit(main())
