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


def _live_note(safety="potential_safety_information", screen: str | None = None, tags=None) -> str:
    """A live note with a complete AI run. `screen` = the second safety check's result (default:
    agrees with the main check)."""
    nid = crm.add_note(rep_id="R01", hcp_id="H002", speaker_role="nurse", channel="in_person",
                       text=TEXT, occurred_at=datetime(2026, 6, 16, 14, 0))  # fmt: skip
    crm.save_ai_result(
        nid,
        {
            "status": "complete",
            "recommendation_json": json.dumps({"result": {"safety": {"result": safety}}}),
            "screen_json": json.dumps({"result": screen or safety}),
            "tags_json": json.dumps({**(tags or TAGS), "note_id": nid}),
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
    crm.confirm_note(nid, rep_problem="wrong doctor")  # sends it to a person
    item = crm.review_queue()[0]
    assert "rep_id" not in item
    assert not any("R01" == v for v in item.values())


def test_safety_flag_reaches_drug_safety_before_any_review(db):
    nid = _live_note()
    assert [f["note_id"] for f in crm.live_safety_flags()] == [nid]
    import cc_data

    items = cc_data.live_safety_items(datetime(2026, 6, 17, 9, 0))
    assert items[0]["key"] == nid and items[0]["state"] == "due"
    rid = crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 16, 16, 0))
    items = cc_data.live_safety_items(datetime(2026, 6, 17, 9, 0))
    # A44: the rep's report arrives for intake; it stays open until drug safety decides.
    assert items[0]["state"] == "due" and items[0]["forwarded_at"] == datetime(2026, 6, 16, 16, 0)
    assert rid == "SR-0001" and crm.safety_reports()[0]["note_id"] == nid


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


# ---------- mentor, Dec 4: the rep validates the record; a person checks only real uncertainty (A36) ----------


def test_unconfirmed_record_waits_for_the_rep_but_safety_does_not(db):
    nid = _live_note()
    assert crm.get_note(nid)["review_status"] == "awaiting_rep"
    assert crm.review_queue() == []  # nothing for the reviewer before the rep confirms
    assert nid not in (crm.validated_dir() / "notes.csv").read_text()
    assert [f["note_id"] for f in crm.live_safety_flags()] == [nid]  # drug safety sees it now
    assert crm.review_summary()["awaiting_rep"] == 1


def test_safety_flag_alone_is_auto_accepted_but_stays_with_drug_safety(db):
    """Both safety checks agree on a flag: no uncertainty, so no person reviews the tags; drug
    safety still has the flag."""
    nid = _live_note()
    assert crm.confirm_note(nid) == []
    assert crm.review_queue() == []
    assert crm.get_note(nid)["review_status"] == "approved"
    assert [f["note_id"] for f in crm.live_safety_flags()] == [nid]


def test_rep_confirmation_counts_even_when_the_checks_disagree(db):
    """Candis, Dec 11: no review page. The rep's confirmation validates the record; the reason is
    kept for quality numbers, and drug safety has the flag either way."""
    nid = _live_note(safety="none_detected", screen="potential_safety_information")
    reasons = crm.confirm_note(nid)
    assert reasons == ["the two safety checks disagree"]
    assert crm.get_note(nid)["review_status"] == "approved"
    assert crm.review_queue() == []
    assert nid in (crm.validated_dir() / "notes.csv").read_text()


def test_rep_problem_holds_the_record_out_of_reports(db):
    nid = _live_note(safety="none_detected")
    crm.confirm_note(nid, rep_problem="Wrong person quoted")
    assert crm.get_note(nid)["review_status"] == "pending"
    assert nid not in (crm.validated_dir() / "notes.csv").read_text()


def test_access_status_change_alone_needs_no_person(db):
    upd = {"status": "resolved_per_office", "evidence": "two patients are stuck on prior auth"}
    nid = _live_note(safety="none_detected", tags={**TAGS, "access_status_update": upd})
    assert crm.confirm_note(nid) == []


def test_fully_certain_record_is_accepted_without_a_person(db):
    nid = _live_note(safety="none_detected")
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
    unknown = {**TAGS, "themes": [{**TAGS["themes"][0], "speaker_role": "unknown"}]}
    res_unknown = {**res, "tags_json": json.dumps(unknown)}
    assert crm.review_reasons({**note, "speaker_role": "unknown"}, res_unknown) == [
        "the AI's speaker differs from the rep's record"
    ]
    assert crm.review_reasons(note, {**res, "safety_result": None}) == [
        "a safety check could not finish",
        "the AI's speaker differs from the rep's record",
    ]


def test_confirming_twice_changes_nothing(db):
    nid = _live_note(safety="none_detected", screen="potential_safety_information")
    first = crm.confirm_note(nid)
    assert first
    assert crm.confirm_note(nid, rep_problem="late change") == first


