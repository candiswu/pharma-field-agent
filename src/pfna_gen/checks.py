"""Deterministic checks on generated text. Cheap, explainable, and run before the reviewer model.

They catch structural and obvious rule breaks; they cannot judge meaning. That is the reviewer's
(and ultimately a human's) job.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from datetime import date, datetime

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


ASSUMPTION_ID = re.compile(r"\bA[1-9]\d?\b")  # A1-A99 (A10-A40 were missed before)
AGE = re.compile(r"\b\d{1,3}[- ]?(?:year|yr)s?[- ]?old\b|\bage[ds]? \d{1,3}\b", re.I)
HONORIFIC_PATIENT = re.compile(r"\b(?:Mr|Mrs|Ms|Miss)\.?\s+[A-Z][a-z]+")
DIGITS = re.compile(r"\d+")
# Reps log meals in CRM expense fields, not in call-note text (team feedback 2026-11-16, A7). An
# in-service or group presentation itself may be named (A7 revised 2026-12-10 after the mentor's
# 2026-12-02 review); "lunch-and-learn" still names a meal, so it stays an error.
MEAL = re.compile(
    r"\b(?:lunch(?:es|eon)?|breakfast|dinner|meals?|catere?d?|catering|food|coffee|"
    r"lunch-and-learns?)\b",
    re.I,
)
# Mentor review 2026-12-02: fellows belong to academic centers, and printed-PI requests are rare (the
# label is online and in the EHR). Allowed when the plan's design asks for them; otherwise a warning.
FELLOW = re.compile(r"\bfellows?\b", re.I)
PRINTED_PI = re.compile(
    r"\bprinted (?:copies|PIs?|prescribing)|\bcop(?:y|ies) of the (?:PI|prescribing information)\b",
    re.I,
)

# Kisqali is an oral tablet: infusion/administration wording is never realistic (mentor, 2026-11-20).
# Bare "IV" is not matched, so "stage IV" stays allowed.
INFUSION = re.compile(
    r"\b(?:infusions?|infused|infusing|intravenous(?:ly)?|injections?|injected|chair time|"
    r"IV (?:bags?|lines?|drips?|push(?:es)?|access))\b",
    re.I,
)
# Company teams, roles and programs a note may name only if the plan's design names them (the
# clinical-educator pathway is hypothetical, A12; program details postdate the simulated period).
COMPANY_ROLE = re.compile(
    r"\b(?:clinical educators?|nurse educators?|field reimbursement(?: managers?)?|FRMs?|ARMs?|ADARs?|"
    r"(?:access (?:&|and) )?reimbursement managers?|patient support (?:programs?|team|services?)|"
    r"co-?pay (?:programs?|cards?|plus)|bridge programs?|patient assistance foundation|foundation)\b",
    re.I,
)

_MONTHS = {
    m: i + 1
    for i, names in enumerate(
        [
            ("january", "jan"),
            ("february", "feb"),
            ("march", "mar"),
            ("april", "apr"),
            ("may",),
            ("june", "jun"),
            ("july", "jul"),
            ("august", "aug"),
            ("september", "sep", "sept"),
            ("october", "oct"),
            ("november", "nov"),
            ("december", "dec"),
        ]
    )
    for m in names
}
# Dates a rep might write: 2026-03-18 · 3/18 · 3/18/26 · 3/18/2026 · March 18 · Mar. 18th
_ISO_DATE = re.compile(r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b")
_SLASH_DATE = re.compile(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2}|\d{4}))?\b")
_MONTH_DATE = re.compile(
    r"\b("
    + "|".join(sorted(_MONTHS, key=len, reverse=True))
    + r")\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b",
    re.I,
)


def _find_dates(text: str, default_year: int) -> list[tuple[str, date | None]]:
    """Return (matched text, parsed date) for each date-like span. Unparseable → date None."""
    found: list[tuple[str, date | None]] = []

    def add(span: str, y: int, m: int, d: int) -> None:
        try:
            found.append((span, date(y, m, d)))
        except ValueError:
            found.append((span, None))

    for mt in _ISO_DATE.finditer(text):
        add(mt.group(0), int(mt.group(1)), int(mt.group(2)), int(mt.group(3)))
    for mt in _SLASH_DATE.finditer(text):
        y = mt.group(3)
        year = default_year if y is None else (2000 + int(y) if len(y) == 2 else int(y))
        add(mt.group(0), year, int(mt.group(1)), int(mt.group(2)))
    for mt in _MONTH_DATE.finditer(text):
        add(mt.group(0), default_year, _MONTHS[mt.group(1).lower()], int(mt.group(2)))
    return found


def _strip_dates(text: str) -> str:
    for pattern in (_ISO_DATE, _SLASH_DATE, _MONTH_DATE):
        text = pattern.sub(" ", text)
    return text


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

    # "the patient Dr. X mentioned" only refers back to an earlier conversation; it does not put
    # new words in the physician's mouth, so it is not a speaker problem.
    refers_back = re.compile(
        r"\b(the|that|this|her|his)\s+(\w+\s+){0,2}(patient|question|issue|request|case|concern|"
        r"item|materials?)s?\s+(that\s+|whom\s+)?$",
        re.I,
    )

    def _attributes_to_doctor(text: str) -> bool:
        return any(
            not refers_back.search(text[max(0, m.start() - 60) : m.start()])
            for m in staff_quotes_doctor.finditer(text)
        )

    texts = {**got_notes, **got_events}
    designs = {**{k: v["design"] for k, v in planned_notes.items()}}
    designs.update({k: v["design"] for k, v in planned_events.items()})
    record_dates = {
        k: datetime.fromisoformat(str(v["occurred_at"])).date()
        for k, v in {**planned_notes, **planned_events}.items()
    }
    all_record_dates = set(record_dates.values())
    # The generator sees every allowed fact (plan.generator_view), so numbers in them are not invented.
    fact_numbers = set(DIGITS.findall(" ".join(f["text"] for f in plan.get("facts_allowed", []))))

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
        if m := MEAL.search(text):
            issues.append(Issue(rid, "realism", "error", f"mentions a meal ('{m.group(0)}')"))
        for pattern, why in (
            (FELLOW, "fellows belong to academic sites"),
            (PRINTED_PI, "printed-PI requests are rare"),
        ):
            if (m := pattern.search(text)) and not pattern.search(designs[rid]):
                issues.append(
                    Issue(
                        rid, "realism", "warning", f"'{m.group(0)}' not in the plan ({why}; mentor)"
                    )
                )
        if m := INFUSION.search(text):
            issues.append(
                Issue(rid, "realism", "error", f"infusion/administration wording ('{m.group(0)}'); "
                      "Kisqali is oral")
            )  # fmt: skip
        for m in COMPANY_ROLE.finditer(text):
            if m.group(0).lower() not in designs[rid].lower():
                issues.append(
                    Issue(rid, "invented_detail", "warning",
                          f"names a company role/program the plan does not ('{m.group(0)}')")
                )  # fmt: skip
                break
        # Dates: allowed if the plan's design text names them (e.g. a booked team meeting), or if they
        # match the date of a record in this history on or before this record's own date. A date
        # of a *later* record is future leakage; any other date is a likely invented detail.
        own = record_dates[rid]
        design_dates = {d for _, d in _find_dates(designs[rid], own.year) if d}
        for span, d in _find_dates(text, own.year):
            if d is None:
                issues.append(Issue(rid, "invented_detail", "warning", f"invalid date '{span}'"))
            elif d in design_dates or (d in all_record_dates and d <= own):
                continue
            elif d in all_record_dates:
                issues.append(
                    Issue(rid, "leakage", "error", f"mentions date of a later record: '{span}'")
                )
            else:
                issues.append(
                    Issue(rid, "invented_detail", "warning", f"date not in history: '{span}'")
                )
        new_numbers = set(DIGITS.findall(_strip_dates(text))) - set(DIGITS.findall(designs[rid]))
        new_numbers -= fact_numbers  # e.g. "28-day cycles" or "grade 2" from an allowed fact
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
        if n["speaker_role"] != "physician" and _attributes_to_doctor(text):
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
