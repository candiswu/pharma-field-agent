"""Record button (mentor, Dec 4): speech becomes text on this computer, the rep checks it.

These tests never load the speech model (it is ~150 MB and optional): the model is replaced by a
stand-in, so they run the same on a laptop with or without `requirements-voice.txt`.
"""

from __future__ import annotations

import io
import sys
import wave
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from pfna import voice

ROOT = Path(__file__).resolve().parents[1]


def _wav(seconds: float, rate: int = 16_000, channels: int = 1, width: int = 2) -> bytes:
    n = int(seconds * rate)
    tone = (np.sin(np.linspace(0, 440 * 2 * np.pi * seconds, n)) * 8000).astype("<i2")
    frames = np.repeat(tone, channels)
    if width == 1:
        frames = (frames // 256 + 128).astype(np.uint8)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(frames.tobytes())
    return buf.getvalue()


def test_the_app_recorders_wav_is_read_at_16_khz_mono():
    s = voice.wav_samples(_wav(1.0))
    assert s.dtype == np.float32 and len(s) == 16_000 and float(np.abs(s).max()) <= 1.0


def test_other_rates_and_stereo_are_mixed_down_and_resampled():
    s = voice.wav_samples(_wav(1.0, rate=48_000, channels=2))
    assert abs(len(s) - 16_000) <= 1


def test_unexpected_audio_format_is_refused_not_guessed():
    with pytest.raises(ValueError):
        voice.wav_samples(_wav(0.5, width=1))


class _FakeModel:
    def __init__(self, words: str):
        self.words, self.calls = words, []

    def transcribe(self, samples, **kwargs):
        self.calls.append(kwargs)
        return iter([SimpleNamespace(text=f" {w}") for w in self.words.split("|")]), None


def test_transcript_uses_the_product_vocabulary_and_the_doctors_name(monkeypatch):
    fake = _FakeModel("saw Dr. Kowalski today.|He asked about NATALEE.")
    monkeypatch.setattr(voice, "_model", lambda: fake)
    text = voice.transcribe(_wav(2.0), names=["Dr. Martin Kowalski", "Northgate Breast Center"])
    assert text == "Saw Dr. Kowalski today. He asked about NATALEE."  # starts with a capital
    hint = fake.calls[0]["initial_prompt"]
    assert "Kisqali" in hint and "Dr. Martin Kowalski" in hint
    assert fake.calls[0]["language"] == "en"


def test_silence_or_a_tap_gives_no_text_and_never_calls_the_model(monkeypatch):
    def boom():
        raise AssertionError("model must not run")

    monkeypatch.setattr(voice, "_model", boom)
    assert voice.transcribe(b"") == ""
    assert voice.transcribe(_wav(0.2)) == ""  # shorter than half a second


def _rep_app():
    for p in (ROOT / "app", ROOT / "app/rep_assistant"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/rep_assistant/Home.py"), default_timeout=60)
    at.secrets["rep_users"] = {
        "rep1": {
            "rep_id": "R01",
            "display_name": "Demo Rep 1",
            "password_sha256": "15dac41b23868b3bda60f6960047d2c0884aff7d0e5c2e8bf19313930c42f247",
        }
    }
    at.run()
    at.text_input[0].input("rep1")
    at.text_input[1].input("demo-r01")
    at.button[0].click()
    at.run()
    at.switch_page("views/after_call.py").run()
    assert not at.exception
    return at


def test_log_a_call_offers_the_record_button_or_says_to_type(monkeypatch):
    """With the speech engine: the recorder. Without it: a plain message, and typing still works."""
    monkeypatch.setattr(voice, "available", lambda: True)
    at = _rep_app()
    assert any(e.type == "audio_input" for e in at.get("audio_input"))
    assert at.text_area(key="note_text") is not None

    monkeypatch.setattr(voice, "available", lambda: False)
    at = _rep_app()
    assert not at.get("audio_input")
    assert any("Type your note below" in c.value for c in at.caption)
    assert at.text_area(key="note_text") is not None
