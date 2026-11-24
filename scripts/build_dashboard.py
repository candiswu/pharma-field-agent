"""Build the PFNA dashboard from saved files.

Reads approved pilot inputs, recommendation-agent runs and score files, computes every
dashboard number, and writes app/dashboard_data.json plus a self-contained app/dashboard.html.

No model calls and no timer: run this after new data is saved (a new run or follow-up event),
and the dashboard updates. Calculations are explained in docs/dashboard/CALCULATIONS.md.

    python scripts/build_dashboard.py                       # repo defaults
    python scripts/build_dashboard.py --source-root ../pharma-field-agent-rec
"""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# handled_by -> dashboard team. MSL and medical information are one pathway (mentor).
TEAM = {
    "access_reimbursement": "access",
    "medical_information": "medical",
    "msl": "medical",
    "patient_support": "assist",
    "rep": "rep",
}
# status_level (SPEC section 5) -> dashboard status
STATUS = {
    "request_addressed": "resolved",
    "ultimate_outcome": "resolved",
    "request_submitted": "pending",
    "contact_made": "pending",
}


def barrier(text: str) -> str:
    """Keyword label for the access barrier, read from the note and its follow-up events."""
    t = text.lower()
    if "prior auth" in t:
        return "Prior authorization"
    if "out-of-pocket" in t or "cost" in t or "afford" in t:
        return "Patient cost"
    if "coverage" in t or "specialty pharmacy" in t:
        return "Coverage process"
    return "Access support (type not stated)"


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def ts(value: str) -> datetime:
    return datetime.fromisoformat(value)


def note_key(row: dict) -> str:
    nid = row["note_id"]
    return nid if nid.startswith("H") else f"{row['hcp_id']}-{nid}"


def latest_runs(runs_dir: Path) -> tuple[dict, dict, dict]:
    """Latest complete run per case across batches (later batch wins), plus its score row."""
    runs, scores, batch_of = {}, {}, {}
    for batch in sorted(runs_dir.glob("batch-*")):
        score_rows = {}
        if (batch / "score.csv").exists():
            score_rows = {r["case_id"]: r for r in read_csv(batch / "score.csv")}
        for case in sorted(p for p in batch.iterdir() if p.is_dir()):
            run_file = case / "run.json"
            if not run_file.exists():
                continue
            run = json.loads(run_file.read_text())
            runs[case.name] = run
            batch_of[case.name] = batch.name
            if case.name in score_rows:
                scores[case.name] = score_rows[case.name]
    return runs, scores, batch_of


