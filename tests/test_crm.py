"""Demo CRM (Proposed SPEC v1.15): two layers, review before reports, safety without waiting."""

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app" / "command_center"))

from pfna import crm  # noqa: E402

TAGS = {
    "note_id": None,
    "themes": [
        {
            "theme_type": "access_barrier",
            "topic": "prior_authorization",
            "label": "Patients stuck on prior authorization",
            "speaker_role": "nurse",
            "evidence": "two patients are stuck on prior auth",
            "mentions_earlier_request": False,
            "competitor_as_documented": None,
        }
    ],
    "access_status_update": None,
}
TEXT = "Nurse said two patients are stuck on prior auth with BlueRiver; one mentioned a rash."


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(crm, "CRM_DIR", tmp_path / "crm")
    crm.reset()
    return tmp_path / "crm"


def _live_note(safety="potential_safety_information") -> str:
    nid = crm.add_note(rep_id="R01", hcp_id="H002", speaker_role="nurse", channel="in_person",
                       text=TEXT, occurred_at=datetime(2026, 6, 16, 14, 0))  # fmt: skip
    crm.save_ai_result(
        nid,
        {
            "status": "complete",
            "tags_json": json.dumps({**TAGS, "note_id": nid}),
            "tags_status": "complete",
            "safety_result": safety,
            "backend": "test",
            "cost_usd": 0.05,
            "latency_s": 12.0,
        },  # fmt: skip
    )
    return nid


def _digest(d: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(d.rglob("*")):
        if p.is_file():
            h.update(p.read_bytes())
    return h.hexdigest()


def test_reset_copies_golden_data_and_never_writes_it(db):
    before = _digest(crm.SOURCE_DIR)
    _live_note()
    crm.reset()
    assert _digest(crm.SOURCE_DIR) == before
    assert crm.live_notes() == []
    assert crm.review_summary()["historical"] > 0


def test_new_note_reaches_reports_only_after_review(db):
    nid = _live_note()
    assert nid in (crm.rep_dir() / "notes.csv").read_text()
    assert nid not in (crm.validated_dir() / "notes.csv").read_text()
    crm.review(note_id=nid, reviewer="data_review", decision="approve")
    assert nid in (crm.validated_dir() / "notes.csv").read_text()
    assert crm.validated_live_tags()[0][1]["themes"][0]["topic"] == "prior_authorization"


def test_rejected_note_never_reaches_reports(db):
    nid = _live_note()
    crm.review(note_id=nid, reviewer="data_review", decision="reject")
    assert nid not in (crm.validated_dir() / "notes.csv").read_text()
    assert crm.validated_live_tags() == []


def test_correction_keeps_the_ai_original_and_counts_the_field(db):
    nid = _live_note()
    after = json.loads(json.dumps({**TAGS, "note_id": nid}))
    after["themes"][0]["speaker_role"] = "coordinator"
    crm.review(note_id=nid, reviewer="data_review", decision="correct", after=after)
    s = crm.review_summary()
    assert s["decisions"] == {"correct": 1}
    assert s["corrected_fields"] == {"speaker_role": 1}
    assert crm.validated_live_tags()[0][1]["themes"][0]["speaker_role"] == "coordinator"


def test_reviewer_never_sees_the_rep(db):
    nid = _live_note()
    crm.confirm_note(nid)
    item = crm.review_queue()[0]
    assert "rep_id" not in item
    assert not any("R01" == v for v in item.values())


def test_safety_flag_reaches_drug_safety_before_any_review(db):
    nid = _live_note()
    assert [f["note_id"] for f in crm.live_safety_flags()] == [nid]
    import cc_data

    items = cc_data.live_safety_items(datetime(2026, 6, 17, 9, 0))
    assert items[0]["key"] == nid and items[0]["state"] == "due"
    crm.record_safety_forward(note_id=nid, at=datetime(2026, 6, 16, 16, 0))
    items = cc_data.live_safety_items(datetime(2026, 6, 17, 9, 0))
    assert items[0]["state"] == "forwarded_on_time"


def test_failed_safety_check_is_queued_as_incomplete(db):
    _live_note(safety=None)
    import cc_data

    assert cc_data.live_safety_items(datetime(2026, 6, 17, 9, 0))[0]["state"] == "incomplete"


def test_approved_live_note_counts_in_command_center_insights(db):
    import cc_data

    from pfna.insights import latest_run

    run_dir = latest_run(cc_data.INSIGHTS_RUNS)
    if run_dir is None:
        pytest.skip("no saved insights run")
    nid = _live_note()
    base = len(cc_data.load_insights(run_dir)["themes"])
    crm.review(note_id=nid, reviewer="data_review", decision="approve")
    ins = cc_data.load_insights(run_dir)
    assert len(ins["themes"]) == base + 1
    assert ins["themes"][-1]["note_id"] == nid and ins["themes"][-1]["rep_id"] == "R01"


def test_ratings_are_reported_only_in_total(db):
    nid = _live_note()
    crm.rate(note_id=nid, rep_id="R01", item_key="0", item_text="x",
             action_type="request_access_support", rating=0, reason="Already done")  # fmt: skip
    rows = crm.ratings_summary()
    assert rows == [{"action_type": "request_access_support", "ratings": 1, "thumbs_up": 0,
                     "thumbs_down": 1}]  # fmt: skip
    assert "rep_id" not in rows[0]


# ---------- mentor, Dec 4: the rep validates the record; a person checks only a subset (A36) ----------


def test_unconfirmed_record_waits_for_the_rep_but_safety_does_not(db):
    nid = _live_note()
    assert crm.get_note(nid)["review_status"] == "awaiting_rep"
    assert crm.review_queue() == []  # nothing for the reviewer before the rep confirms
    assert nid not in (crm.validated_dir() / "notes.csv").read_text()
    assert [f["note_id"] for f in crm.live_safety_flags()] == [nid]  # drug safety sees it now
    assert crm.review_summary()["awaiting_rep"] == 1


def test_safety_flag_sends_the_record_to_a_person(db):
    nid = _live_note()
    reasons = crm.confirm_note(nid)
    assert any("safety" in r for r in reasons)
    assert [i["note_id"] for i in crm.review_queue()] == [nid]
    assert crm.review_queue()[0]["reasons"] == reasons


def test_fully_certain_record_is_accepted_without_a_person(db):
    nid = _live_note(safety="none_detected")  # LIVE-0001: not in the random audit
    assert crm.confirm_note(nid) == []
    assert crm.review_queue() == []
    assert nid in (crm.validated_dir() / "notes.csv").read_text()
    assert crm.review_summary()["decisions"] == {"auto_accept": 1}


def test_rep_problem_or_unclear_speaker_goes_to_a_person(db):
    nid = _live_note(safety="none_detected")
    assert crm.confirm_note(nid, rep_problem="wrong doctor")[0].startswith("the rep says")
    note = {"note_id": "X", "speaker_role": "physician"}
    res = {"status": "complete", "tags_status": "complete", "safety_result": "none_detected",
           "tags_json": json.dumps(TAGS)}  # fmt: skip
    assert crm.review_reasons(note, res) == ["the AI's speaker differs from the rep's record"]
    assert "the AI run was incomplete" in crm.review_reasons(note, None)


def test_confirming_twice_changes_nothing(db):
    nid = _live_note()
    first = crm.confirm_note(nid)
    assert crm.confirm_note(nid, rep_problem="late change") == first
