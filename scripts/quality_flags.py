"""Heuristic quality flags for an evaluation batch: problems the automatic score can't see.

Each flag comes from a manual review finding (runs/.../batch-20261117-194328-dev-v6/MANUAL_REVIEW.md).
They are keyword/rule checks, NOT scored and NOT proof: a flag means "a person should read this case",
and no flag doesn't mean the case is clean. Evaluation harness code, not runtime.

  python scripts/quality_flags.py runs/recommendation/<batch_id> [more batches...]
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PERSUASION = re.compile(
    r"open to revisit|revisit(ing)? (her|his|their) (current )?approach|"
    r"change (her|his|their) (prescribing|approach)|convinc|persuad|win (her|him|them) over|"
    r"shift (her|his|their) (practice|prescribing)",
    re.I,
)
FORWARDED = re.compile(r"forward(ed)?\b.*(safety|pharmacovigilance)", re.I)
ASKS_TO_FORWARD = re.compile(r"\bforward to drug safety", re.I)
REP_ACTION = re.compile(
    r"^(the )?rep (visited|left|dropped|gave|pointed|offered|said|committed)", re.I
)

FLAGS = {
    "persuasion": "Objective, question or action rationale that plans to change the HCP's approach (R5)",
    "a5_without_site_level": "Action cites A5 but no site-level record was given to the agent",
    "pathway_after_forwarding": "Safety pathway asks to forward although a record shows it was forwarded (F22, A11)",
    "rep_action_other_speaker": "Finding that starts with the rep's own action has a non-rep speaker (rough)",
}


def _records(data_dir: Path) -> tuple[set[str], dict[str, str]]:
    with (data_dir / "notes.csv").open(newline="", encoding="utf-8") as f:
        site_level = {r["note_id"] for r in csv.DictReader(f) if not r["hcp_id"]}
    with (data_dir / "followup_events.csv").open(newline="", encoding="utf-8") as f:
        events = {r["event_id"]: r["description"] for r in csv.DictReader(f)}
    return site_level, events


def flag_batch(batch: Path) -> dict[str, list[str]]:
    meta = json.loads((batch / "batch.json").read_text(encoding="utf-8"))
    site_level, events = _records(ROOT / meta.get("data_dir", "data/pilot/approved_v1"))
    out: dict[str, list[str]] = {k: [] for k in FLAGS}
    for p in sorted(batch.glob("*/run.json")):
        run = json.loads(p.read_text(encoding="utf-8"))
        res, cid, ids = run.get("result") or {}, run["run_id"], set(run["input_record_ids"])
        if run["mode"] == "pre_call":
            texts = res.get("discussion_objectives", []) + res.get("clarification_questions", [])
        else:
            texts = [a.get("rationale") or "" for a in res.get("proposed_actions", [])]
        if any(PERSUASION.search(t) for t in texts):
            out["persuasion"].append(cid)
        if any("A5" in (a.get("assumptions") or []) for a in res.get("proposed_actions", [])):
            if not ids & site_level:
                out["a5_without_site_level"].append(cid)
        safety = res.get("safety") or {}
        forwarded = any(FORWARDED.search(events[i]) for i in ids if i in events)
        if forwarded and safety.get("result") not in (None, "none_detected"):
            if ASKS_TO_FORWARD.search(safety.get("proposed_pathway") or ""):
                out["pathway_after_forwarding"].append(cid)
        if any(
            REP_ACTION.search(f.get("summary", "")) and f.get("speaker_role") != "rep"
            for f in res.get("findings", [])
        ):
            out["rep_action_other_speaker"].append(cid)
    return out


def markdown(flags: dict[str, list[str]]) -> list[str]:
    lines = [
        "**Quality flags** (heuristic, not scored; `scripts/quality_flags.py`): a flag means read that case.",
        "",
        "| Flag | Count | Cases |",
        "|---|---|---|",
    ]
    for key, desc in FLAGS.items():
        cases = flags.get(key, [])
        lines.append(f"| {desc} | {len(cases)} | {', '.join(cases) or '—'} |")
    return lines


def main() -> int:
    for arg in sys.argv[1:]:
        batch = Path(arg).resolve()
        flags = flag_batch(batch)
        print(f"{batch.name}: " + ", ".join(f"{k}={len(v)}" for k, v in flags.items()))
        for k, v in flags.items():
            if v:
                print(f"  {k}: {', '.join(v)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
