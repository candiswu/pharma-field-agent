"""Build the model input from selected records only (SPEC §4 step 3).

Never reads eval answers, scenario designs, or future records (checked by tests/test_invariants.py).
"""

from __future__ import annotations

import json
from pathlib import Path

from .brand import Brand, render
from .retrieval import Selection
from .schemas import PostInteractionResult, PreCallBrief

PROMPT_DIR = Path(__file__).resolve().parents[2] / "prompts"
SCHEMAS = {"post_interaction": PostInteractionResult, "pre_call": PreCallBrief}


def _version_num(prompt_version: str) -> int:
    v = prompt_version.lstrip("v")
    return int(v) if v.isdigit() else 0


def _tagged(kind: str, rid: str, attrs: str, text: str) -> str:
    # A closing tag inside the text must not end the record early (prompt injection, P4).
    safe = text.replace("</record", "</ record")
    return f'<record type="{kind}" id="{rid}" {attrs}>\n{safe}\n</record>'


def _record_block_tagged(sel: Selection) -> str:
    """v10 and later (P4, Kira, Nov 19): each record wrapped in <record> markers so the model can
    tell data from instructions. Same header fields as before; the note text is unchanged."""
    lines = []

    def link(n):
        return "site-level" if n.hcp_id is None else f"hcp {n.hcp_id}"

    if sel.trigger:
        t = sel.trigger
        lines.append(_tagged("current_note", t.note_id, f'date="{t.available_at:%Y-%m-%d}" '
                             f'speaker="{t.speaker_role}" link="{link(t)}"', t.text))  # fmt: skip
    for n in sel.prior_notes:
        lines.append(_tagged("prior_note", n.note_id, f'date="{n.available_at:%Y-%m-%d}" '
                             f'speaker="{n.speaker_role}" link="{link(n)}"', n.text))  # fmt: skip
    for e in sel.events:
        lines.append(_tagged("follow_up_event", e.event_id, f'date="{e.available_at:%Y-%m-%d}" '
                             f'source="{e.information_source}"', e.description))  # fmt: skip
    return "\n\n".join(lines) if lines else "(no records available)"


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


LEGACY_HANDLED_BY = ("rep", "medical_information", "msl", "access_reimbursement", "patient_support")
# Speaker roles added in v13 (SPEC v1.18, mentor review 2026-12-02); earlier prompts keep the old list.
NEW_SPEAKER_ROLES_V13 = ("pharmacist", "advanced_practice_provider")


def _schema_text(mode: str, prompt_version: str) -> str:
    """The JSON schema as sent to the model.

    v8 and later (Kira, Nov 17): compact, without pydantic's `title` fields (they only repeat the
    field names), about 44% shorter. Earlier versions keep the original indented form so their saved
    runs stay reproducible.
    """
    schema = SCHEMAS[mode].model_json_schema()
    if _version_num(prompt_version) <= 10 and "HandledBy" in schema.get("$defs", {}):
        # Prompts v0-v10 were sent with the handler list before SPEC v1.8 (patient_support, no
        # clinical_educator); keep it so their saved runs stay reproducible.
        schema["$defs"]["HandledBy"]["enum"] = list(LEGACY_HANDLED_BY)
    if _version_num(prompt_version) <= 12 and "SpeakerRole" in schema.get("$defs", {}):
        roles = schema["$defs"]["SpeakerRole"]["enum"]
        schema["$defs"]["SpeakerRole"]["enum"] = [
            r for r in roles if r not in NEW_SPEAKER_ROLES_V13
        ]
    if _version_num(prompt_version) >= 8:
        return json.dumps(_strip_titles(schema), separators=(",", ":"))
    return json.dumps(schema, indent=1)


def build_prompt(
    mode: str, sel: Selection, prompt_version: str = "v2", brand: Brand | None = None
) -> tuple[str, str]:
    """Return (system, user) strings. Prompt text lives in prompts/<mode>_<version>.md.

    v12 and later carry `{{brand.*}}` placeholders filled from the brand pack (D5); earlier
    versions have none, so they are sent exactly as saved."""
    system = render((PROMPT_DIR / f"{mode}_{prompt_version}.md").read_text(encoding="utf-8"), brand)
    schema = _schema_text(mode, prompt_version)
    tagged = _version_num(prompt_version) >= 10
    records = _record_block_tagged(sel) if tagged else _record_block(sel)
    user = (
        f"Decision time: {sel.decision_at:%Y-%m-%d %H:%M}\n\n"
        f"# Records available at decision time\n\n{records}\n\n"
        f"# Respond with JSON only, matching this schema\n{schema}"
    )
    return system, user
