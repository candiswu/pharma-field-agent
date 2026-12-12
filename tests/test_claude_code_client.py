"""Claude Code backend tests using a fake `claude` executable (no real CLI or network needed)."""

import json
import stat
import sys
from pathlib import Path

import pytest

from pfna.claude_code_client import ClaudeCodeClient, ClaudeCodeError
from pfna_gen.mock import FIXTURE
from pfna_gen.pipeline import Budget, run_pipeline

ROOT = Path(__file__).resolve().parents[1]
PLAN_PATH = ROOT / "data/scenarios/pilot_v1.yaml"

FAKE = r"""#!PYTHON
import json, os, re, sys
args = sys.argv[1:]
system = open(args[args.index("--system-prompt-file") + 1]).read()
user = sys.stdin.read()
with open(os.environ["FAKE_LOG"], "a") as f:
    f.write(json.dumps({"args": args, "cwd": os.getcwd(),
                        "has_api_key": "ANTHROPIC_API_KEY" in os.environ}) + "\n")
if os.environ.get("FAKE_FAIL"):
    print(json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True, "result": "boom"}))
    sys.exit(1)
if "independent reviewer" in system:
    result = json.dumps({"issues": [], "overall": "pass"})
else:
    hid = re.search(r'"history_id":\s*"([^"]+)"', user).group(1)
    result = "```json\n" + json.dumps(json.load(open(os.environ["FAKE_FIXTURE"]))[hid]) + "\n```"
print(json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": result,
                  "usage": {"input_tokens": 1200, "output_tokens": 400},
                  "modelUsage": {"claude-fake-model": {}}, "total_cost_usd": 0.01,
                  "stop_reason": os.environ.get("FAKE_STOP", "end_turn")}))
"""


@pytest.fixture
def fake_claude(tmp_path, monkeypatch):
    path = tmp_path / "claude"
    path.write_text(FAKE.replace("PYTHON", sys.executable))
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    log = tmp_path / "calls.jsonl"
    monkeypatch.setenv("FAKE_LOG", str(log))
    monkeypatch.setenv("FAKE_FIXTURE", str(FIXTURE))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-should-not-be-passed")
    return path, log


def run(tmp_path, client):
    return run_pipeline(
        PLAN_PATH, client, client, runs_root=tmp_path / "runs", export_root=tmp_path / "out",
        run_id="cc", backend="claude-code", budget=Budget(10**9, None, None, None),
    )  # fmt: skip


def test_pipeline_runs_through_claude_code(tmp_path, fake_claude):
    path, log = fake_claude
    out = run(tmp_path, ClaudeCodeClient(model="sonnet", claude_bin=str(path)))
    assert [r.status for r in out["results"]] == ["passed"] * 3
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    assert len(calls) == 6
    for c in calls:
        assert not c["has_api_key"]  # subscription login, never API billing
        assert Path(c["cwd"]).resolve() != ROOT  # repo CLAUDE.md/hooks not loaded
        assert "--max-turns" in c["args"] and "-p" in c["args"]
        assert c["args"][c["args"].index("--model") + 1] == "sonnet"
    m = out["manifest"]
    assert m["backend"] == "claude-code" and m["totals"]["input_tokens"] == 7200
    summary = out["summary_path"].read_text()
    assert "Claude subscription" in summary and "claude-fake-model" in summary


def test_cli_error_becomes_model_error_not_a_pass(tmp_path, fake_claude, monkeypatch):
    path, _ = fake_claude
    monkeypatch.setenv("FAKE_FAIL", "1")
    out = run(tmp_path, ClaudeCodeClient(claude_bin=str(path)))
    assert {r.status for r in out["results"]} == {"model_error"}
    assert (out["export_dir"] / "notes.csv").read_text().count("\n") == 1  # header only


def test_missing_cli_gives_clear_error(monkeypatch):
    monkeypatch.setenv("PATH", "/nonexistent")
    monkeypatch.delenv("PFNA_CLAUDE_BIN", raising=False)
    with pytest.raises(ClaudeCodeError, match="not found"):
        ClaudeCodeClient()


def test_errors_say_what_to_use_after_the_subscription_ended(fake_claude, monkeypatch):
    """No one on the team has Claude after Dec 13, 2026: a failing call must point to the API or
    the free backends and the runbook, not leave a bare `claude -p` message (Candis, Dec 12)."""
    path, _ = fake_claude
    monkeypatch.setenv("FAKE_FAIL", "1")
    with pytest.raises(ClaudeCodeError, match=r"--backend api.*docs/RUNBOOK\.md"):
        ClaudeCodeClient(claude_bin=str(path)).complete("system", "user")
    monkeypatch.setenv("PATH", "/nonexistent")
    monkeypatch.delenv("PFNA_CLAUDE_BIN", raising=False)
    with pytest.raises(ClaudeCodeError, match="ended for this project"):
        ClaudeCodeClient()


def test_stop_reason_is_passed_through(fake_claude, monkeypatch):
    """Truncation detection (runner) needs the CLI's stop_reason (Kira, Nov 17, B4)."""
    path, _ = fake_claude
    client = ClaudeCodeClient(claude_bin=str(path))
    assert client.complete("independent reviewer", "x").stop_reason == "end_turn"
    monkeypatch.setenv("FAKE_STOP", "max_tokens")
    assert client.complete("independent reviewer", "x").stop_reason == "max_tokens"


def test_answer_model_is_separated_from_the_cli_helper_model():
    """P7: `claude -p` also makes a small helper call (Haiku), so modelUsage lists two models."""
    from pfna.claude_code_client import answer_model

    # Real shape from H012-post-N04 (Nov 19): the helper wrote MORE tokens than the short answer.
    usage = {"claude-haiku-5-5": {"outputTokens": 384}, "claude-opus-5-5": {"outputTokens": 309}}
    expected = ("claude-opus-5-5", ["claude-haiku-5-5"])
    assert answer_model(usage, requested="claude-opus-5-5") == expected
    assert answer_model(usage, answer_output_tokens=309) == expected  # not pinned: match the answer
    assert answer_model(usage) == ("claude-haiku-5-5, claude-opus-5-5", [])  # undecided: as before
    assert answer_model({"claude-fake-model": {}}) == ("claude-fake-model", [])
    assert answer_model({}) == (None, [])


def test_eval_scripts_pin_the_model_by_default(monkeypatch):
    """P7: without a pinned model the CLI default can change silently between eval runs."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_recommendation as rr

    monkeypatch.delenv("PFNA_CC_MODEL", raising=False)
    monkeypatch.setenv("PFNA_CLAUDE_BIN", sys.executable)  # any executable; no call is made
    assert rr.build_client("claude-code", "pre_call").model == rr.DEFAULT_CC_MODEL
    assert (
        rr.build_client("claude-code", "pre_call", "claude-sonnet-5-5").model == "claude-sonnet-5-5"
    )
