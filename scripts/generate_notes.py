"""Generate synthetic rep notes from a scenario plan.

Backends (choose with --backend, or set PFNA_BACKEND in .env):
  mock         free; hand-written fixture text, no model calls
  claude-code  real model calls via `claude -p`, using your Claude subscription (no API credits)
  api          real model calls via the Anthropic API (needs API credits)

Examples
  python scripts/generate_notes.py --backend mock
  python scripts/generate_notes.py --backend claude-code --history H002   # one history
  python scripts/generate_notes.py --backend claude-code                   # all of pilot_v1 (H002-H004)
  python scripts/generate_notes.py --backend claude-code \
      --plan data/scenarios/pilot_v2.yaml --history H010                 # a history from another plan
  python scripts/generate_notes.py --dry-run --history H003               # what the model sees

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
from pfna_gen.plan import generator_view, load_plan, missing_use_cases  # noqa: E402


def build_clients(backend: str):
    if backend == "mock":
        from pfna_gen.mock import MockGenerator, MockReviewer

        return MockGenerator(), MockReviewer()

    if backend == "claude-code":
        from pfna.claude_code_client import ClaudeCodeClient

        gen_model = os.environ.get("PFNA_CC_GEN_MODEL") or os.environ.get("PFNA_CC_MODEL")
        rev_model = os.environ.get("PFNA_CC_REVIEW_MODEL") or os.environ.get("PFNA_CC_MODEL")
        return ClaudeCodeClient(gen_model), ClaudeCodeClient(rev_model)

    if backend == "api":
        from pfna.model_client import AnthropicClient

        base = os.environ.get("PFNA_MODEL")
        gen_model = os.environ.get("PFNA_GEN_MODEL") or base
        rev_model = os.environ.get("PFNA_REVIEW_MODEL") or base
        if not gen_model or not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit(
                "Set ANTHROPIC_API_KEY and PFNA_MODEL (or PFNA_GEN_MODEL) in .env first."
            )
        temp = os.environ.get("PFNA_GEN_TEMPERATURE")
        gen = AnthropicClient(gen_model, max_tokens=4000, temperature=float(temp) if temp else None)
        return gen, AnthropicClient(rev_model, max_tokens=3000, temperature=0)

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
    ap.add_argument("--workers", type=int, default=1,
                    help="histories to generate at once (default 1; 3-4 speeds up multi-history plans)")  # fmt: skip
    args = ap.parse_args()
    backend = "mock" if args.mock else args.backend

    plan = load_plan(Path(args.plan))  # validates the plan before anything else
    if gaps := missing_use_cases(plan):
        print(f"Note: this plan has no history tagged for use case(s): {', '.join(gaps)}")
    if args.dry_run:
        for h in plan["histories"]:
            if not args.history or h["history_id"] in args.history:
                print(json.dumps(generator_view(plan, h), indent=1, ensure_ascii=False))
        return 0

    gen, rev = build_clients(backend)
    print(f"Backend: {backend}. Generating...")
    out = run_pipeline(
        Path(args.plan), gen, rev, history_ids=args.history, max_attempts=args.max_attempts,
        is_mock=backend == "mock", backend=backend, workers=args.workers,
    )  # fmt: skip
    print(f"Run {out['run_id']}")
    for hid, h in out["manifest"]["histories"].items():
        print(f"  {hid}: {h['status']} (attempts: {h['attempts']})")
    t = out["manifest"]["totals"]
    print(f"  calls={t['calls']} tokens in/out={t['input_tokens']}/{t['output_tokens']}")
    print(f"Summary: {out['summary_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
