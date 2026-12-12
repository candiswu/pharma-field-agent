"""Compliance keyword check on the rep's own note (pfna.compliance, Proposed A45; mentor review, Dec 11)."""

import csv
from datetime import date
from pathlib import Path

import pytest

from pfna.compliance import check

ROOT = Path(__file__).resolve().parents[1]

# Notes where the office's statement of a patient's coverage/fill status was written into the CRM.
PATIENT_ACCESS_NOTES = {
    "H027-N04", "H040-N03", "H040-N04", "H045-N02", "H047-N03",
    "H050-N04", "H061-N03", "H062-N03", "H070-N02", "H070-N03",
}  # fmt: skip


def _cats(text: str) -> list[str]:
    return [p.category for p in check(text)]


def test_fires_only_on_patient_level_access_notes_in_the_pilot_data():
    """Low false positives: on all 292 approved notes only the patient-level access notes get a prompt."""
    rows = list(csv.DictReader(open(ROOT / "data/pilot/approved_v5/notes.csv", encoding="utf-8")))
    fired = {r["note_id"]: _cats(r["text"]) for r in rows if check(r["text"])}
    assert set(fired) == PATIENT_ACCESS_NOTES
    assert all(c == ["patient_access_status"] for c in fired.values())


@pytest.mark.parametrize(
    "text, cat",
    [
        ("Told her Kisqali works better than Verzenio.", "comparative_claim"),
        ("Kisqali is safer than abemaciclib, I told him.", "comparative_claim"),
        ("Took the office staff to lunch.", "hospitality"),
        ("Promised coverage would come through.", "coverage_promise"),
        ("I guaranteed the plan would cover it.", "coverage_promise"),
        ("Mentioned the off-label dosing he uses.", "off_label"),
        ("The coordinator said the patient has started.", "patient_access_status"),
    ],
)
def test_each_category_fires_on_the_reps_own_wording(text, cat):
    assert _cats(text) == [cat]


@pytest.mark.parametrize(
    "text",
    [
        # someone else's question, reported, and the rep declining: the right behaviour
        "He asked whether ribociclib works better than abemaciclib. Told him I can't compare the two.",
        "He asked about off-label use in DCIS. Offered a medical information request.",
        "Told her the office no longer needs access help.",
        "Dropped off the lunch-and-learn schedule.",
        "She asked who could help with a benefits check before the first fill.",
    ],
)
def test_office_level_notes_and_reported_questions_get_no_prompt(text):
    assert check(text) == []


def test_matched_words_are_verbatim_from_the_note():
    text = "Called the coordinator. She said the prior authorization came through and the patient has her first fill."
    p = check(text)[0]
    assert p.matched in text and "office-level" in p.suggestion


def test_check_is_separate_from_safety_and_never_blocks_saving(monkeypatch):
    """The prompt shows on Log a call; the note is saved and processed as usual (mock backend)."""
    import sys

    sys.path.insert(0, str(ROOT / "tests"))
    from test_followups import _signed_in_rep1

    from pfna import crm

    crm.reset()
    monkeypatch.setenv("PFNA_LIVE_BACKEND", "mock")
    at = _signed_in_rep1()
    at.switch_page("views/after_call.py")
    at.run()
    at.text_area[0].input(
        "Called the coordinator to check if the office needed anything. She said the prior "
        "authorization came through and the patient has her first fill."
    )
    next(b for b in at.button if b.label == "Add record").click()
    at.run()
    assert not at.exception
    assert len(crm.live_notes("R01")) == 1  # saved: the check never blocks
    warn = [w.value for w in at.warning if "Compliance check" in w.value]
    assert warn and "Patient-level access status" in warn[0]
    # safety stays its own result, never replaced by the compliance prompt
    assert not any("Compliance" in e.value for e in at.error)
    crm.reset()


def test_visit_prep_shows_the_companys_call_plan_not_a_ranking():
    import sys

    sys.path.insert(0, str(ROOT / "tests"))
    from test_followups import _signed_in_rep1

    at = _signed_in_rep1()
    at.session_state["demo_day"] = date(2026, 6, 29)
    at.session_state["hcp_id"] = "H012"
    at.switch_page("views/brief.py")
    at.run()
    assert not at.exception
    plan = [c.value for c in at.caption if c.value.startswith("Call plan from sales operations")]
    assert plan and "not an AI ranking" in plan[0]
