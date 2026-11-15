"""Offline stand-ins for the model, so the whole pipeline can be run and tested without spending money.
Mock text is hand-written and clearly labeled as such in every run manifest and summary."""

from __future__ import annotations

import json
import re
from pathlib import Path

from pfna.model_client import ModelResponse

FIXTURE = Path(__file__).parent / "fixtures" / "mock_pilot_v1.json"


class MockGenerator:
    def __init__(self, fixture: Path = FIXTURE, responses: list[str] | None = None):
        self.data = json.loads(fixture.read_text(encoding="utf-8"))
        self.responses = list(responses or [])  # optional scripted responses (for tests)

    def complete(self, system: str, user: str) -> ModelResponse:
        if self.responses:
            return ModelResponse(text=self.responses.pop(0), model_id="mock-generator")
        hid = re.search(r'"history_id":\s*"([^"]+)"', user).group(1)
        return ModelResponse(text=json.dumps(self.data[hid]), model_id="mock-generator")


class MockReviewer:
    def complete(self, system: str, user: str) -> ModelResponse:
        return ModelResponse(text='{"issues": [], "overall": "pass"}', model_id="mock-reviewer")
