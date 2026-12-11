"""Trace every note in the app's data set through every stage of the pipeline, and write the result.

Answers one question for the presentation: did every note go through the same flow? For each note in the
approved input set it checks, from saved files only (no model calls):

  1. plan         the note is designed in a scenario plan (data/scenarios/pilot_v*.yaml) or is the SPEC §9 example
  2. facts        every drug fact the plan allows has a registered source usable by the note's date (no leakage)
  3. human review the note's run has a human decision (accept/edit) and a reviewer in review_log.csv
  4. same text    the approved set carries the reviewed run's text byte for byte
  5. CRM call     exactly one CRM call in the context set carries the note (every note is part of a call)
  6. territory    the note's doctor is aligned to a territory
  7. Rx data      the note's doctor has synthetic prescription rows (or is a stated not-reported prescriber)
  8. insights     the latest brand-insights run read the note completely
  9. safety screen the independent safety screen (rules + classifier) checked the note
 10. agent        the recommendation agent made a post-interaction run on the note

  python scripts/audit_flow.py                 # approved_v5 + ctx_v3 + brand_v5, writes docs/DATA_FLOW_AUDIT.md
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
STAGES = ["plan", "facts", "human review", "same text", "CRM call", "territory", "Rx data",
          "insights", "safety screen", "agent"]  # fmt: skip


def _csv(p: Path) -> list[dict]:
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _history(note_id: str) -> str:
    return note_id.split("-")[0] if "-" in note_id else "H001"


def plans() -> tuple[dict[str, str], dict[str, dict]]:
    """note_id -> plan file; plan file -> {fact id: [source ids]}."""
    where, facts = {}, {}
    for f in sorted((ROOT / "data/scenarios").glob("pilot_v*.yaml")):
        p = yaml.safe_load(f.read_text(encoding="utf-8"))
        facts[f.name] = {x["id"]: list(x.get("sources") or []) for x in p.get("facts_allowed", [])}
        for h in p.get("histories", []):
            for n in h.get("notes", []):
                where.setdefault(n["id"], f.name)
    return where, facts


def approved_runs(set_name: str) -> dict[str, str]:
    import sys

    sys.path.insert(0, str(ROOT / "scripts"))
    from build_input_set import SETS

    return SETS[set_name]


def latest_by_note(pattern: str, key) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for f in sorted(ROOT.glob(pattern)):
        rec = json.loads(f.read_text(encoding="utf-8"))
        nid = key(f, rec)
        if nid:
            out[nid] = rec
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--set", default="v5")
    ap.add_argument("--context", default="data/pilot/context/ctx_v3")
    ap.add_argument("--brand", default="data/pilot/brand/brand_v5")
    ap.add_argument("--out", default=str(ROOT / "docs/DATA_FLOW_AUDIT.md"))
    args = ap.parse_args()

    data = ROOT / f"data/pilot/approved_{args.set}"
    notes = _csv(data / "notes.csv")
    where, plan_facts = plans()
    runs = approved_runs(args.set)
    register = {r["source_id"]: r for r in _csv(ROOT / "research/source_register.csv")}

    # review logs and run texts per history
    logs: dict[str, dict] = {}
    run_text: dict[str, str] = {}
    for run in set(runs.values()):
        d = ROOT / "data/pilot/generated" / run
        logs.update({r["record_id"]: r for r in _csv(d / "review_log.csv")})
        run_text.update({r["note_id"]: r["text"] for r in _csv(d / "notes.csv")})
    example_text = {r["note_id"]: r["text"] for r in _csv(ROOT / "data/pilot/notes.csv")}

    ctx = ROOT / args.context
    calls = defaultdict(int)
    for c in _csv(ctx / "calls.csv"):
        if c["note_id"]:
            calls[c["note_id"]] += 1
    aligned = {a["hcp_id"] for a in _csv(ctx / "alignment.csv")}
    plan_rows = defaultdict(set)
    for p in _csv(ctx / "call_plan.csv"):
        plan_rows[p["hcp_id"]].add(int(p["planned_calls_per_month"]))
    rx = {r["hcp_id"] for r in _csv(ROOT / args.brand / "brand_metrics.csv")}
    # prescribers the synthetic syndicated data leaves out on purpose (brand_rules.yaml), listed in the MANIFEST
    import re

    m = re.search(
        r"not reported: ([^)]*)\)", (ROOT / args.brand / "MANIFEST.md").read_text(encoding="utf-8")
    )
    not_reported = {x.strip() for x in m.group(1).split(",")} if m else set()

    ins_dirs = sorted(
        p for p in (ROOT / "runs/insights").glob("*") if (p / "manifest.json").exists()
    )
    ins_dir = ins_dirs[-1]
    insights = {}
    for line in (ins_dir / "extractions.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        insights[r["note_id"]] = r["status"]

    screens = {}
    for run in sorted((ROOT / "runs/safety_screen").glob("*")):
        meta = json.loads((run / "run.json").read_text()) if (run / "run.json").exists() else {}
        if meta.get("split") == "stress" or not (run / "notes").is_dir():
            continue
        for f in (run / "notes").glob("*.json"):
            r = json.loads(f.read_text(encoding="utf-8"))
            screens[r["note_id"]] = r["status"]

    def case_note(f: Path, rec: dict) -> str | None:
        if rec.get("mode") != "post_interaction":
            return None
        hist, _, num = f.parent.name.partition("-post-")
        return num if hist == "H001" else f"{hist}-{num}"

    agent = latest_by_note("runs/recommendation/batch-*/*/run.json", case_note)

    rows, gaps = [], defaultdict(list)
    for n in notes:
        nid, hist = n["note_id"], _history(n["note_id"])
        doctor = n["hcp_id"] or hist
        when = date.fromisoformat(n["occurred_at"][:10])
        plan = where.get(nid) or ("SPEC §9 worked example" if hist == "H001" else None)
        ok = {}
        ok["plan"] = plan is not None
        if plan in plan_facts:
            usable = []
            for _fid, srcs in plan_facts[plan].items():
                dates = [register[s]["usable_from"] for s in srcs if s in register]
                usable.append(any(d and date.fromisoformat(d) <= when for d in dates))
            ok["facts"] = all(usable)
        else:
            ok["facts"] = hist == "H001"  # hand-written example, no generated facts
        if hist == "H001":
            ok["human review"] = True  # SPEC §9 example, written and reviewed by the team
            ok["same text"] = example_text.get(nid) == n["text"]
        else:
            log = logs.get(nid, {})
            ok["human review"] = log.get("human_decision") in ("accept", "edit") and bool(
                log.get("reviewed_by")
            )
            ok["same text"] = run_text.get(nid) == n["text"]
        ok["CRM call"] = calls.get(nid) == 1
        ok["territory"] = doctor in aligned
        ok["Rx data"] = doctor in rx or doctor in not_reported
        ok["insights"] = insights.get(nid) == "complete"
        ok["safety screen"] = screens.get(nid) == "complete"
        ok["agent"] = nid in agent
        for s in STAGES:
            if not ok[s]:
                gaps[s].append(nid)
        rows.append((nid, hist, plan, ok, 0 in plan_rows.get(doctor, set())))

    total = len(rows)
    agent_status = defaultdict(int)
    for nid, *_ in rows:
        if nid in agent:
            agent_status[agent[nid]["status"]] += 1
    non_target = sorted({r[1] for r in rows if r[4]})
    out = [
        "# Data flow audit",
        "",
        f"Built by `scripts/audit_flow.py` from saved files only (no model calls). Input set `approved_{args.set}` "
        f"({total} notes), context `{Path(args.context).name}`, brand `{Path(args.brand).name}`, insights run "
        f"`{ins_dir.name}`. Re-run after any data or run change.",
        "",
        "| Stage | What is checked | Notes that pass |",
        "|---|---|---|",
    ]
    what = {
        "plan": "designed in a scenario plan (or the SPEC §9 worked example)",
        "facts": "every allowed drug fact has a registered source usable by the note's date",
        "human review": "a person accepted or edited the record (review_log.csv)",
        "same text": "the app reads exactly the reviewed text",
        "CRM call": "exactly one CRM call carries the note",
        "territory": "the doctor is aligned to a territory",
        "Rx data": "the doctor has synthetic prescription rows, or is a stated not-reported prescriber",
        "insights": "the latest brand-insights run read the note completely",
        "safety screen": "the independent safety screen checked the note",
        "agent": "the recommendation agent made a post-interaction run on the note",
    }
    for s in STAGES:
        out.append(f"| {s} | {what[s]} | **{total - len(gaps[s])} / {total}** |")
    out += [
        "",
        "Recommendation-agent run status: "
        + ", ".join(f"{k} {v}" for k, v in sorted(agent_status.items()))
        + ".",
    ]
    if non_target:
        out.append(
            f"Doctors in a territory but not on its target list (0 planned calls, A40): {', '.join(non_target)}."
        )
    out += ["", "## Gaps", ""]
    if not any(gaps.values()):
        out.append("None: every note went through every stage.")
    for s in STAGES:
        if gaps[s]:
            out.append(
                f"- **{s}** ({len(gaps[s])}): {', '.join(gaps[s][:40])}{' ...' if len(gaps[s]) > 40 else ''}"
            )
    out += ["", "## Notes per scenario plan", "", "| Plan | Notes |", "|---|---|"]
    per_plan = defaultdict(int)
    for _, _, plan, _, _ in rows:
        per_plan[plan or "(none)"] += 1
    out += [f"| {k} | {v} |" for k, v in sorted(per_plan.items())]
    Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[6 : 6 + len(STAGES)]))
    return 1 if any(gaps.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
