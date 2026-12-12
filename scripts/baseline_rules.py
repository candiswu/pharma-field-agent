"""Rule-based baseline for the recommendation agent (ROADMAP_V2 C5): no model, only keywords.

Why: a pass rate alone says how often the assistant is right, not how much the model adds. This
script answers the same evaluation cases with transparent keyword rules, saves the outputs in the
exact format of a recommendation batch, and is scored by the same scorer:

  python scripts/baseline_rules.py --split dev
  python scripts/baseline_rules.py --split heldout
  python scripts/score_eval.py runs/baseline/<batch_id>

What it reads (never eval/answers or data/scenarios):
- the case list and each case's run fields (mode, HCP, site, decision time, trigger note) from the
  `input.json` files of the reference model batch it is compared with (`--cases-from`), and
- the approved notes and follow-up events, filtered by `pfna.retrieval.select_records`
  (available_at <= decision_at, same HCP and its site-level records; no future leakage).

Rules (`baseline-rules-v3`; v1–v3 differ only in the safety rules). The action rules were written from SPEC §5–§7
vocabularies and never tuned on held-out. The safety rules are **post hoc on held-out since v2**: rules-v2 added lay
terms after a held-out miss was known (A24), and rules-v3 removed four false alarms a code review found. Post hoc
rules can only flatter the keyword baseline, so on held-out the gap between model and baseline is, if anything,
understated:
- Findings: each sentence of the current note that matches an action keyword, attributed to the
  note's own speaker, with the sentence as verbatim evidence (first sentence if nothing matches).
- Actions: keyword families -> one action each, routed to the SPEC/A8 handler (table KEYWORDS).
  Nothing matched -> `no_additional_action`.
- Safety: the trust layer's keyword rules (`pfna.safety_screen.rule_screen`, rules-v3 since baseline-rules-v3). Post-call:
  the current note. Pre-call: the highest flag over every visible note (A28).
- Pre-call outstanding items: every earlier note with an access or resource keyword, with the
  latest status level from follow-up events that name that note; no event -> status unknown.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.retrieval import load_events, load_notes, select_records  # noqa: E402
from pfna.safety_screen import rule_screen  # noqa: E402
from pfna.schemas import (  # noqa: E402
    PostInteractionResult,
    PreCallBrief,
    RunRecord,
    RunStatus,
    SafetyResult,
)

# v2 (2026-12-07): safety part uses rules-v2 (A24). v3 (2026-12-10): rules-v3. Action rules unchanged.
VERSION = "baseline-rules-v3"
POST_HOC_NOTE = (
    "held-out safety keywords are post hoc (written after held-out results were seen, A24); "
    "this can only flatter the keyword baseline"
)
REFERENCE = {  # model batch each split is compared with (same cases, same inputs)
    "dev": "runs/recommendation/batch-20261123-122944-dev-v11",
    "heldout": "runs/recommendation/batch-20261118-185157-heldout-v9",
}
RUN_FIELDS = ("mode", "hcp_id", "site_id", "decision_at", "trigger_note_id")

# action family -> (action_type, handled_by, keyword regex). Order = output order.
KEYWORDS: list[tuple[str, str | None, re.Pattern]] = [
    (
        "request_access_support",
        "access_reimbursement",
        re.compile(
            r"prior auth|\bPA\b|coverage|insurance|insurer|payer|copay|co-pay|out[- ]of[- ]pocket"
            r"|afford|cost|denied|denial|appeal|specialty pharmacy|benefits? (?:check|investigation)"
            r"|reimburse|paperwork|enrol",
            re.I,
        ),
    ),
    (
        "request_medical_follow_up",
        "medical_information",
        re.compile(
            r"\bdata\b|stud(?:y|ies)|trial|NATALEE|efficacy|evidence|interaction|off[- ]label"
            r"|clinical question|medical question|guideline",
            re.I,
        ),
    ),
    (
        "provide_requested_resource",
        "rep",
        re.compile(
            r"brochure|leave[- ]behind|material|handout|resource|copy of|send (?:her|him|them)",
            re.I,
        ),
    ),
    (
        "plan_follow_up",
        "rep",
        re.compile(
            r"reschedul|next visit|follow[- ]up visit|meeting|appointment|call back|come back", re.I
        ),
    ),
]
OUTSTANDING_FAMILIES = {"request_access_support", "provide_requested_resource"}
_SENT = re.compile(r"[^.!?]+[.!?]*")
_LEVEL = {"none_detected": 0, "unclear_review_needed": 1, "potential_safety_information": 2}


def sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT.findall(text) if len(s.strip()) >= 3]


def matches(text: str) -> list[tuple[str, str | None, str]]:
    """(action_type, handled_by, sentence) for every keyword family hit, first hit per family."""
    out, seen = [], set()
    for action, handler, rx in KEYWORDS:
        for s in sentences(text):
            if action not in seen and rx.search(s):
                out.append((action, handler, s))
                seen.add(action)
    return out


def safety_block(notes) -> dict:
    """Highest rules-v1 flag over the given notes, with that note's verbatim excerpts."""
    best, best_note = None, None
    for n in notes:
        r = rule_screen(
            n, medinfo_routing=False
        )  # baseline-rules-v3 keeps rules-v3 safety behaviour
        if best is None or _LEVEL[r.result] > _LEVEL[best.result]:
            best, best_note = r, n
    if best is None or best.result == SafetyResult.none_detected:
        return {"result": "none_detected"}
    ev = [{"record_id": best_note.note_id, "excerpt": x} for x in best.excerpts]
    documented = (
        ["suspect_product"]
        if re.search(r"kisqali|ribociclib", " ".join(best.excerpts), re.I)
        else []
    )
    if best.result == SafetyResult.potential_safety_information:
        documented.append("adverse_event")
    return {
        "result": best.result.value,
        "evidence": ev,
        "product_or_event_as_documented": None,
        "missing_details": ["details not extracted by the rule baseline"],
        "proposed_pathway": "forward to drug safety review (A4)",
        "minimum_elements_documented": documented,
    }


