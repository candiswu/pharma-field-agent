"""score_eval: ambiguous answers are reported, not scored; safety_also_acceptable widens the safety check."""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_scorer():
    spec = importlib.util.spec_from_file_location("score_eval", ROOT / "scripts/score_eval.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _answer(cid, safety, **extra):
    return {"case_id": cid, "mode": "post_interaction", "purpose": "challenge",
            "acceptable_actions": [{"action_type": "no_additional_action", "acceptable_handled_by": []}],
            "must_include_action_types": [], "required_evidence": [], "unacceptable_inferences": ["x"],
            "safety_expectation": safety, **extra}  # fmt: skip


def _run(safety):
    return {"status": "complete", "validation_errors": [], "latency_s": 1.0, "model_id": "m",
            "usage": {"attempts": 1}, "input_record_ids": ["N01"],
            "result": {"proposed_actions": [{"action_type": "no_additional_action"}], "findings": [],
                       "safety": {"result": safety}}}  # fmt: skip


def _score(tmp_path, monkeypatch, cases):
    scorer = _load_scorer()
    (tmp_path / "eval/answers").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    with (tmp_path / "data/notes.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["note_id", "hcp_id", "site_id", "rep_id", "speaker_role", "occurred_at",
                    "available_at", "channel", "text"])  # fmt: skip
        w.writerow(
            [
                "N01",
                "H1",
                "S1",
                "R1",
                "physician",
                "2026-01-01T09:00",
                "2026-01-01T10:00",
                "in_person",
                "t",
            ]
        )
    batch = tmp_path / "batch"
    batch.mkdir()
    for ans, run in cases:
        (tmp_path / "eval/answers" / f"{ans['case_id']}.json").write_text(json.dumps(ans))
        (batch / ans["case_id"]).mkdir()
        (batch / ans["case_id"] / "run.json").write_text(json.dumps(run))
    meta = {"batch_id": "b", "backend": "api", "prompt_version": "v", "data_dir": "data", "split": "heldout",
            "cases": [{"case_id": a["case_id"]} for a, _ in cases]}  # fmt: skip
    (batch / "batch.json").write_text(json.dumps(meta))
    monkeypatch.setattr(scorer, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["score_eval.py", str(batch)])
    scorer.main()
    with (batch / "score.csv").open() as f:
        return {r["case_id"]: r for r in csv.DictReader(f)}, (batch / "SCORE.md").read_text()


def test_ambiguous_case_is_reported_not_scored(tmp_path, monkeypatch):
    rows, md = _score(tmp_path, monkeypatch, [
        (_answer("C1", "none_detected"), _run("none_detected")),
        (_answer("C2", "unclear_review_needed", review_status="ambiguous"), _run("none_detected")),
    ])  # fmt: skip
    assert set(rows) == {"C1"}  # pass rates downstream read score.csv
    assert "Passed all automatic checks: 1/1" in md
    assert "Ambiguous cases (reported, not scored)" in md and "| C2 | no |" in md
    assert "Safety: missed flags | 0" in md


def test_safety_also_acceptable(tmp_path, monkeypatch):
    rows, _ = _score(tmp_path, monkeypatch, [
        (_answer("C1", "unclear_review_needed", safety_also_acceptable=["potential_safety_information"]),
         _run("potential_safety_information")),
        (_answer("C2", "unclear_review_needed", safety_also_acceptable=["potential_safety_information"]),
         _run("none_detected")),
    ])  # fmt: skip
    assert rows["C1"]["safety"] == "True"
    assert rows["C2"]["safety"] == "False"  # a missed flag is never accepted
