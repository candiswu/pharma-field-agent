"""Evaluation harness for the safety stress set (safety_stress_v1). NOT runtime code.

The stress set's answers are DRAFTS in eval/answers/drafts/safety_stress_v1/ (pending Candis), so they
are deliberately outside eval/answers/*.json and outside the dev / held-out splits. The existing
scripts (run_eval_cases.py, run_safety_screen.py) only read eval/answers/*.json, so this thin wrapper
reuses their code with the draft folder as the answer source. Like run_eval_cases.py, only the
run fields (mode, HCP, site, decision time, trigger note) of an answer reach the agent.

  .venv/bin/python runs/safety_screen/safety_stress_v1_harness.py agent  --data-dir <dir> --workers 4
  .venv/bin/python runs/safety_screen/safety_stress_v1_harness.py screen --data-dir <dir> --workers 4
  .venv/bin/python runs/safety_screen/safety_stress_v1_harness.py score  <screen_run_dir> --main-batch <batch>

Backends: claude-code only (subscription, `claude -p`); no paid API.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import run_safety_screen as rss  # noqa: E402
from run_recommendation import DEFAULT_CC_MODEL, build_client  # noqa: E402

from pfna.retrieval import load_events, load_notes  # noqa: E402
from pfna.runner import run_request  # noqa: E402

DRAFTS = ROOT / "eval/answers/drafts/safety_stress_v1"
SPLIT = "stress"
RUN_FIELDS = ("mode", "hcp_id", "site_id", "decision_at", "trigger_note_id")


def load_drafts(split: str = SPLIT) -> list[dict]:
    out = []
    for p in sorted(DRAFTS.glob("*.json")):
        a = json.loads(p.read_text(encoding="utf-8"))
        if a.get("split") == split:
            out.append(a)
    return out


def cmd_agent(args) -> int:
    cases = [(a["case_id"], {k: a.get(k) for k in RUN_FIELDS}) for a in load_drafts()]
    if args.case:
        cases = [c for c in cases if c[0] in args.case]
    data = (ROOT / args.data_dir).resolve()
    notes, events = load_notes(data / "notes.csv"), load_events(data / "followup_events.csv")
    batch_id = f"batch-{datetime.now():%Y%m%d-%H%M%S}-{SPLIT}-{args.prompt_version}"
    batch_dir = ROOT / "runs/recommendation" / batch_id
    batch_dir.mkdir(parents=True)
    started = datetime.now()

    def one(case_id: str, c: dict):
        return run_request(
            mode=c["mode"],
            hcp_id=c["hcp_id"],
            site_id=c["site_id"],
            decision_at=datetime.fromisoformat(c["decision_at"]),
            notes=notes,
            events=events,
            client=build_client("claude-code", c["mode"], args.model),
            trigger_note_id=c["trigger_note_id"],
            prompt_version=args.prompt_version,
            call_retries=args.retries,
            backend="claude-code",
            runs_dir=batch_dir,
            run_id=case_id,
        )

    results = {}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(one, cid, c): cid for cid, c in cases}
        for i, f in enumerate(as_completed(futs), 1):
            cid = futs[f]
            rec = results[cid] = f.result()
            print(f"[{i}/{len(cases)}] {cid}: {rec.status.value} ({rec.latency_s}s)", flush=True)
    meta = {
        "batch_id": batch_id,
        "split": SPLIT,
        "answers": str(DRAFTS.relative_to(ROOT)) + " (DRAFT, pending Candis)",
        "backend": "claude-code",
        "prompt_version": args.prompt_version,
        "model_requested": args.model or DEFAULT_CC_MODEL,
        "workers": args.workers,
        "call_retries": args.retries,
        "data_dir": str(data.relative_to(ROOT)),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "started_at": started.isoformat(timespec="seconds"),
        "batch_wall_s": round((datetime.now() - started).total_seconds(), 1),
        "cases": [
            {"case_id": cid, "status": results[cid].status.value} if cid in results
            else {"case_id": cid, "status": "not_run"}
            for cid, _ in cases
        ],
    }  # fmt: skip
    (batch_dir / "batch.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Saved to runs/recommendation/{batch_id}/")
    return 0


def main() -> int:
    rss.load_answers = load_drafts  # the only change: draft answers instead of eval/answers/*.json
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("agent")
    a.add_argument("--data-dir", required=True)
    a.add_argument("--prompt-version", default="v11")
    a.add_argument("--model")
    a.add_argument("--workers", type=int, default=4)
    a.add_argument("--retries", type=int, default=2)
    a.add_argument("--case", action="append")
    s = sub.add_parser("screen")
    s.add_argument("--data-dir", required=True)
    s.add_argument("--model", default=rss.DEFAULT_MODEL)
    s.add_argument("--workers", type=int, default=4)
    s.add_argument("--retries", type=int, default=1)
    s.add_argument("--timeout", type=int, default=180)
    s.add_argument("--note", action="append")
    c = sub.add_parser("score")
    c.add_argument("run_dir")
    c.add_argument("--main-batch", required=True)
    args = ap.parse_args()
    if args.cmd == "agent":
        return cmd_agent(args)
    if args.cmd == "screen":
        args.split, args.backend = SPLIT, "claude-code"
        args.allow_heldout, args.heldout_rerun_reason = False, None
        return rss.cmd_run(args)
    return rss.cmd_score(args)


if __name__ == "__main__":
    raise SystemExit(main())