def post_result(sel) -> dict:
    note = sel.trigger
    hits = matches(note.text)
    findings = [
        {"summary": f"Keyword match: {a}", "speaker_role": note.speaker_role.value,
         "evidence": [{"record_id": note.note_id, "excerpt": s}]}
        for a, _, s in hits
    ] or [
        {"summary": "No keyword matched; first sentence of the note.",
         "speaker_role": note.speaker_role.value,
         "evidence": [{"record_id": note.note_id, "excerpt": sentences(note.text)[0]}]}
    ]  # fmt: skip
    actions = [
        {"action_type": a, "handled_by": h, "rationale": f"keyword rule ({VERSION})",
         "evidence": [{"record_id": note.note_id, "excerpt": s}]}
        for a, h, s in hits
    ] or [{"action_type": "no_additional_action", "handled_by": None,
           "rationale": "no keyword rule matched"}]  # fmt: skip
    return {"findings": findings, "proposed_actions": actions, "safety": safety_block([note])}


def pre_result(sel) -> dict:
    notes = sel.prior_notes
    items = []
    for n in notes:
        for a, _, s in matches(n.text):
            if a not in OUTSTANDING_FAMILIES:
                continue
            evs = [e for e in sel.events if e.originating_record_id == n.note_id]
            status = next((e.status_level for e in reversed(evs) if e.status_level), None)
            items.append(
                {
                    "description": f"{a.replace('_', ' ')} raised in {n.note_id}",
                    "known_status": status.value if status else None,
                    "uncertainty": None if status else "no follow-up record states a status",
                    "evidence": [{"record_id": n.note_id, "excerpt": s}]
                    + [{"record_id": e.event_id, "excerpt": e.description} for e in evs],
                }
            )
    recap_ev = (
        [{"record_id": notes[-1].note_id, "excerpt": sentences(notes[-1].text)[0]}] if notes else []
    )
    return {
        "recap": f"{len(notes)} earlier notes and {len(sel.events)} follow-up records visible.",
        "recap_evidence": recap_ev,
        "outstanding_items": items,
        "discussion_objectives": ["Review open items from earlier notes"] if items else [],
        "clarification_questions": [],
        "safety": safety_block(notes),
    }


