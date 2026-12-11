"""Run one recommendation-agent request end to end (SPEC §4, Workflow B).

select records → build prompt → call the model → validate → one bounded repair → save the run.

The runner never reads eval answers or scenario plans, and never turns a failure into "no action":
if the model call errors or the output stays invalid after the repair attempt, the run is saved with
status `incomplete` and its raw output(s) for review.
"""

from __future__ import annotations

import json
import resource
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

from .budget import BudgetStop
from .model_client import ModelClient
from .prompting import build_prompt
from .retrieval import select_records
from .schemas import FollowUpEvent, Note, RunRecord, RunStatus
from .validation import validate_output

REPAIR_TEMPLATE = (
    "\n\n# Your previous answer failed validation\n"
    "Previous answer:\n{previous}\n\n"
    "Problems found:\n{errors}\n\n"
    "Fix every problem and respond again with JSON only. Quote excerpts exactly as they appear in "
    "the cited record, and cite only records listed above."
)


def _complete_with_retries(
    client, system, user, *, retries, backoff_s, attempts, attempt, label=None
):
    """Call the model; retry a *failed call* (timeout, rate limit, network) with backoff.

    This is separate from the repair step: a repair answers a bad *answer*, a retry re-sends
    the same request when no answer came back. Each failed call is logged; if the last retry
    fails too, the exception propagates and the run becomes `incomplete`.
    """
    for k in range(retries + 1):
        try:
            if getattr(client, "accepts_label", False):
                return client.complete(system, user, label=label)
            return client.complete(system, user)
        except BudgetStop:
            raise  # budget/uncertain outcome: stop the run; the budgeted client does its own retries
        except Exception as e:
            if k == retries:
                raise
            attempts.append({"attempt": attempt, "retried_call": k + 1, "error": str(e)[:500]})
            time.sleep(backoff_s * (2**k))
    raise AssertionError("unreachable")


def _sum_usage(usages: list[dict]) -> dict:
    total: dict = {}
    for u in usages:
        for k, v in u.items():
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                total[k] = total.get(k, 0) + v
    return total


def run_request(
    *,
    mode: str,
    hcp_id: str,
    site_id: str,
    decision_at: datetime,
    notes: list[Note],
    events: list[FollowUpEvent],
    client: ModelClient,
    trigger_note_id: str | None = None,
    prompt_version: str = "v15",
    max_attempts: int = 2,
    call_retries: int = 0,
    retry_backoff_s: float = 2.0,
    backend: str = "unknown",
    runs_dir: Path | None = None,
    run_id: str | None = None,
) -> RunRecord:
    """Return the final RunRecord; if runs_dir is given, also save it with every attempt."""
    wall_start = time.perf_counter()
    if mode == "post_interaction" and not trigger_note_id:
        raise ValueError("post_interaction mode needs the triggering note ID")
    if mode == "pre_call" and trigger_note_id:
        raise ValueError("pre_call mode has no triggering note")

    selection = select_records(
        hcp_id=hcp_id,
        site_id=site_id,
        decision_at=decision_at,
        notes=notes,
        events=events,
        trigger_note_id=trigger_note_id,
    )
    system, user = build_prompt(mode, selection, prompt_version)
    run_id = run_id or f"{datetime.now():%Y%m%d-%H%M%S}-{mode}-{hcp_id}-{uuid.uuid4().hex[:4]}"

    attempts: list[dict] = []
    usages: list[dict] = []
    latency = 0.0
    model_id: str | None = None
    settings: dict = {}
    record: RunRecord | None = None
    prompt_for_attempt = user

    for attempt in range(1, max_attempts + 1):
        try:
            resp = _complete_with_retries(
                client,
                system,
                prompt_for_attempt,
                retries=call_retries,
                backoff_s=retry_backoff_s,
                attempts=attempts,
                attempt=attempt,
                label=f"{run_id}:attempt{attempt}",
            )
        except BudgetStop:
            raise  # never turned into an ordinary "incomplete" result; the caller stops the batch
        except Exception as e:  # model/backend failure is a result, not a crash
            attempts.append({"attempt": attempt, "error": f"model call failed: {e}"})
            record = RunRecord(
                run_id=run_id,
                mode=mode,
                hcp_id=hcp_id,
                decision_at=decision_at,
                status=RunStatus.incomplete,
                raw_output="",
                validation_errors=[f"model call failed: {e}"],
                input_record_ids=selection.record_ids,
                prompt_version=prompt_version,
                model_id=model_id,
                model_settings={**settings, "backend": backend},
            )
            break

        model_id, settings = resp.model_id, dict(resp.settings)
        usages.append(resp.usage)
        latency += resp.latency_s
        record = validate_output(
            resp.text,
            mode=mode,
            selection=selection,
            hcp_id=hcp_id,
            run_id=run_id,
            prompt_version=prompt_version,
            model_id=model_id,
            model_settings={**settings, "backend": backend},
        )
        if resp.stop_reason == "max_tokens":
            # A cut-off answer is usually invalid JSON; name the real cause so it isn't hidden.
            record.validation_errors.insert(0, "output truncated: model hit max_tokens")
            record.status, record.result = RunStatus.incomplete, None
        attempts.append(
            {
                "attempt": attempt,
                "stop_reason": resp.stop_reason,
                "raw_output": resp.text,
                "validation_errors": record.validation_errors,
                "usage": resp.usage,
                "latency_s": resp.latency_s,
            }
        )
        if record.status == RunStatus.complete:
            break
        prompt_for_attempt = user + REPAIR_TEMPLATE.format(
            previous=resp.text, errors="\n".join(f"- {e}" for e in record.validation_errors)
        )

    assert record is not None
    # ru_maxrss is bytes on macOS, kilobytes on Linux; this is the local Python process peak.
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    record.usage = {
        **_sum_usage(usages),
        "attempts": sum(1 for a in attempts if "retried_call" not in a),
        "retried_calls": sum(1 for a in attempts if "retried_call" in a),
        "wall_s": round(time.perf_counter() - wall_start, 3),  # whole run incl. validation
        "peak_rss_mb": round(rss / (1024 * 1024 if sys.platform == "darwin" else 1024), 1),
    }
    record.latency_s = round(latency, 3)

    if runs_dir is not None:
        out = Path(runs_dir) / run_id
        out.mkdir(parents=True, exist_ok=True)
        (out / "input.json").write_text(
            json.dumps(
                {
                    "mode": mode,
                    "hcp_id": hcp_id,
                    "site_id": site_id,
                    "decision_at": decision_at.isoformat(),
                    "trigger_note_id": trigger_note_id,
                    "input_record_ids": selection.record_ids,
                    "system_prompt": system,
                    "user_prompt": user,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        (out / "attempts.json").write_text(json.dumps(attempts, indent=2), encoding="utf-8")
        (out / "run.json").write_text(record.model_dump_json(indent=2), encoding="utf-8")
    return record
