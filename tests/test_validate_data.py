"""Data validity sweep (scripts/validate_data.py): the approved set is clean, and real defects are caught."""

import csv
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_data import validate  # noqa: E402

DATA = ROOT / "data/pilot/approved_v4"  # golden set after the mentor review (SPEC v1.18)
CTX = ROOT / "data/pilot/context/ctx_v2"
BRAND = ROOT / "data/pilot/brand/brand_v4"


def test_approved_v4_has_no_errors():
    r = validate(DATA, CTX, BRAND, ROOT / "eval/answers")
    assert r.errors == []
    assert sum(r.checks.values()) > 3000  # every record and every answer quote was checked


def _copy(tmp_path: Path) -> Path:
    d = tmp_path / "data"
    shutil.copytree(DATA, d)
    return d


def _edit(path: Path, row_id: str, key: str, value: str) -> None:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        if row_id in (r.get("hcp_id"), r.get("note_id"), r.get("event_id")) and (
            "note_id" not in r or r["note_id"] == row_id or path.name == "hcps.csv"
        ):
            r[key] = value
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def test_duplicate_name_wrong_doctor_and_time_errors_are_caught(tmp_path):
    d = _copy(tmp_path)
    _edit(d / "hcps.csv", "H015", "hcp_name", "Dr. Priya Raman")  # same as H005
    _edit(d / "notes.csv", "H016-N02", "text", "Saw Dr. Alvarez today. Nothing new.")  # H028's name
    _edit(
        d / "followup_events.csv", "H019-E01", "occurred_at", "2026-01-01T09:00"
    )  # before its note
    msgs = " ".join(validate(d, CTX, None, None).errors)
    assert "2 doctors are named Dr. Priya Raman" in msgs
    assert "H016-N02" in msgs and "Dr. Alvarez" in msgs
    assert "H019-E01" in msgs and "before" in msgs


def test_answer_quote_must_be_verbatim(tmp_path):
    d = _copy(tmp_path)
    ans = tmp_path / "answers"
    ans.mkdir()
    a = json.loads((ROOT / "eval/answers/H020-post-N01.json").read_text())
    a["required_evidence"][0]["key_phrase"] = "a phrase that is not in the note"
    (ans / "H020-post-N01.json").write_text(json.dumps(a))
    assert any("not in H020-N01" in e for e in validate(d, CTX, None, ans).errors)


def test_follow_up_of_a_follow_up_is_traced_to_its_note(tmp_path):
    """A follow-up that continues another follow-up is checked against the note at the start of the chain."""
    d = _copy(tmp_path)
    path = d / "followup_events.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    base = next(r for r in rows if r["event_id"] == "H003-E01")  # from note H003-N02, site S03
    rows += [
        {**base, "event_id": "H003-E90", "originating_record_id": "H003-E01", "site_id": "S99",
         "occurred_at": "2026-03-25T09:00", "available_at": "2026-03-25T09:00"},  # wrong site for the root note
        {**base, "event_id": "H003-E91", "originating_record_id": "H003-E92"},
        {**base, "event_id": "H003-E92", "originating_record_id": "H003-E91"},  # loop: never reaches a note
    ]  # fmt: skip
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    msgs = " ".join(validate(d, CTX, None, None).errors)
    assert "H003-E90" in msgs and "origin H003-N02" in msgs
    assert "H003-E91: chain from H003-E92 never reaches a note" in msgs


def test_generation_content_rules_are_rechecked_on_the_final_set(tmp_path):
    """A human edit must not bring back what the generator was blocked from writing (reviewer, Dec 11)."""
    d = _copy(tmp_path)
    _edit(
        d / "notes.csv", "H016-N02", "text", "Dr. Alvarez asked about chair time for the infusion."
    )
    _edit(
        d / "notes.csv", "H016-N03", "text", "Per A14 the theme is hidden. Nothing else new today."
    )
    _edit(d / "notes.csv", "H016-N04", "text", "Classic challenge case today with the coordinator.")
    errs = "\n".join(validate(d, CTX, BRAND, None).errors)
    assert "H016-N02: 'chair time'" in errs
    assert "H016-N03: 'A14'" in errs
    assert "H016-N04: 'challenge case'" in errs