def _mark(key: str, state: str | None) -> None:
    crm.set_mark(rep_id="R01", item_key=key, state=state, reason="test", origin_record_id="N-test",
                 hcp_id="H002", at=datetime(2026, 6, 16, 15, 0))  # fmt: skip


def _live_event_ids(d: Path) -> list[str]:
    with crm.connect(d) as con:
        return [r[0] for r in con.execute("SELECT event_id FROM events WHERE origin = 'live'")]


def test_live_event_ids_stay_unique_after_a_mark_is_cleared(db):
    """Clearing a mark deletes its event; numbering by count would then reuse a live ID."""
    _mark("item-aaaaaa", "Done")
    _mark("item-bbbbbb", "Done")
    _mark("item-aaaaaa", None)  # deletes the first event
    nid = _live_note()
    crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 16, 16, 0))
    _mark("item-cccccc", "Done")
    ids = _live_event_ids(db)
    assert len(ids) == 3 and len(set(ids)) == 3
    numbers = sorted(int(i.split("-")[1][1:]) for i in ids)
    assert numbers == [2, 3, 4]


def test_removing_one_theme_does_not_mark_the_others_corrected():
    """Themes are matched by evidence, not by position."""
    t1 = TAGS["themes"][0]
    t2 = {**t1, "theme_type": "education_need", "topic": "dosing_schedule",
          "label": "Asked about the schedule", "evidence": "asked how the 21/7 schedule works"}  # fmt: skip
    t3 = {**t1, "theme_type": "safety_theme", "topic": "side_effect_question",
          "label": "Side-effect question", "speaker_role": "physician", "evidence": "one mentioned a rash"}  # fmt: skip
    before = {"themes": [t1, t2, t3], "access_status_update": None}
    after = {"themes": [t2, t3], "access_status_update": None}
    assert crm._changed_fields(before, after) == ["theme added or removed"]
    corrected = {
        "themes": [t1, {**t2, "speaker_role": "physician"}, t3],
        "access_status_update": None,
    }
    assert crm._changed_fields(before, corrected) == ["speaker_role"]


def test_each_reset_starts_a_new_version_so_apps_never_show_stale_data(db):
    """The apps cache the CRM by its version number. When a reset restarted the count at 0, the
    same writes brought back the same number and the app showed data from before the reset
    (seen in the Dec 7 class demo). Each reset must start from a number never used before."""
    _live_note()
    before = crm.version()
    crm.reset()
    _live_note()
    assert crm.version() != before


def test_tests_never_use_the_real_demo_crm():
    """Sandbox rule (tests/conftest.py): a test run never reads or resets demo_crm/, the copy the
    apps are demoed from, including paths the Command Center computes when it is imported."""
    import cc_data

    real = crm.ROOT / "demo_crm"
    assert crm.CRM_DIR != real
    assert real not in cc_data.DATA.parents


def test_live_note_reaches_drug_safety_even_when_the_ai_client_cannot_start(monkeypatch):
    """Reviewer finding (Dec 11): a client that fails to start (no `claude` binary, no API key) used
    to save no result, so the note never reached the safety queue. Now it is saved as incomplete."""
    from pfna import live

    def broken(kind, run_id):
        raise RuntimeError("claude binary not found")

    monkeypatch.setattr(live, "make_clients", broken)
    nid = crm.add_note(rep_id="R01", hcp_id="H002", speaker_role="nurse", channel="in_person",
                       text="Nurse said a patient on therapy felt faint last week.",
                       occurred_at=datetime(2026, 6, 20, 10, 0))  # fmt: skip
    res = live.process_note(nid, "claude-code")
    assert res["status"] == "incomplete" and res["safety_result"] is None
    assert "claude binary not found" in res["errors"]
    assert nid in [f["note_id"] for f in crm.live_safety_flags()]


def test_only_notes_needing_a_safety_look_reach_drug_safety(db):
    """Drug safety gets flagged, unclear and failed notes; a note both checks cleared never goes there."""
    clean = _live_note(safety="none_detected")
    flagged = _live_note(safety="potential_safety_information")
    unclear = _live_note(safety="unclear_review_needed")
    queued = [f["note_id"] for f in crm.live_safety_flags()]
    assert clean not in queued
    assert flagged in queued and unclear in queued


def test_confirm_uses_the_apps_clock_not_the_computer_date(db):
    """Candis, Dec 11: the submitted time shows the demo day, like everything else in the demo."""
    nid = crm.add_note(rep_id="R01", hcp_id="H002", speaker_role="physician", channel="in_person",
                       text="Routine visit, nothing to follow up.",
                       occurred_at=datetime(2026, 4, 13, 10, 0))  # fmt: skip
    crm.confirm_note(nid, at=datetime(2026, 4, 13, 10, 5))
    assert crm.get_note(nid)["rep_confirmed_at"] == "2026-04-13T10:05:00"