def build(source_root: Path, data_dir: Path, runs_dir: Path, config: dict) -> dict:
    notes = {note_key(r): r for r in read_csv(data_dir / "notes.csv")}
    hcps = {r["hcp_id"]: r for r in read_csv(data_dir / "hcps.csv")}
    events = read_csv(data_dir / "followup_events.csv")
    terr = {r["hcp_id"]: r["territory"] for r in read_csv(REPO / config["territories_file"])}
    runs, scores, batch_of = latest_runs(runs_dir)

    def resolve_ref(hcp: str, rid: str) -> str:
        return rid if rid.startswith("H") or rid.startswith("U") else f"{hcp}-{rid}"

    ev_by_origin = defaultdict(list)
    for e in events:
        ev_by_origin[resolve_ref(e["hcp_id"], e["originating_record_id"])].append(e)

    def is_safety_forward(e: dict) -> bool:
        d = e["description"].lower()
        return d.startswith("forwarded") and "safety" in d

    out_notes, access, safety = [], [], []
    for case_id, run in runs.items():
        if run.get("mode") != "post_interaction":
            continue
        hcp = run["hcp_id"]
        nid = resolve_ref(hcp, case_id.split("-post-")[1])
        note = notes.get(nid, {})
        res = run.get("result") or {}
        complete = run.get("status") == "complete" and bool(res)
        acts = res.get("proposed_actions", [])
        teams = sorted({TEAM[a["handled_by"]] for a in acts if a.get("handled_by") in TEAM})
        sl = (res.get("safety") or {}).get("result") if complete else None
        occurred = note.get("occurred_at") or run["decision_at"]
        row = {
            "id": nid,
            "hcp": hcp,
            "hcp_name": hcps.get(hcp, {}).get("hcp_name", hcp),
            "site": hcps.get(hcp, {}).get("site_name", ""),
            "territory": terr.get(hcp, "Unassigned"),
            "date": occurred[:10],
            "month": occurred[:7],
            "speaker": note.get("speaker_role", "unknown"),
            "channel": note.get("channel", ""),
            "text": note.get("text", ""),
            "complete": complete,
            "teams": teams,
            "needs_action": any(a["action_type"] != "no_additional_action" for a in acts),
            "safety": sl or "review_required",
            "actions": [
                {
                    "type": a["action_type"],
                    "team": TEAM.get(a.get("handled_by") or "", "none"),
                    "rationale": a.get("rationale", ""),
                    "evidence": a.get("evidence", []),
                }
                for a in acts
            ],
            "safety_evidence": (res.get("safety") or {}).get("evidence", []),
            "safety_event": (res.get("safety") or {}).get("product_or_event_as_documented"),
            "run_id": run.get("run_id"),
            "batch": batch_of[case_id],
            "cost_usd": (run.get("usage") or {}).get("reported_cost_usd"),
            "latency_s": run.get("latency_s"),
        }
        out_notes.append(row)

        # Access issues: one per note with an access action, matched to its follow-up event.
        for a in acts:
            if a.get("handled_by") == "access_reimbursement":
                evs = sorted(ev_by_origin.get(nid, []), key=lambda e: e["occurred_at"])
                evs = [e for e in evs if not is_safety_forward(e)]
                ev = evs[-1] if evs else None
                days = (ts(evs[0]["occurred_at"]) - ts(occurred)).days if evs else None
                access.append(
                    {
                        "id": nid,
                        "hcp": hcp,
                        "hcp_name": row["hcp_name"],
                        "site": row["site"],
                        "territory": row["territory"],
                        "date": row["date"],
                        "month": row["month"],
                        "need": (a.get("evidence") or [{}])[0].get("excerpt", ""),
                        "barrier": barrier(
                            note.get("text", "") + " " + " ".join(e["description"] for e in evs)
                        ),
                        "status": STATUS.get(ev["status_level"], "pending") if ev else "none",
                        "days_to_handoff": max(days, 0) if days is not None else None,
                        # first date each milestone was logged (SPEC section 5 status levels)
                        "stages": {
                            lvl: min(
                                (e["occurred_at"][:10] for e in evs if e["status_level"] == lvl),
                                default=None,
                            )
                            for lvl in (
                                "request_submitted",
                                "contact_made",
                                "request_addressed",
                                "ultimate_outcome",
                            )
                        },
                    }
                )
                break

        if sl == "potential_safety_information":
            fwd = [e for e in ev_by_origin.get(nid, []) if is_safety_forward(e)]
            cited = {resolve_ref(hcp, ev["record_id"]) for ev in row["safety_evidence"]}
            earlier = [
                e
                for ref in cited - {nid}
                for e in ev_by_origin.get(ref, [])
                if is_safety_forward(e)
            ]
            hours = (
                (ts(fwd[0]["occurred_at"]) - ts(occurred)).total_seconds() / 3600 if fwd else None
            )
            safety.append(
                {
                    "id": nid,
                    "hcp_name": row["hcp_name"],
                    "date": row["date"],
                    "month": row["month"],
                    "speaker": row["speaker"],
                    "event": row["safety_event"],
                    "forward": "forwarded" if fwd else ("earlier" if earlier else "not_recorded"),
                    "hours_to_forward": round(hours, 1) if hours is not None else None,
                }
            )

    # Manual baseline proxy: without the agent, the next routine visit is the next chance to act.
    gaps = []
    by_hcp = defaultdict(list)
    for n in notes.values():
        by_hcp[n["hcp_id"]].append(ts(n["occurred_at"]))
    for dates in by_hcp.values():
        dates.sort()
        gaps += [(b - a).days for a, b in zip(dates, dates[1:], strict=False)]

    # Pre-call briefs: latest per HCP.
    briefs = {}
    for _case_id, run in sorted(runs.items(), key=lambda kv: kv[1]["decision_at"]):
        if run.get("mode") == "pre_call" and run.get("result"):
            r = run["result"]
            briefs[run["hcp_id"]] = {
                "date": run["decision_at"][:10],
                "recap": r.get("recap", ""),
                "outstanding": [o.get("description", "") for o in r.get("outstanding_items", [])],
                "objectives": [
                    o if isinstance(o, str) else o.get("objective") or o.get("description", "")
                    for o in r.get("discussion_objectives", [])
                ],
                "safety": (r.get("safety") or {}).get("result"),
            }

    def truthy(v: str) -> bool:
        return str(v).strip().lower() == "true"

    sc = list(scores.values())
    quality = {
        "cases": len(sc),
        "passed": sum(truthy(r["pass"]) for r in sc),
        "complete": sum(truthy(r["complete"]) for r in sc),
        "evidence_ok": sum(truthy(r["evidence"]) for r in sc),
        "safety_ok": sum(truthy(r["safety"]) for r in sc),
        "median_latency_s": round(statistics.median(float(r["latency_s"]) for r in sc), 1)
        if sc
        else None,
        "cost_per_note_usd": round(statistics.mean(float(r["cost_usd"]) for r in sc), 3)
        if sc
        else None,
        "batches": sorted(set(batch_of[c] for c in scores)),
    }

    nbrx = read_csv(REPO / config["nbrx_file"])
    for r in nbrx:
        r["nbrx"] = int(r["nbrx"])

    return {
        "built_at": datetime.now().isoformat(timespec="minutes"),
        "latest_data_at": max(n["date"] for n in out_notes),
        "config": config,
        "notes": sorted(out_notes, key=lambda n: n["date"]),
        "access": sorted(access, key=lambda a: a["date"]),
        "safety": sorted(safety, key=lambda s: s["date"]),
        "visit_gap_median_days": statistics.median(gaps) if gaps else None,
        "visit_gaps_n": len(gaps),
        "briefs": briefs,
        "hcps": hcps,
        "quality": quality,
        "nbrx": nbrx,
        "sources": {
            "data_dir": str(data_dir.relative_to(source_root)),
            "runs_dir": str(runs_dir.relative_to(source_root)),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--source-root", type=Path, default=REPO, help="repo holding data/ and runs/")
    ap.add_argument("--data-dir", default="data/pilot/approved_v2")
    ap.add_argument("--runs-dir", default="runs/recommendation")
    ap.add_argument("--out", type=Path, default=REPO / "app")
    args = ap.parse_args()

    root = args.source_root.resolve()
    config = json.loads((REPO / "app" / "dashboard_config.json").read_text())
    data = build(root, root / args.data_dir, root / args.runs_dir, config)

    args.out.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=1)
    (args.out / "dashboard_data.json").write_text(payload + "\n")
    template = (REPO / "app" / "dashboard_template.html").read_text()
    html = template.replace("/*__DATA__*/null", payload.replace("</", "<\\/"))
    (args.out / "dashboard.html").write_text(html)
    print(
        f"{len(data['notes'])} notes, {len(data['access'])} access issues, "
        f"{len(data['safety'])} safety flags -> {args.out / 'dashboard.html'}"
    )


if __name__ == "__main__":
    main()
