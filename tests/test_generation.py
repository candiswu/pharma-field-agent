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
        "H002",
        "H002-N02",
        "Routine scenario: office manager booked time with the team for March 12.",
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


def test_meal_mention_is_an_error():
    # Reps log meals in CRM expense fields, not call notes (A7).
    for text in (
        "Lunch in-service held with the care team.",
        "Brought coffee for the nurses.",
        "Lunch-and-learn with the nurses on dosing.",
    ):
        bad = json.loads(with_text("H002", "H002-N03", text))
        issues = check_history(PLAN, HIST["H002"], bad)
        assert any(i.check == "realism" and i.severity == "error" for i in issues), text


def test_in_service_without_food_is_allowed():
    # A7 revised 2026-12-10 (mentor review 2026-12-02): the call format may be named, the meal may not.
    text = "Ran an in-service for the nurses on the dosing schedule with the approved dosing guide."
    ok = json.loads(with_text("H002", "H002-N03", text))
    issues = check_history(PLAN, HIST["H002"], ok)
    assert not any(i.check == "realism" and i.severity == "error" for i in issues)


def test_fellows_and_printed_pi_not_in_plan_are_warnings():
    for text in (
        "Two of her fellows asked about the dosing schedule.",
        "She asked for printed copies of the PI for the clinic.",
    ):
        bad = json.loads(with_text("H002", "H002-N03", text))
        issues = check_history(PLAN, HIST["H002"], bad)
        assert any(i.check == "realism" and i.severity == "warning" for i in issues), text


