"""Build the context datasets (ROADMAP_V2 A2): CRM calls, territory/plan/goals, payer formulary.

Free and deterministic: no model calls. Rules live in config/{calls,territory,formulary}_rules.yaml.

  python scripts/generate_context_data.py                 # build data/pilot/context/ctx_v1/
  python scripts/generate_context_data.py --set ctx_v2    # another output folder
  python scripts/generate_context_data.py --set ctx_v3 --notes data/pilot/approved_v5 --check   # rebuild the current set in memory, compare
  python scripts/generate_context_data.py --set ctx_v2 --notes data/pilot/approved_v4 data/pilot/generated/smoke-1
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna_gen.context_data import build, generate, render, validate  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--set", default="ctx_v1", help="output folder under data/pilot/context/")
    ap.add_argument("--check", action="store_true", help="compare a fresh build with saved files")
    ap.add_argument(
        "--notes", nargs="+", help="note set folders (default: config/calls_rules.yaml note_sets)"
    )
    args = ap.parse_args()
    out = ROOT / "data/pilot/context" / args.set

    if args.check:
        rules, notes, data = generate(ROOT, note_sets=args.notes, set_name=args.set)
        errs = validate(rules, notes, data)
        for fname, text in render(rules, notes, data, args.set, ROOT).items():
            saved = out / fname
            if not saved.exists() or saved.read_text(encoding="utf-8") != text:
                errs.append(f"{saved.relative_to(ROOT)} differs from a fresh build")
        for e in errs:
            print("FAIL", e)
        print("OK" if not errs else f"{len(errs)} problem(s)")
        return 1 if errs else 0

    errs = build(ROOT, out, args.set, note_sets=args.notes)
    if errs:
        for e in errs:
            print("FAIL", e)
        print(f"Not written: {len(errs)} problem(s).")
        return 1
    print(f"Wrote {out.relative_to(ROOT)}")
    print((out / "MANIFEST.md").read_text(encoding="utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
