"""Voice notes: turn a rep's spoken call note into text on this computer.

Mentor, Dec 4: reps record a short voice note after the visit instead of typing. The recording is
transcribed locally with Whisper (faster-whisper), so no audio leaves the laptop and nothing is
billed. The rep always sees the text and can correct it before the note is saved; the audio itself
is never stored.

Optional feature: needs `pip install -r requirements-voice.txt`. Without it the app keeps working
and the rep types the note instead.
"""

from __future__ import annotations

import io
import os
import wave
from collections.abc import Iterable
from functools import lru_cache

MODEL = os.environ.get("PFNA_WHISPER_MODEL", "base.en")  # about 150 MB, downloaded on first use

# Words a general speech model would otherwise mishear in a Kisqali call note.
VOCABULARY = (
    "Kisqali, ribociclib, NATALEE, abemaciclib, Verzenio, aromatase inhibitor, letrozole, "
    "tamoxifen, prior authorization, peer-to-peer, specialty pharmacy, copay, QT, ECG, "
    "liver enzymes, neutropenia, medical information, drug safety, nurse practitioner, "
    "patient navigator, oncology."
)


class VoiceUnavailable(RuntimeError):
    """Voice notes are not set up on this computer (the speech engine is not installed)."""


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        return False
    return True


@lru_cache(maxsize=1)
def _model(name: str = MODEL):
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:  # pragma: no cover - depends on the machine
        raise VoiceUnavailable(
            "Voice notes need the speech engine: pip install -r requirements-voice.txt"
        ) from e
    return WhisperModel(name, device="cpu", compute_type="int8")


def prompt_for(names: Iterable[str] = ()) -> str:
    """Spelling hints for the model: product vocabulary plus the people this rep may name."""
    extra = ", ".join(n for n in names if n)
    return f"{VOCABULARY} {extra}".strip()


RATE = 16_000  # what Whisper expects; the app's recorder already records at this rate


def wav_samples(audio: bytes):
    """WAV bytes -> mono float32 samples at 16 kHz (numpy), without any audio library.

    The browser recorder gives 16-bit PCM WAV. Other rates are resampled linearly (fine for speech).
    """
    import numpy as np

    with wave.open(io.BytesIO(audio)) as w:
        if w.getsampwidth() != 2:
            raise ValueError("Expected 16-bit WAV audio.")
        rate, channels = w.getframerate(), w.getnchannels()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32768
    if channels > 1:
        pcm = pcm.reshape(-1, channels).mean(axis=1)
    if rate != RATE and len(pcm):
        n = int(round(len(pcm) * RATE / rate))
        pcm = np.interp(np.linspace(0, len(pcm) - 1, n), np.arange(len(pcm)), pcm)
    return pcm.astype(np.float32)


def transcribe(audio: bytes, *, names: Iterable[str] = ()) -> str:
    """Spoken note (16-bit WAV, as the browser recorder gives it) -> plain text.

    Returns "" when nothing was said. Raises VoiceUnavailable if the engine is missing.
    """
    if not audio:
        return ""
    samples = wav_samples(audio)
    if len(samples) < RATE // 2:  # under half a second: nothing to transcribe
        return ""
    segments, _info = _model().transcribe(
        samples,
        language="en",
        initial_prompt=prompt_for(names),
        beam_size=5,
        vad_filter=True,  # skip silence, so a quiet start does not invent words
        condition_on_previous_text=False,
    )
    text = " ".join(s.text.strip() for s in segments).strip()
    return text[:1].upper() + text[1:]