def test_drug_safety_intake_log_latest_decision_wins_and_respects_the_date(db):
    """Candis, Dec 11: drug safety's three actions, saved with who and when, never back in time."""
    crm.record_triage(item_key="H006-N03", decision="asked_rep", at=datetime(2026, 4, 13, 10, 0),
                      by="safety_demo")  # fmt: skip
    crm.record_triage(item_key="H006-N03", decision="taken_in", at=datetime(2026, 4, 13, 11, 0),
                      by="safety_demo")  # fmt: skip
    assert crm.triage_log(datetime(2026, 4, 13, 12, 0))["H006-N03"]["decision"] == "taken_in"
    assert crm.triage_log(datetime(2026, 4, 13, 10, 30))["H006-N03"]["decision"] == "asked_rep"
    with pytest.raises(ValueError):
        crm.record_triage(item_key="x", decision="ignore", at=datetime(2026, 4, 13), by="x")


def test_reset_loads_the_synthetic_intake_seed(db):
    if not crm.TRIAGE_SEED.exists():
        pytest.skip("no intake seed built")
    log = crm.triage_log()
    seeded = [r for r in log.values() if r["origin"] == "seed"]
    assert seeded and all(r["decision"] == "taken_in" for r in seeded)


# ---------------------------------------------------------------- pull brings new data (Candis, Dec 12)
# demo_crm/ is gitignored, so a pull never updated it: on Dec 12 a copy built from approved_v4
# crashed three Field Insights Hub pages after main moved to approved_v5. ensure() now rebuilds a
# copy whose golden data no longer matches, silently (nothing shown to reps or leadership).


@pytest.fixture
def golden(tmp_path):
    """A private copy of the golden CSVs, so a test can change the data without touching the repo."""
    src = tmp_path / "golden"
    src.mkdir()
    for name in ("hcps.csv", "notes.csv", "followup_events.csv"):
        (src / name).write_bytes((crm.SOURCE_DIR / name).read_bytes())
    return src


def _edit_one_doctor_name(src):
    import csv

    path = src / "hcps.csv"
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows[0]["hcp_name"] += " Jr."
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def test_ensure_keeps_a_copy_built_from_the_current_data(tmp_path, golden, capsys):
    d = tmp_path / "crm"
    crm.reset(source_dir=golden, crm_dir=d)
    crm.mark_onboarded("R01", d)  # stands in for anything done live in the apps
    before = crm.version(d)
    crm.ensure(d, source_dir=golden)
    assert crm.onboarded("R01", d) and crm.version(d) == before
    assert capsys.readouterr().err == ""


def test_ensure_rebuilds_silently_when_a_pull_changes_the_data(tmp_path, golden, capsys):
    d = tmp_path / "crm"
    crm.reset(source_dir=golden, crm_dir=d)
    crm.mark_onboarded("R01", d)
    _edit_one_doctor_name(golden)
    crm.ensure(d, source_dir=golden)
    assert not crm.onboarded("R01", d)  # rebuilt: same as a reset
    assert crm.meta(d)["source_fingerprint"] == crm.source_fingerprint(golden)
    names = (crm.rep_dir(d) / "hcps.csv").read_text(encoding="utf-8")
    assert " Jr." in names  # the apps read the new data
    out = capsys.readouterr()
    assert out.out == "" and "Demo CRM rebuilt" in out.err  # server terminal only


def test_ensure_rebuilds_a_copy_made_before_the_check_once(tmp_path, golden):
    """Copies built before Dec 12 carry no fingerprint: rebuilt once, then left alone."""
    d = tmp_path / "crm"
    crm.reset(source_dir=golden, crm_dir=d)
    with crm.connect(d) as con:
        con.execute("DELETE FROM meta WHERE key = 'source_fingerprint'")
    crm.mark_onboarded("R01", d)
    crm.ensure(d, source_dir=golden)
    assert not crm.onboarded("R01", d)
    crm.mark_onboarded("R01", d)
    crm.ensure(d, source_dir=golden)
    assert crm.onboarded("R01", d)


def test_fingerprint_follows_content_not_file_dates(golden):
    """A fresh checkout rewrites every file date; only a real data change may trigger a rebuild."""
    import os

    before = crm.source_fingerprint(golden)
    for p in golden.iterdir():
        os.utime(p, ns=(1, 1))
    assert crm.source_fingerprint(golden) == before
    _edit_one_doctor_name(golden)
    assert crm.source_fingerprint(golden) != before


def test_ensure_builds_a_missing_copy(tmp_path, golden):
    d = tmp_path / "crm"
    crm.ensure(d, source_dir=golden)
    assert crm.exists(d) and crm.meta(d)["source_fingerprint"] == crm.source_fingerprint(golden)
