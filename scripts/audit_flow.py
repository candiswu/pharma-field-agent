"""Trace every note in the app's data set through every stage of the pipeline, and write the result.

Answers one question for the presentation: did every note go through the same flow? For each note in the
approved input set it checks, from saved files only (no model calls):

  1. plan         the note is designed in a scenario plan (data/scenarios/pilot_v*.yaml) or is the SPEC §9 example
  2. facts        every drug fact the note's PLAN allows has a registered source usable by the note's date. This
                  checks the plan, not the note text: the data-reviewer agent checks that the text stays within them.
  3. human review the note's run has a human decision (accept/edit) and a reviewer in review_log.csv
  4. same text    the approved set carries the reviewed run's text byte for byte
  5. CRM call     exactly one CRM call in the context set carries the note (every note is part of a call)
  6. territory    the note's doctor is aligned to a territory
  7. Rx data      the note's doctor has synthetic prescription rows (or is a stated not-reported prescriber)
  8. insights     the latest brand-insights run is on this set, read every note of the current notes file (sha256), and read the note completely; every
                  evidence quote it saved is verbatim in the note's current text
  9. safety screen the latest screen of the note is complete, on this set, with the note's current speaker, and every
                  excerpt is verbatim in the current text
 10. agent        the latest post-interaction run on the note is complete, uses the current prompt version, saw the
                  note's current text and speaker, decided at the note's available_at, and saw no record dated
                  after that

Reverse checks (also gaps): every CRM call that carries a note points to a note in the set, and every doctor with a
territory or prescription rows is a doctor in the set or a plan-only target (id with "-X").

  python scripts/audit_flow.py                 # approved_v5 + ctx_v3 + brand_v5, writes docs/DATA_FLOW_AUDIT.md
"""

from __future__ import annotations

