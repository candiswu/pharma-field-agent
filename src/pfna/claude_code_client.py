"""Model access through the Claude Code CLI in headless mode (`claude -p`), billed to the user's
Claude subscription instead of API credits. Same ModelClient interface as AnthropicClient, so the
pipeline doesn't change — swap back to the API later with one flag.

Differences from the API client (recorded in every run manifest):
- no temperature control; model chosen by alias or full name via --model (or Claude Code's default)
- runs in an empty temp directory so the repo's CLAUDE.md, skills and hooks are not loaded;
  user-level Claude Code settings on the machine may still apply
- tools, MCP servers, skills/slash commands and session saving are disabled (lean call)
- ANTHROPIC_API_KEY is removed from the subprocess environment so it uses the subscription login
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

from .model_client import ModelResponse


class ClaudeCodeError(RuntimeError):
    pass


def answer_model(
    model_usage: dict, requested: str | None = None, answer_output_tokens: int | None = None
) -> tuple[str | None, list[str]]:
    """Split the CLI's per-model usage into the model that wrote the answer and helper models.

    `claude -p` also makes a small call of its own (seen: Haiku, ~3k tokens in, 200-400 out), so
    modelUsage lists two models. The answering model is the requested one if it is listed; otherwise
    the one whose output tokens equal the answer's (`usage.output_tokens`). Output size alone is not
    enough: on a very short answer the helper can write more (seen Nov 19, H012-post-N04). If neither
    rule decides, all names are returned joined, as before P7.
    """
    if not model_usage:
        return None, []
    names = list(model_usage)
    main = requested if requested in model_usage else None
    if main is None and answer_output_tokens is not None:
        hits = [
            n
            for n in names
            if isinstance(model_usage[n], dict)
            and model_usage[n].get("outputTokens") == answer_output_tokens
        ]
        main = hits[0] if len(hits) == 1 else None
    if main is None:
        return (names[0], []) if len(names) == 1 else (", ".join(names), [])
    return main, sorted(n for n in names if n != main)


# The team's Claude subscriptions ended on Dec 13, 2026 (Candis, Dec 12). Every error from this
# backend ends with what to do instead, so nobody has to debug a `claude -p` message.
SUBSCRIPTION_ENDED = (
    " | The Claude subscription backend (--backend claude-code) ended for this project on Dec 13, "
    "2026. The apps do not need it: every saved AI result is already in runs/. For new model output "
    "use --backend api where the script offers it (ANTHROPIC_API_KEY in .env, budget-controlled), or "
    "--backend mock / rules for free output. See docs/RUNBOOK.md."
)


class ClaudeCodeClient:
    def __init__(
        self, model: str | None = None, claude_bin: str | None = None, timeout_s: int = 300
    ):
        self.model = model or None
        self.claude_bin = claude_bin or os.environ.get("PFNA_CLAUDE_BIN") or shutil.which("claude")
        if not self.claude_bin:
            raise ClaudeCodeError(
                "Claude Code CLI not found. Install it (or set PFNA_CLAUDE_BIN) and run `claude` "
                "once to log in with your subscription." + SUBSCRIPTION_ENDED
            )
        self.timeout_s = timeout_s
        self.settings = {
            "backend": "claude-code-cli",
            "model_flag": self.model,
            "max_turns": 1,
            "tools": "none",
        }

    def complete(self, system: str, user: str) -> ModelResponse:
        env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
        with tempfile.TemporaryDirectory(prefix="pfna-cc-") as tmp:
            sys_file = Path(tmp) / "system_prompt.md"
            sys_file.write_text(system, encoding="utf-8")
            cmd = [
                self.claude_bin, "-p",
                "--output-format", "json",
                "--system-prompt-file", str(sys_file),
                "--max-turns", "1",
                # Pure text-in/text-out: no tools, MCP servers, skills or saved sessions. Without
                # these, every call carries ~33k tokens of tool definitions it never uses.
                "--tools", "",
                "--strict-mcp-config",
                "--disable-slash-commands",
                "--no-session-persistence",
            ]  # fmt: skip
            if self.model:
                cmd += ["--model", self.model]
            start = time.perf_counter()
            try:
                proc = subprocess.run(
                    cmd, input=user, capture_output=True, text=True, cwd=tmp, env=env,
                    timeout=self.timeout_s,
                )  # fmt: skip
            except subprocess.TimeoutExpired as e:
                raise ClaudeCodeError(f"claude -p timed out after {self.timeout_s}s") from e
            latency = time.perf_counter() - start

        try:
            envelope = json.loads(proc.stdout)
        except json.JSONDecodeError as e:
            raise ClaudeCodeError(
                f"claude -p exit {proc.returncode}; non-JSON output: "
                f"{(proc.stdout or proc.stderr)[:500]}" + SUBSCRIPTION_ENDED
            ) from e
        if envelope.get("is_error") or proc.returncode != 0:
            raise ClaudeCodeError(
                f"claude -p reported an error ({envelope.get('subtype')}): "
                f"{str(envelope.get('result'))[:500]}" + SUBSCRIPTION_ENDED
            )

        usage_raw = envelope.get("usage") or {}
        usage = {
            "input_tokens": int(usage_raw.get("input_tokens", 0))
            + int(usage_raw.get("cache_read_input_tokens", 0))
            + int(usage_raw.get("cache_creation_input_tokens", 0)),
            "output_tokens": int(usage_raw.get("output_tokens", 0)),
            # notional figure reported by the CLI; a subscription is not billed per call
            "reported_cost_usd": envelope.get("total_cost_usd"),
        }
        model_id, helpers = answer_model(
            envelope.get("modelUsage") or {}, self.model, usage["output_tokens"]
        )
        model_id = model_id or self.model or "claude-code-default"
        if helpers:  # the CLI's own small helper call (e.g. Haiku), not the answer
            usage["helper_models"] = helpers
        return ModelResponse(
            text=str(envelope.get("result", "")),
            model_id=model_id,
            usage=usage,
            latency_s=latency,
            settings=self.settings,
            stop_reason=envelope.get("stop_reason"),  # "max_tokens" = answer was cut off
        )
