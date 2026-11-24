"""Data loaders and calculations for the Command Center. No Streamlit here, so tests can import it.

Reads only saved outputs and approved inputs:
- runs/insights/<run_id>/          (scripts/run_insights.py)
- runs/recommendation/batch-*/     (scripts/run_eval_cases.py; latest batch per case wins)
- data/pilot/approved_v2/          (notes metadata, follow-up events)
- data/pilot/brand/brand_v2/       (synthetic Rx data, available_at-dated)
- app/dashboard_config.json        (Kira's dollar inputs; read only)
Never the eval answers or the hidden scenario plans.
"""

from __future__ import annotations

import csv
import json
import statistics
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/pilot/approved_v2"
BRAND = ROOT / "data/pilot/brand/brand_v2/brand_metrics.csv"
TERRITORIES = ROOT / "data/dashboard/territories.csv"
INSIGHTS_RUNS = ROOT / "runs/insights"
REC_RUNS = ROOT / "runs/recommendation"
DOLLAR_CONFIG = ROOT / "app/dashboard_config.json"

MIN_CASE_ELEMENTS = (
    "identifiable_patient",
    "identifiable_reporter",
    "suspect_product",
    "adverse_event",
)


def _csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _dt(s: str | None) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


def notes_meta(data_dir: Path = DATA) -> dict[str, dict]:
    """note_id -> metadata without the text (pages never need the text except drug safety)."""
    return {
        r["note_id"]: {k: v for k, v in r.items() if k != "text"}
        for r in _csv(data_dir / "notes.csv")
    }


def events(data_dir: Path = DATA) -> list[dict]:
    return _csv(data_dir / "followup_events.csv")


def is_safety_forward(ev: dict) -> bool:
    d = ev["description"].lower()
    return d.startswith("forwarded") and "safety" in d


def territory_of(path: Path = TERRITORIES, data_dir: Path = DATA) -> dict[str, str]:
    out = {r["hcp_id"]: r["territory"] for r in _csv(path)} if path.exists() else {}
    for r in _csv(data_dir / "hcps.csv"):
        if r["hcp_id"] in out:
            out.setdefault(r["site_id"], out[r["hcp_id"]])
    return out


def dollar_defaults(path: Path = DOLLAR_CONFIG) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    return {
        "value_per_patient_usd": cfg.get("value_per_patient_usd", 100000),
        "abandon_rate": cfg.get("abandon_rate", 0.18),
        "abandon_rate_low": cfg.get("abandon_rate_low", 0.10),
        "abandon_rate_high": cfg.get("abandon_rate_high", 0.494),
        "abandon_source": cfg.get("abandon_source", ""),
        "value_source": cfg.get("value_source", "A10"),
    }


# ---------- field leadership: access issues, status, Rx, revenue at risk ----------


@dataclass
class AccessIssue:
    note_id: str
    hcp_id: str
    site_id: str
    territory: str
    raised_at: datetime
    topic: str
    status: str  # see STATUS_LABELS
    status_source: str  # record that set the status, e.g. "H004-N04 (coordinator)"
    status_at: datetime | None
    handoff_days: float | None  # note -> first non-safety follow-up event


STATUS_LABELS = {
    "no_followup_logged": "No follow-up logged (unknown)",
    "handed_off": "Handed to access contact, outcome unknown",
    "still_open_per_office": "Office says still open",
    "resolved_per_office": "Office says resolved",
}
OPEN_STATUSES = {"no_followup_logged", "handed_off", "still_open_per_office"}