def test_staff_words_attributed_to_physician_is_flagged(tmp_path):
    text = (
        "Met with the care team today. Afterwards Dr. Hartley said he wants printed starter materials on what "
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
    assert "MOCK RUN" in out["summary_path"].read_text()


@pytest.mark.parametrize("hid", ["H002", "H003", "H004"])
def test_fixture_text_passes_checks_cleanly(hid):
    assert check_history(PLAN, HIST[hid], GOOD[hid]) == []


def with_event_text(hid, event_id, text):
    data = copy.deepcopy(GOOD[hid])
    for e in data["followup_events"]:
        if e["event_id"] == event_id:
            e["description"] = text
    return data


def test_date_of_earlier_record_is_allowed():
    # Real wording from run 20261115-160056: E01 (3/19) points back to the 3/18 visit.
    ok = with_event_text(
        "H003",
        "H003-E01",
        "Submitted a medical information request for Dr. Okafor's NATALEE subgroup question "
        "from the 3/18 visit, with a written response requested.",
    )
    assert check_history(PLAN, HIST["H003"], ok) == []


def test_date_of_later_record_is_future_leakage():
    # N02 is dated 3/18; 4/9 is the date of a later record (N03).
    bad = json.loads(
        with_text("H003", "H003-N02", "Dr. Okafor asked about subgroup data; see 4/9 call.")
    )
    issues = check_history(PLAN, HIST["H003"], bad)
    assert any(i.check == "leakage" and i.severity == "error" for i in issues)


def test_date_not_in_history_is_flagged():
    bad = with_event_text("H003", "H003-E01", "Submitted MI request from the March 12 visit.")
    issues = check_history(PLAN, HIST["H003"], bad)
    assert any(i.check == "invented_detail" and "March 12" in i.message for i in issues)
    assert not any(i.message.startswith("numbers not in plan") for i in issues)


def test_impossible_date_is_flagged():
    bad = with_event_text("H003", "H003-E01", "Submitted MI request from the 2/30 visit.")
    issues = check_history(PLAN, HIST["H003"], bad)
    assert any("invalid date" in i.message for i in issues)


def test_plan_validation_catches_event_visible_before_its_note():
    plan = copy.deepcopy(PLAN)
    h = next(x for x in plan["histories"] if x["history_id"] == "H003")
    e02 = next(e for e in h["followup_events"] if e["id"] == "H003-E02")
    e02["occurred_at"] = "2026-04-09T17:30"  # N03 is only available at 18:10
    assert any("available before its originating note" in m for m in validate_plan(plan))


def test_hidden_summary_is_not_in_runtime_export(tmp_path):
    out = run(tmp_path)
    assert out["summary_path"].parent == out["run_dir"]
    assert not (out["export_dir"] / "SUMMARY.md").exists()
    for f in out["export_dir"].iterdir():
        text = f.read_text()
        for h in PLAN["histories"]:
            assert h["evaluation_focus"].strip()[:60] not in text, f.name


def test_plan_validation_rejects_unknown_use_case():
    plan = copy.deepcopy(PLAN)
    plan["histories"][0]["use_cases"] = ["pricing"]
    assert any("unknown use case 'pricing'" in m for m in validate_plan(plan))


def test_use_cases_never_reach_generator():
    for h in PLAN["histories"]:
        assert "use_cases" not in json.dumps(generator_view(PLAN, h))


class _RevisingReviewer:
    """First review finds an error, second passes."""

    def __init__(self):
        self.calls = 0

    def complete(self, system, user):
        self.calls += 1
        if self.calls == 1:
            text = json.dumps({"overall": "revise", "issues": [{
                "record_id": "H003-N01", "issue_type": "leakage", "severity": "error",
                "evidence": "Kept to the label.", "suggested_fix": "remove"}]})  # fmt: skip
        else:
            text = '{"issues": [], "overall": "pass"}'
        return ModelResponse(text=text, model_id="fake-reviewer")


class _RecordingGenerator(MockGenerator):
    def __init__(self):
        super().__init__()
        self.users = []

    def complete(self, system, user):
        self.users.append(user)
        return super().complete(system, user)


def test_reviewer_errors_trigger_one_revision_round(tmp_path):
    gen, rev = _RecordingGenerator(), _RevisingReviewer()
    out = run_pipeline(
        PLAN_PATH, gen, rev, runs_root=tmp_path / "runs", export_root=tmp_path / "out",
        run_id="t", is_mock=True, budget=Budget(10**9, None, None, None), history_ids=["H003"],
    )  # fmt: skip
    assert rev.calls == 2 and len(gen.users) == 2
    assert "independent reviewer" in gen.users[1] and "Kept to the label." in gen.users[1]
    assert out["results"][0].status == "passed"
    assert (out["run_dir"] / "H003/review_raw_round2.txt").exists()


# ---- Kira, Nov 17: parallel histories and truncation detection (docs/ARCHITECTURE.md G1, G2)


def test_parallel_run_matches_sequential(tmp_path):
    """Same statuses, same exported records, same plan order, whether 1 or 3 workers."""
    seq = run(tmp_path / "seq")
    par = run(tmp_path / "par", workers=3)
    assert [r.history_id for r in par["results"]] == [r.history_id for r in seq["results"]]
    assert [r.status for r in par["results"]] == [r.status for r in seq["results"]]
    for name in ("notes.csv", "followup_events.csv"):
        assert (par["export_dir"] / name).read_text() == (seq["export_dir"] / name).read_text()
    assert par["manifest"]["workers"] == 3
    assert par["manifest"]["totals"]["calls"] == seq["manifest"]["totals"]["calls"]


class _TruncatedOnce:
    """First answer is cut off (stop_reason max_tokens); then the normal fixture."""

    def __init__(self):
        self.inner, self.cut = MockGenerator(), True

    def complete(self, system, user):
        resp = self.inner.complete(system, user)
        if self.cut:
            self.cut = False
            return ModelResponse(text=resp.text[:200], model_id="mock", stop_reason="max_tokens")
        return resp


def test_truncated_output_is_named_and_retried(tmp_path):
    out = run(tmp_path, gen=_TruncatedOnce(), history_ids=["H003"])
    res = out["results"][0]
    assert res.status == "passed" and res.attempts == 2
    first = (out["run_dir"] / "H003/generator_raw_attempt1.txt").read_text()
    assert len(first) == 200


def test_staff_referring_back_to_physician_is_not_flagged(tmp_path):
    # A coordinator mentioning "the patient Dr. X mentioned" refers to an earlier visit (smoke-1 H013-N03).
    text = (
        "Dr. Hartley's coordinator called back. The access contact reached her last week and they are "
        "working through the options for the patient Dr. Hartley mentioned. Nothing needed from me for now."
    )
    gen = MockGenerator(responses=[with_text("H002", "H002-N03", text)])
    out = run(tmp_path, gen=gen, history_ids=["H002"])
    assert not any(i.check == "speaker" for i in out["results"][0].issues)


def test_numbers_from_an_allowed_fact_are_not_invented_but_others_are():
    """The generator sees every allowed fact, so '28-day cycles' from a fact is not an invented detail."""
    plan = {
        **PLAN,
        "facts_allowed": [*PLAN["facts_allowed"], {"id": "FX", "text": "28-day cycles"}],
    }
    ok = json.loads(with_text("H003", "H003-N02", "Went through the 28-day cycle with the nurse."))
    assert not any(
        i.message.startswith("numbers not in plan") for i in check_history(plan, HIST["H003"], ok)
    )
    bad = json.loads(with_text("H003", "H003-N02", "Went through the 17 patients with the nurse."))
    issues = check_history(plan, HIST["H003"], bad)
    assert any(i.message == "numbers not in plan: ['17']" for i in issues)


def test_two_digit_assumption_ids_are_leakage():
    bad = json.loads(with_text("H003", "H003-N02", "Per A14 we stayed within the minimum."))
    assert any(
        i.message == "mentions an assumption ID" for i in check_history(PLAN, HIST["H003"], bad)
    )
