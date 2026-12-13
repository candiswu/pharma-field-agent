"""Data loaders and calculations for the Field Insights Hub. No Streamlit here, so tests can import it.

Reads only saved outputs and approved inputs:
- runs/insights/<run_id>/          (scripts/run_insights.py)
- runs/recommendation/batch-*/     (scripts/run_eval_cases.py; latest batch per case wins)
- demo_crm/validated/              (Proposed SPEC v1.15: the demo CRM's validated layer = the golden
                                   approved_v5 notes + live notes a reviewer approved; pfna.crm)
- data/pilot/brand/brand_v5/       (synthetic Rx data, available_at-dated)
- app/dashboard_config.json        (Kira's dollar inputs; read only)
- data/pilot/context/ctx_v3/       (territories, alignment, goals; via pfna.context, as-of)
- runs/safety_screen/ (per-note screen output for the safety queue; score.json aggregates for Quality),
  runs/eval_gate/, runs/baseline/ (Quality page; derived scores only)
- config/*.yaml, research/source_register.csv, docs/ASSUMPTIONS.md (Lineage page)
Never the eval answers or the hidden scenario plans.
"""

from __future__ import annotations

import calendar
import csv
import json
import re
import statistics
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GOLDEN = ROOT / "data/pilot/approved_v5"  # read only; the demo CRM is copied from it on reset

from pfna import crm  # noqa: E402

crm.ensure()
DATA = (
    crm.validated_dir()
)  # validated layer only: the Field Insights Hub never reads unreviewed notes
BRAND = ROOT / "data/pilot/brand/brand_v5/brand_metrics.csv"
CONTEXT_SET = ROOT / "data/pilot/context/ctx_v3"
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


def note_texts(data_dir: Path = DATA) -> dict[str, dict]:
    """note_id -> {text, speaker_role, occurred_at} for the drug safety queue only (drug safety may
    read the note; commercial pages never call this). Live notes included."""
    out = {
        r["note_id"]: {k: r[k] for k in ("text", "speaker_role", "occurred_at")}
        for r in _csv(data_dir / "notes.csv")
    }
    for n in crm.live_notes():
        out[n["note_id"]] = {k: n[k] for k in ("text", "speaker_role", "occurred_at")}
    return out


def events(data_dir: Path = DATA) -> list[dict]:
    return _csv(data_dir / "followup_events.csv")


def is_safety_forward(ev: dict) -> bool:
    d = ev["description"].lower()
    return d.startswith("forwarded") and "safety" in d


def territory_of(
    as_of: datetime | None = None, set_dir: Path = CONTEXT_SET, data_dir: Path = DATA
) -> dict[str, str]:
    """hcp_id (and site_id) -> territory name, from the data spine's alignment (ctx_v1), as known
    at ``as_of``. Site-level notes map through their site. Unaligned → missing (shown 'unassigned')."""
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    when = as_of or datetime.max
    names = {t.territory_id: t.territory_name for t in visible(ctx.territories, when)}
    out: dict[str, str] = {}
    for a in visible(ctx.alignment, when):
        if a.territory_id in names:
            out[a.hcp_id] = names[a.territory_id]
            out.setdefault(a.site_id, names[a.territory_id])
    return out


def goal_gap(as_of: datetime, set_dir: Path = CONTEXT_SET, brand: Path = BRAND) -> list[dict]:
    """Per territory and month: goal (published by ``as_of``) vs synthetic NBRx actual (only months
    whose Rx data was published by ``as_of``; A13 lag). One row per territory-month with a goal.

    Goals come from the fictional forecast (data-spine T7/T8); actual = sum over HCPs aligned to the
    territory. Rows are territories, never reps compared with each other (R2).
    """
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    terr = {t.territory_id: t for t in visible(ctx.territories, as_of)}
    hcp_terr = {a.hcp_id: a.territory_id for a in visible(ctx.alignment, as_of)}
    goals = [g for g in visible(ctx.goals, as_of) if g.territory_id in terr]
    metrics = {g.metric for g in goals}
    actual: dict[tuple[str, str], float] = {}
    for r in _csv(brand):
        if (
            r["family"] == "B"
            and r["measure"] in metrics
            and r["hcp_id"] in hcp_terr
            and _dt(r["available_at"]) <= as_of
        ):
            k = (hcp_terr[r["hcp_id"]], r["month"])
            actual[k] = actual.get(k, 0.0) + float(r["value"])
    out = []
    for g in sorted(goals, key=lambda g: (g.territory_id, g.month)):
        a = actual.get((g.territory_id, g.month))
        out.append(
            {
                "territory": terr[g.territory_id].territory_name,
                "territory_id": g.territory_id,
                "cycle": g.cycle,
                "month": g.month,
                "metric": g.metric,
                "unit": g.unit,
                "goal": g.goal,
                "actual": a,
                "gap": None if a is None else a - g.goal,
            }
        )
    return out


def lifetime_value(cfg: dict) -> dict:
    """A10 revised (mentor, Dec 4): average list-price revenue from one patient who starts therapy.

    LTV = price per cycle × (share completing the course × cycles in the course
                             + share stopping for side effects × cycles before that stop).
    Patients who stop for any other reason count as 0 cycles, so this is a lower bound.
    """
    lv = cfg.get("lifetime_value") or {}
    if not lv:
        return {"value": None}
    price = float(lv["price_per_cycle_usd"])
    full = float(lv["cycles_full_course"]) * float(lv["share_complete_course"])
    early = float(lv["share_stop_side_effects"]) * float(lv["cycles_before_side_effect_stop"])
    cycles = full + early
    return {
        "value": round(price * cycles, -3),
        "expected_cycles": cycles,
        "price_per_cycle": price,
        "inputs": lv,
    }


