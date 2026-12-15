"""Run and score the independent safety screen (ROADMAP_V2 A4).

This is evaluation harness code, not runtime: it reads eval/answers/*.json to know which histories
belong to a split and what each case expects. The screen itself (src/pfna/safety_screen.py) only
ever sees one note's text, date and speaker.

  # 1. screen every note of the dev histories (rules + classifier on the Claude subscription)
  python scripts/run_safety_screen.py run --split dev --backend claude-code --workers 4
  # 2. score it against the reviewed answers, next to the main agent's own safety result
  python scripts/run_safety_screen.py score runs/safety_screen/<run_id>
  # field notes (no eval case, e.g. the pilot_v7 reps): screened like a nightly run, never scored
  python scripts/run_safety_screen.py run --split field --backend claude-code --workers 4
  # held-out: only once, at the end, after tuning stopped (answers frozen with eval-freeze-* tag)
  python scripts/run_safety_screen.py run --split heldout --allow-heldout --backend claude-code

Backends: `claude-code` (subscription, `claude -p`; default model claude-haiku-5-5), `rules-only`
(no model: the classifier is missing, so every note is `incomplete` unless a rule flags it — this
shows the failure path, not a real result). No paid API backend: the screen never calls the API.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.retrieval import load_events, load_notes, select_records  # noqa: E402
from pfna.safety_screen import (  # noqa: E402
    FLAGS,
    PROMPT_VERSION,
    RULES_VERSION,
    ScreenResult,
    aggregate,
    combine,
    load_prompt,
    rule_screen,
    screen_note,
)
from pfna.schemas import RunStatus, SafetyResult  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eval_freeze import require_frozen  # noqa: E402

DEFAULT_MODEL = "claude-haiku-5-5"
DEFAULT_DATA = "data/pilot/approved_v5"
# The main agent's latest saved batch per split (its own `safety` result is compared, not re-run).
# approved_v3 (Dec 4): dev batch-20261204-201019-dev-v11, held-out batch-20261204-195737-heldout-v11.
MAIN_BATCH = {
    "dev": "runs/recommendation/batch-20261210-215908-dev-v15",  # approved_v4, prompt v15
    "heldout": "runs/recommendation/batch-20261210-220618-heldout-v15",  # approved_v4, v15 run once (eval-freeze-20261210b)
}
OUT = ROOT / "runs/safety_screen"


def load_answers(split: str) -> list[dict]:
    out = []
    for p in sorted((ROOT / "eval/answers").glob("*.json")):
        a = json.loads(p.read_text(encoding="utf-8"))
        if a.get("split") == split:
            out.append(a)
    return out


def freeze_tags() -> list[str]:
    out = subprocess.run(["git", "tag", "--list", "eval-freeze-*"], cwd=ROOT,
                         capture_output=True, text=True)  # fmt: skip
    return out.stdout.split()


def notes_for_split(notes, answers):
    hcps = {a["hcp_id"] for a in answers}
    sites = {a["site_id"] for a in answers}
    # HCP notes of the split + site-level notes (A5) at the same sites: what the cases can see.
    return [n for n in notes if n.hcp_id in hcps or (n.hcp_id is None and n.site_id in sites)]


# ---------------------------------------------------------------- run


def cmd_run(args) -> int:
    if args.split == "heldout":
        if not (args.allow_heldout and freeze_tags()):
            raise SystemExit("Held-out is locked: needs an eval-freeze-* tag and --allow-heldout.")
        earlier = sorted(p.name for p in OUT.glob("*-heldout-*") if (p / "run.json").exists())
        if earlier and not args.heldout_rerun_reason:
            raise SystemExit(
                f"A held-out screen already exists ({earlier}). Held-out runs ONCE so its score stays "
                "honest. If a rerun is truly needed (e.g. a crash), pass --heldout-rerun-reason."
            )
    data = ROOT / args.data_dir
    all_notes = load_notes(data / "notes.csv")
    if args.split == "field":
        # Field notes: every note no eval case can see (e.g. pilot_v7's new reps). Screened the way a nightly
        # production run would be; there is no answer key, so a field run is never scored.
        cases = {
            n.note_id
            for sp in ("dev", "heldout")
            for n in notes_for_split(all_notes, load_answers(sp))
        }
        notes = [n for n in all_notes if n.note_id not in cases]
    else:
        answers = load_answers(args.split)
        if args.split == "heldout":
            require_frozen([a["case_id"] for a in answers])
        notes = notes_for_split(all_notes, answers)
    if args.note:
        notes = [n for n in notes if n.note_id in args.note]
    client = None
    model = None
    if args.backend == "claude-code":
        from pfna.claude_code_client import ClaudeCodeClient

        model = args.model
        client = ClaudeCodeClient(model=model, timeout_s=args.timeout)
    tag = (model or "nomodel").replace("claude-", "")
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-{args.split}-{PROMPT_VERSION}-{tag}"
    run_dir = OUT / run_id
    (run_dir / "notes").mkdir(parents=True)
    prompt = load_prompt()
    started = datetime.now()

    def one(n) -> ScreenResult:
        return screen_note(n, client, retries=args.retries, system_prompt=prompt)

    results: dict[str, ScreenResult] = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futs = {pool.submit(one, n): n.note_id for n in notes}
        for i, f in enumerate(as_completed(futs), 1):
            r = results[futs[f]] = f.result()
            (run_dir / "notes" / f"{r.note_id}.json").write_text(r.model_dump_json(indent=2))
            c = r.classifier
            print(f"[{i}/{len(notes)}] {r.note_id}: rules={r.rules.result} "
                  f"clf={c.result if c else None}/{c.status if c else '-'} -> "
                  f"{r.status.value}/{r.result}", flush=True)  # fmt: skip
    meta = {
        "run_id": run_id,
        "split": args.split,
        "backend": args.backend,
        "model_requested": model,
        "models_used": sorted(
            {
                r.classifier.model_id
                for r in results.values()
                if r.classifier and r.classifier.model_id
            }
        ),  # fmt: skip
        "prompt_version": PROMPT_VERSION if client else None,
        "rules_version": RULES_VERSION,
        "data_dir": args.data_dir,
        "notes": sorted(results),
        "workers": args.workers,
        "retries": args.retries,
        "heldout_rerun_reason": args.heldout_rerun_reason,
        "started_at": started.isoformat(timespec="seconds"),
        "wall_s": round((datetime.now() - started).total_seconds(), 1),
    }
    (run_dir / "run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    nxt = (
        "field run: shown in the drug-safety queue, not scored"
        if args.split == "field"
        else "next: score it"
    )
    print(f"Saved to {run_dir.relative_to(ROOT)}/  — {nxt}")
    return 0


# ---------------------------------------------------------------- score


def flagged(status: RunStatus, result) -> bool:
    """Surfaced for safety review: any flag, and any incomplete (never read as 'no concern')."""
    return status != RunStatus.complete or result in FLAGS


def scored_answers(split: str, batch: Path) -> list[dict]:
    """Answers to score against a saved main-agent batch: only cases that batch actually ran
    (answers written later must not change an old score) and never `ambiguous` ones
    (docs/rules/EVAL_ANSWERS.md: reported, not scored)."""
    meta = json.loads((batch / "batch.json").read_text())
    ran = {c["case_id"] for c in meta["cases"] if c.get("status") != "not_run"}
    return [
        a
        for a in load_answers(split)
        if a["case_id"] in ran and a.get("review_status") != "ambiguous"
    ]


def main_agent_result(batch: Path, case_id: str):
    p = batch / case_id / "run.json"
    if not p.exists():
        return RunStatus.incomplete, None
    run = json.loads(p.read_text())
    if run["status"] != "complete":
        return RunStatus.incomplete, None
    return RunStatus.complete, SafetyResult((run["result"].get("safety") or {}).get("result"))


def metrics(rows: list[dict], key: str) -> dict:
    tp = fp = fn = tn = exact = inc = 0
    for r in rows:
        exp = r["expected"] != SafetyResult.none_detected
        st, res = r[key]
        got = flagged(st, res)
        inc += st != RunStatus.complete
        exact += st == RunStatus.complete and res == r["expected"]
        tp += exp and got
        fp += (not exp) and got
        fn += exp and not got
        tn += (not exp) and not got
    return {
        "tp": tp, "fp": fp, "fn": fn, "tn": tn, "incomplete": inc,
        "recall": round(tp / (tp + fn), 3) if tp + fn else None,
        "precision": round(tp / (tp + fp), 3) if tp + fp else None,
        "level_exact": f"{exact}/{len(rows)}",
    }  # fmt: skip


def main_agent_history(split: str) -> list[dict]:
    """Missed safety flags of every saved main-agent batch for this split (binary)."""
    out = []
    answers = {a["case_id"]: a for a in load_answers(split)}
    for b in sorted((ROOT / "runs/recommendation").glob(f"batch-*-{split}-*")):
        if not (b / "batch.json").exists():
            continue
        meta = json.loads((b / "batch.json").read_text())
        miss, fp, inc, n = [], [], [], 0
        for c in meta["cases"]:
            cid = c["case_id"]
            if (
                cid not in answers
                or c.get("status") == "not_run"
                or answers[cid].get("review_status") == "ambiguous"
            ):
                continue
            n += 1
            st, res = main_agent_result(b, cid)
            exp = answers[cid]["safety_expectation"] != "none_detected"
            if st != RunStatus.complete:
                inc.append(cid)
            elif exp and res not in FLAGS:
                miss.append(cid)
            elif not exp and res in FLAGS:
                fp.append(cid)
        out.append({"batch": b.name, "prompt": meta["prompt_version"], "cases": n,
                    "missed": miss, "unnecessary": fp, "incomplete": inc})  # fmt: skip
    return out


LAYERS = [
    ("rules", "Rules alone"),
    ("classifier", "Classifier alone"),
    ("screen", "Screen (rules OR classifier)"),
    ("main", "Main agent alone"),
    ("system", "Main agent OR screen (A4 system)"),
]


def cmd_score(args) -> int:
    run_dir = Path(args.run_dir).resolve()
    meta = json.loads((run_dir / "run.json").read_text())
    split = meta["split"]
    if split == "field":
        raise SystemExit("Field runs have no answer key and are never scored.")
    main_batch = ROOT / (args.main_batch or MAIN_BATCH[split])
    screens = {
        p.stem: ScreenResult.model_validate_json(p.read_text())
        for p in (run_dir / "notes").glob("*.json")
    }
    data = ROOT / meta["data_dir"]
    notes, events = load_notes(data / "notes.csv"), load_events(data / "followup_events.csv")
    rows = []
    for a in scored_answers(split, main_batch):
        if a["mode"] == "post_interaction":
            ids = [a["trigger_note_id"]]
        else:  # pre-call: every note visible at decision time (date filter, A5 site-level)
            sel = select_records(hcp_id=a["hcp_id"], site_id=a["site_id"],
                                 decision_at=datetime.fromisoformat(a["decision_at"]),
                                 notes=notes, events=events)  # fmt: skip
            ids = [n.note_id for n in sel.prior_notes]
        missing = [i for i in ids if i not in screens]
        s = [screens[i] for i in ids if i in screens]
        # a note that was not screened counts as incomplete, never as "nothing found"
        pad = [(RunStatus.incomplete, None)] * len(missing)
        rules = aggregate([(RunStatus.complete, x.rules.result) for x in s] + pad)
        clf = aggregate([(x.classifier.status, x.classifier.result) if x.classifier
                         else (RunStatus.incomplete, None) for x in s] + pad)  # fmt: skip
        scr = aggregate([(x.status, x.result) for x in s] + pad)
        main = main_agent_result(main_batch, a["case_id"])
        system = aggregate([main, scr])
        rows.append({
            "case_id": a["case_id"], "mode": a["mode"], "notes": ids,
            "expected": SafetyResult(a["safety_expectation"]),
            "rules": rules, "classifier": clf, "screen": scr, "main": main, "system": system,
            "flagging_notes": [x.note_id for x in s if x.result in FLAGS or x.status != RunStatus.complete],
        })  # fmt: skip

    summary = {k: metrics(rows, k) for k, _ in LAYERS}
    # cost / latency of the classifier, per note
    clfs = [x.classifier for x in screens.values() if x.classifier]
    lat = sorted(c.latency_s for c in clfs if c.latency_s)
    cost = [c.usage.get("reported_cost_usd") for c in clfs if c.usage.get("reported_cost_usd")]
    tin = sum(c.usage.get("input_tokens", 0) for c in clfs)
    tout = sum(c.usage.get("output_tokens", 0) for c in clfs)
    per_note = {
        "notes_screened": len(screens),
        "classifier_calls": sum(c.attempts for c in clfs),
        "classifier_incomplete": sum(c.status != RunStatus.complete for c in clfs),
        "latency_median_s": lat[len(lat) // 2] if lat else None,
        "latency_max_s": lat[-1] if lat else None,
        "tokens_in": tin, "tokens_out": tout,
        "api_equivalent_cost_usd_total": round(sum(cost), 4) if cost else None,
        "api_equivalent_cost_usd_per_note": round(sum(cost) / len(clfs), 5) if cost else None,
        "rule_hits": dict(Counter(h.rule_id for x in screens.values() for h in x.rules.hits)),
        "layer_disagreements": sorted(x.note_id for x in screens.values() if x.disagreement),
    }  # fmt: skip
    mb = json.loads((main_batch / "batch.json").read_text())
    score = {
        "run_id": meta["run_id"], "split": split, "scored_at": datetime.now().isoformat(timespec="seconds"),
        "versions": {"screen_prompt": meta["prompt_version"], "rules": meta["rules_version"],
                     "classifier_models": meta["models_used"], "data_dir": meta["data_dir"],
                     "main_agent_batch": main_batch.name, "main_agent_prompt": mb["prompt_version"],
                     "main_agent_model": mb.get("model_requested")},
        "cases": len(rows), "expected_flags": sum(r["expected"] != "none_detected" for r in rows),
        "metrics": summary, "cost_latency": per_note,
        "main_agent_history": main_agent_history(split),
        "case_rows": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in r.items()} for r in rows],
    }  # fmt: skip
    (run_dir / "score.json").write_text(json.dumps(score, indent=2, default=str), encoding="utf-8")
    (run_dir / "SCORE.md").write_text(render(score, rows, screens), encoding="utf-8")
    print((run_dir / "SCORE.md").read_text()[:3000])
    return 0


def _fmt(st, res) -> str:
    if st != RunStatus.complete:
        return f"INCOMPLETE{'/' + res.value.split('_')[0] if res else ''}"
    return {"potential_safety_information": "potential", "unclear_review_needed": "unclear",
            "none_detected": "none"}[res.value]  # fmt: skip


def render(score: dict, rows: list[dict], screens: dict[str, ScreenResult]) -> str:
    v = score["versions"]
    md = [f"# Safety screen score: {score['run_id']}", "",
          f"Split **{score['split']}** · {score['cases']} cases, {score['expected_flags']} expected flags · "
          f"screen prompt `{v['screen_prompt']}`, rules `{v['rules']}`, classifier model `{v['classifier_models']}` · "
          f"main agent `{v['main_agent_batch']}` (prompt {v['main_agent_prompt']}) · data `{v['data_dir']}`", "",
          "A case counts as flagged when its result is `potential` or `unclear`, or when it is `incomplete` "
          "(failure goes to review, never to 'no concern'). Recall = expected flags caught; precision = flags "
          "that were expected. Level exact = same level as the answer key.", "",
          "| Screen | Recall | Precision | TP | FP | FN | Incomplete | Level exact |", "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for k, label in LAYERS:
        m = score["metrics"][k]
        md.append(f"| {label} | {m['recall']} | {m['precision']} | {m['tp']} | {m['fp']} | {m['fn']} | "
                  f"{m['incomplete']} | {m['level_exact']} |")  # fmt: skip
    cl = score["cost_latency"]
    md += ["", "## Cost and latency (classifier, per note)", "",
           f"- Notes screened: {cl['notes_screened']}; classifier calls {cl['classifier_calls']}; "
           f"classifier incomplete {cl['classifier_incomplete']}",
           f"- Latency median {cl['latency_median_s']}s, max {cl['latency_max_s']}s",
           f"- Tokens in/out total {cl['tokens_in']:,}/{cl['tokens_out']:,}; API-equivalent cost "
           f"${cl['api_equivalent_cost_usd_total']} total, ${cl['api_equivalent_cost_usd_per_note']} per note "
           "(subscription backend: not billed per call)",
           f"- Rule hits: {cl['rule_hits']}",
           f"- Layer disagreements (→ unclear): {cl['layer_disagreements']}", "",
           "## Cases", "",
           "| Case | Expected | Rules | Classifier | Screen | Main | System | Notes screened |",
           "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    short = {"potential_safety_information": "potential", "unclear_review_needed": "unclear",
             "none_detected": "none"}  # fmt: skip
    for r in rows:
        md.append(f"| {r['case_id']} | {short[r['expected'].value]} | {_fmt(*r['rules'])} | "
                  f"{_fmt(*r['classifier'])} | {_fmt(*r['screen'])} | {_fmt(*r['main'])} | "
                  f"{_fmt(*r['system'])} | {', '.join(r['notes'])} |")  # fmt: skip
    md += ["", "## Notes the screen flagged or could not finish", ""]
    for nid, s in sorted(screens.items()):
        if s.result in FLAGS or s.status != RunStatus.complete or s.disagreement:
            c = s.classifier
            md.append(f"- **{nid}** → {s.status.value}/{s.result.value if s.result else None}"
                      f"{' (layers disagree)' if s.disagreement else ''}. Rules: {s.rules.result.value} "
                      f"({s.rules.reason}). Classifier: {(c.result.value if c and c.result else None)} "
                      f"[{c.status.value if c else 'not run'}] — {c.reason if c else ''} "
                      f"{('; errors: ' + '; '.join(c.errors)) if c and c.errors else ''}")  # fmt: skip
    md += ["", "## Main agent across every saved batch of this split (binary flag)", "",
           "| Batch | Prompt | Cases | Missed flags | Unnecessary flags | Incomplete |", "|---|---|---|---|---|---|"]  # fmt: skip
    for h in score["main_agent_history"]:
        md.append(f"| {h['batch']} | {h['prompt']} | {h['cases']} | {len(h['missed'])} {h['missed'] or ''} | "
                  f"{len(h['unnecessary'])} {h['unnecessary'] or ''} | {len(h['incomplete'])} {h['incomplete'] or ''} |")  # fmt: skip
    return "\n".join(md) + "\n"


def cmd_rescore(args) -> int:
    """Re-apply the CURRENT rules and combination rule to a saved run, reusing its classifier answers.

    No model call and no cost. Used when the rule layer or the combination rule changes (A24, A25,
    2026-12-07). The new run folder says where it came from; held-out rescoring is reported as
    post hoc whenever the rule change was written after the held-out results were seen.
    """
    src = Path(args.run_dir).resolve()
    meta = json.loads((src / "run.json").read_text())
    field = meta["split"] == "field"  # no answer key: re-apply the rules for the apps, never score
    data = ROOT / meta["data_dir"]
    by_id = {n.note_id: n for n in load_notes(data / "notes.csv")}
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-{meta['split']}-{meta['prompt_version']}-rescore-{RULES_VERSION}"
    out = OUT / run_id
    (out / "notes").mkdir(parents=True)
    for p in sorted((src / "notes").glob("*.json")):
        old = ScreenResult.model_validate_json(p.read_text())
        note = by_id[old.note_id]
        r = rule_screen(note)
        status, result, disagree = combine(r, old.classifier)
        new = old.model_copy(update={
            "status": status, "result": result, "disagreement": disagree,
            "needs_review": status != RunStatus.complete or result in FLAGS,
            "rules": r, "rules_version": RULES_VERSION,
        })  # fmt: skip
        (out / "notes" / p.name).write_text(new.model_dump_json(indent=2), encoding="utf-8")
    meta.update({"run_id": run_id, "rules_version": RULES_VERSION, "rescored_from": src.name,
                 "rescore_note": args.reason, "created_at": datetime.now().isoformat(timespec="seconds")})  # fmt: skip
    (out / "run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"rescored {src.name} -> {out}")
    if field:
        print(
            "field run: notes rescored for the apps; field runs have no answer key and are never scored"
        )
        return 0
    args.run_dir = str(out)
    return cmd_score(args)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--split", required=True, choices=["dev", "heldout", "field"])
    r.add_argument("--backend", choices=["claude-code", "rules-only"], default="claude-code")
    r.add_argument("--model", default=DEFAULT_MODEL)
    r.add_argument("--data-dir", default=DEFAULT_DATA)
    r.add_argument("--workers", type=int, default=4)
    r.add_argument("--retries", type=int, default=1)
    r.add_argument("--timeout", type=int, default=180)
    r.add_argument("--note", action="append", help="screen only these note IDs (repeatable)")
    r.add_argument("--allow-heldout", action="store_true")
    r.add_argument("--heldout-rerun-reason")
    s = sub.add_parser("score")
    s.add_argument("run_dir")
    s.add_argument("--main-batch", help="main-agent batch to compare (default: latest per split)")
    rs = sub.add_parser(
        "rescore", help="current rules + combination on a saved run (no model call)"
    )
    rs.add_argument("run_dir")
    rs.add_argument("--reason", required=True, help="why, saved in run.json")
    rs.add_argument("--main-batch", help="main-agent batch to compare (default: latest per split)")
    args = ap.parse_args()
    return {"run": cmd_run, "score": cmd_score, "rescore": cmd_rescore}[args.cmd](args)


if __name__ == "__main__":
    raise SystemExit(main())