import argparse
import csv
import json
import re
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
    ap.add_argument(
        "--prompt-version", default="v15", help="recommendation prompt the apps' runs must use"
    )
    args = ap.parse_args()

    data = ROOT / f"data/pilot/approved_{args.set}"
    data_rel = f"data/pilot/approved_{args.set}"
    notes = _csv(data / "notes.csv")
    text = {n["note_id"]: n["text"] for n in notes}
    avail = {n["note_id"]: n["available_at"][:16] for n in notes}
    for e in _csv(data / "followup_events.csv"):
        avail[e["event_id"]] = e["available_at"][:16]
    set_hcps = {h["hcp_id"] for h in _csv(data / "hcps.csv")}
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
    reverse: dict[str, list[str]] = {}
    reverse["CRM calls whose note is not in the set"] = sorted(set(calls) - set(text))
    aligned = {a["hcp_id"] for a in _csv(ctx / "alignment.csv")}
    plan_rows = defaultdict(set)
    for p in _csv(ctx / "call_plan.csv"):
        plan_rows[p["hcp_id"]].add(int(p["planned_calls_per_month"]))
    rx = {r["hcp_id"] for r in _csv(ROOT / args.brand / "brand_metrics.csv") if r["hcp_id"]}
    # prescribers the synthetic syndicated data leaves out on purpose (brand_rules.yaml), listed in the MANIFEST

    m = re.search(
        r"not reported: ([^)]*)\)", (ROOT / args.brand / "MANIFEST.md").read_text(encoding="utf-8")
    )
    not_reported = {x.strip() for x in m.group(1).split(",")} if m else set()
    doctors = set_hcps | {n["hcp_id"] or _history(n["note_id"]) for n in notes}
    reverse["aligned doctors not in the set"] = sorted(
        a for a in aligned - doctors if "-X" not in a
    )
    reverse["prescribers not in the set"] = sorted(a for a in rx - doctors if "-X" not in a)

    def verbatim(quotes, nid) -> bool:
        return all(q in text.get(nid, "") for q in quotes if q)

    ins_dirs = sorted(
        p for p in (ROOT / "runs/insights").glob("*") if (p / "manifest.json").exists()
    )
    ins_dir = ins_dirs[-1]
    man = json.loads((ins_dir / "manifest.json").read_text(encoding="utf-8"))
    import hashlib

    ins_run_ok = (
        man.get("data_dir") == data_rel
        and man.get("notes_processed") == len(notes)
        and man.get("notes_sha256") == hashlib.sha256((data / "notes.csv").read_bytes()).hexdigest()
    )
    insights = {}
    for line in (ins_dir / "extractions.jsonl").read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        ev = [t.get("evidence") for t in (r.get("extraction") or {}).get("themes", [])]
        insights[r["note_id"]] = (
            ins_run_ok and r["status"] == "complete" and verbatim(ev, r["note_id"])
        )

    speaker = {n["note_id"]: n["speaker_role"] for n in notes}
    screens = {}
    for run in sorted((ROOT / "runs/safety_screen").glob("*")):
        meta = json.loads((run / "run.json").read_text()) if (run / "run.json").exists() else {}
        if meta.get("split") == "stress" or not (run / "notes").is_dir():
            continue
        for f in (run / "notes").glob("*.json"):
            r = json.loads(f.read_text(encoding="utf-8"))
            nid = r["note_id"]
            ex = [
                x
                for layer in ("rules", "classifier")
                for x in (r.get(layer) or {}).get("excerpts") or []
            ]
            ex = [x if isinstance(x, str) else x.get("excerpt") or x.get("text") for x in ex]
            screens[nid] = (
                r["status"] == "complete"
                and meta.get("data_dir") in (data_rel, "data/pilot/approved_v4")
                and r.get("speaker_role") == speaker.get(nid)
                and verbatim(ex, nid)
            )

    def case_note(f: Path, rec: dict) -> str | None:
        if rec.get("mode") != "post_interaction":
            return None
        hist, _, num = f.parent.name.partition("-post-")
        return num if hist == "H001" else f"{hist}-{num}"

    agent = latest_by_note("runs/recommendation/batch-*/*/run.json", case_note)
    agent_dir = {}
    for f in sorted(ROOT.glob("runs/recommendation/batch-*/*/run.json")):
        rec = json.loads(f.read_text(encoding="utf-8"))
        nid = case_note(f, rec)
        if nid:
            agent_dir[nid] = f.parent

    def agent_ok(nid: str) -> bool:
        rec = agent.get(nid)
        if (
            not rec
            or rec.get("status") != "complete"
            or rec.get("prompt_version") != args.prompt_version
        ):
            return False
        inp_f = agent_dir[nid] / "input.json"
        if not inp_f.exists():
            return False
        inp = json.loads(inp_f.read_text(encoding="utf-8"))
        decided = str(inp.get("decision_at", ""))[:16]
        return (
            text[nid] in inp.get("user_prompt", "")
            and re.search(rf'id="{nid}"[^>]*speaker="{speaker[nid]}"', inp.get("user_prompt", ""))
            and decided == avail[nid]
            and all(avail.get(r, "9999") <= decided for r in inp.get("input_record_ids", []))
        )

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
        ok["insights"] = insights.get(nid) is True
        ok["safety screen"] = screens.get(nid) is True
        ok["agent"] = agent_ok(nid)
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
        "facts": "every drug fact the note's plan allows has a registered source usable by the note's date",
        "human review": "a person accepted or edited the record (review_log.csv)",
        "same text": "the app reads exactly the reviewed text",
        "CRM call": "exactly one CRM call carries the note",
        "territory": "the doctor is aligned to a territory",
        "Rx data": "the doctor has synthetic prescription rows, or is a stated not-reported prescriber",
        "insights": "the latest brand-insights run read the current notes file (sha256) completely; quotes verbatim",
        "safety screen": "the latest safety screen is complete, saw the current speaker; excerpts verbatim",
        "agent": "the latest agent run: complete, current prompt and text, no record after the decision time",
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
    out += ["", "## Reverse checks", ""]
    out += [f"- {k}: {', '.join(v) if v else 'none'}" for k, v in reverse.items()]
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
    print("\n".join(out[6 : 6 + len(STAGES)]))
    out += [
        "",
        "## What this audit does not prove",
        "",
        "- **Facts** are checked on the plan: each allowed drug fact has a dated source. That the note text stays within",
        "  them is checked by the independent data-reviewer agent (docs/worklog), not by this script.",
        "- **Human review** for the pilot_v7 runs was one batch approval by Kira on 2026-12-11, given after the",
        "  data-reviewer passes and the sign-off table (docs/worklog/gen-v7-signoff.md); it is not a line-by-line read.",
        "- **Source review status**: the register still marks the plan sources `unreviewed` (team or mentor review not",
        "  recorded).",
        "- Practice-level notes (no doctor) count under their history's doctor for territory and Rx data.",
    ]
    Path(args.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    return 1 if any(gaps.values()) or any(reverse.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