def dollar_defaults(path: Path = DOLLAR_CONFIG) -> dict:
    # No silent fallback (data scientist, Dec 11): a missing config used to give $100k / 18% without a word, a 3.9x
    # swing in every dollar figure. Fail loudly instead; pages already catch errors and say numbers are unavailable.
    if not path.exists():
        raise FileNotFoundError(f"dollar config missing: {path}")
    cfg = json.loads(path.read_text(encoding="utf-8"))
    ltv = lifetime_value(cfg)
    conservative = cfg.get("value_conservative_usd", cfg.get("value_per_patient_usd", 100000))
    return {
        "value_per_patient_usd": ltv["value"] or conservative,
        "value_conservative_usd": conservative,
        "lifetime_value": ltv,
        "abandon_rate": cfg.get("abandon_rate", 0.18),
        "abandon_rate_low": cfg.get("abandon_rate_low", 0.10),
        "abandon_rate_high": cfg.get("abandon_rate_high", 0.494),
        "abandon_source": cfg.get("abandon_source", ""),
        "value_source": (
            "A10: lifetime value per patient at list price, lower bound (S094, S064, S065)"
            if ltv["value"]
            else cfg.get("value_source", "A10")
        ),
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
    # later notes at the same office about the same kind of problem, raised while this one was
    # still open: counted as updates to this issue, not as new issues (no double counting)
    also_raised_in: list[str] = field(default_factory=list)


STATUS_LABELS = {
    "no_followup_logged": "No follow-up logged (unknown)",
    "handed_off": "Handed to access contact, outcome unknown",
    "still_open_per_office": "Office says still open",
    "resolved_per_office": "Office says resolved",
    "office_update_topic_unclear": "Office update, topic unclear",
}
OPEN_STATUSES = {"no_followup_logged", "handed_off", "still_open_per_office",
                 "office_update_topic_unclear"}  # fmt: skip
# Known open (final review, Dec 11; mentor + data scientist): raised and handed to the access contact, or the office
# says it is still open. The other open statuses are unknown (nothing logged, or an office update whose topic is
# unclear), so revenue at risk is shown as a range: known open only, up to all open or unknown. Missing history
# stays unknown: neither end is a forecast.
KNOWN_OPEN_STATUSES = {"handed_off", "still_open_per_office"}


def money_m(x: float) -> str:
    """$1,466,640 -> '$1.47M' (headline tiles)."""
    return f"${x / 1e6:.2f}M"


def risk_range(n_known: int, n_all: int, abandon_rate: float, value_per_patient: float) -> str:
    """Revenue at risk as one string used on every page: '$1.47M–$2.10M' (or one value if equal)."""
    lo = revenue_at_risk(n_known, abandon_rate, value_per_patient)
    hi = revenue_at_risk(n_all, abandon_rate, value_per_patient)
    return money_m(hi) if lo == hi else f"{money_m(lo)}–{money_m(hi)}"


def access_issues(
    insights: dict,
    data_dir: Path = DATA,
    as_of: datetime | None = None,
    territories: dict[str, str] | None = None,
) -> list[AccessIssue]:
    """One issue per note that newly raises an access barrier (not a mention of an earlier one).

    Status comes only from records: a follow-up event for that note (handed off) or a later note
    at the same HCP/site whose extraction reports the office's view (resolved / still open). The
    latest record wins. Nothing is inferred: no record → "no follow-up logged (unknown)".
    ``territories`` (hcp/site → name, from ``territory_of``) overrides the territory saved in the
    insights run, which used an older proposed mapping.

    No double counting (Kira, Dec 4; Candis to confirm): a later note at the same HCP/site with the
    same topic, raised while an earlier issue there is not yet resolved, is an update to that issue
    (listed in ``also_raised_in``), not a new one. Different topics stay separate, because we never
    infer that two notes are about the same patient (H005). This stops the dollar figures from moving when the
    AI tags a follow-up as a new request. Unknown issues (nothing logged, topic unclear) count as open, so revenue
    at risk is shown as a range from known open only up to open or unknown (final review, Dec 11).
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
    hists: dict[str, list] = {}  # issue note_id -> its status history (for the topic check below)
    open_by: dict[
        tuple[str, str], tuple[AccessIssue, list]
    ] = {}  # (hcp/site, topic) -> issue, hist
    for note_id, t in sorted(issue_notes.items(), key=lambda x: _dt(meta[x[0]]["available_at"])):
        m = meta[note_id]
        raised = _dt(m["available_at"])
        if raised > as_of:
            continue
        key = m["hcp_id"] or m["site_id"]
        prev = open_by.get((key, t["topic"]))
        if prev:
            earlier = [h for h in prev[1] if h[0] <= raised]
            if not earlier or earlier[-1][1] != "resolved_per_office":
                issue, hist = prev
                issue.also_raised_in.append(note_id)
                for e in evs:  # a hand-off recorded on the later note updates the same issue
                    at = _dt(e["available_at"])
                    if e["originating_record_id"] == note_id and at <= as_of:
                        hist.append((at, "handed_off", f"{e['event_id']} (rep recorded)"))
                hist.sort(key=lambda h: h[0])
                if hist:
                    issue.status_at, issue.status, issue.status_source = hist[-1]
                continue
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
                territory=t["territory"]
                if territories is None
                else territories.get(m["hcp_id"]) or territories.get(m["site_id"], "unassigned"),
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
        open_by[(key, t["topic"])] = (out[-1], hist)
        hists[note_id] = hist

    # Cautious rule (Kira, Dec 11, after the reviewer's finding): an office "resolved" note carries no topic. If
    # one such note would close open issues with DIFFERENT topics at the same HCP/site, we cannot tell which one the
    # office meant, so none counts as resolved: each becomes "office update, topic unclear" and stays open. Same
    # topic, or only one open issue there: resolved as before. Never inferred, so the resolved count stays conservative.
    closes: dict[
        str, list[tuple[AccessIssue, int]]
    ] = {}  # status source -> issues it would resolve
    for issue in out:
        hist = hists[issue.note_id]
        for k, (_, status, src) in enumerate(hist):
            was_open = k == 0 or hist[k - 1][1] != "resolved_per_office"
            if status == "resolved_per_office" and was_open:
                closes.setdefault(src, []).append((issue, k))
    for hits in closes.values():
        if len({issue.topic for issue, _ in hits}) > 1:
            for issue, k in hits:
                at, _, s = hists[issue.note_id][k]
                hists[issue.note_id][k] = (at, "office_update_topic_unclear", s)
    for issue in out:
        if hists[issue.note_id]:
            issue.status_at, issue.status, issue.status_source = hists[issue.note_id][-1]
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
        d = out.setdefault(
            r["hcp_id"], {"nbrx_latest": 0, "trx_latest": 0, "trx_3m": 0, "class_trx_3m": 0}
        )
        v = float(r["value"])
        if r["month"] == latest and r["measure"] in ("nbrx", "trx"):
            d[f"{r['measure']}_latest"] += v
        if r["month"] in months and r["measure"] in ("trx", "class_trx"):
            d[f"{r['measure']}_3m"] += v
    for d in (
        out.values()
    ):  # Kisqali share of the doctor's CDK4/6 class (brand_v4 on; None without class data)
        d["share_3m"] = d["trx_3m"] / d["class_trx_3m"] if d["class_trx_3m"] else None
    return out, latest


def territory_rx(path: Path = BRAND, as_of: datetime | None = None) -> list[dict]:
    """Brand performance by month, whole territory (sums over prescribers; no HCP shown). Kisqali NBRx/TRx and,
    when the set has it (brand_v4 on), the CDK4/6 class total and Kisqali's share of it (mentor S059; A13).
    With ``as_of``, only months published by then (syndicated lag, A13; no future data on screen)."""
    by: dict[str, dict] = {}
    for r in _csv(path):
        if as_of is not None and _dt(r["available_at"]) > as_of:
            continue
        if r["family"] == "B" and r["hcp_id"]:
            d = by.setdefault(r["month"], {"month": r["month"], "available_at": r["available_at"]})
            d[r["measure"]] = d.get(r["measure"], 0) + float(r["value"])
    out = []
    for m in sorted(by):
        d = by[m]
        if d.get("class_trx"):
            d["trx_share"] = d["trx"] / d["class_trx"]
            d["nbrx_share"] = d["nbrx"] / d["class_nbrx"] if d.get("class_nbrx") else None
        out.append(d)
    return out


# ---------- field leadership scorecard (SPEC v1.18; research 2026-12-10: S025, S085-S088) ----------
def _months_between(a: str, b: str) -> int:
    (ya, ma), (yb, mb) = map(int, a.split("-")), map(int, b.split("-"))
    return (yb - ya) * 12 + (mb - ma)


def field_execution(as_of: datetime, set_dir: Path = CONTEXT_SET) -> list[dict]:
    """Leading indicators per territory for the call-plan cycle that contains ``as_of`` (S085): target doctors on
    the plan, how many were reached (at least one call this cycle), planned calls to date vs calls made on targets
    (call-plan adherence). From the CRM call log and the published plan; territories, never reps ranked (R2)."""
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    terr = {t.territory_id: t for t in visible(ctx.territories, as_of)}
    m = as_of.strftime("%Y-%m")
    plan = [p for p in visible(ctx.call_plan, as_of)
            if p.month_start <= m <= p.month_end and p.territory_id in terr]  # fmt: skip
    calls = visible(ctx.calls, as_of)
    out = []
    for tid, t in sorted(terr.items()):
        rows = [p for p in plan if p.territory_id == tid]
        if not rows:
            continue
        start = min(p.month_start for p in rows)
        # full months before this one + the share of this month that has passed (mid-month adherence is not
        # understated by counting the whole month's plan)
        days = calendar.monthrange(as_of.year, as_of.month)[1]
        elapsed = _months_between(start, m) + as_of.day / days
        targets = {p.hcp_id for p in rows if p.planned_calls_per_month > 0}
        planned = round(
            sum(p.planned_calls_per_month for p in rows if p.hcp_id in targets) * elapsed, 1
        )
        cyc = [
            c
            for c in calls
            if c.rep_id == t.rep_id and start <= c.occurred_at.strftime("%Y-%m") <= m
        ]
        on_target = [c for c in cyc if c.hcp_id in targets]
        reached = {c.hcp_id for c in on_target}
        out.append({
            "territory": t.territory_name, "territory_id": tid, "cycle": rows[0].cycle,
            "months_elapsed": elapsed, "targets": len(targets), "reached": len(reached),
            "reach": len(reached) / len(targets) if targets else None,
            "planned_calls": planned, "calls_on_targets": len(on_target),
            "adherence": len(on_target) / planned if planned else None, "all_calls": len(cyc),
        })  # fmt: skip
    return out


def territory_month_rx(
    as_of: datetime, set_dir: Path = CONTEXT_SET, brand: Path = BRAND
) -> list[dict]:
    """Prescriber measures summed per territory and month, only months published by ``as_of`` (lag, A13)."""
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    names = {t.territory_id: t.territory_name for t in visible(ctx.territories, as_of)}
    hcp_terr = {a.hcp_id: a.territory_id for a in visible(ctx.alignment, as_of)}
    acc: dict[tuple[str, str], dict] = {}
    for r in _csv(brand):
        if r["family"] != "B" or r["hcp_id"] not in hcp_terr or _dt(r["available_at"]) > as_of:
            continue
        tid = hcp_terr[r["hcp_id"]]
        d = acc.setdefault((tid, r["month"]), {"territory_id": tid, "territory": names.get(tid, tid),
                                               "month": r["month"]})  # fmt: skip
        d[r["measure"]] = d.get(r["measure"], 0.0) + float(r["value"])
    return [acc[k] for k in sorted(acc)]


# Adoption groups (PROPOSED A37): Kisqali's share of the doctor's new CDK4/6 patients, year to date in
# published data. The rules live in pfna.segments with the potential x adoption segments (A38); the
# names below are kept for the pages and tests that already use them.
from pfna import segments as hcp_seg  # noqa: E402

SEGMENTS = hcp_seg.ADOPTION
SEGMENT_CUTS = hcp_seg.SHARE_CUTS
MIN_CLASS_STARTS = hcp_seg.MIN_CLASS_STARTS
NOT_CALLED_DAYS = 60
segment_of = hcp_seg.adoption_of


def _targets(
    as_of: datetime,
    set_dir: Path = CONTEXT_SET,
    brand: Path = BRAND,
    rx_published_by: datetime | None = None,
    rx_from_month: str | None = None,
):
    """Target doctors aligned to a territory on ``as_of``, their prescription sums from data published
    by ``rx_published_by`` (default ``as_of``; lag, A13) for months from ``rx_from_month`` on (default:
    all), and their last call by ``as_of``. Shared by the segment views."""
    rx_published_by = rx_published_by or as_of
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    names = {t.territory_id: t.territory_name for t in visible(ctx.territories, as_of)}
    hcp_terr = {
        a.hcp_id: a.territory_id for a in visible(ctx.alignment, as_of) if a.territory_id in names
    }
    rx: dict[str, dict[str, float]] = {}
    for r in _csv(brand):
        if (
            r["family"] == "B"
            and r["hcp_id"] in hcp_terr
            and _dt(r["available_at"]) <= rx_published_by
            and (rx_from_month is None or r["month"] >= rx_from_month)
        ):
            d = rx.setdefault(r["hcp_id"], {})
            d[r["measure"]] = d.get(r["measure"], 0.0) + float(r["value"])
    last_call: dict[str, datetime] = {}
    for c in visible(ctx.calls, as_of):
        if c.occurred_at <= as_of and c.occurred_at > last_call.get(c.hcp_id, datetime.min):
            last_call[c.hcp_id] = c.occurred_at
    return names, hcp_terr, rx, last_call


def calls_by_hcp(as_of: datetime, since: datetime, set_dir: Path = CONTEXT_SET) -> dict[str, int]:
    """Rep calls per doctor from ``since`` up to ``as_of`` (CRM records visible by then). Internal: pages
    show totals per segment only, never a doctor's own count."""
    from pfna.context import as_of as visible
    from pfna.context import load_context

    out: dict[str, int] = {}
    for c in visible(load_context(set_dir).calls, as_of):
        if since <= c.occurred_at <= as_of:
            out[c.hcp_id] = out.get(c.hcp_id, 0) + 1
    return out


def adoption_segments(
    as_of: datetime, set_dir: Path = CONTEXT_SET, brand: Path = BRAND
) -> tuple[list[dict], dict[str, int]]:
    """Target doctors per territory by adoption segment, with how many were not called in the last
    ``NOT_CALLED_DAYS`` days. Only data published by ``as_of`` (lag, A13). Counts only, no doctor listed.
    Returns (rows of territory x segment, doctors without prescription data per territory)."""
    names, hcp_terr, rx, last_call = _targets(as_of, set_dir, brand)
    cutoff = as_of - timedelta(days=NOT_CALLED_DAYS)
    acc: dict[tuple[str, str], dict] = {}
    no_data: dict[str, int] = {}
    for h, tid in hcp_terr.items():
        d = rx.get(h)
        if (
            not d or "class_nbrx" not in d
        ):  # not in the demo brand set: unknown, never "zero" (missing stays unknown)
            no_data[names[tid]] = no_data.get(names[tid], 0) + 1
            continue
        seg = segment_of(d.get("nbrx", 0.0), d["class_nbrx"])
        row = acc.setdefault((tid, seg), {"territory_id": tid, "territory": names[tid], "segment": seg,
                                          "doctors": 0, "not_called": 0})  # fmt: skip
        row["doctors"] += 1
        row["not_called"] += last_call.get(h, datetime.min) < cutoff
    order = {s: i for i, s in enumerate(SEGMENTS)}
    return sorted(acc.values(), key=lambda r: (r["territory_id"], order[r["segment"]])), no_data


def hcp_segments(
    as_of: datetime, set_dir: Path = CONTEXT_SET, brand: Path = BRAND
) -> tuple[dict[str, dict], int]:
    """Each target doctor's potential tier, adoption group and segment (A38) from the latest segment
    build published by ``as_of``: prescription data published by the build date, last 12 months only.
    Segments are held between builds, like real target lists; territory and last call are as of
    ``as_of``. INTERNAL: pages show counts per segment, never a doctor's own segment. Returns (per
    doctor, doctors without prescription data in the build: unknown, never counted as zero)."""
    build = hcp_seg.latest_build(as_of)
    if build is None:
        names, hcp_terr, _, _ = _targets(as_of, set_dir, brand)
        return {}, len(hcp_terr)
    names, hcp_terr, rx, last_call = _targets(
        as_of, set_dir, brand, rx_published_by=build, rx_from_month=hcp_seg.window_start(build)
    )
    known = {h: d for h, d in rx.items() if "class_nbrx" in d and "class_trx" in d}
    tiers = hcp_seg.potential_tiers({h: d["class_trx"] for h, d in known.items()})
    out = {}
    for h, d in known.items():
        adoption = hcp_seg.adoption_of(d.get("nbrx", 0.0), d["class_nbrx"])
        out[h] = {
            "territory": names[hcp_terr[h]],
            "tier": tiers[h],
            "adoption": adoption,
            "segment": hcp_seg.segment_of(tiers[h], adoption),
            "class_trx": d["class_trx"],
            "class_nbrx": d["class_nbrx"],
            "nbrx": d.get("nbrx", 0.0),
            "last_call": last_call.get(h),
        }
    return out, len(hcp_terr) - len(out)


def segment_build(as_of: datetime, brand: Path = BRAND) -> dict:
    """Which segment build is in force on ``as_of``: its date, the prescription months it used (published
    by the build date, last 12 months) and the next rebuild. Read from the data, so it follows any change."""
    build = hcp_seg.latest_build(as_of)
    months: list[str] = []
    if build is not None:
        start = hcp_seg.window_start(build)
        months = sorted({
            r["month"] for r in _csv(brand)
            if r["family"] == "B" and _dt(r["available_at"]) <= build and r["month"] >= start
        })  # fmt: skip
    return {"build": build, "months": months, "next": hcp_seg.next_build(as_of)}


# Theme types shown per HCP segment: needs the field meets with call time and approved materials. Safety
# themes go to drug safety, never into commercial views; "other" is not actionable. Access barriers are left
# out on purpose: showing access counts by prescriber segment invites steering reimbursement help by
# prescribing volume, the inducement pattern OIG warns about (A2, S075; SPEC v1.32). Access is shown once,
# across all segments.
BARRIER_TYPES = ("education_need", "objection", "competitor_mention")


def _quarter(date_or_month: str) -> str:
    """'2026-04-02T..' or '2026-04' -> 'Q2'; '' for a missing date."""
    return f"Q{(int(date_or_month[5:7]) - 1) // 3 + 1}" if len(date_or_month) >= 7 else ""


def segment_summary(as_of: datetime, insights: dict, threshold) -> dict:
    """Leadership view of the segments: one row per segment with doctors, share of class volume,
    Kisqali share of new patients, doctors not called in 60+ days, open access issues and starts at
    risk, and the barriers reps documented (counted with the privacy minimum, like Brand insights).
    Also the potential x adoption grid and segment counts by territory. Counts only."""
    from pfna.insights import aggregate

    docs, no_data = hcp_segments(as_of)
    d = dollar_defaults()
    per_issue = float(d["abandon_rate"]) * float(d["value_per_patient_usd"])
    cutoff = as_of - timedelta(days=NOT_CALLED_DAYS)
    # A segment under 3 doctors shows its doctor count only (A14 doctor minimum). Its doctors are left out of
    # every share's denominator, so no hidden number can be worked out by subtracting the others from 100%
    # (A18's aim), and no other segment has to be hidden with it (Kira, Dec 13: Defend, 9 doctors, was hidden
    # only because 'Too early to tell' had 1 doctor; SPEC v1.35).
    sizes: dict[str, int] = {}
    for x in docs.values():
        sizes[x["segment"]] = sizes.get(x["segment"], 0) + 1
    shown = {h for h, x in docs.items() if sizes[x["segment"]] >= hcp_seg.MIN_SEGMENT_DOCTORS}
    total_volume = sum(docs[h]["class_trx"] for h in shown) or 1.0
    # Call allocation (Kira, Dec 13): each segment's share of rep calls on target doctors next to its share of
    # class volume, the standard targeting check. Calls from Jan 1 to the as-of date; totals per segment only.
    calls = calls_by_hcp(as_of, datetime(as_of.year, 1, 1))
    total_calls = sum(calls.get(h, 0) for h in shown) or 1
    # Notes the AI read per segment: the denominator for "what reps hear" as a rate (Week 4: rates over counts,
    # so the 45-doctor Light touch segment doesn't win every theme by size). Same notes as the theme counts.
    meta = notes_meta(ROOT / insights["manifest"]["data_dir"])
    live = [row for row, _ in crm.validated_live_tags()]
    hcp_of = {nid: m["hcp_id"] for nid, m in meta.items()}
    hcp_of.update({row["note_id"]: row.get("hcp_id") for row in live})
    # Quarter of each note from its visit date, the same date the theme's month comes from.
    when = {nid: m.get("occurred_at") or "" for nid, m in meta.items()}
    when.update({row["note_id"]: row.get("occurred_at") or "" for row in live})
    seg_notes: dict[str, int] = {}
    seg_notes_q: dict[tuple[str, str], int] = {}
    for rec in insights["records"]:
        h = hcp_of.get(rec["note_id"])
        if rec.get("status") == "complete" and h in docs:
            sgm = docs[h]["segment"]
            seg_notes[sgm] = seg_notes.get(sgm, 0) + 1
            q = _quarter(when.get(rec["note_id"], ""))
            if q:
                seg_notes_q[(sgm, q)] = seg_notes_q.get((sgm, q), 0) + 1
    open_issues: dict[str, int] = {}
    known_total = 0
    for i in access_issues(insights, as_of=as_of, territories=territory_of(as_of)):
        if i.status in KNOWN_OPEN_STATUSES and i.hcp_id in docs:
            known_total += 1
        if i.status in OPEN_STATUSES and i.hcp_id in docs:
            s = docs[i.hcp_id]["segment"]
            open_issues[s] = open_issues.get(s, 0) + 1
    rows = []
    for s in hcp_seg.SEGMENTS:
        members = [x for x in docs.values() if x["segment"] == s]
        if not members:
            continue
        class_n = sum(x["class_nbrx"] for x in members)
        rows.append({
            "segment": s,
            "doctors": len(members),
            "volume_share": sum(x["class_trx"] for x in members) / total_volume,
            "call_share": sum(calls.get(h, 0) for h, x in docs.items() if x["segment"] == s) / total_calls,
            "calls_per_hcp": sum(calls.get(h, 0) for h, x in docs.items() if x["segment"] == s) / len(members),
            "notes": seg_notes.get(s, 0),
            "kisqali_new_share": (sum(x["nbrx"] for x in members) / class_n) if class_n else None,
            "not_called": sum(1 for x in members if (x["last_call"] or datetime.min) < cutoff),
            "open_access_issues": open_issues.get(s, 0),
            "starts_at_risk_usd": open_issues.get(s, 0) * per_issue,
            "small": len(members) < hcp_seg.MIN_SEGMENT_DOCTORS,
        })  # fmt: skip
    # A segment of one or two doctors would show those doctors' own numbers: count only. Its doctors are
    # already outside the share denominators above, so nothing hidden can be recovered by subtraction.
    # Access issues and dollars of a small segment are one or two doctors' too (reviewer, Dec 11): hidden.
    for r in rows:
        if r["small"]:
            r["volume_share"] = r["kisqali_new_share"] = r["call_share"] = None
            r["calls_per_hcp"] = r["notes"] = None
            r["open_access_issues"] = r["starts_at_risk_usd"] = r["not_called"] = None
    themes = [
        {**t, "segment": docs[t["hcp_id"]]["segment"]}
        for t in insights["themes"]
        if t["theme_type"] in BARRIER_TYPES
        and t.get("hcp_id") in docs
        and _dt(t["available_at"]) <= as_of
    ]
    # Education rate per segment per quarter (Brief 9: "how is it trending"): theme counts keep the privacy
    # minimum; a hidden cell gives no rate. Small segments get none (their rows are counts only).
    edu_q = aggregate(
        [
            {**t, "quarter": _quarter(t["month"])}
            for t in themes
            if t["theme_type"] == "education_need"
        ],
        ["segment", "quarter"],
        threshold,
    )
    small = {r["segment"] for r in rows if r["small"]}
    edu_trend = [
        {
            "segment": e["segment"],
            "quarter": e["quarter"],
            "edu_notes": None if e["suppressed"] else e["notes"],
            "notes": seg_notes_q.get((e["segment"], e["quarter"]), 0),
        }
        for e in edu_q
        if e["segment"] not in small
    ]
    grid: dict[tuple[str, str], int] = {}
    by_territory: dict[tuple[str, str], int] = {}
    for x in docs.values():
        grid[(x["tier"], x["adoption"])] = grid.get((x["tier"], x["adoption"]), 0) + 1
        k = (x["territory"], x["segment"])
        by_territory[k] = by_territory.get(k, 0) + 1
    return {
        "segments": rows,
        "open_issues_total": sum(
            open_issues.values()
        ),  # all segments together (= the headline count)
        "open_known_total": known_total,
        "barriers": aggregate(themes, ["segment", "theme_type"], threshold),
        "barrier_topics": aggregate(themes, ["segment", "topic"], threshold),
        "edu_trend": edu_trend,
        "grid": grid,
        "by_territory": by_territory,
        "doctors": len(docs),
        "no_data": no_data,
        "per_issue_usd": per_issue,
        **segment_build(as_of),
        # totals only (no doctor ids), for "Kisqali's share across all doctors" next to a segment's share
        "doctor_totals": [
            {"nbrx": x["nbrx"], "class_nbrx": x["class_nbrx"]} for x in docs.values()
        ],
    }


def safety_summary(as_of: datetime) -> dict:
    """The one set of safety numbers every Hub page shows (Overview, Field leadership, Safety
    queue), from the same worklist on the same day, so the pages always agree.

    Two questions, kept apart:
    - Did the **rep** forward it within one business day? (on time / late / never; leadership's
      compliance number). Judged once a deadline has passed or a forward is logged.
    - Did the report **reach drug safety** within one business day, by the rep's forward or by
      drug safety taking it in from the flag? (drug safety's number).
    Flags with no follow-up log (eval-only histories) are unknown and left out."""
    items = safety_worklist(latest_case_runs(), screen_notes(), as_of)
    n = lambda *states: sum(1 for i in items if i["state"] in states)  # noqa: E731
    flags = [i for i in items if i.get("kind") == "flag"]
    rf = lambda v: sum(1 for i in flags if i.get("rep_forward") == v)  # noqa: E731
    reach = [i for i in flags if i.get("rep_forward") not in ("unknown", None)
             and (i.get("reached_at") or (i.get("due") and as_of > i["due"]))]  # fmt: skip
    return {
        "as_of": as_of,
        "items": items,
        "judged": rf("on_time") + rf("late") + rf("never"),
        "on_time": rf("on_time"),
        "late": rf("late"),
        "never": rf("never"),
        "caught": sum(1 for i in flags if i.get("rep_forward") == "never" and i.get("triage")),
        "reach_judged": len(reach),
        "reached_on_time": sum(
            1 for i in reach if i.get("reached_at") and i["reached_at"] <= i["due"]
        ),
        "in_window": n("due"),
        "past_target": n("overdue"),
        "decide": n("review", "incomplete"),
        "waiting_on_rep": n("asked_rep"),
        "open": n(*OPEN_SAFETY_STATES),
    }


def adoption(crm_dir: Path | None = None) -> dict:
    """Real usage of the assistant from the demo CRM (S087 frames adoption as usage, satisfaction and time): live
    calls logged, AI result completeness and latency, suggestions rated helpful, actions marked done or handed off,
    and AI tags the reviewer kept vs corrected. Zero until people use the app; never filled in."""
    with crm.connect(crm_dir) as con:
        q = lambda sql: con.execute(sql).fetchone()[0]  # noqa: E731
        lat = [
            r[0]
            for r in con.execute("SELECT latency_s FROM ai_results WHERE latency_s IS NOT NULL")
        ]
        return {
            "live_notes": q("SELECT COUNT(*) FROM notes WHERE origin = 'live'"),
            "rep_confirmed": q("SELECT COUNT(*) FROM notes WHERE origin = 'live' AND rep_confirmed_at IS NOT NULL"),
            "ai_results": q("SELECT COUNT(*) FROM ai_results"),
            "ai_complete": q("SELECT COUNT(*) FROM ai_results WHERE status = 'complete'"),
            "median_latency_s": statistics.median(lat) if lat else None,
            "ratings": q("SELECT COUNT(*) FROM suggestion_ratings"),
            "helpful": q("SELECT COUNT(*) FROM suggestion_ratings WHERE rating = 1"),
            "marked_done": q("SELECT COUNT(*) FROM marks WHERE state = 'Done'"),
            "marked_handed_off": q("SELECT COUNT(*) FROM marks WHERE state = 'Handed off'"),
            "reviews": q("SELECT COUNT(*) FROM reviews"),
            "reviews_kept": q("SELECT COUNT(*) FROM reviews WHERE decision = 'approve'"),
        }  # fmt: skip


def revenue_at_risk(open_issues: int, abandon_rate: float, value_per_patient: float) -> float:
    """A10 estimate: open access issues × chance the patient never starts × value per patient.

    One access issue ≈ one patient start at stake. Rx volume is NOT multiplied in (that would
    double count) and never decides who gets access support: every open issue does (A2, OIG).
    """
    return open_issues * abandon_rate * value_per_patient


def value_protected(resolved_issues: int, abandon_rate: float, value_per_patient: float) -> float:
    """A10/A19 estimate of value created: access issues the office reports resolved × the chance the
    patient would otherwise have abandoned × value per patient. An estimate, not proof that PFNA
    caused the start (SPEC §10): the office, the access team and the payer did the work.
    """
    return resolved_issues * abandon_rate * value_per_patient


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


def _record_ids(data_dir: Path = DATA) -> set[str]:
    return set(notes_meta(data_dir)) | {e["event_id"] for e in events(data_dir)}


def latest_case_runs(root: Path = REC_RUNS, data_dir: Path = DATA) -> dict[str, dict]:
    """case_id -> latest run.json across batch-* folders (batch names sort by time).

    Only runs whose every input record is in the app's data set: a run made on another (newer)
    approved set is never mixed into this one."""
    known = _record_ids(data_dir)
    out: dict[str, dict] = {}
    for b in sorted(p for p in root.glob("batch-*") if p.is_dir()):
        meta = (
            json.loads((b / "batch.json").read_text(encoding="utf-8"))
            if (b / "batch.json").exists()
            else {}
        )
        for case in sorted(p for p in b.iterdir() if (p / "run.json").exists()):
            run = json.loads((case / "run.json").read_text(encoding="utf-8"))
            if not set(run.get("input_record_ids") or []) <= known:
                continue
            run["_batch"] = b.name
            run["_split"] = meta.get("split")
            out[case.name] = run
    return out


def distinct_quotes(evidence: list[tuple[str, str]]) -> list[tuple[str, str]]:
    """Drop a quote that repeats an earlier one from the same record: the two safety checks often
    quote the same sentence, one with a word or two more ("He said ..."). The first is kept."""

    def norm(s: str) -> str:
        return " ".join(re.sub(r"[^\w\s]", " ", s.lower()).split())

    out: list[tuple[str, str]] = []
    for rid, ex in evidence:
        n = norm(ex)
        if any(r == rid and (n in norm(e) or norm(e) in n) for r, e in out):
            continue
        out.append((rid, ex))
    return out


def safety_due(learned: datetime) -> datetime:
    """Drug-safety target (A4, confirmed by the mentor Dec 4): within 24 hours of the rep learning
    it, i.e. one business day. A deadline that lands on a weekend moves to Monday at the same time.
    A company convention, not the manufacturer's regulatory clock (15 calendar days, S061)."""
    due = learned + timedelta(hours=24)
    while due.weekday() >= 5:
        due += timedelta(days=1)
    return due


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
                "forwarded_within_24h": (fwd_at <= safety_due(occurred))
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


# ---------- drug-safety queue: second, independent screen (trust layer, A4) ----------


def hcp_names(data_dir: Path = DATA) -> dict[str, dict]:
    """hcp_id -> {hcp_name, site_name} for display (X1: names first, IDs secondary)."""
    return {
        r["hcp_id"]: {
            "hcp_name": r["hcp_name"],
            "site_name": r["site_name"],
            "site_id": r["site_id"],
        }
        for r in _csv(data_dir / "hcps.csv")
    }


# Demo day (Candis, Dec 11): Monday Jun 29 is "today" in both apps (moved from Apr 13 to match the
# Hub's Jun 30 view). A note a rep logs live moves the clock to its day, so it shows at once.
SAFETY_DEMO_DAY = date(2026, 6, 29)  # moved from Apr 13 (Candis, Dec 11): one clock with the Hub
# Queue states. Open: drug safety still has to act, also on a report the rep sent (A44, Dec 11: the
# rep's report arrives for intake; it doesn't close itself). Closed only by drug safety's intake
# decision (A41). "asked_rep" stays open: drug safety is waiting on the rep's details.
OPEN_SAFETY_STATES = ("overdue", "due", "asked_rep", "review", "incomplete")
TRIAGE_STATES = ("taken_in", "not_a_report", "asked_rep")


def safety_demo_as_of() -> datetime:
    """The demo's "now" for every Hub page, the same day as the Rep Assistant: Monday Jun 29 (or the
    newest live note's day) at the real time of day, so a note logged or an intake decision made a
    moment ago is included, and "due in N hours" counts from now."""
    live = [datetime.fromisoformat(n["occurred_at"]) for n in crm.live_notes()]
    day = max([SAFETY_DEMO_DAY, *(t.date() for t in live)])
    now = datetime.combine(day, datetime.now().time().replace(microsecond=0))
    return max([now, *(t for t in live if t.date() == day)])


def demo_day() -> date:
    """The Hub's default "Data as of" day: the demo day, or the newest live note's day."""
    return safety_demo_as_of().date()


def miss_reasons(item: dict, data_dir: Path = DATA) -> list[str]:
    """Why a rep could have missed forwarding this flag, read from the record itself (speaker,
    the AI's missing case elements, what the rep logged instead). Never a guess about the rep:
    an empty list means the record shows no reason."""
    out = []
    if (item.get("speaker_role") or "unknown") == "unknown":
        out.append("the speaker wasn't identified")
    missing = set(item.get("elements_missing") or [])
    if "suspect_product" in missing:
        out.append("no specific drug was named")
    elif any("non-company product" in str(x) for x in item.get("missing_details") or []):
        out.append("the event was on another company's drug")
    if "identifiable_patient" in missing:
        # ICH E2D: a patient is identifiable from any detail (age, sex, initials) or because the
        # reporting HCP knows the specific patient; a name is never needed (mentor review, Dec 11).
        out.append(
            "no patient detail was recorded (age, sex, initials, or that the doctor knows the patient)"
        )
    if "adverse_event" in missing:
        out.append("it was unclear whether anything happened to the patient")
    for e in events(data_dir):
        if (
            e["originating_record_id"] == item["key"]
            and "medical information" in e["description"].lower()
        ):
            out.append("the rep sent a medical information request instead")
            break
    m = notes_meta(data_dir).get(item["key"], {})
    seen, heard = _dt(m.get("available_at")), _dt(m.get("occurred_at"))
    if seen and heard and (seen - heard).days >= 1:
        out.append(f"the note was logged {(seen - heard).days} days after the visit")
    return out


# Day 15 (mentor review, Dec 11): a serious and unexpected adverse drug experience is reported to FDA
# within 15 calendar days of the company's first awareness ("Day 0"), 21 CFR 314.80 (S013). A rep
# hearing it counts as company awareness, so Day 0 = learned_at. Shown as a date for intake; whether
# the case is serious and unexpected is drug safety's medical judgement, never the AI's.
DAY_15 = timedelta(days=15)


def _rule_words(text: str, rule_id: str) -> list[str]:
    """The words a brand-neutral screen rule matches in `text` (verbatim, in order, no repeats).
    Reuses pfna.safety_screen's rules so the queue and the screen never disagree on a term list."""
    from pfna.safety_screen import RULES  # local: the screen pulls in the brand pack

    rule = next(r for r in RULES if r.rule_id == rule_id)
    rx = re.compile(rule.pattern, re.I)
    return list(dict.fromkeys(m.group(0) for m in rx.finditer(text or "")))


def safety_worklist(
    runs: dict[str, dict],
    screens: dict[str, dict] | None,
    as_of: datetime,
    data_dir: Path = DATA,
    triage: dict[str, dict] | None = None,
) -> list[dict]:
    """S1: the drug-safety intake worklist as of a date, most urgent first.

    One row per thing a reviewer must look at:
    - `flag`: a source record the main assistant flagged (deadline = 24 hours after the rep
      learned it, one business day, A4; a company convention, not regulation);
    - `review`: a note that only the second, independent check sent to review (a person decides);
    - `incomplete`: a run that failed validation (manual review; never "no concern").
    A flag on an eval-only history (no follow-up log in the pilot data) is `no_log`: forwarding
    unknown, never counted as missed.
    Only records known by `as_of` are listed. Forwarding counts only if logged by `as_of`.
    Drug safety's intake decisions (`triage`, default: the demo CRM's log by `as_of`) close or park
    an open item; `rep_forward` keeps the rep's own record (on_time, late, never, pending, unknown).
    """
    meta = notes_meta(data_dir)
    queue = safety_queue(runs, data_dir)
    out: list[dict] = []
    flagged_keys: set[str] = set()
    for i in queue:
        if i["kind"] == "incomplete":
            out.append({**i, "state": "incomplete", "due": None, "learned_at": None})
            continue
        flagged_keys.add(i["key"])
        flagged_keys.update(rid for rid, _ in i["evidence"])
        learned = i["occurred_at"] or i["flagged_at"]
        if learned is None or learned > as_of:
            continue
        due = safety_due(learned)
        fwd = i["forwarded_at"] if i["forwarded_at"] and i["forwarded_at"] <= as_of else None
        if not fwd and i["key"] not in meta:
            # Eval-only history with no follow-up log in this data set: forwarding is unknown,
            # not "missed" (missing history stays unknown).
            state = "no_log"
        else:
            state = "overdue" if as_of > due else "due"
        out.append({**i, "state": state, "due": due, "learned_at": learned, "forwarded_at": fwd})
    for d in dual_check(runs, screens, data_dir):
        if not d["needs_review"] or d["note_id"] in flagged_keys:
            continue
        if d["screen_split"] in TEST_BENCH_SPLITS:
            continue
        m = meta.get(d["note_id"], {})
        learned = _dt(m.get("occurred_at")) or _dt(d.get("available_at"))
        if learned is None or learned > as_of:
            continue
        out.append(
            {
                "key": d["note_id"],
                "kind": "review",
                "state": "review",
                "result": d["decision"],
                "hcp_id": d["hcp_id"],
                "speaker_role": d["speaker_role"],
                "learned_at": learned,
                "due": safety_due(learned),
                "evidence": [(d["note_id"], ex) for ex in dict.fromkeys(d["screen_excerpts"])],
                "elements_missing": [],
                "why": d["rules_reason"] or d["classifier_reason"] or "",
                "main_flagged": d["main"] in FLAG_RESULTS,
            }
        )
    out.extend(live_safety_items(as_of))
    log = crm.triage_log(as_of) if triage is None else triage
    sent: dict[str, list[dict]] = {}
    for rp in crm.safety_reports():  # oldest first
        if _dt(rp["sent_at"]) <= as_of:
            sent.setdefault(rp["note_id"], []).append(rp)
    texts = note_texts(data_dir)
    for r in out:
        r["reports"] = sent.get(r["key"], [])  # the rep's reports on this note (A44)
        # Intake fields (mentor review, Dec 11). Words only; the AI never judges seriousness.
        body = " ".join(
            [texts.get(r["key"], {}).get("text") or "", *(ex for _, ex in r.get("evidence") or [])]
        )
        r["serious_words"] = _rule_words(body, "hospital_death")
        r["complaint_words"] = _rule_words(body, "product_complaint")
        r["day0"] = r.get("learned_at")
        r["day15"] = r["day0"] + DAY_15 if r.get("day0") else None
        if r.get("kind") == "flag":
            f, due = r.get("forwarded_at"), r.get("due")
            if r["state"] == "no_log":
                r["rep_forward"] = "unknown"
            elif f:
                r["rep_forward"] = "on_time" if f <= due else "late"
            else:
                r["rep_forward"] = "never" if due and as_of > due else "pending"
        t = log.get(r["key"])
        r["triage"] = t
        if t and r["state"] in OPEN_SAFETY_STATES:
            r["state"] = t["decision"]  # drug safety's decision closes it (or parks it: asked_rep)
        times = [x for x in (r.get("forwarded_at"), _dt(t["decided_at"]) if t else None) if x]
        r["reached_at"] = min(times) if times else None  # first time drug safety had it
        r["miss_reasons"] = (
            miss_reasons(r, data_dir)
            if r.get("rep_forward") == "never" and not r.get("live")
            else []
        )
    rank = {"overdue": 0, "due": 1, "asked_rep": 2, "review": 3, "incomplete": 4, "no_log": 5}
    rank |= {"taken_in": 6, "not_a_report": 7}

    def key(r: dict):
        # Possible serious outcomes first within the same state (PV intake triage), then due time.
        due = r.get("due") or datetime.max
        return (rank[r["state"]], not r.get("serious_words"), due, r["key"])

    return sorted(out, key=key)


SAFETY_SCREEN_RUNS = ROOT / "runs/safety_screen"
FLAG_RESULTS = ("potential_safety_information", "unclear_review_needed")
# Splits that are test benches, not field notes: scored on the Quality page, never queued.
TEST_BENCH_SPLITS = frozenset({"stress"})
_LEVEL = {"none_detected": 0, "unclear_review_needed": 1, "potential_safety_information": 2}


def screen_notes(root: Path = SAFETY_SCREEN_RUNS, data_dir: Path = DATA) -> dict[str, dict]:
    """note_id -> the latest saved dual-screen result for that note (runs/safety_screen/*/notes).

    Reads only the runtime per-note outputs (rules layer, classifier layer, combined result),
    never score.json case rows, which carry the answer key's expected values. Test-bench runs
    (e.g. the safety stress set) are skipped: their fictional notes are not queue items.
    """
    known = set(notes_meta(data_dir))  # only notes in the app's data set
    out: dict[str, dict] = {}
    for run in sorted(p for p in root.glob("*") if (p / "notes").is_dir()):
        meta = (
            json.loads((run / "run.json").read_text(encoding="utf-8"))
            if (run / "run.json").exists()
            else {}
        )
        if meta.get("split") in TEST_BENCH_SPLITS:
            continue
        for f in sorted((run / "notes").glob("*.json")):
            d = json.loads(f.read_text(encoding="utf-8"))
            if d.get("note_id") not in known:
                continue
            d["_run"] = run.name
            d["_split"] = meta.get("split")
            out[d["note_id"]] = d
    return out


def post_run_by_note(runs: dict[str, dict], meta: dict[str, dict]) -> dict[str, dict]:
    """note_id -> the latest post-interaction run triggered by that note.

    Case IDs look like ``H003-post-N03``; the note is ``H003-N03`` (or ``N03`` for the H001
    pilot notes, which carry no HCP prefix)."""
    out: dict[str, dict] = {}
    for case_id, run in runs.items():
        m = re.fullmatch(r"(.+)-post-(N\d+)", case_id)
        if not m or run.get("mode") != "post_interaction":
            continue
        hcp, n = m.groups()
        for cand in (f"{hcp}-{n}", n):
            if cand in meta and (meta[cand].get("hcp_id") or hcp) == hcp:
                out[cand] = run
                break
    return out


def _main_state(run: dict | None) -> str:
    if run is None:
        return "not run"
    if run.get("status") != "complete" or not run.get("result"):
        return "incomplete"
    return run["result"]["safety"]["result"]


def _screen_state(scr: dict | None) -> str:
    if scr is None:
        return "not run"
    if scr.get("status") != "complete":
        return "incomplete"
    return scr.get("result") or "incomplete"


def dual_check(
    runs: dict[str, dict],
    screens: dict[str, dict] | None = None,
    data_dir: Path = DATA,
) -> list[dict]:
    """One row per note: the main agent's safety result (its post-interaction run on that note)
    next to the second screen (keyword rules + small classifier), and what the queue does.

    Decision (never lowers a flag; failure is never "no concern"):
    - either check incomplete → ``incomplete`` (manual review)
    - one check not run → the other check's result, marked partial
    - both agree → that result
    - one flags and the other doesn't → ``unclear_review_needed`` (a person decides)
    - both flag at different levels → the higher level (A25)
    """
    meta = notes_meta(data_dir)
    screens = screen_notes() if screens is None else screens
    by_note = post_run_by_note(runs, meta)
    out = []
    for note_id in sorted(set(by_note) | set(screens)):
        run, scr = by_note.get(note_id), screens.get(note_id)
        main, screen = _main_state(run), _screen_state(scr)
        rules = ((scr or {}).get("rules") or {}).get("result") or "not run"
        clf_layer = (scr or {}).get("classifier") or {}
        clf = clf_layer.get("result") if clf_layer.get("status") == "complete" else None
        clf = clf or ("incomplete" if scr else "not run")
        fired = [
            name
            for name, r in (("main agent", main), ("keyword rules", rules), ("classifier", clf))
            if r in FLAG_RESULTS
        ]
        partial = False
        disagreement = False
        if "incomplete" in (main, screen):
            decision = "incomplete"
        elif "not run" in (main, screen):
            partial = True
            other = screen if main == "not run" else main
            decision = other if other != "not run" else "incomplete"
        elif main == screen:
            decision = main
        elif main in FLAG_RESULTS and screen in FLAG_RESULTS:
            decision = max(main, screen, key=_LEVEL.get)
        else:
            decision = "unclear_review_needed"
            disagreement = True
        m = meta.get(note_id, {})
        out.append(
            {
                "note_id": note_id,
                "hcp_id": m.get("hcp_id") or (scr or {}).get("hcp_id") or "",
                "site_id": m.get("site_id", ""),
                "speaker_role": m.get("speaker_role") or (scr or {}).get("speaker_role"),
                "available_at": _dt(m.get("available_at")),
                "main": main,
                "rules": rules,
                "classifier": clf,
                "screen": screen,
                "screen_layers_disagree": bool((scr or {}).get("disagreement")),
                "fired": fired,
                "checks_disagree": disagreement,
                "partial": partial,
                "decision": decision,
                "needs_review": decision != "none_detected",
                "screen_split": (scr or {}).get("_split"),
                "screen_run": (scr or {}).get("_run"),
                "main_batch": (run or {}).get("_batch"),
                "rules_reason": ((scr or {}).get("rules") or {}).get("reason"),
                "classifier_reason": clf_layer.get("reason"),
                "screen_excerpts": [
                    *(((scr or {}).get("rules") or {}).get("excerpts") or []),
                    *(clf_layer.get("excerpts") or []),
                ],
            }
        )
    return out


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


# ---------- Quality (C5): scores from saved runs only ----------

EVAL_GATE_DIR = ROOT / "runs/eval_gate"
EVAL_GATE_CONFIG = ROOT / "config/eval_gate.yaml"
EVAL_GATE_SCRIPT = ROOT / "scripts/eval_gate.py"
BASELINE_RUNS = ROOT / "runs/baseline"


def scores_by_version(root: Path = REC_RUNS) -> list[dict]:
    """Latest scored batch per (split, prompt version), oldest version first."""
    latest: dict[tuple[str, str], dict] = {}
    for b in batch_stats(root):  # sorted by batch name = time
        latest[(b["split"], b["prompt_version"])] = b
    return sorted(latest.values(), key=lambda b: b["created_at"])


def rule_baseline(root: Path = BASELINE_RUNS) -> list[dict]:
    """Latest scored rule-based (no model) baseline batch per split, from runs/baseline
    (scripts/baseline_rules.py, scored by scripts/score_eval.py). Empty = none yet."""
    latest: dict[str, dict] = {}
    if root.exists():
        for b in batch_stats(root):
            meta = json.loads((root / b["batch"] / "batch.json").read_text(encoding="utf-8"))
            latest[b["split"]] = {**b, "reference_batch": meta.get("reference_batch")}
    return [latest[k] for k in ("dev", "heldout") if k in latest]


CHECK_LABELS = {
    "pass": "Passed all automatic checks",
    "safety": "Safety result correct",
    "required_actions": "Required actions present (after call)",
    "actions_allowed": "Only acceptable actions (after call)",
    "evidence": "Required evidence cited",
    "outstanding_status": "Open items with right status (pre-call)",
}


def _check_rates(batch_dir: Path) -> dict[str, tuple[int, int]]:
    rows = _csv(batch_dir / "score.csv")
    out = {}
    for k in CHECK_LABELS:
        vals = [r[k] == "True" for r in rows if r.get(k) not in (None, "")]
        out[k] = (sum(vals), len(vals))
    return out


def baseline_comparison(
    baseline_root: Path = BASELINE_RUNS, rec_root: Path = REC_RUNS
) -> list[dict]:
    """Per split and check: rule baseline vs the model batch it was run against (same cases,
    same inputs). Reads only score.csv files; the scorer (scripts/score_eval.py) read eval/."""
    out = []
    for b in rule_baseline(baseline_root):
        ref = b.get("reference_batch")
        if not ref or not (rec_root / ref / "score.csv").exists():
            continue
        base = _check_rates(baseline_root / b["batch"])
        model = _check_rates(rec_root / ref)
        for k, label in CHECK_LABELS.items():
            (bp, bn), (mp, mn) = base[k], model[k]
            if not bn or not mn:
                continue
            out.append(
                {
                    "split": b["split"],
                    "check": label,
                    "rule baseline": bp / bn,
                    "model": mp / mn,
                    "model adds (points)": round(100 * (mp / mn - bp / bn)),
                    "cases": f"{bp}/{bn} vs {mp}/{mn}",
                    "baseline batch": b["batch"],
                    "model batch": ref,
                }
            )
    return out


def safety_screen_scores(root: Path = SAFETY_SCREEN_RUNS) -> dict[str, dict]:
    """split -> the latest safety-screen score.json for that split."""
    out: dict[str, dict] = {}
    for f in sorted(root.glob("*/score.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d["_run_dir"] = f.parent.name
        out[d["split"]] = d
    return out


def eval_gate_status(gate_dir: Path = EVAL_GATE_DIR, config: Path = EVAL_GATE_CONFIG) -> dict:
    """Re-run the gate's pure comparison (scripts/eval_gate.py `check`) on the committed scorecards.

    No model calls and no answer files: `check` only compares two saved JSON scorecards. If the
    script can't be loaded, fall back to the committed REPORT.md text.
    """
    import importlib.util

    import yaml

    base_f, cand_f = gate_dir / "baseline.json", gate_dir / "candidate.json"
    if not (base_f.exists() and cand_f.exists()):
        return {"available": False}
    base = json.loads(base_f.read_text(encoding="utf-8"))
    cand = json.loads(cand_f.read_text(encoding="utf-8"))
    out = {"available": True, "baseline": base, "candidate": cand}
    try:
        spec = importlib.util.spec_from_file_location("pfna_eval_gate", EVAL_GATE_SCRIPT)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cfg = yaml.safe_load(config.read_text(encoding="utf-8"))
        passed, lines = mod.check(base, cand, cfg)
        out.update(passed=passed, lines=lines, how="re-checked now from the saved scorecards")
    except Exception as e:  # noqa: BLE001 - show the committed report instead of crashing
        report = (gate_dir / "REPORT.md").read_text(encoding="utf-8").splitlines()
        lines = [x for x in report if x.split(" ", 1)[0] in ("ok", "WARN", "FAIL", "INFO")]
        out.update(
            passed=any(x.startswith("Gate PASSED") for x in report),
            lines=lines,
            how=f"from the committed REPORT.md (live re-check unavailable: {type(e).__name__})",
        )
    return out


# ---------- Lineage (C6): rules file -> rule -> cited source ----------

SOURCE_REGISTER = ROOT / "research/source_register.csv"
ASSUMPTIONS = ROOT / "docs/ASSUMPTIONS.md"
RESEARCH_NOTES = ROOT / "research/notes/2026-11-24_researcher_runs.md"
LINEAGE_FILES = [
    ("CRM call activity (ctx_v3 calls)", ROOT / "config/calls_rules.yaml"),
    ("Territories, call plan, goals (ctx_v3)", ROOT / "config/territory_rules.yaml"),
    ("Payers and PA policies (ctx_v3 formulary)", ROOT / "config/formulary_rules.yaml"),
    ("Prescription data (brand_v5)", ROOT / "config/brand_rules.yaml"),
    ("Synthetic rep notes (generator)", ROOT / "docs/synthetic_data/SYNTHETIC_DATA_AGENT.md"),
]

_PROPOSED = re.compile(r"PROPOSED-A#?[A-Za-z0-9]+")
_SRC = re.compile(r"\bS\d{3}\b")
_RN = re.compile(r"\bRN[12]-\d+\b")
_ASSUMPTION = re.compile(r"\bA\d{1,2}\b")


def source_register(path: Path = SOURCE_REGISTER) -> dict[str, dict]:
    return {r["source_id"]: r for r in _csv(path)}


def assumptions(path: Path = ASSUMPTIONS) -> dict[str, dict]:
    """A# -> {text, status} from the table rows of docs/ASSUMPTIONS.md (read only)."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 5 and re.fullmatch(r"A\d{1,2}", cells[0]):
            out[cells[0]] = {"text": cells[1], "status": cells[-1]}
    return out


def research_notes(path: Path = RESEARCH_NOTES) -> dict[str, str]:
    """RN1-<row> (first table) and RN2-<item> (report 2) -> the raw line, for unregistered citations."""
    out: dict[str, str] = {}
    if not path.exists():
        return out
    part = 1
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# Researcher report 2"):
            part = 2
        m = re.match(r"^\|\s*(\d+)\s*\|(.*)", line) if part == 1 else re.match(r"^(\d+) (.*)", line)
        if m:
            out[f"RN{part}-{m.group(1)}"] = m.group(2).strip(" |")
    return out


def citation_key_map(path: Path = RESEARCH_NOTES) -> dict[str, dict]:
    """RN key -> {sources: [S###...], note: caveat text} from the "Citation key map" table in the
    research notes (e.g. ``| RN1-11 | S039 (Aetna; version ... unconfirmed) |``)."""
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    in_map = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            in_map = "citation key map" in line.lower()
            continue
        m = re.match(r"^\|\s*(RN[12]-\d+)\s*\|(.*)\|\s*$", line) if in_map else None
        if m:
            cell = m.group(2).strip()
            note = re.sub(r"\bS\d{3}\b|,|\band\b", " ", cell)
            note = re.sub(r"[()\s]+", " ", note).strip()
            out[m.group(1)] = {"sources": _SRC.findall(cell), "note": note}
    return out


def _refs(text: str) -> dict[str, list[str]]:
    proposed = sorted(set(_PROPOSED.findall(text)))
    rest = _PROPOSED.sub(" ", text)
    return {
        "sources": sorted(set(_SRC.findall(rest))),
        "research_notes": sorted(set(_RN.findall(rest)), key=lambda x: (x[:3], int(x[4:]))),
        "assumptions": sorted(set(_ASSUMPTION.findall(rest)), key=lambda x: int(x[1:])),
        "proposed": proposed,
    }


def _blocks_yaml(lines: list[str]) -> list[tuple[str, list[str]]]:
    """Split a rules yaml into rules: each top-level key (and each 2-space child key under a
    value-less parent). A comment block directly above a key (no blank line) belongs to it."""
    blocks: list[tuple[str, list[str]]] = []
    pending: list[str] = []
    parent: str | None = None
    cur: list[str] | None = None
    for line in lines:
        top = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        child = re.match(r"^  ([A-Za-z_\"][\w\"-]*):\s*(.*)$", line)
        if not line.strip():
            pending = []
            continue
        if line.lstrip().startswith("#") and not line.startswith("  "):
            pending.append(line)
            continue
        if top:
            value = top.group(2).split("#", 1)[0].strip()
            parent = None if value else top.group(1)
            cur = [*pending, line]
            blocks.append((top.group(1), cur))
        elif child and parent:
            cur = [*pending, line]
            blocks.append((f"{parent}.{child.group(1).strip(chr(34))}", cur))
        elif cur is not None:
            cur.append(line)
        pending = []
    return blocks


def _blocks_md(lines: list[str]) -> list[tuple[str, list[str]]]:
    blocks: list[tuple[str, list[str]]] = []
    for line in lines:
        if line.startswith("#"):
            blocks.append((line.lstrip("#").strip(), []))
        elif blocks:
            blocks[-1][1].append(line)
    return blocks


def rules_lineage(
    path: Path, open_assumptions: set[str] | None = None, key_map: dict | None = None
) -> list[dict]:
    """One row per rule in a rules file: cited sources, research notes, assumptions, PROPOSED tags.

    ``basis`` (plain language): "PROPOSED (not agreed)" if any PROPOSED tag; else "open assumption"
    if it cites an A# still open; else "sourced" if it cites a registered source or research note;
    else "assumption" (cites only confirmed A#s) or "no citation". ``RN…`` keys are resolved to
    registered ``S###`` sources through the citation key map (``resolved``, ``all_sources``).
    """
    lines = path.read_text(encoding="utf-8").splitlines()
    blocks = _blocks_md(lines) if path.suffix == ".md" else _blocks_yaml(lines)
    open_assumptions = open_assumptions or set()
    # A child key that cites nothing itself is folded back into its parent rule.
    merged: list[tuple[str, list[str]]] = []
    for name, body in blocks:
        parent = name.split(".", 1)[0]
        if "." in name and merged and merged[-1][0].split(".", 1)[0] == parent:
            if not any(_refs("\n".join(body)).values()):
                merged[-1][1].extend(body)
                continue
        merged.append((name, list(body)))
    keymap = citation_key_map() if key_map is None else key_map
    out = []
    for name, body in merged:
        text = "\n".join(body)
        r = _refs(text)
        # RN keys that the citation key map resolves to registered sources (S###)
        r["resolved"] = {k: keymap[k]["sources"] for k in r["research_notes"] if k in keymap}
        r["unresolved_notes"] = [k for k in r["research_notes"] if k not in keymap]
        r["all_sources"] = sorted(
            set(r["sources"]) | {x for v in r["resolved"].values() for x in v}
        )
        if r["proposed"]:
            basis = "PROPOSED (not agreed)"
        elif set(r["assumptions"]) & open_assumptions:
            basis = "open assumption"
        elif r["sources"] or r["research_notes"]:
            basis = "sourced"
        elif r["assumptions"]:
            basis = "assumption"
        else:
            basis = "no citation"
        out.append({"rule": name, "text": text, "basis": basis, **r})
    return out


# ---------- demo CRM: live notes (Proposed SPEC v1.15) ----------


def live_safety_items(as_of: datetime) -> list[dict]:
    """Safety flags on notes reps wrote live, in the worklist's shape. They reach drug safety at
    once, before (and regardless of) the rep's confirmation. A failed check is listed as
    `incomplete`, never dropped."""
    out = []
    for f in crm.live_safety_flags():
        learned = _dt(f["occurred_at"])
        if learned is None or learned > as_of:
            continue
        rec = f.get("recommendation") or {}
        res = (rec.get("result") or {}).get("safety") or {}
        scr = f.get("screen") or {}
        if f["safety_result"] is None:
            out.append(
                {
                    "key": f["note_id"], "kind": "incomplete", "state": "incomplete",
                    "due": None, "learned_at": learned, "hcp_id": f["hcp_id"],
                    "errors": [f.get("errors") or "a safety check failed"], "evidence": [],
                    "elements_missing": [], "live": True,
                }
            )  # fmt: skip
            continue
        due = safety_due(learned)
        fwd = _dt(f["forwarded_at"]) if f.get("forwarded_at") else None
        fwd = fwd if fwd and fwd <= as_of else None
        state = "overdue" if as_of > due else "due"  # open until drug safety decides (A44)
        evidence = [(e["record_id"], e["excerpt"]) for e in res.get("evidence") or []]
        for layer in ("rules", "classifier"):
            for ex in (scr.get(layer) or {}).get("excerpts") or []:
                evidence.append((f["note_id"], ex))
        evidence = distinct_quotes(evidence)
        documented = set(res.get("minimum_elements_documented") or [])
        out.append(
            {
                "key": f["note_id"],
                "kind": "flag",
                "state": state,
                "result": f["safety_result"],
                "hcp_id": f["hcp_id"],
                "speaker_role": f["speaker_role"],
                "learned_at": learned,
                "due": due,
                "forwarded_at": fwd,
                "evidence": list(dict.fromkeys(evidence)),
                "elements_missing": [x for x in MIN_CASE_ELEMENTS if x not in documented]
                if res
                else list(MIN_CASE_ELEMENTS),
                "product_or_event": res.get("product_or_event_as_documented"),
                "missing_details": res.get("missing_details") or [],
                "pathway": res.get("proposed_pathway"),
                "why": "; ".join(
                    x
                    for x in (
                        (scr.get("rules") or {}).get("reason"),
                        (scr.get("classifier") or {}).get("reason"),
                    )
                    if x
                ),  # fmt: skip
                "main_flagged": (res.get("result") or "none_detected") != "none_detected",
                "live": True,
            }
        )
    return out


def analysed_notes_by_quarter(ins: dict) -> dict[str, int]:
    """Every note the AI read successfully (with or without a theme), by quarter of the interaction:
    the denominator for theme rates, so a quarter with fewer notes doesn't look like a falling theme.
    Batch notes take their date from the run's data folder; reviewed live notes from the demo CRM."""
    when = {
        nid: m["occurred_at"] for nid, m in notes_meta(ROOT / ins["manifest"]["data_dir"]).items()
    }
    when.update({row["note_id"]: row["occurred_at"] for row, _ in crm.validated_live_tags()})
    out: dict[str, int] = {}
    for r in ins["records"]:
        if r.get("status") == "complete" and r["note_id"] in when:
            q = f"Q{(int(when[r['note_id']][5:7]) - 1) // 3 + 1}"
            out[q] = out.get(q, 0) + 1
    return out


REGION_THEMES = ("access_barrier", "education_need", "competitor_mention", "objection")


def region_theme_rates(ins: dict, as_of: datetime, threshold) -> list[dict]:
    """Brief 9 "by region": share of each payer region's notes with each theme, Jan to the as-of date.

    Region = the payer region the rep's territory sits in (A39: North, Central, South; three reps each), so a
    cell can pass the A14 minimum (5 notes, 3 reps, 3 doctors); a single territory is one rep and never can.
    Theme counts come from ``aggregate`` (A14 + A18 complementary suppression); a hidden cell has no rate.
    Access by region is allowed: the OIG rule (A2) is about prescriber value, not geography."""
    from pfna.context import as_of as visible
    from pfna.context import load_context
    from pfna.insights import aggregate

    tmap = territory_of(as_of)
    region = {
        t.territory_name: t.region for t in visible(load_context(CONTEXT_SET).territories, as_of)
    }
    meta = notes_meta(ROOT / ins["manifest"]["data_dir"])
    live = [row for row, _ in crm.validated_live_tags()]
    place = {nid: (m.get("hcp_id"), m.get("site_id")) for nid, m in meta.items()}
    place.update({row["note_id"]: (row.get("hcp_id"), row.get("site_id")) for row in live})

    def _region(hcp: str | None, site: str | None) -> str | None:
        return region.get(tmap.get(hcp or "", tmap.get(site or "", "")))

    notes: dict[str, int] = {}
    for r in ins["records"]:
        if r.get("status") == "complete" and r["note_id"] in place:
            g = _region(*place[r["note_id"]])
            if g:
                notes[g] = notes.get(g, 0) + 1
    rows = []
    for t in ins["themes"]:
        if t["theme_type"] in REGION_THEMES and _dt(t["available_at"]) <= as_of:
            g = _region(t.get("hcp_id"), t.get("site_id"))
            if g:
                rows.append({**t, "region": g})
    out = []
    for c in aggregate(rows, ["region", "theme_type"], threshold):
        n = notes.get(c["region"], 0)
        hidden = c["suppressed"] or not n
        out.append({"region": c["region"], "theme_type": c["theme_type"], "notes_read": n,
                    "rate": None if hidden else c["notes"] / n})  # fmt: skip
    return out


def load_insights(run_dir: Path | None) -> dict | None:
    """The saved insights run plus every live note the rep confirmed (held-out ones excluded).

    Live notes join only after review (validated layer). Their final, reviewed tags are used, in
    the same row shape as the batch run, so every page counts them the same way."""
    from pfna.insights import ExtractionRecord, NoteExtraction, load_run, theme_rows
    from pfna.schemas import Note

    if run_dir is None:
        return None
    ins = load_run(run_dir)
    terr = territory_of()
    # Territory names are looked up again from today's alignment (Dec 11 rename: "North" -> "Westchester"
    # etc.). A saved run stores the name as text, so without this a live note (current name) and the saved
    # notes (old name) would show the same territory twice. Same doctor -> same territory, only the label moves.
    ins = {
        **ins,
        "themes": [
            {
                **t,
                "territory": terr.get(
                    t.get("hcp_id") or "", terr.get(t.get("site_id") or "", t.get("territory"))
                ),
            }
            for t in ins["themes"]
        ],
    }
    live = crm.validated_live_tags()
    if not live:
        return ins
    records, notes = [], []
    for row, tags in live:
        note = Note.model_validate({k: row[k] or None for k in (
            "note_id", "hcp_id", "site_id", "rep_id", "speaker_role", "occurred_at",
            "available_at", "channel", "text")})  # fmt: skip
        ext = NoteExtraction.model_validate(tags)
        rec = ExtractionRecord(note.note_id, "complete", ext, raw_output="(reviewed)")
        records.append(rec)
        notes.append(note)
    ins = {**ins, "records": ins["records"] + [r.to_json() for r in records]}
    ins["themes"] = ins["themes"] + theme_rows(records, notes, terr)
    return ins


# ---- executive trend view: the same headline numbers at earlier dates (Overview, Field leadership) ----


def quarter_start_before(as_of: datetime) -> datetime:
    """End of the previous quarter (the comparison point for 'vs last quarter'), e.g. Jun 30 -> Mar 31 23:59."""
    first_month = 3 * ((as_of.month - 1) // 3) + 1
    return datetime(as_of.year, first_month, 1) - timedelta(minutes=1)


def month_ends(start: datetime, end: datetime) -> list[datetime]:
    """Last minute of every month from start's month through end's month (end itself if mid-month)."""
    out, y, m = [], start.year, start.month
    while (y, m) <= (end.year, end.month):
        last = datetime(y, m, calendar.monthrange(y, m)[1], 23, 59)
        out.append(min(last, end))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def headline_at(insights: dict | None, when: datetime) -> dict:
    """Open and resolved access issues and safety forwarding as known at `when`, by the same rules as
    the Overview's headline numbers, so a past value and today's value are always comparable."""
    n_open = n_res = n_known = n_raised = 0
    if insights:
        issues = access_issues(insights, as_of=when, territories=territory_of(when))
        n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
        n_known = sum(1 for i in issues if i.status in KNOWN_OPEN_STATUSES)
        n_res = sum(1 for i in issues if i.status == "resolved_per_office")
        n_raised = len(issues)
    sf = safety_summary(when)  # the same safety numbers as every other Hub page (rep forwards)
    judged, on_time = sf["judged"], sf["on_time"]
    return {"as_of": when, "open": n_open, "open_known": n_known, "resolved": n_res, "raised": n_raised,
            "safety_items": len(sf["items"]),
            "safety_judged": judged, "safety_on_time": on_time,
            "on_time_rate": on_time / judged if judged else None}  # fmt: skip