def run_case(case: dict, notes, events) -> dict:
    t0 = time.perf_counter()
    decision_at = datetime.fromisoformat(case["decision_at"])
    sel = select_records(hcp_id=case["hcp_id"], site_id=case["site_id"], decision_at=decision_at,
                         notes=notes, events=events,
                         trigger_note_id=case.get("trigger_note_id"))  # fmt: skip
    raw, errors, result = "", [], None
    try:
        if case["mode"] == "post_interaction":
            out = post_result(sel)
            result = PostInteractionResult(**out)
        else:
            out = pre_result(sel)
            result = PreCallBrief(**out)
        raw = json.dumps(out)
        texts = sel.texts()
        for ev in re.findall(r'"record_id": "([^"]+)", "excerpt": "((?:[^"\\]|\\.)*)"', raw):
            if json.loads(f'"{ev[1]}"') not in texts.get(ev[0], ""):
                errors.append(f"excerpt not verbatim in {ev[0]}")
    except Exception as e:  # a rule bug is a failure, never "no action"
        errors.append(f"{type(e).__name__}: {e}"[:300])
    status = RunStatus.incomplete if errors else RunStatus.complete
    rec = RunRecord(
        run_id=case["case_id"], mode=case["mode"], hcp_id=case["hcp_id"],
        decision_at=decision_at, status=status, result=None if errors else result,
        raw_output=raw, validation_errors=errors, input_record_ids=sel.record_ids,
        prompt_version=VERSION, model_id=None, model_settings={"backend": "rules"},
        usage={"attempts": 1, "input_tokens": 0, "output_tokens": 0, "reported_cost_usd": 0.0},
        latency_s=round(time.perf_counter() - t0, 4),
    )  # fmt: skip
    return json.loads(rec.model_dump_json())


def load_cases(ref: Path) -> list[dict]:
    """Case IDs and run fields from the reference batch's saved inputs (not from eval/)."""
    meta = json.loads((ref / "batch.json").read_text(encoding="utf-8"))
    out = []
    for c in meta["cases"]:
        inp = json.loads((ref / c["case_id"] / "input.json").read_text(encoding="utf-8"))
        out.append({"case_id": c["case_id"], **{k: inp.get(k) for k in RUN_FIELDS}})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--split", required=True, choices=["dev", "heldout"])
    ap.add_argument("--cases-from", help="reference model batch (default per split)")
    ap.add_argument("--out", default=str(ROOT / "runs/baseline"))
    args = ap.parse_args()

    ref = (ROOT / (args.cases_from or REFERENCE[args.split])).resolve()
    if "eval" in ref.relative_to(ROOT).parts:
        raise SystemExit("cases come from a saved model batch, never from eval/")
    ref_meta = json.loads((ref / "batch.json").read_text(encoding="utf-8"))
    data_dir = ROOT / ref_meta["data_dir"]
    notes = load_notes(data_dir / "notes.csv")
    events = load_events(data_dir / "followup_events.csv")
    cases = load_cases(ref)

    started = datetime.now()
    batch_id = f"batch-{started:%Y%m%d-%H%M%S}-{args.split}-{VERSION}"
    out = Path(args.out) / batch_id
    out.mkdir(parents=True, exist_ok=False)
    t0 = time.perf_counter()
    status = []
    for c in cases:
        run = run_case(c, notes, events)
        (out / c["case_id"]).mkdir()
        (out / c["case_id"] / "run.json").write_text(json.dumps(run, indent=2), encoding="utf-8")
        status.append({"case_id": c["case_id"], "status": run["status"], "attempts": 1})
    meta = {
        "batch_id": batch_id,
        "split": args.split,
        "backend": "rules",
        "prompt_version": VERSION,
        "model_requested": None,
        "workers": 1,
        "data_dir": ref_meta["data_dir"],
        "reference_batch": ref.name,
        "note": POST_HOC_NOTE if args.split == "heldout" else None,
        "created_at": started.isoformat(timespec="seconds"),
        "batch_wall_s": round(time.perf_counter() - t0, 3),
        "cases": status,
    }
    (out / "batch.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    bad = [s["case_id"] for s in status if s["status"] != "complete"]
    print(f"{len(cases)} cases, {len(bad)} incomplete {bad or ''} -> {out.relative_to(ROOT)}")
    print(f"Score: python scripts/score_eval.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
