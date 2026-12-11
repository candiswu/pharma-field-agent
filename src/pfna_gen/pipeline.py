"""Synthetic-data pipeline: plan -> generate -> automatic checks (bounded retry) -> independent
review -> save everything -> export runtime CSVs + human review log + mentor summary.

This is a fixed workflow, not an autonomous agent: Python decides every step; the model writes
prose (generator) and critiques it (reviewer).
"""

from __future__ import annotations

import csv
import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from pfna.budget import BudgetStop
from pfna.model_client import ModelClient

from .checks import Issue, check_history
from .plan import build_records, file_sha256, generator_view, load_plan

ROOT = Path(__file__).resolve().parents[2]
GEN_PROMPT = (
    ROOT / "prompts/generation/generate_history_v8.md"
)  # mentor review 2026-12-02 (SPEC v1.17)
REVIEW_PROMPT = ROOT / "prompts/generation/review_history_v5.md"

NOTE_COLS = ["note_id", "hcp_id", "site_id", "rep_id", "speaker_role", "occurred_at",
             "available_at", "channel", "text"]  # fmt: skip
EVENT_COLS = ["event_id", "hcp_id", "site_id", "originating_record_id", "description",
              "status_level", "occurred_at", "available_at", "information_source"]  # fmt: skip


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Budget:
    max_tokens: int
    max_cost_usd: float | None
    price_in_per_mtok: float | None
    price_out_per_mtok: float | None
    input_tokens: int = 0
    output_tokens: int = 0
    calls: int = 0

    @classmethod
    def from_env(cls) -> Budget:
        def f(name):
            v = os.environ.get(name)
            return float(v) if v else None

        return cls(
            max_tokens=int(os.environ.get("PFNA_MAX_RUN_TOKENS", "150000")),
            max_cost_usd=f("PFNA_MAX_RUN_COST_USD"),
            price_in_per_mtok=f("PFNA_PRICE_INPUT_PER_MTOK"),
            price_out_per_mtok=f("PFNA_PRICE_OUTPUT_PER_MTOK"),
        )

    @property
    def cost_usd(self) -> float | None:
        if self.price_in_per_mtok is None or self.price_out_per_mtok is None:
            return None
        return (
            self.input_tokens * self.price_in_per_mtok
            + self.output_tokens * self.price_out_per_mtok
        ) / 1e6

    def add(self, usage: dict) -> None:
        self.calls += 1
        self.input_tokens += usage.get("input_tokens", 0)
        self.output_tokens += usage.get("output_tokens", 0)

    def check(self) -> None:
        if self.input_tokens + self.output_tokens > self.max_tokens:
            raise BudgetExceeded(f"token cap {self.max_tokens} reached")
        if self.max_cost_usd is not None and (self.cost_usd or 0) > self.max_cost_usd:
            raise BudgetExceeded(f"cost cap ${self.max_cost_usd} reached")


@dataclass
class HistoryResult:
    history_id: str
    # passed | needs_human_review | failed_checks | skipped_budget | model_error | stopped_budget
    # | not_started. "stopped_budget" = a paid call was refused or its outcome was uncertain.
    status: str = "pending"
    attempts: int = 0
    issues: list[Issue] = field(default_factory=list)
    review: dict = field(default_factory=dict)
    parsed: dict | None = None


def _parse_json(raw: str):
    m = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    return json.loads(m.group(1) if m else raw)


_BUDGET_LOCK = threading.Lock()  # histories may run in parallel (workers > 1)


def _call(client: ModelClient, system: str, user: str, budget: Budget, log: list, label: str):
    with _BUDGET_LOCK:
        budget.check()
    if getattr(client, "accepts_label", False):  # budgeted API client: label goes to the ledger
        resp = client.complete(system, user, label=label)
    else:
        resp = client.complete(system, user)
    with _BUDGET_LOCK:
        budget.add(resp.usage)
    log.append(
        {"call": label, "model_id": resp.model_id, "settings": resp.settings, "usage": resp.usage,
         "latency_s": round(resp.latency_s, 2), "at": datetime.now().isoformat(timespec="seconds")}
    )  # fmt: skip
    return resp


