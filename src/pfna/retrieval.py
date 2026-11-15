"""Select records the rep could see at decision time (SPEC §4 step 2).

Only explicit filtering — no vector DB. Missing history stays missing; nothing is inferred here.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .schemas import FollowUpEvent, Note


@dataclass
class Selection:
    decision_at: datetime
    trigger: Note | None
    prior_notes: list[Note] = field(default_factory=list)
    events: list[FollowUpEvent] = field(default_factory=list)

    @property
    def record_ids(self) -> list[str]:
        ids = [n.note_id for n in self.prior_notes] + [e.event_id for e in self.events]
        return ([self.trigger.note_id] if self.trigger else []) + ids

    def texts(self) -> dict[str, str]:
        """record_id -> text, used to verify evidence excerpts."""
        out = {n.note_id: n.text for n in self.prior_notes}
        out.update({e.event_id: e.description for e in self.events})
        if self.trigger:
            out[self.trigger.note_id] = self.trigger.text
        return out


def _rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return [{k: (v or None) for k, v in row.items()} for row in csv.DictReader(f)]


def load_notes(path: Path) -> list[Note]:
    return [Note(**r) for r in _rows(path)]


def load_events(path: Path) -> list[FollowUpEvent]:
    return [FollowUpEvent(**r) for r in _rows(path)]


def _visible(rec, hcp_id: str, site_id: str, include_site_level: bool) -> bool:
    if rec.hcp_id == hcp_id:
        return True
    # A5: site-level records (no HCP) for the same site are included, marked as site-level
    return include_site_level and rec.hcp_id is None and rec.site_id == site_id


def select_records(
    *,
    hcp_id: str,
    site_id: str,
    decision_at: datetime,
    notes: list[Note],
    events: list[FollowUpEvent],
    trigger_note_id: str | None = None,
    include_site_level: bool = True,
) -> Selection:
    """Return only records with available_at <= decision_at for this HCP (and its site, per A5)."""
    trigger = None
    prior: list[Note] = []
    for n in notes:
        if n.available_at > decision_at or not _visible(n, hcp_id, site_id, include_site_level):
            continue
        if n.note_id == trigger_note_id:
            trigger = n
        else:
            prior.append(n)
    if trigger_note_id and trigger is None:
        raise ValueError(f"trigger note {trigger_note_id} is not available at {decision_at}")
    evs = [
        e
        for e in events
        if e.available_at <= decision_at and _visible(e, hcp_id, site_id, include_site_level)
    ]
    prior.sort(key=lambda n: n.available_at)
    evs.sort(key=lambda e: e.available_at)
    return Selection(decision_at=decision_at, trigger=trigger, prior_notes=prior, events=evs)
