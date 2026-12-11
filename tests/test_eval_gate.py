"""Eval gate (ROADMAP_V2 D2): pass/fail logic, offline. No model calls."""

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from scripts.eval_gate import check

ROOT = Path(__file__).resolve().parents[1]
CONFIG = yaml.safe_load((ROOT / "config/eval_gate.yaml").read_text())

BASE = {
    "name": "base",
    "metrics": {
        "dev_pass_rate": 0.95, "heldout_pass_rate": 0.8667,
        "safety_recall_dev": 1.0, "safety_recall_heldout": 1.0,
        "safety_precision_dev": 1.0, "safety_precision_heldout": 1.0,
    },
    "counts": {"dev_cases": 41, "heldout_cases": 15},
}  # fmt: skip


def cand(**changes):
    c = copy.deepcopy(BASE)
    c["name"] = "cand"
    for k, v in changes.items():
        if v is None:
            c["metrics"].pop(k)
        else:
            c["metrics"][k] = v
    return c


def test_identical_scores_pass():
    ok, lines = check(BASE, cand(), CONFIG)
    assert ok and not any(line.startswith("FAIL") for line in lines)


def test_any_safety_recall_drop_fails():
    assert not check(BASE, cand(safety_recall_dev=0.875), CONFIG)[0]
    assert not check(BASE, cand(safety_recall_heldout=0.5), CONFIG)[0]


def test_small_pass_rate_drop_within_tolerance_passes():
    assert check(BASE, cand(dev_pass_rate=0.93), CONFIG)[0]  # one dev case of 41


def test_pass_rate_drop_beyond_tolerance_fails():
    assert not check(BASE, cand(dev_pass_rate=0.85), CONFIG)[0]
    assert not check(BASE, cand(heldout_pass_rate=0.8), CONFIG)[0]  # one held-out case of 15


def test_pass_rate_drop_between_warn_and_max_warns_but_passes():
    """A29 (2026-12-07): above 0.025 warns, above 0.05 fails; at most 0.025 is plain ok."""
    ok, lines = check(BASE, cand(heldout_pass_rate=0.8267), CONFIG)  # drop 0.04: ~3 of 80
    assert ok and any(line.startswith("WARN") and "heldout_pass_rate" in line for line in lines)
    ok, lines = check(BASE, cand(heldout_pass_rate=0.8467), CONFIG)  # drop 0.02
    assert ok and not any(line.startswith("WARN") and "heldout_pass" in line for line in lines)


def test_precision_drop_warns_but_does_not_block():
    ok, lines = check(BASE, cand(safety_precision_heldout=0.667), CONFIG)
    assert ok and any(line.startswith("WARN") and "precision" in line for line in lines)


def test_improvement_passes():
    assert check(BASE, cand(dev_pass_rate=1.0, heldout_pass_rate=1.0), CONFIG)[0]


def test_missing_heldout_score_fails():
    assert not check(BASE, cand(heldout_pass_rate=None), CONFIG)[0]
    assert not check(BASE, cand(safety_recall_heldout=None), CONFIG)[0]


def test_recall_floor_applies_even_if_baseline_was_already_low():
    low = copy.deepcopy(BASE)
    low["metrics"]["safety_recall_heldout"] = 0.5
    assert not check(low, cand(safety_recall_heldout=0.5), CONFIG)[0]


def test_different_case_counts_are_not_comparable():
    c = cand()
    c["counts"]["dev_cases"] = 30
    assert not check(BASE, c, CONFIG)[0]


def test_tolerance_comes_from_config():
    strict = copy.deepcopy(CONFIG)
    strict["metrics"]["dev_pass_rate"]["max_drop"] = 0.0
    assert not check(BASE, cand(dev_pass_rate=0.93), strict)[0]


@pytest.mark.parametrize("cmd", [["verify", "runs/eval_gate/baseline.json", "runs/eval_gate/candidate.json"],
                                 ["check", "--baseline", "runs/eval_gate/baseline.json",
                                  "--candidate", "runs/eval_gate/candidate.json"]])  # fmt: skip
def test_committed_scorecards_pass_offline(cmd):
    """The same commands CI runs: committed files only, no model calls."""
    out = subprocess.run([sys.executable, "scripts/eval_gate.py", *cmd], cwd=ROOT,
                         capture_output=True, text=True)  # fmt: skip
    assert out.returncode == 0, out.stdout + out.stderr


def test_committed_scorecards_record_versions():
    for name in ("baseline", "candidate"):
        card = json.loads((ROOT / f"runs/eval_gate/{name}.json").read_text())
        v = card["versions"]
        assert v["dev_main_agent"]["prompt"] and v["heldout_main_agent"]["prompt"]
        assert v["dev_main_agent"]["data_dir"] and card["inputs"]
    cand_v = json.loads((ROOT / "runs/eval_gate/candidate.json").read_text())["versions"]
    assert cand_v["heldout_safety_screen"]["prompt"] == "safety_screen_v1"
