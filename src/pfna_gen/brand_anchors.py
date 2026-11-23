"""Brand step 1: read each HCP's generated notes and list "anchors" for the brand data (SPEC v1.11).

An anchor is a statement in a note or follow-up that says something about prescribing (e.g. "she has
started a few adjuvant patients"). A model (or the free rule-based fallback) proposes anchors; code
then checks every one: the record must belong to the HCP, the quote must appear word for word, and
the fact/certainty must be from the fixed lists. The brand generator turns *stated* anchors into
constraints, so the numbers never contradict the notes. Anchors never contain numbers, and the notes
are never changed.
"""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROMPT = ROOT / "prompts/generation/brand_anchors_v1.md"

FACTS = (
    "has_patients_on_therapy",
    "patient_on_therapy_event",
    "patient_about_to_start",
    "coverage_obtained",
    "mainly_uses_other_therapy",
    "uses_both_options",
    "not_yet_convinced",
)
CERTAINTY = ("stated", "uncertain")


@dataclass
class Record:
    record_id: str
    occurred_at: str
    speaker: str
    text: str


@dataclass
class AnchorResult:
    hcp_id: str
    anchors: list[dict] = field(default_factory=list)
    rejected: list[dict] = field(
        default_factory=list
    )  # proposed but failed a check (kept for review)
    method: str = ""
    raw: str = ""


def load_history_records(note_dir: Path) -> dict[str, list[Record]]:
    """HCP-linked notes plus follow-up events from one exported note set, grouped by hcp_id."""
    out: dict[str, list[Record]] = {}
    for r in csv.DictReader((note_dir / "notes.csv").open(encoding="utf-8")):
        if r["hcp_id"]:
            out.setdefault(r["hcp_id"], []).append(
                Record(r["note_id"], r["occurred_at"], r["speaker_role"], r["text"])
            )
    ev = note_dir / "followup_events.csv"
    if ev.exists():
        for r in csv.DictReader(ev.open(encoding="utf-8")):
            if r["hcp_id"]:
                out.setdefault(r["hcp_id"], []).append(
                    Record(r["event_id"], r["occurred_at"], "rep", r["description"])
                )
    for recs in out.values():
        recs.sort(key=lambda x: (x.occurred_at, x.record_id))
    return out


def user_prompt(hcp_id: str, records: list[Record]) -> str:
    lines = [f"HCP: {hcp_id}", "", "Records (oldest first):"]
    for r in records:
        lines.append(f"- {r.record_id} | {r.occurred_at[:10]} | speaker: {r.speaker} | {r.text}")
    return "\n".join(lines)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("’", "'")).strip().lower()


def validate(hcp_id: str, records: list[Record], proposed: list[dict]) -> AnchorResult:
    by_id = {r.record_id: r for r in records}
    res = AnchorResult(hcp_id)
    seen = set()
    for a in proposed:
        rec = by_id.get(a.get("record_id", ""))
        why = (
            "record not in this HCP's history" if rec is None
            else "fact not allowed" if a.get("fact") not in FACTS
            else "certainty not allowed" if a.get("certainty") not in CERTAINTY
            else "quote not found word for word" if not a.get("quote") or _norm(a["quote"]) not in _norm(rec.text)
            else None
        )  # fmt: skip
        if why:
            res.rejected.append({**a, "reason": why})
            continue
        key = (a["record_id"], a["fact"])
        if key in seen:
            continue
        seen.add(key)
        res.anchors.append(
            {"record_id": a["record_id"], "month": rec.occurred_at[:7], "fact": a["fact"],
             "certainty": a["certainty"], "quote": a["quote"]}
        )  # fmt: skip
    return res


def _parse(raw: str) -> dict:
    m = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    return json.loads(m.group(1) if m else raw)


def extract_with_model(client, hcp_id: str, records: list[Record], label: str = "") -> AnchorResult:
    system = PROMPT.read_text(encoding="utf-8")
    user = user_prompt(hcp_id, records)
    if getattr(client, "accepts_label", False):
        resp = client.complete(system, user, label=label or f"brand_anchors:{hcp_id}")
    else:
        resp = client.complete(system, user)
    try:
        proposed = _parse(resp.text).get("anchors", [])
    except (json.JSONDecodeError, AttributeError) as e:
        res = AnchorResult(hcp_id, method="model", raw=resp.text)
        res.rejected.append({"reason": f"output was not valid JSON: {e}"})
        return res
    res = validate(hcp_id, records, proposed)
    res.method, res.raw = f"model:{resp.model_id}", resp.text
    return res


# --- free rule-based fallback (mock backend, tests, no-model runs) -------------------------------
_RULES = [
    ("has_patients_on_therapy", r"(started|start(ed)? (a few|some|several)?\s*\w*\s*patients on|has patients on|patients on (adjuvant )?kisqali)"),
    ("patient_on_therapy_event", r"patient (on|who has been on) (adjuvant )?kisqali .*?(had|has been|went|stopped|paused|reduced)|(paused|stopped) (her |his |their )?treatment"),
    ("patient_about_to_start", r"(about to start|starting adjuvant|waiting to start|patient starting)"),
    ("coverage_obtained", r"coverage (came through|was approved)"),
    ("mainly_uses_other_therapy", r"(mostly|currently) uses? abemaciclib|uses abemaciclib for (most|her|his)"),
    ("uses_both_options", r"(both cdk4/6 options|uses both)"),
    ("not_yet_convinced", r"not (yet )?convinced"),
]  # fmt: skip
_HEDGE = re.compile(r"\b(thinks|think|believes|heard|wasn't sure|not sure|not certain)\b", re.I)


def extract_with_rules(hcp_id: str, records: list[Record]) -> AnchorResult:
    proposed = []
    for r in records:
        for sentence in re.split(r"(?<=[.!?])\s+", r.text):
            for fact, pat in _RULES:
                if re.search(pat, sentence, re.I):
                    proposed.append({"record_id": r.record_id, "quote": sentence.strip(), "fact": fact,
                                     "certainty": "uncertain" if _HEDGE.search(sentence) else "stated"})  # fmt: skip
    res = validate(hcp_id, records, proposed)
    res.method = "rules"
    return res


def save(res: AnchorResult, out_dir: Path, raw_dir: Path | None = None) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{res.hcp_id}.json").write_text(
        json.dumps({"hcp_id": res.hcp_id, "method": res.method, "anchors": res.anchors,
                    "rejected": res.rejected}, indent=1, ensure_ascii=False),
        encoding="utf-8",
    )  # fmt: skip
    if raw_dir is not None and res.raw:
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"{res.hcp_id}_raw.txt").write_text(res.raw, encoding="utf-8")


def load_anchors(anchor_dir: Path) -> dict[str, list[dict]]:
    out = {}
    for p in sorted(anchor_dir.glob("H*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out[d["hcp_id"]] = d["anchors"]
    return out