def access_issues(
    insights: dict, data_dir: Path = DATA, as_of: datetime | None = None
) -> list[AccessIssue]:
    """One issue per note that newly raises an access barrier (not a mention of an earlier one).

    Status comes only from records: a follow-up event for that note (handed off) or a later note
    at the same HCP/site whose extraction reports the office's view (resolved / still open). The
    latest record wins. Nothing is inferred: no record → "no follow-up logged (unknown)".
    """
    meta = notes_meta(data_dir)
    evs = [e for e in events(data_dir) if not is_safety_forward(e)]
    themes = insights["themes"]
    as_of = as_of or datetime.max

    issue_notes: dict[str, dict] = {}
    for t in themes:
        if t["theme_type"] == "access_barrier" and not t["mentions_earlier_request"]:
            issue_notes.setdefault(t["note_id"], t)

    updates = []  # (when, hcp/site key, status, source)
    for rec in insights["records"]:
        ext = rec.get("extraction") or {}
        upd = ext.get("access_status_update")
        if rec["status"] == "complete" and upd:
            m = meta[rec["note_id"]]
            updates.append(
                (
                    _dt(m["available_at"]),
                    m["hcp_id"] or m["site_id"],
                    upd["status"],
                    f"{rec['note_id']} ({upd['speaker_role']})",
                )
            )

    out = []
    for note_id, t in issue_notes.items():
        m = meta[note_id]
        raised = _dt(m["available_at"])
        if raised > as_of:
            continue
        key = m["hcp_id"] or m["site_id"]
        hist = []
        first_event = None
        for e in evs:
            at = _dt(e["available_at"])
            if e["originating_record_id"] == note_id and at <= as_of:
                hist.append((at, "handed_off", f"{e['event_id']} (rep recorded)"))
                first_event = min(first_event or at, at)
        for at, k, status, src in updates:
            if k == key and raised < at <= as_of:
                hist.append((at, status, src))
        hist.sort(key=lambda h: h[0])
        status, src, status_at = ("no_followup_logged", "", None)
        if hist:
            status_at, status, src = hist[-1]
        out.append(
            AccessIssue(
                note_id=note_id,
                hcp_id=m["hcp_id"],
                site_id=m["site_id"],
                territory=t["territory"],
                raised_at=raised,
                topic=t["topic"],
                status=status,
                status_source=src,
                status_at=status_at,
                handoff_days=round((first_event - raised).total_seconds() / 86400, 1)
                if first_event
                else None,
            )
        )
    # Several issues at one HCP may share one later status note; that is reported, not merged.
    return sorted(out, key=lambda i: i.raised_at)


def rx_as_of(as_of: datetime, path: Path = BRAND) -> tuple[dict[str, dict], str | None]:
    """Per HCP: latest available month's NBRx/TRx and 3-month TRx, using only rows with
    available_at <= as_of (syndicated data lag, A13). Returns (by_hcp, latest month)."""
    rows = [
        r
        for r in _csv(path)
        if r["family"] == "B" and r["hcp_id"] and _dt(r["available_at"]) <= as_of
    ]
    if not rows:
        return {}, None
    latest = max(r["month"] for r in rows)
    months = sorted({r["month"] for r in rows})[-3:]
    out: dict[str, dict] = {}
    for r in rows:
        d = out.setdefault(r["hcp_id"], {"nbrx_latest": 0, "trx_latest": 0, "trx_3m": 0})
        v = float(r["value"])
        if r["month"] == latest and r["measure"] in ("nbrx", "trx"):
            d[f"{r['measure']}_latest"] += v
        if r["month"] in months and r["measure"] == "trx":
            d["trx_3m"] += v
    return out, latest


def revenue_at_risk(open_issues: int, abandon_rate: float, value_per_patient: float) -> float:
    """A10 estimate: open access issues × chance the patient never starts × value per patient.

    One access issue ≈ one patient start at stake. Rx volume is NOT multiplied in (that would
    double count); it is shown beside the estimate to prioritize where to send access support.
    """
    return open_issues * abandon_rate * value_per_patient


def followthrough(data_dir: Path = DATA, territories: dict | None = None) -> list[dict]:
    """Days from a note becoming available to the first follow-up event recorded for it."""
    meta = notes_meta(data_dir)
    territories = territories or {}
    first: dict[str, tuple[datetime, dict]] = {}
    for e in events(data_dir):
        nid = e["originating_record_id"]
        if nid not in meta:
            continue
        at = _dt(e["available_at"])
        if nid not in first or at < first[nid][0]:
            first[nid] = (at, e)
    out = []
    for nid, (at, e) in first.items():
        m = meta[nid]
        out.append(
            {
                "note_id": nid,
                "territory": territories.get(
                    m["hcp_id"], territories.get(m["site_id"], "unassigned")
                ),
                "kind": "safety forward" if is_safety_forward(e) else "hand-off",
                "days": round((at - _dt(m["available_at"])).total_seconds() / 86400, 2),
            }
        )
    return out


