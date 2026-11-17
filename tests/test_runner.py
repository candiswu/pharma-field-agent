"""End-to-end runner (SPEC §4 Workflow B) on the §9 worked example, with fake model clients."""

import json
from datetime import datetime
from pathlib import Path

import pytest

from pfna.model_client import MockClient, ModelResponse
from pfna.retrieval import load_events, load_notes
from pfna.runner import run_request
from pfna.schemas import ActionType, RunStatus, SafetyResult

ROOT = Path(__file__).resolve().parents[1]
NOTES = load_notes(ROOT / "data/pilot/notes.csv")
EVENTS = load_events(ROOT / "data/pilot/followup_events.csv")
FIX = ROOT / "src/pfna/fixtures"


class SequenceClient:
    """Returns the given outputs in order and remembers every prompt it received."""

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.prompts: list[str] = []

    def complete(self, system, user):
        self.prompts.append(user)
        out = self.outputs.pop(0)
        if isinstance(out, Exception):
            raise out
        return ModelResponse(text=out, model_id="fake", usage={"input_tokens": 10})


class FailingClient:
    def complete(self, system, user):
        raise RuntimeError("backend unavailable")


def run(client, mode="post_interaction", when="2026-05-04T16:00", trigger="N01", **kw):
    return run_request(
        mode=mode,
        hcp_id="H001",
        site_id="S01",
        decision_at=datetime.fromisoformat(when),
        notes=NOTES,
        events=EVENTS,
        client=client,
        trigger_note_id=trigger,
        backend="test",
        **kw,
    )


def test_mock_post_interaction_is_complete_and_saved(tmp_path):
    client = MockClient((FIX / "mock_post_interaction.json").read_text())
    rec = run(client, runs_dir=tmp_path, run_id="r1")
    assert rec.status == RunStatus.complete, rec.validation_errors
    assert rec.result.proposed_actions[0].action_type == ActionType.request_access_support
    assert rec.result.safety.result == SafetyResult.none_detected
    saved = tmp_path / "r1"
    assert {p.name for p in saved.iterdir()} == {"input.json", "attempts.json", "run.json"}
    assert json.loads((saved / "run.json").read_text())["model_settings"]["backend"] == "test"


def test_mock_pre_call_may15_is_complete():
    client = MockClient((FIX / "mock_pre_call.json").read_text())
    rec = run(client, mode="pre_call", when="2026-05-15T08:00", trigger=None)
    assert rec.status == RunStatus.complete, rec.validation_errors
    assert set(rec.input_record_ids) == {"N01", "N02", "U01"}  # N03 (May 18) not yet visible


def test_invalid_then_valid_is_repaired_once():
    good = (FIX / "mock_post_interaction.json").read_text()
    client = SequenceClient(["not json", good])
    rec = run(client)
    assert rec.status == RunStatus.complete
    assert rec.usage["attempts"] == 2
    assert "failed validation" in client.prompts[1]
    assert "invalid JSON" in client.prompts[1]


def test_still_invalid_after_repair_is_incomplete_not_no_action():
    rec = run(SequenceClient(["not json", "still not json"]))
    assert rec.status == RunStatus.incomplete
    assert rec.result is None  # never converted into "no action" / "none detected"
    assert rec.raw_output == "still not json"
    assert rec.usage["attempts"] == 2


def test_model_failure_is_incomplete_not_crash(tmp_path):
    rec = run(FailingClient(), runs_dir=tmp_path, run_id="r2")
    assert rec.status == RunStatus.incomplete
    assert rec.result is None
    assert "model call failed" in rec.validation_errors[0]
    assert (tmp_path / "r2" / "run.json").exists()


def test_repair_prompt_adds_no_future_records():
    client = SequenceClient(["not json", "not json"])
    run(client)  # decision May 4: N02, U01, N03 are not yet available
    for prompt in client.prompts:
        for future_id in ("N02", "N03", "U01"):
            assert f"NOTE {future_id}" not in prompt and f"EVENT {future_id}" not in prompt


def test_mode_and_trigger_must_match():
    with pytest.raises(ValueError):
        run(MockClient("{}"), trigger=None)
    with pytest.raises(ValueError):
        run(MockClient("{}"), mode="pre_call", when="2026-05-15T08:00", trigger="N01")


def test_v1_prompts_carry_the_dr_chen_fixes():
    post = (ROOT / "prompts/post_interaction_v1.md").read_text()
    pre = (ROOT / "prompts/pre_call_v1.md").read_text()
    assert "Never propose your own deadline" in post  # fix 1: no invented timing
    assert "A2 and A8" in post  # fix 2: cite access assumptions
    for p in (post, pre):  # fix 3: empty safety fields when nothing is detected
        assert "none_detected" in p and "minimum_elements_documented" in p


def test_v2_prompts_carry_the_dev_eval_decisions():
    post = (ROOT / "prompts/post_interaction_v2.md").read_text()
    pre = (ROOT / "prompts/pre_call_v2.md").read_text()
    assert "Do NOT propose actions for older open items" in post  # decision 1
    assert "appears ONLY in the `safety` result" in post  # decision 2
    assert "A rep's promise is not a submission" in post and "A rep's promise" in pre  # status fix
    assert "drug_safety`, or `rep`" not in post


def test_run_records_wall_time_and_memory():
    rec = run(MockClient((FIX / "mock_post_interaction.json").read_text()))
    assert rec.usage["wall_s"] >= 0 and rec.usage["peak_rss_mb"] > 0
