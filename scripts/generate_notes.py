"""Generate synthetic rep notes from a scenario plan.

Backends (choose with --backend, or set PFNA_BACKEND in .env):
  mock         free; hand-written fixture text, no model calls
  claude-code  real model calls via `claude -p`, using your Claude subscription (no API credits)
  api          real model calls via the Anthropic API (needs API credits). Budget-controlled:
               every call is reserved in runs/budget/ledger.jsonl first and refused if it would
               exceed config/budget.yaml; sequential only; stops on any uncertain outcome.
               Estimate first: python scripts/budget.py estimate generation --plan ... (docs/BUDGET.md)

Examples
  python scripts/generate_notes.py --backend mock
  python scripts/generate_notes.py --backend claude-code --history H002   # one history
  python scripts/generate_notes.py --backend claude-code                   # all of pilot_v1 (H002-H004)
  python scripts/generate_notes.py --backend claude-code \
      --plan data/scenarios/pilot_v2.yaml --history H010                 # a history from another plan
  python scripts/generate_notes.py --dry-run --history H003               # what the model sees
  python scripts/generate_notes.py --backend api --phase generation_smoke \
      --plan data/scenarios/<plan>.yaml --run-id smoke-1                   # paid, after approval
  python scripts/generate_notes.py --backend api --phase generation_smoke --run-id smoke-1 --resume

Outputs: runs/generation/<run_id>/ (raw, manifest, SUMMARY.md with hidden intent) and
data/pilot/generated/<run_id>/ (runtime CSVs + review_log.csv only). A run becomes data only after
human review; approved runs are listed in data/pilot/generated/APPROVED.md.
Guide: docs/synthetic_data/SYNTHETIC_DATA_AGENT.md
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna_gen.pipeline import run_pipeline  # noqa: E402
from pfna_gen.plan import generator_view, load_plan, missing_use_cases, plan_warnings  # noqa: E402


def build_clients(backend: str, run_id: str | None = None, phase: str | None = None):
    if backend == "mock":
        from pfna_gen.mock import MockGenerator, MockReviewer

        return MockGenerator(), MockReviewer()

    if backend == "claude-code":
        from pfna.claude_code_client import ClaudeCodeClient

        gen_model = os.environ.get("PFNA_CC_GEN_MODEL") or os.environ.get("PFNA_CC_MODEL")
        rev_model = os.environ.get("PFNA_CC_REVIEW_MODEL") or os.environ.get("PFNA_CC_MODEL")
        return ClaudeCodeClient(gen_model), ClaudeCodeClient(rev_model)

    if backend == "api":
        from pfna.budget import BudgetGuard
        from pfna.budgeted_client import BudgetedAnthropicClient

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("Set ANTHROPIC_API_KEY in .env first (never export it in your shell).")
        guard = BudgetGuard(run_id, phase)
        return (
            BudgetedAnthropicClient(guard, "generation"),
            BudgetedAnthropicClient(guard, "generation_review"),
        )

    raise SystemExit(f"unknown backend {backend!r}")


def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--plan", default=str(ROOT / "data/scenarios/pilot_v1.yaml"))
    ap.add_argument("--history", action="append", help="history id (repeatable); default: all")
    ap.add_argument("--backend", choices=["mock", "claude-code", "api"],
                    default=os.environ.get("PFNA_BACKEND", "claude-code"))  # fmt: skip
    ap.add_argument("--mock", action="store_true", help="shortcut for --backend mock")
    ap.add_argument("--dry-run", action="store_true", help="print generator input and exit")
    ap.add_argument("--max-attempts", type=int, default=2)
    ap.add_argument("--phase", default="generation_smoke",
                    help="budget phase in config/budget.yaml (api backend only)")  # fmt: skip
    ap.add_argument("--run-id", help="run ID (needed with --resume); default: a timestamp")
    ap.add_argument("--resume", action="store_true",
                    help="continue --run-id; finished histories are kept, not regenerated")  # fmt: skip
    ap.add_argument(
        "--no-brand",
        action="store_true",
        help="skip the brand step (by default brand data is built on top of the new notes)",
    )
    ap.add_argument("--workers", type=int, default=1,
                    help="histories to generate at once (default 1; 3-4 speeds up multi-history plans)")  # fmt: skip
    args = ap.parse_args()
    backend = "mock" if args.mock else args.backend

    plan = load_plan(Path(args.plan))  # validates the plan before anything else
    if gaps := missing_use_cases(plan):
        print(f"Note: this plan has no history tagged for use case(s): {', '.join(gaps)}")
    for w in plan_warnings(plan):
        print(f"Note: {w}")
    if args.dry_run:
        for h in plan["histories"]:
            if not args.history or h["history_id"] in args.history:
                print(json.dumps(generator_view(plan, h), indent=1, ensure_ascii=False))
        return 0

    from datetime import datetime

    from pfna.budget import BudgetStop, effective_workers

    if args.resume and not args.run_id:
        raise SystemExit("--resume needs --run-id")
    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S") + (
        "-mock" if backend == "mock" else ""
    )
    workers = effective_workers(backend, args.workers)
    if workers != args.workers:
        print("Paid API backend: running one history at a time (--workers ignored).")
    gen, rev = build_clients(backend, run_id, args.phase)
    print(f"Backend: {backend}. Generating...")
    try:
        out = run_pipeline(
            Path(args.plan), gen, rev, history_ids=args.history, max_attempts=args.max_attempts,
            is_mock=backend == "mock", backend=backend, workers=workers, run_id=run_id,
            resume=args.resume,
        )  # fmt: skip
    except BudgetStop as e:  # e.g. refused before the first call
        raise SystemExit(f"Stopped by the budget controls: {e}") from e
    print(f"Run {out['run_id']}")
    for hid, h in out["manifest"]["histories"].items():
        print(f"  {hid}: {h['status']} (attempts: {h['attempts']})")
    t = out["manifest"]["totals"]
    print(f"  calls={t['calls']} tokens in/out={t['input_tokens']}/{t['output_tokens']}")
    print(f"Summary: {out['summary_path']}")
    stopped = any(h["status"] == "stopped_budget" for h in out["manifest"]["histories"].values())
    if not args.no_brand and not stopped:
        # Brand step (SPEC v1.11): read the new notes, then build aligned brand data on top of them.
        import subprocess

        brand_backend = {"mock": "rules"}.get(backend, backend)
        cmd = [sys.executable, str(ROOT / "scripts/generate_brand.py"), "--set", f"brand-{out['run_id']}",
               "--notes", f"data/pilot/generated/{out['run_id']}", "--backend", brand_backend,
               "--phase", args.phase]  # fmt: skip
        print("Brand step: " + " ".join(cmd[1:]))
        if subprocess.run(cmd, cwd=ROOT).returncode != 0:
            print("Brand step FAILED; the notes are saved. Rerun the command above after fixing.")
    if any(h["status"] == "stopped_budget" for h in out["manifest"]["histories"].values()):
        print(
            "STOPPED by the budget controls (see error.txt in the stopped history). Finished "
            "histories are saved; after reconciling, rerun with --run-id ... --resume."
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
