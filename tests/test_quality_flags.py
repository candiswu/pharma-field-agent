"""Heuristic quality flags (scripts/quality_flags.py) on hand-made runs (Kira, Nov 17)."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import quality_flags  # noqa: E402

SAFETY_FLAG = {"result": "potential_safety_information", "evidence": [],
               "proposed_pathway": "forward to drug safety (pharmacovigilance) review within 1 business day"}  # fmt: skip


def write_run(batch, run_id, mode, ids, result):
    (batch / run_id).mkdir(parents=True)
    run = {"run_id": run_id, "mode": mode, "input_record_ids": ids, "result": result}
    (batch / run_id / "run.json").write_text(json.dumps(run))


def test_each_flag_fires_and_clean_runs_pass(tmp_path):
    (tmp_path / "batch.json").write_text(json.dumps({"data_dir": "data/pilot/approved_v1"}))
    write_run(tmp_path, "pers", "pre_call", ["H007-N02"], {
        "discussion_objectives": ["Check whether she is now open to revisiting her approach."],
        "clarification_questions": [], "safety": {"result": "none_detected"}})  # fmt: skip
    write_run(tmp_path, "a5", "post_interaction", ["H001-N01"], {
        "findings": [], "safety": {"result": "none_detected"},
        "proposed_actions": [{"action_type": "plan_follow_up", "assumptions": ["A5"]}]})  # fmt: skip
    write_run(tmp_path, "fwd", "pre_call", ["H003-N03", "H003-E02"], {
        "discussion_objectives": [], "clarification_questions": [], "safety": SAFETY_FLAG})  # fmt: skip
    write_run(tmp_path, "spk", "post_interaction", ["H007-N01"], {
        "findings": [{"summary": "The rep left a card.", "speaker_role": "office_staff"}],
        "proposed_actions": [], "safety": {"result": "none_detected"}})  # fmt: skip
    write_run(tmp_path, "ok", "post_interaction", ["H004-N02"], {
        "findings": [{"summary": "The rep left a card.", "speaker_role": "rep"}],
        "safety": {"result": "none_detected"},
        "proposed_actions": [{"action_type": "plan_follow_up", "assumptions": ["A5"]}]})  # fmt: skip
    flags = quality_flags.flag_batch(tmp_path)
    assert flags == {
        "persuasion": ["pers"],
        "a5_without_site_level": ["a5"],
        "pathway_after_forwarding": ["fwd"],
        "rep_action_other_speaker": ["spk"],
    }
