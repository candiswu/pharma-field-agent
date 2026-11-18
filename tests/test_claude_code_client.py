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


def test_stop_reason_is_passed_through(fake_claude, monkeypatch):
    """Truncation detection (runner) needs the CLI's stop_reason (Kira, Nov 17, B4)."""
    path, _ = fake_claude
    client = ClaudeCodeClient(claude_bin=str(path))
    assert client.complete("independent reviewer", "x").stop_reason == "end_turn"
    monkeypatch.setenv("FAKE_STOP", "max_tokens")
    assert client.complete("independent reviewer", "x").stop_reason == "max_tokens"
