"""Today's follow-ups for one rep (ROADMAP_V2 B1) and the read-only views the Rep Assistant shows.

What it does, in one line: for the HCPs on *one rep's* call plan, list the documented, time-sensitive
open items as of a decision date, each with a reason, its age in days, verbatim evidence and the
speaker of the conversation it came from.

Rules this module keeps (CLAUDE.md, SPEC, BUSINESS_CASE R1/R3/R6):
- **Rep isolation.** Every public function takes a ``rep_id`` or checks the call plan; rep A never
  gets rep B's HCPs (``assert_on_plan`` raises ``PermissionError``).
- **No future leakage.** Records come only from ``pfna.retrieval.select_records`` at the decision
  date, saved results are used only if their own ``decision_at`` is not later than it, and Rx rows
  only if ``available_at`` is not later than it.
- **Ordering is documented urgency, then age.** Never predicted prescribing value: the ordering
  functions do not receive Rx or any value data at all (SPEC: HCP ranking is out of scope).
- **Evidence is re-checked.** Saved results are re-validated against today's data with
  ``pfna.validation.validate_output``; a result that fails is treated as incomplete and the rule-based
  check is shown instead (never "nothing to do").
- **Missing history stays unknown.** The rule-based check says "no later status recorded", never
  "not done" or "denied".
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from enum import IntEnum
from pathlib import Path

from .retrieval import Selection, load_events, load_notes, select_records
from .schemas import (
    FollowUpEvent,
    Note,
    PostInteractionResult,
    PreCallBrief,
    RunStatus,
    SafetyResult,
    StatusLevel,
)
from .validation import validate_output

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = ROOT / "data/pilot/approved_v2"
DEFAULT_RUNS_DIR = ROOT / "runs/recommendation"
DEFAULT_BRAND_METRICS = ROOT / "data/pilot/brand/brand_v2/brand_metrics.csv"
# Call plans are being built by another session (data/pilot/context/). First file found wins.
CALL_PLAN_CANDIDATES = (ROOT / "data/pilot/context/call_plan.csv",)

CLOSED_STATUSES = {StatusLevel.request_addressed, StatusLevel.ultimate_outcome}


# ---------------------------------------------------------------- data loading


@dataclass
class Dataset:
    notes: list[Note]
    events: list[FollowUpEvent]
    hcps: dict[str, dict]  # hcp_id -> row of hcps.csv
    data_dir: Path

    @property
    def records_by_id(self) -> dict[str, Note | FollowUpEvent]:
        out: dict[str, Note | FollowUpEvent] = {n.note_id: n for n in self.notes}
        out.update({e.event_id: e for e in self.events})
        return out


def load_dataset(data_dir: Path = DEFAULT_DATA_DIR) -> Dataset:
    data_dir = Path(data_dir)
    with (data_dir / "hcps.csv").open(newline="", encoding="utf-8") as f:
        hcps = {r["hcp_id"]: r for r in csv.DictReader(f)}
    return Dataset(
        notes=load_notes(data_dir / "notes.csv"),
        events=load_events(data_dir / "followup_events.csv"),
        hcps=hcps,
        data_dir=data_dir,
    )


# ---------------------------------------------------------------- call plan (rep scope)


@dataclass
class CallPlan:
    hcps_by_rep: dict[str, set[str]]
    source: str  # "call_plan_file:<path>" or "temporary_adapter"

    @property
    def is_temporary(self) -> bool:
        return self.source == "temporary_adapter"

    def hcps_for(self, rep_id: str) -> set[str]:
        return set(self.hcps_by_rep.get(rep_id, set()))


def _read_call_plan(path: Path) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row.get("rep_id") and row.get("hcp_id"):
                out.setdefault(row["rep_id"].strip(), set()).add(row["hcp_id"].strip())
    return out


def derive_call_plan_from_notes(dataset: Dataset) -> dict[str, set[str]]:
    """TEMPORARY adapter until data/pilot/context/ call plans exist.

    Each HCP in the directory is assigned to exactly one rep: the rep who wrote most of its notes
    (ties → lowest rep_id). Site-level notes count for every HCP at that site. HCPs with no notes are
    on nobody's plan. This is alignment (who covers whom), not data the agent reasons on.
    """
    sites: dict[str, list[str]] = {}
    for hid, row in dataset.hcps.items():
        sites.setdefault(row["site_id"], []).append(hid)
    counts: dict[str, Counter] = {}
    for n in dataset.notes:
        targets = [n.hcp_id] if n.hcp_id else sites.get(n.site_id, [])
        for hid in targets:
            if hid in dataset.hcps:
                counts.setdefault(hid, Counter())[n.rep_id] += 1
    plan: dict[str, set[str]] = {}
    for hid, c in counts.items():
        top = max(c.values())
        owner = min(r for r, k in c.items() if k == top)
        plan.setdefault(owner, set()).add(hid)
    return plan


def load_call_plan(dataset: Dataset, candidates: tuple[Path, ...] = CALL_PLAN_CANDIDATES):
    for path in candidates:
        if Path(path).exists():
            plan = _read_call_plan(Path(path))
            # Only HCPs we have records for can be shown; unknown IDs are ignored, not invented.
            plan = {r: {h for h in hs if h in dataset.hcps} for r, hs in plan.items()}
            return CallPlan(plan, f"call_plan_file:{Path(path).name}")
    return CallPlan(derive_call_plan_from_notes(dataset), "temporary_adapter")


def assert_on_plan(rep_id: str, hcp_id: str, plan: CallPlan) -> None:
    if hcp_id not in plan.hcps_for(rep_id):
        raise PermissionError(f"{hcp_id} is not on the call plan of {rep_id}")


# ---------------------------------------------------------------- saved results


@dataclass
class SavedRun:
    run_id: str
    batch: str  # folder name of the batch, or "" for single runs
    mode: str
    hcp_id: str
    decision_at: datetime
    status: RunStatus
    result: dict | None
    trigger_note_id: str | None
    prompt_version: str | None
    validation_errors: list[str]
    path: Path

    @property
    def created_key(self) -> str:
        # batch-20261123-122944-dev-v11 and 20261117-022246-pre_call-H001 both sort by timestamp
        name = self.batch or self.path.name
        return name.removeprefix("batch-")[:15]  # YYYYMMDD-HHMMSS


def load_saved_runs(runs_dir: Path = DEFAULT_RUNS_DIR) -> list[SavedRun]:
    runs_dir = Path(runs_dir)
    out: list[SavedRun] = []
    if not runs_dir.exists():
        return out
    for run_file in sorted(runs_dir.glob("**/run.json")):
        try:
            d = json.loads(run_file.read_text(encoding="utf-8"))
            trig = None
            inp = run_file.with_name("input.json")
            if inp.exists():
                trig = json.loads(inp.read_text(encoding="utf-8")).get("trigger_note_id")
            parent = run_file.parent.parent
            out.append(
                SavedRun(
                    run_id=d["run_id"],
                    batch=parent.name if parent.name.startswith("batch-") else "",
                    mode=d["mode"],
                    hcp_id=d.get("hcp_id") or "",
                    decision_at=datetime.fromisoformat(d["decision_at"]),
                    status=RunStatus(d["status"]),
                    result=d.get("result"),
                    trigger_note_id=trig,
                    prompt_version=d.get("prompt_version"),
                    validation_errors=d.get("validation_errors") or [],
                    path=run_file.parent,
                )
            )
        except (KeyError, ValueError, json.JSONDecodeError):
            continue  # unreadable files are skipped, never guessed
    return out


@dataclass
class CheckedRun:
    """A saved run re-checked against the data visible at its own decision time."""

    run: SavedRun
    result: PreCallBrief | PostInteractionResult | None
    errors: list[str]

    @property
    def ok(self) -> bool:
        return self.result is not None and not self.errors


def _selection(dataset: Dataset, hcp_id: str, decision_at: datetime, trigger=None) -> Selection:
    site_id = dataset.hcps[hcp_id]["site_id"]
    return select_records(
        hcp_id=hcp_id,
        site_id=site_id,
        decision_at=decision_at,
        notes=dataset.notes,
        events=dataset.events,
        trigger_note_id=trigger,
    )


def check_run(run: SavedRun, dataset: Dataset) -> CheckedRun:
    if run.status != RunStatus.complete or run.result is None:
        return CheckedRun(run, None, run.validation_errors or ["saved run is incomplete"])
    try:
        sel = _selection(dataset, run.hcp_id, run.decision_at, run.trigger_note_id)
    except (KeyError, ValueError) as e:
        return CheckedRun(run, None, [f"records not available: {e}"])
    rec = validate_output(
        json.dumps(run.result), mode=run.mode, selection=sel, hcp_id=run.hcp_id, run_id=run.run_id
    )
    return CheckedRun(run, rec.result, rec.validation_errors)


def _pick_latest(runs: list[SavedRun]) -> SavedRun | None:
    # latest decision time first; for the same decision, the newest batch wins (even if incomplete:
    # we never silently fall back to an older prompt's answer)
    return max(runs, key=lambda r: (r.decision_at, r.created_key), default=None)


def latest_brief(
    hcp_id: str, decision_at: datetime, runs: list[SavedRun], dataset: Dataset
) -> CheckedRun | None:
    cands = [
        r
        for r in runs
        if r.mode == "pre_call" and r.hcp_id == hcp_id and r.decision_at <= decision_at
    ]
    best = _pick_latest(cands)
    return check_run(best, dataset) if best else None


def recent_after_call_results(
    hcp_id: str, decision_at: datetime, runs: list[SavedRun], dataset: Dataset, limit: int = 3
) -> list[CheckedRun]:
    by_trigger: dict[str, list[SavedRun]] = {}
    for r in runs:
        if r.mode == "post_interaction" and r.hcp_id == hcp_id and r.decision_at <= decision_at:
            by_trigger.setdefault(r.trigger_note_id or r.run_id, []).append(r)
    picked = [_pick_latest(v) for v in by_trigger.values()]
    picked.sort(key=lambda r: r.decision_at, reverse=True)
    return [check_run(r, dataset) for r in picked[:limit]]


# ---------------------------------------------------------------- open items


class Urgency(IntEnum):
    """Lower = more urgent. Documented urgency only; nothing about prescribing value."""

    safety = 1  # drug-safety request or potential safety information
    office_request = 2  # something the office asked for, or the rep promised, not documented done
    awaiting_other_team = 3  # handed to medical information/MSL; check the office got an answer


URGENCY_LABEL = {
    Urgency.safety: "Drug safety",
    Urgency.office_request: "Office request",
    Urgency.awaiting_other_team: "Waiting on another team",
}


@dataclass
class EvidenceView:
    record_id: str
    excerpt: str
    record_kind: str  # "note" | "follow-up log"
    speaker: str  # note's recorded speaker role, or "rep" for the rep's follow-up log
    record_date: datetime | None
    site_level: bool = False

    @property
    def speaker_label(self) -> str:
        if self.record_kind == "note":
            where = "site-level note" if self.site_level else "note"
            who = "an unidentified speaker" if self.speaker == "unknown" else f"the {self.speaker}"
            return f"{where} of a conversation with {who.replace('_', ' ')}"
        return "rep's follow-up log"


@dataclass
class OpenItem:
    hcp_id: str
    urgency: Urgency
    reason: str
    opened_at: datetime
    age_days: int
    evidence: list[EvidenceView]
    source: str  # "saved_brief" | "rule_based"
    known_status: str | None = None
    uncertainty: str | None = None


@dataclass
class HcpFollowups:
    hcp_id: str
    hcp_name: str
    site_name: str
    items: list[OpenItem]
    source_note: str  # plain-language "where these items came from"
    brief_run_id: str | None = None
    brief_decision_at: datetime | None = None

    @property
    def top_urgency(self) -> Urgency:
        return min(i.urgency for i in self.items)

    @property
    def oldest_age(self) -> int:
        return max(i.age_days for i in self.items)


def evidence_view(record_id: str, excerpt: str, dataset: Dataset) -> EvidenceView:
    rec = dataset.records_by_id.get(record_id)
    if isinstance(rec, Note):
        return EvidenceView(
            record_id, excerpt, "note", rec.speaker_role.value, rec.occurred_at, rec.hcp_id is None
        )
    if isinstance(rec, FollowUpEvent):
        return EvidenceView(record_id, excerpt, "follow-up log", "rep", rec.occurred_at)
    return EvidenceView(record_id, excerpt, "unknown", "unknown", None)


def _cap(text: str | None) -> str:
    return (text[:1].upper() + text[1:]) if text else ""


def _age(opened: datetime, decision_at: datetime) -> int:
    return max(0, (decision_at.date() - opened.date()).days)


_SAFETY = re.compile(r"\bsafety\b|adverse|pharmacovigilance", re.I)
_MEDINFO = re.compile(r"medical information|\bMSL\b|medical science liaison", re.I)


def classify_text(text: str) -> Urgency:
    if _SAFETY.search(text):
        return Urgency.safety
    if _MEDINFO.search(text):
        return Urgency.awaiting_other_team
    return Urgency.office_request


def items_from_brief(
    checked: CheckedRun, dataset: Dataset, decision_at: datetime
) -> list[OpenItem]:
    brief = checked.result
    assert isinstance(brief, PreCallBrief)
    hcp_id = checked.run.hcp_id
    items: list[OpenItem] = []
    for oi in brief.outstanding_items:
        if oi.known_status in CLOSED_STATUSES:
            continue
        ev = [evidence_view(e.record_id, e.excerpt, dataset) for e in oi.evidence]
        dates = [e.record_date for e in ev if e.record_date]
        opened = min(dates) if dates else checked.run.decision_at
        items.append(
            OpenItem(
                hcp_id=hcp_id,
                urgency=classify_text(oi.description),
                reason=oi.description,
                opened_at=opened,
                age_days=_age(opened, decision_at),
                evidence=ev,
                source="saved_brief",
                known_status=oi.known_status.value if oi.known_status else None,
                uncertainty=oi.uncertainty,
            )
        )
    s = brief.safety
    if s.result != SafetyResult.none_detected and not already_forwarded(
        [e.record_id for e in s.evidence], dataset, decision_at
    ):
        ev = [evidence_view(e.record_id, e.excerpt, dataset) for e in s.evidence]
        dates = [e.record_date for e in ev if e.record_date]
        opened = min(dates) if dates else checked.run.decision_at
        label = (
            "Potential safety information"
            if s.result == SafetyResult.potential_safety_information
            else "Unclear: safety review needed"
        )
        items.append(
            OpenItem(
                hcp_id=hcp_id,
                urgency=Urgency.safety,
                reason=f"{label}. {_cap(s.proposed_pathway)}".strip(),
                opened_at=opened,
                age_days=_age(opened, decision_at),
                evidence=ev,
                source="saved_brief",
            )
        )
    return items


_FORWARDED = re.compile(r"forwarded\b.*\bsafety", re.I)


def already_forwarded(record_ids: list[str], dataset: Dataset, decision_at: datetime) -> bool:
    """True when every cited note has a follow-up log entry (visible by the decision date) saying it
    was forwarded to drug safety. Drug safety then owns the case (A11); the brief still shows the
    flag, but it is not a rep to-do. Anything less than that stays a to-do (conservative)."""
    notes = [r for r in record_ids if isinstance(dataset.records_by_id.get(r), Note)]
    if not notes:
        return False
    fwd = {
        e.originating_record_id
        for e in dataset.events
        if e.available_at <= decision_at and _FORWARDED.search(e.description)
    }
    return all(n in fwd for n in notes)


# --- transparent rule-based check (fallback; every rule is listed in the UI) ---

RULES = [
    "R1 Drug safety asked the rep for follow-up (follow-up log) and no later log entry exists for "
    "that conversation → Drug safety.",
    "R2 A request was submitted (follow-up log, status 'request submitted') and no later log entry "
    "for the same conversation records contact made, addressed or an outcome → Office request "
    "(access) or Waiting on another team (medical information).",
    "R3 A note records a request from the office or a promise by the rep, and no follow-up log entry "
    "points to that note → Office request. Sentences that report something done ('dropped off', "
    "'sent', 'submitted') are not requests. A later conversation may already have settled it.",
]

_SAFETY_REQUEST = re.compile(
    r"drug safety (asked|requested|would like)|safety specialist would like", re.I
)
_REQUEST = re.compile(
    r"\b(asked (me |us )?(for|to|if|whether|who|about)|requested|would like (a|some|the|to|me)|"
    r"wants? (a|the|to|some)|need(s|ed)? help|told (him|her|them) I('d| would)|"
    r"I('ll| will) (bring|send|drop|follow|check|get|connect))\b",
    re.I,
)
# A sentence that reports something done ("Dropped off the materials she asked for") is not a request.
_DONE = re.compile(
    r"\b(dropped off|delivered|handed|brought|sent|gave|submitted|forwarded|emailed)\b", re.I
)
_SENTENCE = re.compile(r"(?<=[.!?])\s+")
_PROGRESS = {StatusLevel.contact_made, StatusLevel.request_addressed, StatusLevel.ultimate_outcome}


def rule_based_items(
    sel: Selection, hcp_id: str, dataset: Dataset, *, only_after: datetime | None = None
) -> list[OpenItem]:
    """Open items from records alone. ``only_after``: ignore records available at or before it
    (used to add what a saved brief could not have seen)."""
    decision_at = sel.decision_at
    notes = list(sel.prior_notes) + ([sel.trigger] if sel.trigger else [])
    events = sel.events

    def new(rec) -> bool:
        return only_after is None or rec.available_at > only_after

    def later_events(e: FollowUpEvent) -> list[FollowUpEvent]:
        return [
            x
            for x in events
            if x is not e
            and x.originating_record_id
            and x.originating_record_id == e.originating_record_id
            and x.occurred_at > e.occurred_at
        ]

    items: list[OpenItem] = []

    visible = {n.note_id: n for n in notes}

    def origin_evidence(e: FollowUpEvent) -> list[tuple[Note, str]]:
        """The originating note (if visible), quoted at its request sentence: shows who asked."""
        n = visible.get(e.originating_record_id or "")
        if n is None:
            return []
        hits = [s for s in _SENTENCE.split(n.text) if _REQUEST.search(s)]
        return [(n, (hits[0] if hits else _SENTENCE.split(n.text)[0]).strip())]

    def add(urg, reason, rec, excerpt, extra=()):
        pairs = [*extra, (rec, excerpt)]
        opened = min(r.occurred_at for r, _ in pairs)
        items.append(
            OpenItem(
                hcp_id=hcp_id,
                urgency=urg,
                reason=reason,
                opened_at=opened,
                age_days=_age(opened, decision_at),
                evidence=[
                    evidence_view(getattr(r, "note_id", None) or r.event_id, x, dataset)
                    for r, x in pairs
                ],
                source="rule_based",
            )
        )

    for e in events:
        if not new(e):
            continue
        if _SAFETY_REQUEST.search(e.description) and not later_events(e):
            add(
                Urgency.safety,
                "Drug safety asked for follow-up; no later follow-up log entry is recorded.",
                e,
                e.description,
                origin_evidence(e),
            )
        elif e.status_level == StatusLevel.request_submitted and not any(
            x.status_level in _PROGRESS for x in later_events(e)
        ):
            urg = classify_text(e.description)
            if urg == Urgency.safety:  # a submitted request that mentions safety stays top
                reason = "Request submitted; no later status recorded in the follow-up log."
            elif urg == Urgency.awaiting_other_team:
                reason = (
                    "Medical information request submitted; no response recorded. Medical answers "
                    "the question; the rep can only check the office received it."
                )
            else:
                reason = "Request submitted; no later status recorded in the follow-up log."
            add(urg, reason, e, e.description, origin_evidence(e))

    linked = {e.originating_record_id for e in events if e.originating_record_id}
    for n in notes:
        if not new(n) or n.note_id in linked:
            continue
        hits = [s for s in _SENTENCE.split(n.text) if _REQUEST.search(s) and not _DONE.search(s)]
        if hits:
            add(
                Urgency.office_request,
                "Request or promise in a note with no follow-up log entry. "
                "A later conversation may already have settled it.",
                n,
                hits[0].strip(),
            )
    return items


# ---------------------------------------------------------------- B1: today's follow-ups


def followups_for_hcp(
    hcp_id: str, decision_at: datetime, dataset: Dataset, runs: list[SavedRun]
) -> HcpFollowups:
    row = dataset.hcps[hcp_id]
    sel = _selection(dataset, hcp_id, decision_at)
    checked = latest_brief(hcp_id, decision_at, runs, dataset)
    if checked and checked.ok:
        items = items_from_brief(checked, dataset, decision_at)
        bdate = checked.run.decision_at
        newer = rule_based_items(sel, hcp_id, dataset, only_after=bdate)
        items += newer
        note = f"Saved pre-call brief of {bdate:%b %d, %Y} (evidence re-checked)"
        n_newer = sum(1 for r in [*sel.prior_notes, *sel.events] if r.available_at > bdate)
        if n_newer:
            note += (
                f". {n_newer} record(s) arrived after it and may have settled some items; "
                "they were checked with the rules"
            )
        return HcpFollowups(
            hcp_id, row["hcp_name"], row["site_name"], items, note, checked.run.run_id, bdate
        )
    note = "Rule-based check of notes and follow-up log (no saved brief for this date)"
    if checked and not checked.ok:
        note = "Rule-based check (the saved brief failed re-validation and is not shown)"
    return HcpFollowups(
        hcp_id, row["hcp_name"], row["site_name"], rule_based_items(sel, hcp_id, dataset), note
    )


def order_followups(rows: list[HcpFollowups]) -> list[HcpFollowups]:
    """Most urgent documented item first, then the oldest open item, then HCP ID (stable).

    Deliberately takes nothing but the open items: no Rx, no value, no prediction.
    """
    for r in rows:
        r.items.sort(key=lambda i: (i.urgency, -i.age_days, i.opened_at))
    return sorted(rows, key=lambda r: (r.top_urgency, -r.oldest_age, r.hcp_id))


def todays_followups(
    rep_id: str,
    decision_at: datetime,
    dataset: Dataset,
    plan: CallPlan,
    runs: list[SavedRun],
) -> list[HcpFollowups]:
    rows = []
    for hcp_id in sorted(plan.hcps_for(rep_id)):
        if hcp_id not in dataset.hcps:
            continue
        r = followups_for_hcp(hcp_id, decision_at, dataset, runs)
        if r.items:
            rows.append(r)
    return order_followups(rows)


# ---------------------------------------------------------------- Rx trend (context only)


@dataclass
class RxTrend:
    hcp_id: str
    measure: str
    points: list[tuple[str, float]]  # (YYYY-MM, value), oldest first
    as_of_month: str | None
    published_at: datetime | None
    source_label: str | None


def rx_trend(
    hcp_id: str, decision_at: datetime, path: Path = DEFAULT_BRAND_METRICS, measure: str = "trx"
) -> RxTrend:
    """Monthly prescriber Rx for context in the brief. Only rows published by the decision date
    (syndicated data is lagged, BUSINESS_CASE R3). Never used for ordering."""
    pts: list[tuple[str, float, datetime, str]] = []
    path = Path(path)
    if path.exists():
        with path.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["hcp_id"] != hcp_id or r["measure"] != measure:
                    continue
                avail = datetime.fromisoformat(r["available_at"])
                if avail <= decision_at:
                    pts.append((r["month"], float(r["value"]), avail, r["source_label"]))
    pts.sort()
    if not pts:
        return RxTrend(hcp_id, measure, [], None, None, None)
    last = pts[-1]
    return RxTrend(hcp_id, measure, [(m, v) for m, v, _, _ in pts], last[0], last[2], last[3])


# ---------------------------------------------------------------- brief view (B2)


@dataclass
class BriefView:
    hcp_id: str
    decision_at: datetime
    checked: CheckedRun | None
    newer_records: list[str] = field(default_factory=list)  # IDs the saved brief could not see
    visible_record_ids: list[str] = field(default_factory=list)


def brief_view(
    rep_id: str,
    hcp_id: str,
    decision_at: datetime,
    dataset: Dataset,
    plan: CallPlan,
    runs: list[SavedRun],
) -> BriefView:
    assert_on_plan(rep_id, hcp_id, plan)
    sel = _selection(dataset, hcp_id, decision_at)
    checked = latest_brief(hcp_id, decision_at, runs, dataset)
    newer: list[str] = []
    if checked:
        b = checked.run.decision_at
        newer = [n.note_id for n in sel.prior_notes if n.available_at > b]
        newer += [e.event_id for e in sel.events if e.available_at > b]
    return BriefView(hcp_id, decision_at, checked, newer, sel.record_ids)
