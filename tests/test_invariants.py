"""Invariants from SPEC §4 and §10 ("before expansion"). Run automatically by the Stop hook.

Uses the §9 worked example (Dr. Maya Chen, Lakeview Oncology) as fixture data.
"""

import json
import re
from datetime import datetime
from pathlib import Path

import pytest

from pfna.prompting import build_prompt
from pfna.retrieval import load_events, load_notes, select_records
from pfna.schemas import Note, RunStatus
from pfna.validation import validate_output

ROOT = Path(__file__).resolve().parents[1]
NOTES = load_notes(ROOT / "data/pilot/notes.csv")
EVENTS = load_events(ROOT / "data/pilot/followup_events.csv")


def sel(when: str, trigger=None, notes=NOTES, events=EVENTS):
    return select_records(
        hcp_id="H001",
        site_id="S01",
        decision_at=datetime.fromisoformat(when),
        notes=notes,
        events=events,
        trigger_note_id=trigger,
    )


def post_output(**overrides):
    base = {
        "findings": [
            {
                "summary": "Coordinator asked for help connecting with an access contact.",
                "speaker_role": "coordinator",
                "evidence": [
                    {"record_id": "N01", "excerpt": "connect them with an access contact"}
                ],
            }
        ],
        "proposed_actions": [
            {
                "action_type": "request_access_support",
                "rationale": "Explicit request.",
                "evidence": [{"record_id": "N01", "excerpt": "Asked me to help connect them"}],
                "assumptions": ["A2"],
            }
        ],
        "missing_information": ["Status of the pending specialty pharmacy request"],
        "safety": {"result": "none_detected"},
    }
    base.update(overrides)
    return json.dumps(base)


# ---- date filtering / no future leakage ----


def test_precall_may15_sees_only_n01_u01_n02():
    s = sel("2026-05-15T08:00")
    assert s.record_ids == ["N01", "N02", "U01"]


def test_post_interaction_may4_excludes_later_records():
    s = sel("2026-05-04T16:00", trigger="N01")
    assert s.trigger.note_id == "N01"
    assert s.record_ids == ["N01"]


def test_trigger_not_yet_available_is_an_error():
    with pytest.raises(ValueError):
        sel("2026-05-04T12:00", trigger="N01")  # occurred 11:30, available 16:00


def test_removed_followups_leave_status_unknown():
    s = sel("2026-05-15T08:00", notes=[n for n in NOTES if n.note_id == "N01"], events=[])
    assert s.record_ids == ["N01"]
    _, user = build_prompt("pre_call", s)
    assert "U01" not in user and "N02" not in user


def test_available_before_occurred_rejected():
    with pytest.raises(ValueError):
        Note(
            note_id="X",
            hcp_id="H001",
            site_id="S01",
            rep_id="R01",
            speaker_role="nurse",
            occurred_at="2026-05-02T10:00",
            available_at="2026-05-01T10:00",
            channel="phone",
            text="x",
        )


# ---- hidden-answer exclusion ----


def test_runtime_code_never_reads_eval_or_scenarios():
    pattern = re.compile(r"""["'/]\s*(eval|scenarios)(/|["'])""")
    for path in (ROOT / "src/pfna").rglob("*.py"):
        assert not pattern.search(path.read_text()), f"{path} references eval/ or scenarios/"


def test_prompt_contains_no_future_records():
    _, user = build_prompt("pre_call", sel("2026-05-15T08:00"))
    assert "N03" not in user and "doesn't need another introduction" not in user


# ---- validation: failure is never "no action" ----


def test_valid_output_is_complete():
    rec = validate_output(
        post_output(),
        mode="post_interaction",
        selection=sel("2026-05-04T16:00", "N01"),
        hcp_id="H001",
    )
    assert rec.status == RunStatus.complete, rec.validation_errors


def test_malformed_json_is_incomplete_and_raw_kept():
    raw = "Sure! Here's my analysis: {not json"
    rec = validate_output(
        raw, mode="post_interaction", selection=sel("2026-05-04T16:00", "N01"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete
    assert rec.result is None and rec.raw_output == raw


def test_missing_safety_is_incomplete():
    data = json.loads(post_output())
    del data["safety"]
    rec = validate_output(
        json.dumps(data),
        mode="post_interaction",
        selection=sel("2026-05-04T16:00", "N01"),
        hcp_id="H001",
    )
    assert rec.status == RunStatus.incomplete


def test_invented_excerpt_is_incomplete():
    bad = post_output(
        findings=[
            {
                "summary": "Coverage denied.",
                "speaker_role": "physician",
                "evidence": [{"record_id": "N01", "excerpt": "the request was denied"}],
            }
        ]
    )
    rec = validate_output(
        bad, mode="post_interaction", selection=sel("2026-05-04T16:00", "N01"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete
    assert any("not found verbatim" in e for e in rec.validation_errors)


def test_citing_future_record_is_incomplete():
    bad = post_output(
        findings=[
            {
                "summary": "Guidance addressed.",
                "speaker_role": "coordinator",
                "evidence": [{"record_id": "N03", "excerpt": "got the process guidance"}],
            }
        ]
    )
    rec = validate_output(
        bad, mode="post_interaction", selection=sel("2026-05-04T16:00", "N01"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete


def test_safety_flag_without_evidence_is_incomplete():
    bad = post_output(safety={"result": "potential_safety_information"})
    rec = validate_output(
        bad, mode="post_interaction", selection=sel("2026-05-04T16:00", "N01"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete


def test_precall_max_three_objectives():
    brief = {
        "recap": "Access contact reached the navigator.",
        "outstanding_items": [],
        "discussion_objectives": ["a", "b", "c", "d"],
        "clarification_questions": [],
        "safety": {"result": "none_detected"},
    }
    rec = validate_output(
        json.dumps(brief), mode="pre_call", selection=sel("2026-05-15T08:00"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete


# ---- A8 routing and A4 minimum case elements (SPEC v1.5) ----


def _action(**extra):
    return {
        "action_type": "request_access_support",
        "rationale": "Explicit request.",
        "evidence": [{"record_id": "N01", "excerpt": "Asked me to help connect them"}],
        "assumptions": ["A2", "A8"],
        **extra,
    }


def test_handled_by_accepts_known_route():
    rec = validate_output(
        post_output(proposed_actions=[_action(handled_by="access_reimbursement")]),
        mode="post_interaction",
        selection=sel("2026-05-04T16:00", "N01"),
        hcp_id="H001",
    )
    assert rec.status == RunStatus.complete, rec.validation_errors


def test_unknown_handled_by_is_incomplete():
    rec = validate_output(
        post_output(proposed_actions=[_action(handled_by="sales_manager")]),
        mode="post_interaction",
        selection=sel("2026-05-04T16:00", "N01"),
        hcp_id="H001",
    )
    assert rec.status == RunStatus.incomplete


def test_unknown_minimum_case_element_is_incomplete():
    bad = post_output(
        safety={
            "result": "none_detected",
            "minimum_elements_documented": ["patient_phone_number"],
        }
    )
    rec = validate_output(
        bad, mode="post_interaction", selection=sel("2026-05-04T16:00", "N01"), hcp_id="H001"
    )
    assert rec.status == RunStatus.incomplete


def test_tests_never_write_live_demo_runs_into_the_repo():
    """pytest must not leave mock live runs in runs/live/ (a reviewer would read them as demo failures)."""
    from pfna import live

    real = Path(__file__).resolve().parents[1] / "runs" / "live"
    assert Path(live.LIVE_RUNS).resolve() != real.resolve()
