"""Live note processing (Proposed SPEC v1.15): what happens when a rep submits a note.

A controlled workflow: code decides every step, the model only reads text. For one new note:

1. **Second safety check** (keyword rules + a small model) on the note alone.
2. **Rep's next steps + safety result** (the recommendation agent, post-interaction mode), using only
   records available by the note's time (no future leakage). One repair attempt if validation fails.
3. **Proposed tags** for the Field data reviewer (speaker, theme, topic, access status), every quote
   checked word for word. One repair attempt.
4. **Route:** the rep sees step 2 at once; any safety flag from step 1 or 2 goes to drug safety at
   once (no review wait); step 3 waits for the reviewer. A failed step is ``incomplete``, never
   "no action" or "no safety concern".

Backends: ``api`` (default; budget-controlled, phase ``live_demo`` in config/budget.yaml),
``claude-code`` (subscription), ``mock`` (tests). Set with ``PFNA_LIVE_BACKEND``.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from datetime import datetime
from pathlib import Path

from . import crm
from .budget import BudgetStop, Pricing, usage_cost
from .insights import build_insights_prompt, load_prompt, validate_extraction
from .retrieval import load_events, load_notes
from .runner import run_request
from .safety_screen import screen_note
from .schemas import Note, RunStatus, SafetyResult

ROOT = Path(__file__).resolve().parents[2]
LIVE_RUNS = Path(
    os.environ.get("PFNA_LIVE_RUNS_DIR") or ROOT / "runs/live"
)  # tests: a throwaway dir
PHASE = "live_demo"
_LEVEL = {
    SafetyResult.none_detected.value: 0,
    SafetyResult.unclear_review_needed.value: 1,
    SafetyResult.potential_safety_information.value: 2,
}


def backend() -> str:
    return os.environ.get("PFNA_LIVE_BACKEND", "api")


def make_clients(kind: str, run_id: str) -> dict:
    """One client per step. On the API every call is reserved and logged in the budget ledger."""
    if kind == "api":
        from .budget import BudgetGuard
        from .budgeted_client import BudgetedAnthropicClient

        guard = BudgetGuard(run_id, PHASE)
        return {
            "recommendation": BudgetedAnthropicClient(guard, "recommendation"),
            "screen": BudgetedAnthropicClient(guard, "safety_screen"),
            "tags": BudgetedAnthropicClient(guard, "insight_tags"),
        }
    if kind == "claude-code":
        from .claude_code_client import ClaudeCodeClient

        return {
            "recommendation": ClaudeCodeClient(model="claude-opus-5-5"),
            "screen": ClaudeCodeClient(model="claude-haiku-5-5"),
            "tags": ClaudeCodeClient(model="claude-sonnet-5-5"),
        }
    if kind == "mock":  # tests only: a model that answers "{}", so every step must fail safely
        from .model_client import MockClient

        return {k: MockClient("{}") for k in ("recommendation", "screen", "tags")}
    raise ValueError(f"unknown live backend {kind!r}")


def _cost(usage: dict, model_id: str | None, pricing: Pricing) -> float:
    if not usage or not model_id or model_id not in pricing.models:
        return 0.0
    return usage_cost(pricing.price(model_id), usage)


class _Metered:
    """Wraps a client to add up cost (list-price equivalent) and time for this note."""

    def __init__(self, inner, pricing: Pricing):
        self.inner, self.pricing = inner, pricing
        self.cost, self.latency, self.models = 0.0, 0.0, set()
        self.accepts_label = getattr(inner, "accepts_label", False)

    def complete(self, system, user, **kw):
        resp = self.inner.complete(system, user, **kw)
        self.cost += _cost(resp.usage, resp.model_id, self.pricing)
        self.latency += resp.latency_s or 0.0
        self.models.add(resp.model_id)
        return resp


def _tags(note: Note, client, attempts: int = 2) -> tuple[dict | None, str, list[str]]:
    system = load_prompt()
    system, user = build_insights_prompt(note, system)
    errors: list[str] = []
    prompt = user
    for _ in range(attempts):
        try:
            resp = client.complete(system, prompt)
        except BudgetStop:
            raise
        except Exception as e:  # noqa: BLE001 - a failed call is a result: incomplete
            errors.append(f"tag call failed: {e}")
            continue
        rec = validate_extraction(resp.text, note)
        if rec.status == "complete":
            return rec.extraction.model_dump(mode="json"), "complete", rec.warnings
        errors = rec.errors
        prompt = (
            user + "\n\n# Your previous answer failed validation\n" + "\n".join(errors) +
            "\nFix every problem. Quote evidence exactly as it appears in the note. JSON only."
        )  # fmt: skip
    return None, "incomplete", errors


def process_note(
    note_id: str, kind: str | None = None, *, clients: dict | None = None,
    crm_dir: Path | None = None, runs_dir: Path | None = None,
) -> dict:  # fmt: skip
    """Run all steps for one saved live note, store the result in the CRM and return it."""
    kind = kind or backend()
    runs_dir = runs_dir or LIVE_RUNS  # looked up at call time, so tests can redirect it
    row = crm.get_note(note_id, crm_dir)
    if row is None:
        raise KeyError(note_id)
    data = crm.rep_dir(crm_dir)
    notes = load_notes(data / "notes.csv")
    events = load_events(data / "followup_events.csv")
    note = next(n for n in notes if n.note_id == note_id)
    run_id = f"{datetime.now():%Y%m%d-%H%M%S}-live-{note_id}-{uuid.uuid4().hex[:4]}"
    c: dict[str, _Metered] = {}
    errors: list[str] = []
    start = time.perf_counter()

    out: dict = {"backend": kind}
    try:
        # Inside the try: a client that cannot start (e.g. no `claude` binary, no API key) must
        # still save an incomplete result, so the note reaches drug safety (A26), never vanishes.
        pricing = Pricing.load()
        raw = clients or make_clients(kind, run_id)
        c = {k: _Metered(v, pricing) for k, v in raw.items()}
        # 1. independent second safety check
        screen = screen_note(note, c["screen"])
        out["screen_json"] = screen.model_dump_json()
        # 2. the rep's next steps + the main safety result
        rec = run_request(
            mode="post_interaction", hcp_id=note.hcp_id, site_id=note.site_id,
            decision_at=note.available_at, notes=notes, events=events, client=c["recommendation"],
            trigger_note_id=note_id, backend=kind, runs_dir=runs_dir, run_id=run_id,
        )  # fmt: skip
        out["recommendation_json"] = rec.model_dump_json()
        errors += rec.validation_errors
        # 3. proposed tags for the reviewer
        tags, tag_status, tag_msgs = _tags(note, c["tags"])
        out["tags_json"] = json.dumps(tags) if tags else None
        out["tags_status"] = tag_status
        if tag_status != "complete":
            errors += tag_msgs
        # Highest safety level wins; any failed safety layer → no level (queued as incomplete).
        main = rec.result.safety.result.value if rec.status == RunStatus.complete else None
        second = (
            screen.result.value if screen.status == RunStatus.complete and screen.result else None
        )
        # A26: if either check failed, there is no level: the note is queued as incomplete.
        out["safety_result"] = max(main, second, key=_LEVEL.get) if main and second else None
        out["status"] = (
            "complete"
            if rec.status == RunStatus.complete and out["safety_result"]
            else "incomplete"
        )
    except BudgetStop as e:
        errors.append(f"stopped by the budget guard: {e}")
        out["status"] = "incomplete"
    except Exception as e:  # noqa: BLE001 - failure is a result, never "no action"
        errors.append(f"processing failed: {e}")
        out["status"] = "incomplete"

    out["errors"] = "\n".join(errors) or None
    out["models"] = ", ".join(sorted(m for x in c.values() for m in x.models if m))
    out["cost_usd"] = round(sum(x.cost for x in c.values()), 5)
    out["latency_s"] = round(time.perf_counter() - start, 1)
    crm.save_ai_result(note_id, out, crm_dir)
    return crm.ai_result(note_id, crm_dir)
