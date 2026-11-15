"""Deterministic checks on generated text. Cheap, explainable, and run before the reviewer model.

They catch structural and obvious rule breaks; they cannot judge meaning. That is the reviewer's
(and ultimately a human's) job.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from pydantic import ValidationError

from .plan import build_records


@dataclass
class Issue:
    record_id: str
    check: str
    severity: str  # "error" blocks export after retries; "warning" goes to human review
    message: str

    def as_dict(self) -> dict:
        return asdict(self)


ASSUMPTION_ID = re.compile(r"\bA[1-9]\b")
AGE = re.compile(r"\b\d{1,3}[- ]?(?:year|yr)s?[- ]?old\b|\bage[ds]? \d{1,3}\b", re.I)
HONORIFIC_PATIENT = re.compile(r"\b(?:Mr|Mrs|Ms|Miss)\.?\s+[A-Z][a-z]+")
DIGITS = re.compile(r"\d+")


def _words(text: str) -> int:
    return len(re.findall(r"\b\w[\w'’-]*\b", text))


def check_history(plan: dict, history: dict, parsed: dict) -> list[Issue]:
    issues: list[Issue] = []
    hid = history["history_id"]
    planned_notes = {n["id"]: n for n in history["notes"]}
    planned_events = {e["id"]: e for e in history.get("followup_events", [])}

    # ---- structure ----
    if not isinstance(parsed, dict):
        return [Issue(hid, "structure", "error", "output is not a JSON object")]
    got_notes = {
        str(n.get("note_id")): str(n.get("text") or "")
        for n in parsed.get("notes", [])
        if isinstance(n, dict)
    }
    got_events = {
        str(e.get("event_id")): str(e.get("description") or "")
        for e in parsed.get("followup_events", [])
        if isinstance(e, dict)
    }
    for missing in planned_notes.keys() - got_notes.keys():
        issues.append(Issue(missing, "structure", "error", "planned note missing from output"))
    for missing in planned_events.keys() - got_events.keys():
        issues.append(Issue(missing, "structure", "error", "planned event missing from output"))
    for extra in (got_notes.keys() - planned_notes.keys()) | (
        got_events.keys() - planned_events.keys()
    ):
        issues.append(Issue(extra, "structure", "error", "record not in the plan"))
    if any(i.severity == "error" for i in issues):
        return issues

    hidden = [t.lower() for t in plan.get("global_hidden_terms", []) + history["hidden_terms"]]
    last_name = history["hcp"]["hcp_name"].split()[-1]
    staff_quotes_doctor = re.compile(
        rf"\bDr\.?\s+{re.escape(last_name)}\b[^.]{{0,60}}\b"
        r"(said|says|asked|told|requested|mentioned|wants|wanted|noted)\b",
        re.I,
    )

    texts = {**got_notes, **got_events}
    designs = {**{k: v["design"] for k, v in planned_notes.items()}}
    designs.update({k: v["design"] for k, v in planned_events.items()})

    for rid, text in texts.items():
        low = text.lower()
        if not text.strip():
            issues.append(Issue(rid, "structure", "error", "empty text"))
            continue
        for term in hidden:
            if term in low:
                issues.append(Issue(rid, "leakage", "error", f"contains hidden term '{term}'"))
        if ASSUMPTION_ID.search(text):
            issues.append(Issue(rid, "leakage", "error", "mentions an assumption ID"))
        if AGE.search(text) or HONORIFIC_PATIENT.search(text):
            issues.append(Issue(rid, "privacy", "error", "possible patient identifier"))
        new_numbers = set(DIGITS.findall(text)) - set(DIGITS.findall(designs[rid]))
        if new_numbers:
            issues.append(
                Issue(
                    rid, "invented_detail", "warning", f"numbers not in plan: {sorted(new_numbers)}"
                )
            )

    for rid, text in got_notes.items():
        n = planned_notes[rid]
        lo, hi = plan["length_words"][n["length"]]
        w = _words(text)
        if not lo <= w <= hi:
            issues.append(Issue(rid, "length", "warning", f"{w} words, target {lo}-{hi}"))
        if n["speaker_role"] != "physician" and staff_quotes_doctor.search(text):
            issues.append(
                Issue(
                    rid,
                    "speaker",
                    "warning",
                    f"speaker is {n['speaker_role']} but the text attributes words to Dr. {last_name}",
                )
            )

    try:
        build_records(history, got_notes, got_events)
    except (ValidationError, KeyError, ValueError) as e:
        issues.append(Issue(hid, "schema", "error", f"records fail runtime schema: {e}"))
    return issues
