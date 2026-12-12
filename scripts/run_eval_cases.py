"""Run the recommendation agent on every evaluation case of one split.

This is evaluation harness code, not runtime: it reads eval/answers/*.json ONLY for each case's
mode, HCP, site, decision time and triggering note. Nothing else from an answer file is passed
to the agent. Held-out cases are refused until their answers are frozen with a git tag
`eval-freeze-YYYYMMDD` and --allow-heldout is given.

  python scripts/run_eval_cases.py --split dev --backend claude-code --workers 4
  python scripts/run_eval_cases.py --split dev --backend claude-code --case H003-post-N03
Field notes (no eval case, e.g. pilot_v7's reps): one post-interaction run per note, made the same way as an
eval case (decision time = when the note became available), never scored:
  python scripts/run_eval_cases.py --split field --data-dir data/pilot/approved_v5 --backend claude-code --workers 4
Demo-morning visit prep for every doctor (pre-call, never scored):
  python scripts/run_eval_cases.py --split prep --prep-at 2026-06-29T08:00 --data-dir data/pilot/approved_v5 --workers 4
Then score:  python scripts/score_eval.py runs/recommendation/<batch_id>
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from eval_freeze import require_frozen  # noqa: E402
from run_recommendation import DEFAULT_CC_MODEL, build_client  # noqa: E402

from pfna.retrieval import load_events, load_notes  # noqa: E402
from pfna.runner import run_request  # noqa: E402

RUN_FIELDS = ("mode", "hcp_id", "site_id", "decision_at", "trigger_note_id")


def freeze_tags() -> list[str]:
    out = subprocess.run(["git", "tag", "--list", "eval-freeze-*"], cwd=ROOT,
                         capture_output=True, text=True)  # fmt: skip
    return out.stdout.split()


def main() -> int:
    try:
        from dotenv import load_dotenv

        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--split", required=True, choices=["dev", "heldout", "field", "prep"])
    ap.add_argument("--prep-at", default="2026-06-29T08:00",
                    help="prep split only: visit-prep time for every doctor (the demo morning)")  # fmt: skip
    ap.add_argument("--backend", choices=["claude-code", "api", "mock"],
                    default=os.environ.get("PFNA_BACKEND", "claude-code"))  # fmt: skip
    ap.add_argument("--data-dir", default=str(ROOT / "data/pilot/approved_v1"))
    ap.add_argument("--prompt-version", default="v15")
    ap.add_argument("--case", action="append", help="run only these case IDs (repeatable)")
    ap.add_argument("--allow-heldout", action="store_true")
    ap.add_argument("--field-mode", choices=["post_interaction", "pre_call"], default="post_interaction",
                    help="field split only: after-call runs (one per note) or visit-prep briefs (one before "
                         "each visit that has earlier records, at 8:00 that day)")  # fmt: skip
    ap.add_argument(
        "--workers",
        type=int,
        default=1,
        help="cases to run at once (default 1; 4 is a sensible speed-up)",
    )
    ap.add_argument("--retries", type=int, default=2,
                    help="re-send a failed model call (timeout/rate limit) up to N times")  # fmt: skip
    ap.add_argument("--phase", default="recommendation_eval",
                    help="budget phase in config/budget.yaml (api backend only)")  # fmt: skip
    ap.add_argument("--model", help=f"exact model ID (claude-code default: {DEFAULT_CC_MODEL}; "
                    "api default: PFNA_MODEL)")  # fmt: skip
    args = ap.parse_args()

    if args.split == "heldout" and not (args.allow_heldout and freeze_tags()):
        raise SystemExit(
            "Held-out cases are locked: freeze their answers first (git tag eval-freeze-YYYYMMDD), "
            "then pass --allow-heldout."
        )

    data = Path(args.data_dir).resolve()  # relative paths (e.g. data/pilot/approved_v2) work too
    notes, events = load_notes(data / "notes.csv"), load_events(data / "followup_events.csv")
    answers = [json.loads(p.read_text(encoding="utf-8"))
               for p in sorted((ROOT / "eval/answers").glob("*.json"))]  # fmt: skip
    cases = []
    if args.split == "field":
        # Every note no eval case is triggered by gets the same post-interaction run an eval case gets: the
        # history's doctor (site-level notes too, as in the eval), decision time = when the note became available.
        # Only the note ID is used from the answer files (to skip notes the eval already covers).
        covered = {a.get("trigger_note_id") for a in answers if a.get("mode") == "post_interaction"}
        if args.field_mode == "pre_call":
            # Visit prep for doctors the eval has no brief for: one brief at 8:00 on each visit day that has
            # earlier records (what the rep knew that morning). Never scored, like every field run.
            briefed = {a.get("hcp_id") for a in answers if a.get("mode") == "pre_call"}
            by_hist: dict[str, list] = {}
            for n in notes:
                if "-" in n.note_id:
                    by_hist.setdefault(n.note_id.split("-", 1)[0], []).append(n)
            for hist, ns in sorted(by_hist.items()):
                if hist in briefed:
                    continue
                for day in sorted({n.occurred_at.date() for n in ns}):
                    at = datetime.combine(day, datetime.min.time()).replace(hour=8)
                    if not any(n.available_at <= at for n in ns):
                        continue  # nothing logged yet: no brief to prepare
                    case_id = f"{hist}-pre-{day:%m%d}"
                    if not args.case or case_id in args.case:
                        site = next(n.site_id for n in ns)
                        cases.append((case_id, {"mode": "pre_call", "hcp_id": hist, "site_id": site,
                                                "decision_at": at.isoformat(timespec="minutes"),
                                                "trigger_note_id": None}))  # fmt: skip
        for n in (
            sorted(notes, key=lambda n: n.note_id) if args.field_mode == "post_interaction" else []
        ):
            if n.note_id in covered or "-" not in n.note_id:
                continue
            hist, num = n.note_id.split("-", 1)
            case_id = f"{hist}-post-{num}"
            if not args.case or case_id in args.case:
                c = {"mode": "post_interaction", "hcp_id": hist, "site_id": n.site_id,
                     "decision_at": n.available_at.isoformat(timespec="minutes"),
                     "trigger_note_id": n.note_id}  # fmt: skip
                cases.append((case_id, c))
    elif args.split == "prep":
        # Demo morning visit prep (Candis, Dec 11): one pre-call brief per doctor in the data set, as of
        # --prep-at, so every rep's Today list and visit prep come from the AI, not the keyword fallback.
        # Never scored. Only records available by then are used (no future leakage, runner as-of filter).
        import csv

        at = args.prep_at
        tag = at[5:7] + at[8:10]
        for h in csv.DictReader(open(data / "hcps.csv", encoding="utf-8")):
            case_id = f"{h['hcp_id']}-pre-{tag}"
            if not args.case or case_id in args.case:
                cases.append((case_id, {"mode": "pre_call", "hcp_id": h["hcp_id"],
                                        "site_id": h["site_id"] or None, "decision_at": at,
                                        "trigger_note_id": None}))  # fmt: skip
    else:
        for a in answers:
            if a.get("split") == args.split and (not args.case or a["case_id"] in args.case):
                cases.append((a["case_id"], {k: a.get(k) for k in RUN_FIELDS}))
    if not cases:
        raise SystemExit("no matching cases")
    if args.split == "heldout":
        require_frozen([cid for cid, _ in cases])
    batch_id = f"batch-{datetime.now():%Y%m%d-%H%M%S}-{args.split}-{args.prompt_version}"
    batch_dir = ROOT / "runs/recommendation" / batch_id
    batch_dir.mkdir(parents=True)
    started = datetime.now()

    from pfna.budget import BudgetGuard, BudgetStop, effective_workers

    guard = BudgetGuard(batch_id, args.phase) if args.backend == "api" else None
    workers = effective_workers(args.backend, args.workers)
    if args.backend == "api":
        args.retries = 0  # the budgeted client retries only "not processed" errors itself
        if workers != args.workers:
            print("Paid API backend: running one case at a time (--workers ignored).")

    def run_case(case_id: str, c: dict):
        return run_request(
            mode=c["mode"],
            hcp_id=c["hcp_id"],
            site_id=c["site_id"],
            decision_at=datetime.fromisoformat(c["decision_at"]),
            notes=notes,
            events=events,
            client=build_client(args.backend, c["mode"], args.model, guard),
            trigger_note_id=c["trigger_note_id"],
            prompt_version=args.prompt_version,
            call_retries=args.retries,
            backend=args.backend,
            runs_dir=batch_dir,
            run_id=case_id,
        )

    # Cases are independent (each reads shared records, writes its own folder), so they can run
    # in parallel threads; the model calls are network/subprocess waits, not Python work.
    # Note: per-case peak_rss_mb is the whole process's peak, so it is shared across workers.
    results: dict[str, object] = {}
    stopped: str | None = None
    if workers == 1:  # sequential; a budget stop ends the batch before the next case
        for i, (case_id, c) in enumerate(cases, 1):
            try:
                rec = results[case_id] = run_case(case_id, c)
            except BudgetStop as e:
                stopped = f"{type(e).__name__} at {case_id}: {e}"
                print(f"STOPPED by the budget controls: {stopped}", flush=True)
                break
            print(f"[{i}/{len(cases)}] {case_id}: {rec.status.value} ({rec.usage.get('attempts')} attempt(s), {rec.latency_s}s)", flush=True)  # fmt: skip
    else:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(run_case, cid, c): cid for cid, c in cases}
            for i, fut in enumerate(as_completed(futures), 1):
                case_id = futures[fut]
                rec = results[case_id] = fut.result()
                print(f"[{i}/{len(cases)}] {case_id}: {rec.status.value} ({rec.usage.get('attempts')} attempt(s), {rec.latency_s}s)", flush=True)  # fmt: skip
    index = [
        {"case_id": cid, "status": results[cid].status.value,
         "attempts": results[cid].usage.get("attempts")}
        if cid in results else {"case_id": cid, "status": "not_run"}
        for cid, _ in cases
    ]  # fmt: skip

    (batch_dir / "batch.json").write_text(json.dumps({
        "batch_id": batch_id, "split": args.split, "backend": args.backend,
        "prompt_version": args.prompt_version,
        "model_requested": args.model or (DEFAULT_CC_MODEL if args.backend == "claude-code" else os.environ.get("PFNA_MODEL")),
        "workers": workers, "call_retries": args.retries,
        "budget_phase": args.phase if args.backend == "api" else None, "stopped": stopped, "data_dir": str(data.relative_to(ROOT)),
        "created_at": datetime.now().isoformat(timespec="seconds"), "started_at": started.isoformat(timespec="seconds"), "batch_wall_s": round((datetime.now() - started).total_seconds(), 1), "cases": index,
    }, indent=2), encoding="utf-8")  # fmt: skip
    print(f"Saved to runs/recommendation/{batch_id}/")
    return 2 if stopped else 0


if __name__ == "__main__":
    raise SystemExit(main())
