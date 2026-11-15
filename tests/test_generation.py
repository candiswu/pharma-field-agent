"""Synthetic-data pipeline tests (offline, mock clients only)."""

import copy
import json
from datetime import datetime
from pathlib import Path

import pytest
import yaml

from pfna.model_client import ModelResponse
from pfna.retrieval import load_events, load_notes, select_records
from pfna_gen.checks import check_history
from pfna_gen.mock import FIXTURE, MockGenerator, MockReviewer
from pfna_gen.pipeline import NOTE_COLS, Budget, run_pipeline
from pfna_gen.plan import generator_view, load_plan, validate_plan

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "data/scenarios/pilot_v1.yaml"
PLAN = load_plan(PLAN_PATH)
GOOD = json.loads(FIXTURE.read_text())
HIST = {h["history_id"]: h for h in PLAN["histories"]}


def run(tmp_path, gen=None, **kw):
    return run_pipeline(
        PLAN_PATH,
        gen or MockGenerator(),
        MockReviewer(),
        runs_root=tmp_path / "runs",
        export_root=tmp_path / "out",
        run_id="t",
        is_mock=True,
        budget=kw.pop("budget", Budget(10**9, None, None, None)),
        **kw,
    )


def with_text(hid, note_id, text):
    data = copy.deepcopy(GOOD[hid])
    for n in data["notes"]:
        if n["note_id"] == note_id:
            n["text"] = text
    return json.dumps(data)


def test_mock_run_exports_runtime_loadable_data(tmp_path):
    out = run(tmp_path)
    assert all(r.status == "passed" for r in out["results"])
    notes = load_notes(out["export_dir"] / "notes.csv")
    events = load_events(out["export_dir"] / "followup_events.csv")
    assert len(notes) == 13 and len(events) == 3
    header = (out["export_dir"] / "notes.csv").read_text().splitlines()[0].split(",")
    assert header == NOTE_COLS
    site_level = [n for n in notes if n.note_id == "H004-N02"][0]
    assert site_level.hcp_id is None


def test_hidden_intent_never_reaches_generator_or_runtime_csv(tmp_path):
    out = run(tmp_path)
    gen_input = (out["run_dir"] / "H004/generator_input.json").read_text()
    exported = (out["export_dir"] / "notes.csv").read_text()
    for h in PLAN["histories"]:
        focus = h["evaluation_focus"][:40]
        assert focus not in gen_input and focus not in exported
    for key in ("evaluation_focus", "hidden_terms", "purpose", "assumptions"):
        assert key not in generator_view(PLAN, HIST["H004"])


def test_runtime_retrieval_on_generated_history(tmp_path):
    out = run(tmp_path)
    s = select_records(
        hcp_id="H004",
        site_id="S04",
        decision_at=datetime(2026, 4, 20, 8),
        notes=load_notes(out["export_dir"] / "notes.csv"),
        events=load_events(out["export_dir"] / "followup_events.csv"),
    )
    assert "H004-N02" in s.record_ids  # site-level note included (A5)
    assert "H004-N05" not in s.record_ids  # June note is in the future


def test_leakage_triggers_retry_then_pass(tmp_path):
    bad = with_text(
        "H002", "H002-N02", "Routine scenario: office manager booked lunch for March 12."
    )
    gen = MockGenerator(responses=[bad])  # first call bad, then fixture
    out = run(tmp_path, gen=gen, history_ids=["H002"])
    r = out["results"][0]
    assert r.attempts == 2 and r.status == "passed"


def test_persistent_bad_json_fails_and_is_not_exported(tmp_path):
    gen = MockGenerator(responses=["not json", "still not json"])
    out = run(tmp_path, gen=gen, history_ids=["H002"])
    assert out["results"][0].status == "failed_checks"
    assert load_notes(out["export_dir"] / "notes.csv") == []


def test_patient_age_is_a_privacy_error():
    bad = json.loads(
        with_text("H003", "H003-N03", "Nurse said a 54-year-old patient had high LFTs.")
    )
    issues = check_history(PLAN, HIST["H003"], bad)
    assert any(i.check == "privacy" and i.severity == "error" for i in issues)


def test_staff_words_attributed_to_physician_is_flagged(tmp_path):
    text = (
        "In-service today. Afterwards Dr. Hartley said he wants printed starter materials on what "
        "to expect early in therapy, including monitoring visits, for new patients. Told the team "
        "I'd check which approved materials are available and bring them by next time I visit."
    )
    gen = MockGenerator(responses=[with_text("H002", "H002-N03", text)])
    out = run(tmp_path, gen=gen, history_ids=["H002"])
    r = out["results"][0]
    assert any(i.check == "speaker" for i in r.issues)
    assert r.status == "needs_human_review"


def test_budget_cap_stops_run(tmp_path):
    class Expensive(MockGenerator):
        def complete(self, system, user):
            resp = super().complete(system, user)
            return ModelResponse(
                resp.text, "mock", usage={"input_tokens": 900, "output_tokens": 200}
            )

    out = run(tmp_path, gen=Expensive(), budget=Budget(1000, None, None, None))
    statuses = [r.status for r in out["results"]]
    assert "skipped_budget" in statuses


def test_plan_validation_catches_out_of_order_notes():
    plan = yaml.safe_load(PLAN_PATH.read_text())
    notes = plan["histories"][0]["notes"]
    notes[0]["occurred_at"], notes[1]["occurred_at"] = (
        notes[1]["occurred_at"],
        notes[0]["occurred_at"],
    )
    assert any("chronological" in e for e in validate_plan(plan))


def test_mock_run_is_labeled_in_summary(tmp_path):
    out = run(tmp_path)
    assert "MOCK RUN" in (out["export_dir"] / "SUMMARY.md").read_text()


@pytest.mark.parametrize("hid", ["H002", "H003", "H004"])
def test_fixture_text_passes_checks_cleanly(hid):
    assert check_history(PLAN, HIST[hid], GOOD[hid]) == []
