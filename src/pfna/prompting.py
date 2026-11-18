"""Build the model input from selected records only (SPEC §4 step 3).

Never reads eval answers, scenario designs, or future records (checked by tests/test_invariants.py).
"""

from __future__ import annotations

import json
from pathlib import Path

from .retrieval import Selection
from .schemas import PostInteractionResult, PreCallBrief

PROMPT_DIR = Path(__file__).resolve().parents[2] / "prompts"
SCHEMAS = {"post_interaction": PostInteractionResult, "pre_call": PreCallBrief}


def _record_block(sel: Selection) -> str:
    lines = []
    if sel.trigger:
        t = sel.trigger
        lines.append(
            f"## CURRENT NOTE {t.note_id} | {t.available_at:%Y-%m-%d} | speaker: {t.speaker_role} "
            f"| {'site-level' if t.hcp_id is None else 'hcp ' + t.hcp_id}\n{t.text}"
        )
    for n in sel.prior_notes:
        lines.append(
            f"## PRIOR NOTE {n.note_id} | {n.available_at:%Y-%m-%d} | speaker: {n.speaker_role} "
            f"| {'site-level' if n.hcp_id is None else 'hcp ' + n.hcp_id}\n{n.text}"
        )
    for e in sel.events:
        lines.append(
            f"## FOLLOW-UP EVENT {e.event_id} | {e.available_at:%Y-%m-%d} | source: "
            f"{e.information_source}\n{e.description}"
        )
    return "\n\n".join(lines) if lines else "(no records available)"


def _strip_titles(obj):
    if isinstance(obj, dict):
        return {k: _strip_titles(v) for k, v in obj.items() if k != "title"}
    if isinstance(obj, list):
        return [_strip_titles(v) for v in obj]
    return obj


def _schema_text(mode: str, prompt_version: str) -> str:
    """The JSON schema as sent to the model.

    v8 and later (Kira, Nov 17): compact, without pydantic's `title` fields (they only repeat the
    field names), about 44% shorter. Earlier versions keep the original indented form so their saved
    runs stay reproducible.
    """
    schema = SCHEMAS[mode].model_json_schema()
    version = int(prompt_version.lstrip("v")) if prompt_version.lstrip("v").isdigit() else 0
    if version >= 8:
        return json.dumps(_strip_titles(schema), separators=(",", ":"))
    return json.dumps(schema, indent=1)


def build_prompt(mode: str, sel: Selection, prompt_version: str = "v2") -> tuple[str, str]:
    """Return (system, user) strings. Prompt text lives in prompts/<mode>_<version>.md."""
    system = (PROMPT_DIR / f"{mode}_{prompt_version}.md").read_text(encoding="utf-8")
    schema = _schema_text(mode, prompt_version)
    user = (
        f"Decision time: {sel.decision_at:%Y-%m-%d %H:%M}\n\n"
        f"# Records available at decision time\n\n{_record_block(sel)}\n\n"
        f"# Respond with JSON only, matching this schema\n{schema}"
    )
    return system, user
