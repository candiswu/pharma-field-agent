"""Model access, kept separate so models can be swapped (SPEC §11).

The API key is read from the environment/.env by the app only — never exported in the shell where
Claude Code runs (otherwise Claude Code itself may bill to the API key).
Verify model IDs and prices in the Anthropic Console before paid runs.
"""

from __future__ import annotations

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
    """Retired: paid API calls must go through `pfna.budgeted_client.BudgetedAnthropicClient`.

    The old client let the SDK retry failed requests on its own (uncounted), had no per-request
    budget reservation, and sent `temperature`, which Opus 5.5 rejects (docs/BUDGET.md).
    """

    def __init__(self, *args, **kwargs):
        raise RuntimeError(
            "AnthropicClient is retired: use pfna.budgeted_client.BudgetedAnthropicClient so every "
            "paid call is reserved, logged and capped (docs/BUDGET.md)"
        )
