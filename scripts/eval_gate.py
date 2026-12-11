"""Eval gate (ROADMAP_V2 D2): block a prompt/model/data change whose scores regress.

A *scorecard* is a small JSON file with the numbers the gate compares (dev and held-out pass rates,
safety recall and precision) plus the versions they came from and a hash of every input file. It is
built offline from files already saved in runs/ — no model calls.

  # build a scorecard from saved, scored runs
  python scripts/eval_gate.py scorecard --name candidate \
      --dev-batch runs/recommendation/<dev batch> --heldout-batch runs/recommendation/<heldout batch> \
      [--dev-screen runs/safety_screen/<dev run> --heldout-screen runs/safety_screen/<heldout run>]
  # compare (exit 1 on regression)
  python scripts/eval_gate.py check --baseline runs/eval_gate/baseline.json \
      --candidate runs/eval_gate/candidate.json
  # CI: confirm committed scorecards match the committed files they were built from
  python scripts/eval_gate.py verify runs/eval_gate/baseline.json runs/eval_gate/candidate.json

Safety recall/precision come from the safety-screen score (`system` = main agent OR screen) when a
screen run is given, otherwise from the main agent's own `safety` result. Evaluation code: reads
eval/answers; runtime (src/pfna/) never does.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

CONFIG = ROOT / "config/eval_gate.yaml"
OUT = ROOT / "runs/eval_gate"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


# ---------------------------------------------------------------- scorecard


def batch_part(batch: Path) -> tuple[dict, dict, dict]:
    """Pass rate and versions from a scored recommendation batch (score.csv + batch.json)."""
    meta = json.loads((batch / "batch.json").read_text())
    with (batch / "score.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    passed = sum(r["pass"] == "True" for r in rows)
    models = sorted({r["model_id"] for r in rows if r.get("model_id")})
    return (
        {"pass_rate": round(passed / len(rows), 4) if rows else None, "cases": len(rows)},
        {
            "batch": batch.name,
            "prompt": meta["prompt_version"],
            "models": models,
            "data_dir": meta["data_dir"],
        },  # fmt: skip
        {
            rel(batch / "score.csv"): sha(batch / "score.csv"),
            rel(batch / "batch.json"): sha(batch / "batch.json"),
        },  # fmt: skip
    )


def main_only_safety(batch: Path, split: str) -> dict:
    from run_safety_screen import main_agent_result, metrics, scored_answers

    from pfna.schemas import SafetyResult

    rows = [{"expected": SafetyResult(a["safety_expectation"]),
             "main": main_agent_result(batch, a["case_id"])} for a in scored_answers(split, batch)]  # fmt: skip
    return metrics(rows, "main")


def build_scorecard(name, dev_batch, heldout_batch, dev_screen=None, heldout_screen=None) -> dict:
    card = {"name": name, "metrics": {}, "counts": {}, "versions": {}, "inputs": {},
            "built_from": {"dev_batch": dev_batch and rel(dev_batch),
                           "heldout_batch": heldout_batch and rel(heldout_batch),
                           "dev_screen": dev_screen and rel(dev_screen),
                           "heldout_screen": heldout_screen and rel(heldout_screen)}}  # fmt: skip
    for split, batch, screen in (("dev", dev_batch, dev_screen),
                                 ("heldout", heldout_batch, heldout_screen)):  # fmt: skip
        if batch is None:
            continue
        part, ver, inputs = batch_part(batch)
        card["metrics"][f"{split}_pass_rate"] = part["pass_rate"]
        card["counts"][f"{split}_cases"] = part["cases"]
        card["versions"][f"{split}_main_agent"] = ver
        card["inputs"].update(inputs)
        if screen is not None:
            sc = json.loads((screen / "score.json").read_text())
            if sc["versions"]["main_agent_batch"] != batch.name:
                raise SystemExit(f"{screen.name} was scored against {sc['versions']['main_agent_batch']}, "
                                 f"not {batch.name}: rescore it with --main-batch")  # fmt: skip
            m = sc["metrics"]["system"]
            card["versions"][f"{split}_safety_screen"] = {
                "run": sc["run_id"], "prompt": sc["versions"]["screen_prompt"],
                "rules": sc["versions"]["rules"], "models": sc["versions"]["classifier_models"]}  # fmt: skip
            card["inputs"][rel(screen / "score.json")] = sha(screen / "score.json")
            card["safety_source"] = "main agent OR independent screen"
        else:
            m = main_only_safety(batch, split)
            card.setdefault("safety_source", "main agent only")
        card["metrics"][f"safety_recall_{split}"] = m["recall"]
        card["metrics"][f"safety_precision_{split}"] = m["precision"]
        card["counts"][f"{split}_expected_flags"] = m["tp"] + m["fn"]
        card["counts"][f"{split}_flags_caught"] = m["tp"]
    return card


def git_commit() -> str | None:
    out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
                         capture_output=True, text=True)  # fmt: skip
    return out.stdout.strip() or None


# ---------------------------------------------------------------- gate


def check(baseline: dict, candidate: dict, config: dict) -> tuple[bool, list[str]]:
    """Pure comparison. Returns (passed, report lines). No file or model access."""
    lines, failed = [], False
    bm, cm = baseline.get("metrics", {}), candidate.get("metrics", {})

    def fail(msg):
        nonlocal failed
        failed = True
        lines.append(f"FAIL  {msg}")

    if config.get("require_same_case_counts", True):
        for k, v in baseline.get("counts", {}).items():
            if k in candidate.get("counts", {}) and candidate["counts"][k] != v:
                fail(f"{k}: baseline {v}, candidate {candidate['counts'][k]} — not comparable")
    for name, rule in config.get("metrics", {}).items():
        b, c = bm.get(name), cm.get(name)
        on_fail = rule.get("on_fail", "fail")
        if c is None:
            msg = f"{name}: missing in candidate (baseline {b})"
            if config.get("missing_metric", "fail") == "fail" and on_fail == "fail":
                fail(msg)
            else:
                lines.append(f"WARN  {msg}")
            continue
        if b is None:
            lines.append(f"INFO  {name}: {c} (no baseline value to compare)")
            continue
        drop = round(b - c, 6)
        if drop > rule.get("max_drop", 0.0) + 1e-9:
            msg = f"{name}: {b} → {c} (drop {drop:.3f} > allowed {rule.get('max_drop', 0.0)})"
            if on_fail == "fail":
                fail(msg)
            else:
                lines.append(f"WARN  {msg}")
        elif "warn_drop" in rule and drop > rule["warn_drop"] + 1e-9:
            lines.append(f"WARN  {name}: {b} → {c} (drop {drop:.3f} > warning level "
                         f"{rule['warn_drop']}; list the cases that flipped)")  # fmt: skip
        else:
            lines.append(f"ok    {name}: {b} → {c}")
    for name, floor in (config.get("floors") or {}).items():
        c = cm.get(name)
        if c is None or c < floor:
            fail(f"{name}: {c} is below the floor {floor}")
    return not failed, lines


def cmd_scorecard(a) -> int:
    def p(x):
        return (ROOT / x).resolve() if x else None

    card = build_scorecard(a.name, p(a.dev_batch), p(a.heldout_batch), p(a.dev_screen),
                           p(a.heldout_screen))  # fmt: skip
    card["built_at"] = datetime.now().isoformat(timespec="seconds")
    card["git_commit"] = git_commit()
    out = Path(a.out) if a.out else OUT / f"{a.name}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(card["metrics"], indent=2))
    print(f"Saved {rel(out)}")
    return 0


def cmd_check(a) -> int:
    config = yaml.safe_load(Path(a.config).read_text())
    base = json.loads(Path(a.baseline).read_text())
    cand = json.loads(Path(a.candidate).read_text())
    ok, lines = check(base, cand, config)
    head = [f"Eval gate: baseline `{base['name']}` vs candidate `{cand['name']}`",
            f"  baseline versions:  {json.dumps(base.get('versions'))}",
            f"  candidate versions: {json.dumps(cand.get('versions'))}",
            f"  safety source: baseline={base.get('safety_source')}, candidate={cand.get('safety_source')}"]  # fmt: skip
    verdict = "PASSED" if ok else "FAILED: the candidate must not become the default"
    report = "\n".join(head + lines + [f"Gate {verdict}"])
    print(report)
    if a.report:
        Path(a.report).write_text(report + "\n", encoding="utf-8")
    return 0 if ok else 1


def cmd_verify(a) -> int:
    """Offline integrity check: hashes of the files a scorecard was built from, then a rebuild."""
    bad = False
    for path in a.scorecards:
        card = json.loads(Path(path).read_text())
        for f, h in card["inputs"].items():
            if not (ROOT / f).exists():
                print(f"FAIL {path}: input {f} is missing")
                bad = True
            elif sha(ROOT / f) != h:
                print(f"FAIL {path}: input {f} changed since the scorecard was built")
                bad = True
        bf = card["built_from"]
        rebuilt = build_scorecard(card["name"], *[(ROOT / bf[k]) if bf.get(k) else None for k in
                                  ("dev_batch", "heldout_batch", "dev_screen", "heldout_screen")])  # fmt: skip
        if rebuilt["metrics"] != card["metrics"]:
            print(f"FAIL {path}: metrics differ from a rebuild: {rebuilt['metrics']}")
            bad = True
        else:
            print(f"ok   {path}: inputs unchanged, metrics reproduce")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scorecard")
    s.add_argument("--name", required=True)
    s.add_argument("--dev-batch", required=True)
    s.add_argument("--heldout-batch")
    s.add_argument("--dev-screen")
    s.add_argument("--heldout-screen")
    s.add_argument("--out")
    c = sub.add_parser("check")
    c.add_argument("--baseline", required=True)
    c.add_argument("--candidate", required=True)
    c.add_argument("--config", default=str(CONFIG))
    c.add_argument("--report", help="also write the report to this file")
    v = sub.add_parser("verify")
    v.add_argument("scorecards", nargs="+")
    a = ap.parse_args()
    return {"scorecard": cmd_scorecard, "check": cmd_check, "verify": cmd_verify}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
