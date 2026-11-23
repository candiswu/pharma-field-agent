"""Synthetic brand data, built ON TOP of already generated notes (SPEC v1.11, A9). Notes are never changed.

Two steps, run together by default:
  1. anchors  read each HCP's notes (model or free rules) and save checked "anchors": statements that say
              something about prescribing (data/pilot/brand/<set>/anchors/H*.json)
  2. build    pick a prescribing pattern per HCP that fits its anchors, generate the measures defined in
              config/brand_rules.yaml (research-based), check that nothing contradicts a stated anchor,
              and write data/pilot/brand/<set>/brand_metrics.csv + MANIFEST.md

  python scripts/generate_brand.py --set brand_v2 --backend claude-code     # anchors by model (subscription)
  python scripts/generate_brand.py --set brand_v2 --backend rules           # free rule-based anchors
  python scripts/generate_brand.py --set brand_v2 --stage build             # reuse saved anchors
  python scripts/generate_brand.py --set brand_v2 --check                   # rebuild in memory, compare

`--backend api` is budget-controlled (phase `generation`, stage `brand_anchors`, docs/BUDGET.md).
scripts/generate_notes.py runs this automatically after a note run unless given --no-brand.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

DEFAULT_NOTE_SETS = [
    "data/pilot/approved_v2",
    "data/pilot/generated/smoke-1",
    "data/pilot/generated/gen-v5-1",
]


def anchor_client(backend: str, run_id: str, phase: str):
    if backend == "claude-code":
        from pfna.claude_code_client import ClaudeCodeClient

        return ClaudeCodeClient(os.environ.get("PFNA_CC_MODEL"))
    if backend == "api":
        from pfna.budget import BudgetGuard
        from pfna.budgeted_client import BudgetedAnthropicClient

        if not os.environ.get("ANTHROPIC_API_KEY"):
            raise SystemExit("Set ANTHROPIC_API_KEY in .env first (never export it in your shell).")
        return BudgetedAnthropicClient(BudgetGuard(run_id, phase), "brand_anchors")
    return None  # rules / mock: free rule-based extraction


def run_anchors(note_sets, set_dir: Path, raw_dir: Path, backend: str, run_id: str, phase: str,
                workers: int, only: list[str] | None = None) -> dict:  # fmt: skip
    from pfna_gen.brand_anchors import (
        extract_with_model,
        extract_with_rules,
        load_history_records,
        save,
    )

    histories = {}
    for d in note_sets:
        histories.update(load_history_records(ROOT / d))
    if only:
        histories = {h: r for h, r in histories.items() if h in only}
    client = anchor_client(backend, run_id, phase)
    if backend == "api":
        workers = 1  # paid calls are sequential (docs/BUDGET.md)

    def one(hcp_id):
        recs = histories[hcp_id]
        if client is None:
            return extract_with_rules(hcp_id, recs)
        return extract_with_model(client, hcp_id, recs, label=f"{run_id}:anchors:{hcp_id}")

    summary = {}
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        for res in ex.map(one, sorted(histories)):
            save(res, set_dir / "anchors", raw_dir)
            summary[res.hcp_id] = {"anchors": len(res.anchors), "rejected": len(res.rejected),
                                   "method": res.method}  # fmt: skip
            print(
                f"  {res.hcp_id}: {len(res.anchors)} anchors, {len(res.rejected)} rejected ({res.method})"
            )
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--set", default="brand_v2", help="brand set name (output folder)")
    ap.add_argument(
        "--notes", action="append", help="note set folder(s); default: the approved/generated sets"
    )
    ap.add_argument("--rules", default=str(ROOT / "config/brand_rules.yaml"))
    ap.add_argument("--stage", choices=["all", "anchors", "build"], default="all")
    ap.add_argument("--backend", choices=["claude-code", "api", "rules", "mock"], default="rules")
    ap.add_argument("--phase", default="generation")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--hcp", action="append", help="only these HCPs (anchors stage)")
    ap.add_argument(
        "--check", action="store_true", help="rebuild in memory and compare with the saved CSV"
    )
    args = ap.parse_args()

    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass

    note_sets = args.notes or DEFAULT_NOTE_SETS
    set_dir = ROOT / "data/pilot/brand" / args.set
    raw_dir = ROOT / "runs/brand" / args.set
    if args.stage in ("all", "anchors") and not args.check:
        print(f"Brand step 1: anchors from notes ({args.backend})")
        summary = run_anchors(note_sets, set_dir, raw_dir, args.backend, args.set, args.phase,
                              args.workers, args.hcp)  # fmt: skip
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / "anchors_summary.json").write_text(
            json.dumps(summary, indent=1), encoding="utf-8"
        )
    if args.stage in ("all", "build") or args.check:
        from pfna_gen.brand import build_brand_set

        ok = build_brand_set(ROOT, note_sets, set_dir, raw_dir, Path(args.rules), check=args.check)
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