# ---------- drug-safety queue ----------


def latest_case_runs(root: Path = REC_RUNS) -> dict[str, dict]:
    """case_id -> latest run.json across batch-* folders (batch names sort by time)."""
    out: dict[str, dict] = {}
    for b in sorted(p for p in root.glob("batch-*") if p.is_dir()):
        meta = (
            json.loads((b / "batch.json").read_text(encoding="utf-8"))
            if (b / "batch.json").exists()
            else {}
        )
        for case in sorted(p for p in b.iterdir() if (p / "run.json").exists()):
            run = json.loads((case / "run.json").read_text(encoding="utf-8"))
            run["_batch"] = b.name
            run["_split"] = meta.get("split")
            out[case.name] = run
    return out


def _next_business_day_end(d: datetime) -> datetime:
    nxt = d.date() + timedelta(days=1)
    while nxt.weekday() >= 5:
        nxt += timedelta(days=1)
    return datetime.combine(nxt, datetime.max.time())


def safety_queue(runs: dict[str, dict], data_dir: Path = DATA) -> list[dict]:
    """One queue item per flagged source record, plus one per incomplete run.

    Incomplete runs are queued for manual review: a failed screen is never "no concern".
    """
    meta = notes_meta(data_dir)
    forwards = {}
    for e in events(data_dir):
        if is_safety_forward(e):
            forwards.setdefault(e["originating_record_id"], e)

    items: dict[str, dict] = {}
    for case_id, run in sorted(runs.items()):
        if run.get("status") != "complete" or not run.get("result"):
            items[f"incomplete:{case_id}"] = {
                "key": case_id,
                "kind": "incomplete",
                "result": "screen incomplete: manual review",
                "cases": [case_id],
                "hcp_id": run.get("hcp_id"),
                "batch": run["_batch"],
                "errors": run.get("validation_errors", [])[:3],
            }
            continue
        s = run["result"]["safety"]
        if s["result"] == "none_detected":
            continue
        ev = s.get("evidence") or []
        source = ev[0]["record_id"] if ev else case_id
        it = items.get(source)
        if it is None:
            m = meta.get(source, {})
            occurred = _dt(m.get("occurred_at"))
            flagged_at = _dt(run["decision_at"]) if run["mode"] == "post_interaction" else None
            fwd = forwards.get(source)
            fwd_at = _dt(fwd["available_at"]) if fwd else None
            documented = set(s.get("minimum_elements_documented") or [])
            it = items[source] = {
                "key": source,
                "kind": "flag",
                "result": s["result"],
                "hcp_id": run.get("hcp_id"),
                "speaker_role": m.get("speaker_role"),
                "occurred_at": occurred,
                "flagged_at": flagged_at,
                "hours_to_flag": round((flagged_at - occurred).total_seconds() / 3600, 1)
                if flagged_at and occurred
                else None,
                "evidence": [(e["record_id"], e["excerpt"]) for e in ev],
                "product_or_event": s.get("product_or_event_as_documented"),
                "elements_documented": [x for x in MIN_CASE_ELEMENTS if x in documented],
                "elements_missing": [x for x in MIN_CASE_ELEMENTS if x not in documented],
                "missing_details": s.get("missing_details") or [],
                "pathway": s.get("proposed_pathway"),
                "forwarded_at": fwd_at,
                "forwarded_within_1bd": (fwd_at <= _next_business_day_end(occurred))
                if fwd_at and occurred
                else None,
                "cases": [],
                "batch": run["_batch"],
                "prompt_version": run.get("prompt_version"),
            }
        it["cases"].append(case_id)
        # Prefer the post-interaction run on the source note itself for timing.
        if run["mode"] == "post_interaction" and case_id.endswith(source) and not it["flagged_at"]:
            it["flagged_at"] = _dt(run["decision_at"])
    return list(items.values())


