"""Load a scenario plan and turn it into what the generator sees and into runtime records.

Workflow A (data preparation) only. Runtime code in src/pfna never imports this package.
Python owns structure (IDs, dates, speakers, links); the model only writes prose.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta
from pathlib import Path

import yaml

from pfna.schemas import FollowUpEvent, Note

HIDDEN_KEYS = {"evaluation_focus", "hidden_terms", "purpose", "assumptions"}


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def load_plan(path: Path) -> dict:
    plan = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    errors = validate_plan(plan)
    if errors:
        raise ValueError("Scenario plan is invalid:\n- " + "\n- ".join(errors))
    return plan


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(str(s))


# Topic themes every scenario set must span (team feedback 2026-11-15; see the
# write-synthetic-notes skill). Hidden metadata: never sent to the generator.
USE_CASES = ("safety", "access", "competitor", "unclear", "efficacy")


def missing_use_cases(plan: dict) -> list[str]:
    covered = {u for h in plan["histories"] for u in h.get("use_cases", [])}
    return [u for u in USE_CASES if u not in covered]


def _available(record: dict) -> datetime:
    return _dt(record["occurred_at"]) + timedelta(hours=record.get("available_lag_hours", 0))


def validate_plan(plan: dict) -> list[str]:
    """Structural checks on the plan itself, before any money is spent."""
    errs: list[str] = []
    start = _dt(plan["period"]["start"])
    end = _dt(plan["period"]["end"]) + timedelta(days=1)
    seen: set[str] = set()
    from .checks import INFUSION, MEAL  # the generator copies designs, so they must be clean too

    for h in plan["histories"]:
        hid = h["history_id"]
        for rec in [*h["notes"], *h.get("followup_events", [])]:
            for name, rx in (("meal/in-service", MEAL), ("infusion/administration", INFUSION)):
                if m := rx.search(rec.get("design", "")):
                    errs.append(f"{rec['id']}: design mentions {name} ('{m.group(0)}')")
        for u in h.get("use_cases", []):
            if u not in USE_CASES:
                errs.append(f"{hid}: unknown use case '{u}' (allowed: {', '.join(USE_CASES)})")
        last = None
        note_times: dict[str, datetime] = {}
        note_available: dict[str, datetime] = {}
        for n in h["notes"]:
            if n["id"] in seen:
                errs.append(f"duplicate id {n['id']}")
            seen.add(n["id"])
            t = _dt(n["occurred_at"])
            note_times[n["id"]] = t
            note_available[n["id"]] = _available(n)
            if not start <= t < end:
                errs.append(f"{n['id']} occurs outside the simulation period")
            if last and t < last:
                errs.append(f"{hid}: notes are not in chronological order at {n['id']}")
            last = t
            if n["length"] not in plan["length_words"]:
                errs.append(f"{n['id']}: unknown length {n['length']}")
            if n["link"] not in {"hcp", "site"}:
                errs.append(f"{n['id']}: link must be hcp or site")
        for e in h.get("followup_events", []):
            if e["id"] in seen:
                errs.append(f"duplicate id {e['id']}")
            seen.add(e["id"])
            origin = e.get("originating_record_id")
            if origin and origin not in note_times:
                errs.append(f"{e['id']}: originating record {origin} not in this history")
            elif origin and _dt(e["occurred_at"]) < note_times[origin]:
                errs.append(f"{e['id']}: occurs before its originating note")
            elif origin and _available(e) < note_available[origin]:
                # Otherwise a decision time exists where the follow-up is visible but the note
                # that caused it is not — a quiet form of future leakage.
                errs.append(f"{e['id']}: becomes available before its originating note")
    return errs


def plan_warnings(plan: dict) -> list[str]:
    """Non-blocking design checks (mentor, 2026-11-20): keep physician-centered interactions
    prominent; staff notes stay only where they serve a clear purpose."""
    warnings: list[str] = []
    total = physician = 0
    for h in plan["histories"]:
        notes = h["notes"]
        doc = sum(n["speaker_role"] == "physician" for n in notes)
        total += len(notes)
        physician += doc
        if notes and doc * 2 < len(notes):
            warnings.append(
                f"{h['history_id']}: only {doc}/{len(notes)} notes have the physician as speaker"
            )
    if total and physician * 2 < total:
        warnings.append(f"plan: only {physician}/{total} notes have the physician as speaker")
    return warnings


def generator_view(plan: dict, history: dict) -> dict:
    """What the generator model is allowed to see. Hidden evaluation intent is excluded."""
    lengths = plan["length_words"]
    return {
        "history_id": history["history_id"],
        "hcp": history["hcp"],
        "site": history["site"],
        "facts_allowed": [{"id": f["id"], "text": f["text"]} for f in plan["facts_allowed"]],
        "notes": [
            {
                "note_id": n["id"],
                "date": str(n["occurred_at"])[:10],
                "speaker_role": n["speaker_role"],
                "channel": n["channel"],
                "about": "the whole practice (site-level)"
                if n["link"] == "site"
                else f"{history['hcp']['hcp_name']} and team",
                "target_words": lengths[n["length"]],
                "content": n["design"],
                "must_not_state": n.get("must_not_state", []),
            }
            for n in history["notes"]
        ],
        "followup_events": [
            {
                "event_id": e["id"],
                "date": str(e["occurred_at"])[:10],
                "related_note_id": e.get("originating_record_id"),
                "content": e["design"],
            }
            for e in history.get("followup_events", [])
        ],
    }


def build_records(
    history: dict, note_texts: dict[str, str], event_texts: dict[str, str]
) -> tuple[list[Note], list[FollowUpEvent]]:
    hcp_id = history["hcp"]["hcp_id"]
    site_id = history["site"]["site_id"]
    notes = []
    for n in history["notes"]:
        occurred = _dt(n["occurred_at"])
        notes.append(
            Note(
                note_id=n["id"],
                hcp_id=None if n["link"] == "site" else hcp_id,
                site_id=site_id,
                rep_id=history["rep_id"],
                speaker_role=n["speaker_role"],
                occurred_at=occurred,
                available_at=occurred + timedelta(hours=n["available_lag_hours"]),
                channel=n["channel"],
                text=note_texts[n["id"]].strip(),
            )
        )
    events = []
    for e in history.get("followup_events", []):
        occurred = _dt(e["occurred_at"])
        events.append(
            FollowUpEvent(
                event_id=e["id"],
                hcp_id=hcp_id,
                site_id=site_id,
                originating_record_id=e.get("originating_record_id"),
                description=event_texts[e["id"]].strip(),
                status_level=e.get("status_level"),
                occurred_at=occurred,
                available_at=occurred + timedelta(hours=e["available_lag_hours"]),
                information_source=e["information_source"],
            )
        )
    return notes, events
