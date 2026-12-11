"""Rule-based baseline (ROADMAP_V2 C5): no model, transparent, same inputs and scorer as the model."""

import csv
import importlib.util
import json
from datetime import datetime
from pathlib import Path

import pytest

from pfna.schemas import Note

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "runs/baseline"


def _mod():
    spec = importlib.util.spec_from_file_location(
        "baseline_rules", ROOT / "scripts/baseline_rules.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _note(text, speaker="coordinator"):
    return Note(note_id="X-N01", hcp_id="H900", site_id="S900", rep_id="R01",
                speaker_role=speaker, occurred_at="2026-03-01T10:00",
                available_at="2026-03-01T15:00", channel="phone", text=text)  # fmt: skip


def _batches(split):
    return sorted(BASE.glob(f"batch-*-{split}-baseline-rules-v3"))


def test_keyword_rules_route_to_spec_handlers():
    m = _mod()
    hits = m.matches("The office says prior authorization is pending. She asked for a brochure.")
    assert ("request_access_support", "access_reimbursement") in [(a, h) for a, h, _ in hits]
    assert ("provide_requested_resource", "rep") in [(a, h) for a, h, _ in hits]


def test_nothing_matched_gives_no_additional_action_with_speaker_kept():
    from pfna.retrieval import Selection

    m = _mod()
    n = _note("We talked about the weather. Nothing else came up.", speaker="nurse")
    out = m.post_result(Selection(decision_at=n.available_at, trigger=n))
    assert [a["action_type"] for a in out["proposed_actions"]] == ["no_additional_action"]
    assert out["findings"][0]["speaker_role"] == "nurse"
    assert out["safety"]["result"] == "none_detected"


def test_cases_never_come_from_eval():
    m = _mod()
    src = (ROOT / "scripts/baseline_rules.py").read_text(encoding="utf-8")
    assert "eval/answers" not in src.replace("never eval/answers", "")
    cases = m.load_cases(ROOT / m.REFERENCE["dev"])
    assert len(cases) == 41 and set(cases[0]) == {"case_id", *m.RUN_FIELDS}


@pytest.mark.parametrize("split", ["dev", "heldout"])
def test_saved_baseline_is_reproducible_verbatim_and_has_no_future_records(split):
    m = _mod()
    batch = _batches(split)[-1]
    meta = json.loads((batch / "batch.json").read_text(encoding="utf-8"))
    data = ROOT / meta["data_dir"]
    notes = m.load_notes(data / "notes.csv")
    events = m.load_events(data / "followup_events.csv")
    avail = {n.note_id: n.available_at for n in notes} | {
        e.event_id: e.available_at for e in events
    }
    for c in m.load_cases(ROOT / "runs/recommendation" / meta["reference_batch"]):
        saved = json.loads((batch / c["case_id"] / "run.json").read_text(encoding="utf-8"))
        assert saved["status"] == "complete", saved["validation_errors"]
        assert saved["model_id"] is None and saved["usage"]["reported_cost_usd"] == 0.0
        again = m.run_case(c, notes, events)
        assert again["result"] == saved["result"]  # deterministic: same rules, same output
        when = datetime.fromisoformat(c["decision_at"])
        assert all(avail[r] <= when for r in saved["input_record_ids"])


@pytest.mark.parametrize("split", ["dev", "heldout"])
def test_baseline_scores_below_model_on_same_cases(split):
    batch = _batches(split)[-1]
    ref = json.loads((batch / "batch.json").read_text(encoding="utf-8"))["reference_batch"]

    def rate(p):
        with p.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        return sum(r["pass"] == "True" for r in rows) / len(rows), {r["case_id"] for r in rows}

    b, bcases = rate(batch / "score.csv")
    mdl, mcases = rate(ROOT / "runs/recommendation" / ref / "score.csv")
    assert bcases == mcases
    assert b < mdl