# ---------- AI operations ----------


def batch_stats(root: Path = REC_RUNS) -> list[dict]:
    out = []
    for b in sorted(p for p in root.glob("batch-*") if p.is_dir()):
        if not (b / "score.csv").exists() or not (b / "batch.json").exists():
            continue
        meta = json.loads((b / "batch.json").read_text(encoding="utf-8"))
        rows = _csv(b / "score.csv")

        def nums(col, rows=rows):
            return [float(r[col]) for r in rows if r.get(col) not in (None, "")]

        passed = [r.get("pass") == "True" for r in rows]
        out.append(
            {
                "batch": b.name,
                "created_at": meta.get("created_at") or b.name[6:21],
                "split": meta.get("split"),
                "prompt_version": meta.get("prompt_version"),
                "model": meta.get("model_requested") or (rows[0].get("model_id") if rows else None),
                "backend": meta.get("backend"),
                "cases": len(rows),
                "pass_rate": round(sum(passed) / len(passed), 3) if passed else None,
                "mean_cost_usd": round(statistics.mean(nums("cost_usd")), 4)
                if nums("cost_usd")
                else None,
                "median_latency_s": round(statistics.median(nums("latency_s")), 2)
                if nums("latency_s")
                else None,
            }
        )
    return out


def stage_latency(batch_dir: Path, insights_usage: dict | None) -> list[dict]:
    """Model-call latency vs end-to-end time per stage, from saved runs."""
    rows = _csv(batch_dir / "score.csv")
    out = []
    for mode, label in (("pre_call", "Pre-call brief"), ("post_interaction", "After-call result")):
        rs = [r for r in rows if r["mode"] == mode and r.get("latency_s")]
        if not rs:
            continue
        lat = [float(r["latency_s"]) for r in rs]
        wall = [float(r["wall_s"]) for r in rs if r.get("wall_s")]
        cost = [float(r["cost_usd"]) for r in rs if r.get("cost_usd")]
        out.append(
            {
                "stage": label,
                "runs": len(rs),
                "model_call_median_s": round(statistics.median(lat), 2),
                "end_to_end_median_s": round(statistics.median(wall), 2) if wall else None,
                "cost_per_run_usd": round(statistics.mean(cost), 4) if cost else None,
                "tokens_in_mean": round(statistics.mean(float(r["input_tokens"]) for r in rs)),
                "tokens_out_mean": round(statistics.mean(float(r["output_tokens"]) for r in rs)),
            }
        )
    if insights_usage and insights_usage.get("notes"):
        per = [u for u in insights_usage["per_note"] if u["latency_s"]]
        out.append(
            {
                "stage": "Insights extraction (per note)",
                "runs": len(per),
                "model_call_median_s": insights_usage.get("latency_median_s"),
                "end_to_end_median_s": None,
                "cost_per_run_usd": round(
                    insights_usage["reported_cost_usd"] / max(1, len(per)), 4
                ),
                "tokens_in_mean": round(insights_usage["input_tokens"] / max(1, len(per))),
                "tokens_out_mean": round(insights_usage["output_tokens"] / max(1, len(per))),
            }
        )
    return out


def annual_cost(
    reps: int,
    calls_per_week: float,
    weeks: float,
    briefs_per_call: float,
    cost_per_brief: float,
    insights_cost_per_note: float,
    batch_discount: float,
) -> dict:
    """annual = reps × calls/week × weeks × (briefs/call × cost/brief + insights/note × (1 − discount))"""
    calls = reps * calls_per_week * weeks
    briefs = calls * briefs_per_call * cost_per_brief
    insights = calls * insights_cost_per_note * (1 - batch_discount)
    total = briefs + insights
    return {
        "calls_per_year": calls,
        "briefs_usd": briefs,
        "insights_usd": insights,
        "total_usd": total,
        "per_rep_per_month_usd": total / reps / 12 if reps else 0.0,
    }


def today() -> date:
    return date.today()