def run_pipeline(
    plan_path: Path,
    gen_client: ModelClient,
    review_client: ModelClient,
    *,
    runs_root: Path = ROOT / "runs/generation",
    export_root: Path = ROOT / "data/pilot/generated",
    history_ids: list[str] | None = None,
    max_attempts: int = 2,
    review_rounds: int = 2,
    budget: Budget | None = None,
    run_id: str | None = None,
    is_mock: bool = False,
    backend: str = "api",
    workers: int = 1,
    resume: bool = False,
) -> dict:
    """Run the pipeline. With `resume=True` and an existing `run_id`, histories that already
    finished (their `result.json` checkpoint says so) are loaded instead of regenerated."""
    plan = load_plan(plan_path)
    if getattr(gen_client, "accepts_label", False) or getattr(
        review_client, "accepts_label", False
    ):
        workers = 1  # paid API calls are always sequential (docs/BUDGET.md)
    budget = budget or Budget.from_env()
    run_id = run_id or datetime.now().strftime("%Y%m%d-%H%M%S") + ("-mock" if is_mock else "")
    run_dir = runs_root / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    gen_system = GEN_PROMPT.read_text(encoding="utf-8")
    review_system = REVIEW_PROMPT.read_text(encoding="utf-8")
    calls: list[dict] = []
    if resume and (run_dir / "manifest.json").exists():
        calls = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8")).get("calls", [])

    histories = [h for h in plan["histories"] if not history_ids or h["history_id"] in history_ids]
    if history_ids and len(histories) != len(history_ids):
        raise ValueError(f"unknown history id in {history_ids}")

    def process(h: dict) -> HistoryResult:
        """One history: generate -> checks -> retry -> review -> revise. Writes only its own folder."""
        res = HistoryResult(h["history_id"])
        hdir = run_dir / h["history_id"]
        hdir.mkdir(exist_ok=True)
        view = generator_view(plan, h)
        base_user = json.dumps(view, indent=1, ensure_ascii=False)
        (hdir / "generator_input.json").write_text(base_user, encoding="utf-8")
        user = base_user
        try:
            for review_round in range(1, review_rounds + 1):
                res.parsed = None
                # ---- generate with bounded retry ----
                for _ in range(max_attempts):
                    res.attempts += 1
                    attempt = res.attempts
                    resp = _call(
                        gen_client,
                        gen_system,
                        user,
                        budget,
                        calls,
                        f"{h['history_id']}:gen{attempt}",
                    )
                    (hdir / f"generator_raw_attempt{attempt}.txt").write_text(
                        resp.text, encoding="utf-8"
                    )
                    if getattr(resp, "stop_reason", None) == "max_tokens":
                        # A cut-off answer can't be complete JSON; say why instead of "invalid JSON".
                        parsed = None
                        res.issues = [Issue(h["history_id"], "structure", "error",
                                            "output truncated: the model hit max_tokens (history may "
                                            "be too long for one call)")]  # fmt: skip
                    else:
                        try:
                            parsed = _parse_json(resp.text)
                            res.issues = check_history(plan, h, parsed)
                        except json.JSONDecodeError as e:
                            parsed = None
                            res.issues = [
                                Issue(h["history_id"], "structure", "error", f"invalid JSON: {e}")
                            ]
                    errors = [i for i in res.issues if i.severity == "error"]
                    if not errors:
                        res.parsed = parsed
                        break
                    user = (
                        base_user
                        + "\n\nYour previous output failed these automatic checks. Fix them and return "
                        "the complete JSON again:\n"
                        + "\n".join(f"- {i.record_id}: {i.message}" for i in errors)
                    )
                (hdir / "checks.json").write_text(
                    json.dumps([i.as_dict() for i in res.issues], indent=1), encoding="utf-8"
                )
                if res.parsed is None:
                    res.status = "failed_checks"
                    break

                # ---- independent review (a separate call that never sees the generator prompt) ----
                review_user = json.dumps(
                    {"plan": view, "generated": res.parsed}, indent=1, ensure_ascii=False
                )
                rresp = _call(
                    review_client,
                    review_system,
                    review_user,
                    budget,
                    calls,
                    f"{h['history_id']}:review{review_round}",
                )
                (hdir / f"review_raw_round{review_round}.txt").write_text(
                    rresp.text, encoding="utf-8"
                )
                try:
                    res.review = _parse_json(rresp.text)
                except json.JSONDecodeError:
                    res.review = {
                        "overall": "review_failed",
                        "issues": [],
                    }  # never treated as a pass
                (hdir / "review.json").write_text(
                    json.dumps(res.review, indent=1), encoding="utf-8"
                )

                has_warning = any(i.severity == "warning" for i in res.issues)
                res.status = (
                    "passed"
                    if res.review.get("overall") == "pass" and not has_warning
                    else "needs_human_review"
                )
                review_errors = [
                    i for i in res.review.get("issues", []) if i.get("severity") == "error"
                ]
                if not review_errors or review_round == review_rounds:
                    break
                # One revision round: send the reviewer's errors back to the generator. The reviewer
                # only ever saw the generator's own view, so its feedback cannot leak hidden intent.
                user = (
                    base_user
                    + "\n\nAn independent reviewer found these problems in your previous output. "
                    "Fix them and return the complete JSON again:\n"
                    + "\n".join(
                        f"- {i.get('record_id')}: {i.get('issue_type')}: {i.get('evidence')}"
                        + (f" (suggested: {i['suggested_fix']})" if i.get("suggested_fix") else "")
                        for i in review_errors
                    )
                )
        except BudgetStop as e:
            # Refused or uncertain paid call: stop this history and the run; nothing is retried.
            res.status = "stopped_budget"
            res.issues.append(Issue(h["history_id"], "budget", "error", f"{type(e).__name__}: {e}"))
            (hdir / "error.txt").write_text(repr(e), encoding="utf-8")
        except BudgetExceeded as e:
            res.status = "skipped_budget"
            res.issues.append(Issue(h["history_id"], "budget", "error", str(e)))
        except Exception as e:  # model/CLI failure → incomplete, never a silent pass
            if res.parsed is not None:  # notes generated and checked; only the review call failed
                res.status = "needs_human_review"
                res.review = {"overall": "review_failed", "issues": []}
            else:
                res.status = "model_error"
            res.issues.append(Issue(h["history_id"], "model_error", "error", str(e)[:500]))
            (hdir / "error.txt").write_text(repr(e), encoding="utf-8")
        return res

    # Histories are independent (own folder, own prompts), so they can run in parallel threads; the
    # model calls are waits, not Python work. Results keep plan order. With workers > 1 the budget
    # cap is checked before each call, so in-flight calls can overshoot it by up to `workers` calls.
    if workers > 1:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(process, histories))
    else:
        results = []
        stopped = False
        for h in histories:
            done = _load_checkpoint(run_dir / h["history_id"]) if resume else None
            if done is not None:
                results.append(done)  # finished in an earlier invocation: not regenerated
                continue
            if stopped:
                results.append(HistoryResult(h["history_id"], status="not_started"))
                continue
            res = process(h)
            _save_checkpoint(run_dir / h["history_id"], res)
            results.append(res)
            stopped = res.status == "stopped_budget"

    manifest = {
        "run_id": run_id,
        "is_mock": is_mock,
        "backend": "mock" if is_mock else backend,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "scenario_file": str(Path(plan_path).relative_to(ROOT))
        if Path(plan_path).is_relative_to(ROOT)
        else str(plan_path),
        "scenario_sha256": file_sha256(plan_path),
        "scenario_status": plan.get("status"),
        "prompts": {
            "generator": {"file": GEN_PROMPT.name, "sha256": file_sha256(GEN_PROMPT)},
            "reviewer": {"file": REVIEW_PROMPT.name, "sha256": file_sha256(REVIEW_PROMPT)},
        },
        "max_attempts": max_attempts,
        "review_rounds": review_rounds,
        "workers": workers,
        "calls": calls,
        "totals": {
            "calls": budget.calls,
            "input_tokens": budget.input_tokens,
            "output_tokens": budget.output_tokens,
            "estimated_cost_usd": budget.cost_usd,
        },  # fmt: skip
        "histories": {r.history_id: {"status": r.status, "attempts": r.attempts} for r in results},
    }
    (run_dir / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    export_dir = _export(plan, results, export_root / run_id)
    # The summary shows each history's hidden evaluation focus, so it lives with the raw run
    # records, never next to the CSVs the runtime loads.
    summary_path = run_dir / "SUMMARY.md"
    summary_path.write_text(_summary(plan, results, manifest), encoding="utf-8")
    return {"run_id": run_id, "run_dir": run_dir, "export_dir": export_dir, "manifest": manifest,
            "summary_path": summary_path, "results": results}  # fmt: skip


DONE_STATUSES = {"passed", "needs_human_review", "failed_checks"}


def _save_checkpoint(hdir: Path, res: HistoryResult) -> None:
    hdir.mkdir(parents=True, exist_ok=True)
    (hdir / "result.json").write_text(json.dumps({
        "history_id": res.history_id, "status": res.status, "attempts": res.attempts,
        "issues": [i.as_dict() for i in res.issues], "review": res.review, "parsed": res.parsed,
    }, indent=1, ensure_ascii=False), encoding="utf-8")  # fmt: skip


def _load_checkpoint(hdir: Path) -> HistoryResult | None:
    """A finished history from an earlier invocation, or None if it must (re)run."""
    path = hdir / "result.json"
    if not path.exists():
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    if d.get("status") not in DONE_STATUSES:
        return None
    return HistoryResult(
        d["history_id"], status=d["status"], attempts=d.get("attempts", 0),
        issues=[Issue(**i) for i in d.get("issues", [])], review=d.get("review") or {},
        parsed=d.get("parsed"),
    )  # fmt: skip


def _export(plan: dict, results: list[HistoryResult], out: Path) -> Path:
    """Write runtime-shaped CSVs (no hidden fields) plus a review log for humans."""
    out.mkdir(parents=True, exist_ok=True)
    by_id = {h["history_id"]: h for h in plan["histories"]}
    notes, events, hcps, review_rows = [], [], [], []
    for r in results:
        if r.parsed is None:
            continue
        h = by_id[r.history_id]
        texts = {n["note_id"]: n["text"] for n in r.parsed["notes"]}
        descs = {e["event_id"]: e["description"] for e in r.parsed.get("followup_events", [])}
        ns, es = build_records(h, texts, descs)
        notes += ns
        events += es
        hcps.append({**h["hcp"], **h["site"]})
        auto = {}
        for i in r.issues:
            auto.setdefault(i.record_id, []).append(f"[{i.severity}] {i.check}: {i.message}")
        rev = {}
        for i in r.review.get("issues", []):
            rev.setdefault(i.get("record_id", r.history_id), []).append(
                f"[{i.get('severity')}] {i.get('issue_type')}: {i.get('evidence', '')}"
            )
        for rec_id in [n.note_id for n in ns] + [e.event_id for e in es]:
            review_rows.append({
                "record_id": rec_id, "history_id": r.history_id, "pipeline_status": r.status,
                "auto_checks": " | ".join(auto.get(rec_id, [])),
                "reviewer_model": " | ".join(rev.get(rec_id, [])),
                "human_decision": "", "human_notes": "", "reviewed_by": "", "reviewed_at": "",
            })  # fmt: skip

    def write(name, rows, cols):
        with (out / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)

    write("notes.csv", [{c: _fmt(getattr(n, c)) for c in NOTE_COLS} for n in notes], NOTE_COLS)
    write(
        "followup_events.csv",
        [{c: _fmt(getattr(e, c)) for c in EVENT_COLS} for e in events],
        EVENT_COLS,
    )
    write("hcps.csv", hcps, ["hcp_id", "hcp_name", "specialty", "site_id", "site_name"])
    write("review_log.csv", review_rows, list(review_rows[0]) if review_rows else ["record_id"])
    return out


def _fmt(v):
    if v is None:
        return ""
    if isinstance(v, datetime):
        return v.isoformat(timespec="minutes")
    return str(v)


def _summary(plan: dict, results: list[HistoryResult], manifest: dict) -> str:
    by_id = {h["history_id"]: h for h in plan["histories"]}
    t = manifest["totals"]
    if manifest.get("backend") == "claude-code":
        cost = "Claude subscription via Claude Code (no per-call API billing)"
    elif manifest.get("backend") == "api":
        cost = "tracked in the budget ledger; see COST_REPORT.md (`scripts/budget.py report`)"
    elif t["estimated_cost_usd"] is not None:
        cost = f"${t['estimated_cost_usd']:.4f}"
    else:
        cost = "not estimated (set prices in .env)"
    models = sorted({c["model_id"] for c in manifest["calls"]})
    lines = [
        f"# Synthetic pilot `{manifest['run_id']}` — {plan['scenario_set']}",
        "",
        "> **Provisional, fictional data for mentor review.** Not validated; clinical facts limited to "
        "`facts_allowed` (sources unverified); domain rules use labeled prototype assumptions (A1–A10, docs/ASSUMPTIONS.md).",
    ]
    if manifest["is_mock"]:
        lines += ["", "> ⚠️ **MOCK RUN** — text came from a hand-written fixture, not a model call."]
    lines += [
        "",
        f"- Backend: {manifest.get('backend')} · Models: {', '.join(models) or '—'} · Calls: {t['calls']} · Tokens in/out: "
        f"{t['input_tokens']}/{t['output_tokens']} · Est. cost: {cost}",
        f"- Scenario file: `{manifest['scenario_file']}` (sha {manifest['scenario_sha256']}) · "
        f"Prompts: generator {manifest['prompts']['generator']['sha256']}, "
        f"reviewer {manifest['prompts']['reviewer']['sha256']}",
        "",
        "| History | Purpose | Status | Attempts | Auto-check issues | Reviewer verdict |",
        "|---|---|---|---|---|---|",
    ]
    for r in results:
        h = by_id[r.history_id]
        lines.append(
            f"| {r.history_id} {h['hcp']['hcp_name']} | {h['purpose']} | {r.status} | {r.attempts} | "
            f"{len(r.issues)} | {r.review.get('overall', '—')} |"
        )
    for r in results:
        h = by_id[r.history_id]
        lines += ["", f"## {r.history_id} · {h['hcp']['hcp_name']}, {h['site']['site_name']}", ""]
        lines += [
            f"**What this history tests (hidden from the model):** {h['evaluation_focus'].strip()}"
        ]
        if h["assumptions"]:
            lines += [f"**Relies on assumptions:** {', '.join(h['assumptions'])}"]
        if r.parsed is None:
            lines += ["", f"_No usable output ({r.status})._"]
            continue
        texts = {n["note_id"]: n["text"] for n in r.parsed["notes"]}
        lines += ["", "| ID | Date | Speaker | Channel | Note |", "|---|---|---|---|---|"]
        for n in h["notes"]:
            who = n["speaker_role"] + (" (site-level)" if n["link"] == "site" else "")
            body = texts[n["id"]].replace("\n", " ").replace("|", "/")
            lines.append(
                f"| {n['id']} | {str(n['occurred_at'])[:10]} | {who} | {n['channel']} | {body} |"
            )
        evs = {e["event_id"]: e["description"] for e in r.parsed.get("followup_events", [])}
        for e in h.get("followup_events", []):
            lines.append(
                f"| {e['id']} | {str(e['occurred_at'])[:10]} | rep-recorded event | — | {evs[e['id']]} |"
            )
        flagged = [i for i in r.issues] + [
            Issue(
                i.get("record_id", ""),
                i.get("issue_type", ""),
                i.get("severity", ""),
                i.get("evidence", ""),
            )
            for i in r.review.get("issues", [])
        ]
        if flagged:
            lines += ["", "**Flags for human review:**"]
            lines += [f"- `{i.record_id}` {i.severity} · {i.check}: {i.message}" for i in flagged]
    lines += [
        "",
        "## Questions for the mentor",
        "1. Do these read like real retrospective rep notes (length, voice, what gets written down)?",
        "2. Would a rep realistically record events like the access introduction and safety forwarding (A1, A4)?",
        "3. Is the speaker attribution (nurse / coordinator / navigator vs. physician) realistic?",
        "4. Which situations are missing from these three histories?",
    ]
    return "\n".join(lines) + "\n"
