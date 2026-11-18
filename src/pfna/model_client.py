"""Model access, kept separate so models can be swapped (SPEC §11).

The API key is read from the environment/.env by the app only — never exported in the shell where
Claude Code runs (otherwise Claude Code itself may bill to the API key).
Verify model IDs and prices in the Anthropic Console before paid runs.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Protocol


@dataclass
class ModelResponse:
    text: str
    model_id: str
    usage: dict = field(default_factory=dict)
    latency_s: float = 0.0
    settings: dict = field(default_factory=dict)
    stop_reason: str | None = None  # "max_tokens" means the answer was cut off


class ModelClient(Protocol):
    def complete(self, system: str, user: str) -> ModelResponse: ...


class MockClient:
    """Returns a canned response — for tests and dashboard work without spending money."""

    def __init__(self, canned: str):
        self.canned = canned

    def complete(self, system: str, user: str) -> ModelResponse:
        return ModelResponse(text=self.canned, model_id="mock")


class AnthropicClient:
    def __init__(
        self, model_id: str | None = None, max_tokens: int = 2000, temperature: float | None = None
    ):
        try:
            from dotenv import load_dotenv

            load_dotenv()
        except ImportError:
            pass
        import anthropic  # imported lazily so tests don't need it

        self.model_id = model_id or os.environ["PFNA_MODEL"]
        self.settings: dict = {"max_tokens": max_tokens}
        if temperature is not None:  # omitted = model default; always recorded in the run log
            self.settings["temperature"] = temperature
        self._client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY

    def complete(self, system: str, user: str) -> ModelResponse:
        start = time.perf_counter()
        msg = self._client.messages.create(
            model=self.model_id,
            system=system,
            messages=[{"role": "user", "content": user}],
            **self.settings,
        )
        text = "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")
        return ModelResponse(
            text=text,
            model_id=msg.model,
            usage={
                "input_tokens": msg.usage.input_tokens,
                "output_tokens": msg.usage.output_tokens,
            },
            latency_s=time.perf_counter() - start,
            settings=self.settings,
            stop_reason=msg.stop_reason,
        )
