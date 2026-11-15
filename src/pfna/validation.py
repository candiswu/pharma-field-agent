"""Validate model output (SPEC §4 step 5–6).

Checks structure, allowed values, cited record IDs, verbatim excerpts, and date restrictions.
These checks cannot establish medical or semantic correctness. Any failure → status `incomplete`;
the raw output is always preserved and nothing is converted into "no action".
"""

from __future__ import annotations

import json
import re
import uuid

from pydantic import BaseModel, ValidationError

from .retrieval import Selection
from .schemas import Evidence, PostInteractionResult, PreCallBrief, RunRecord, RunStatus

MODES = {"post_interaction": PostInteractionResult, "pre_call": PreCallBrief}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def _all_evidence(result) -> list[Evidence]:
    found: list[Evidence] = []

    def walk(obj):
        if isinstance(obj, Evidence):
            found.append(obj)
        elif isinstance(obj, list):
            for x in obj:
                walk(x)
        elif isinstance(obj, BaseModel):
            for name in type(obj).model_fields:
                walk(getattr(obj, name))

    walk(result)
    return found


def _strip_fences(raw: str) -> str:
    m = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    return m.group(1) if m else raw


def validate_output(
    raw_output: str, *, mode: str, selection: Selection, hcp_id: str | None, **metadata
) -> RunRecord:
    errors: list[str] = []
    result = None
    try:
        data = json.loads(_strip_fences(raw_output))
        result = MODES[mode].model_validate(data)
    except json.JSONDecodeError as e:
        errors.append(f"invalid JSON: {e}")
    except ValidationError as e:
        errors.extend(f"schema: {err['loc']}: {err['msg']}" for err in e.errors())

    if result is not None:
        allowed = {k: _norm(v) for k, v in selection.texts().items()}
        for ev in _all_evidence(result):
            if ev.record_id not in allowed:
                errors.append(
                    f"evidence cites {ev.record_id}, which was not available at decision time"
                )
            elif _norm(ev.excerpt) not in allowed[ev.record_id]:
                errors.append(f"excerpt not found verbatim in {ev.record_id}: {ev.excerpt!r}")

    return RunRecord(
        run_id=metadata.pop("run_id", uuid.uuid4().hex[:12]),
        mode=mode,
        hcp_id=hcp_id,
        decision_at=selection.decision_at,
        status=RunStatus.incomplete if errors else RunStatus.complete,
        result=None if errors else result,
        raw_output=raw_output,
        validation_errors=errors,
        input_record_ids=selection.record_ids,
        **metadata,
    )
