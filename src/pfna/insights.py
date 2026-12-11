"""Brand insights: extract themes from notes and aggregate them safely (ROADMAP_V2 C1, A14).

Two halves:
1. **Extraction** (one model call per note): `build_insights_prompt` → model → `validate_extraction`.
   Validation checks JSON, fixed vocabularies, the note ID and that every evidence quote is verbatim
   in the note. Any failure → status `incomplete`; the raw output is kept and the note is never
   silently treated as "no themes".
2. **Aggregation** (no model): `aggregate` counts themes by any grouping and suppresses every cell
   that rests on fewer than `min_notes` notes or `min_reps` distinct reps (A14: 5 notes, 3 reps).
   Suppressed cells keep no counts, so a viewer can't recover them.

Runtime only: reads notes the caller passes in. Nothing here reads eval/ or the scenario plans.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError, model_validator

from .schemas import Note, SpeakerRole
from .validation import _norm, _strip_fences

ROOT = Path(__file__).resolve().parents[2]
PROMPTS_DIR = ROOT / "prompts"

# A14 (revised 2026-12-07, team decision on research): show a theme only if it rests on >= 5
# notes from >= 3 reps about >= 3 different HCPs (or sites, for site-level notes), so neither one
# rep nor one doctor can be singled out. An internal policy, not an industry standard: the closest
# public rules are small-cell floors (CMS: cells of 1-10 suppressed, S077) and k-anonymity (S078).
A14_MIN_NOTES = 5
A14_MIN_REPS = 3
A14_MIN_HCPS = 3
# A17 (revised 2026-12-07): labeled demo view for the 3-rep pilot. Never the default. Raised from
# >= 1 rep to >= 2 reps and >= 2 HCPs so even the demo never shows one rep's or one doctor's theme.
DEMO_MIN_NOTES = 2
DEMO_MIN_REPS = 2
DEMO_MIN_HCPS = 2


class ThemeType(StrEnum):
    access_barrier = "access_barrier"
    objection = "objection"
    education_need = "education_need"
    competitor_mention = "competitor_mention"
    safety_theme = "safety_theme"
    other = "other"


# Analytics taxonomy (A15): aggregation keys, not company policy or clinical facts.
TOPICS: dict[ThemeType, tuple[str, ...]] = {
    ThemeType.access_barrier: (
        "prior_authorization",
        "coverage_process",
        "patient_out_of_pocket_cost",
        "specialty_pharmacy",
        "support_program_paperwork",
        "other_access",
    ),
    ThemeType.objection: (
        "monitoring_burden",
        "prefers_competitor",
        "satisfied_with_current_approach",
        "patient_selection",
        "other_objection",
    ),
    ThemeType.education_need: (
        "monitoring_schedule",
        "side_effect_management",
        "dose_adjustment",
        "trial_data",
        "patient_materials",
        "prescribing_information_copies",
        "support_program_information",
        "other_education",
    ),
    ThemeType.competitor_mention: (
        "comparison_question",
        "current_competitor_use",
        "other_competitor",
    ),
    ThemeType.safety_theme: ("liver_tests", "qt_ecg", "cardiac_symptom", "other_safety"),
    ThemeType.other: ("office_access_restriction", "other_topic"),
}

THEME_TYPE_LABELS = {
    ThemeType.access_barrier: "Access barrier",
    ThemeType.objection: "Objection",
    ThemeType.education_need: "Education need",
    ThemeType.competitor_mention: "Competitor mention",
    ThemeType.safety_theme: "Safety theme",
    ThemeType.other: "Other",
}


# ---------- extraction contract ----------


class Theme(BaseModel):
    theme_type: ThemeType
    topic: str
    label: str = Field(min_length=2, max_length=80)
    speaker_role: SpeakerRole
    evidence: str = Field(min_length=3, description="Verbatim span of the note text")
    mentions_earlier_request: bool = False
    competitor_as_documented: str | None = None

    @model_validator(mode="after")
    def _topic_in_taxonomy(self):
        if self.topic not in TOPICS[self.theme_type]:
            raise ValueError(f"topic {self.topic!r} is not allowed for {self.theme_type.value}")
        return self


class AccessStatusUpdate(BaseModel):
    status: Literal["resolved_per_office", "still_open_per_office"]
    speaker_role: SpeakerRole
    evidence: str = Field(min_length=3)


class NoteExtraction(BaseModel):
    note_id: str
    themes: list[Theme] = Field(default_factory=list)
    access_status_update: AccessStatusUpdate | None = None


@dataclass
class ExtractionRecord:
    """Everything saved for one note, including failures."""

    note_id: str
    status: str  # "complete" | "incomplete"
    extraction: NoteExtraction | None
    raw_output: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_json(self) -> dict:
        return {
            "note_id": self.note_id,
            "status": self.status,
            "extraction": self.extraction.model_dump(mode="json") if self.extraction else None,
            "raw_output": self.raw_output,
            "errors": self.errors,
            "warnings": self.warnings,
        }


# ---------- prompt ----------


PROMPT_VERSION = "v2"  # v2 = v1 + pharmacist and NP/PA roles (SPEC v1.18)


def load_prompt(version: str = PROMPT_VERSION) -> str:
    text = (PROMPTS_DIR / f"insights_{version}.md").read_text(encoding="utf-8")
    # The marker must be on a line of its own (the doc header mentions it inline).
    parts = re.split(r"^=== SYSTEM ===[ \t]*$", text, maxsplit=1, flags=re.M)
    if len(parts) != 2:
        raise ValueError(f"prompts/insights_{version}.md has no '=== SYSTEM ===' line")
    return parts[1].strip()


def build_insights_prompt(note: Note, system: str) -> tuple[str, str]:
    payload = {
        "note_id": note.note_id,
        "recorded_speaker_role": note.speaker_role.value,
        "channel": note.channel,
        "text": note.text,
    }
    user = (
        "Label this note. The recorded speaker role is the main person the rep spoke with; others "
        "may also be quoted in the text.\n\n" + json.dumps(payload, ensure_ascii=False, indent=1)
    )
    return system, user


# ---------- validation ----------


def validate_extraction(raw_output: str, note: Note) -> ExtractionRecord:
    errors: list[str] = []
    warnings: list[str] = []
    ext = None
    try:
        ext = NoteExtraction.model_validate(json.loads(_strip_fences(raw_output)))
    except json.JSONDecodeError as e:
        errors.append(f"invalid JSON: {e}")
    except ValidationError as e:
        errors.extend(f"schema: {err['loc']}: {err['msg']}" for err in e.errors())

    if ext is not None:
        if ext.note_id != note.note_id:
            errors.append(f"note_id {ext.note_id!r} does not match {note.note_id!r}")
        text = _norm(note.text)
        quotes = [(f"theme {i}", t.evidence) for i, t in enumerate(ext.themes)]
        if ext.access_status_update:
            quotes.append(("access_status_update", ext.access_status_update.evidence))
        for where, q in quotes:
            if _norm(q) not in text:
                errors.append(f"{where}: evidence not found verbatim in {note.note_id}: {q!r}")
        # Speaker check is a warning, not a failure: notes often quote a second person
        # (e.g. a nurse speaking at a physician visit). Reviewers see the count in AI operations.
        allowed = {note.speaker_role, SpeakerRole.unknown, SpeakerRole.rep}
        for i, t in enumerate(ext.themes):
            if t.speaker_role not in allowed:
                warnings.append(
                    f"theme {i}: speaker {t.speaker_role.value} differs from recorded "
                    f"{note.speaker_role.value}; check attribution"
                )

    return ExtractionRecord(
        note_id=note.note_id,
        status="incomplete" if errors else "complete",
        extraction=None if errors else ext,
        raw_output=raw_output,
        errors=errors,
        warnings=warnings,
    )


# ---------- selection and enrichment ----------


def notes_available(notes: list[Note], as_of: datetime) -> list[Note]:
    """No future leakage: only notes whose available_at <= as_of."""
    return sorted((n for n in notes if n.available_at <= as_of), key=lambda n: n.available_at)


def theme_rows(
    records: list[ExtractionRecord], notes: list[Note], territory_of: dict[str, str]
) -> list[dict]:
    """One row per validated theme, with the grouping fields aggregation needs.

    `territory_of` maps hcp_id or site_id to a territory. Rows carry the evidence quote for the
    audit trail; the Command Center's brand page never displays it.
    """
    by_id = {n.note_id: n for n in notes}
    rows = []
    for rec in records:
        if rec.status != "complete" or rec.extraction is None:
            continue
        n = by_id[rec.note_id]
        for t in rec.extraction.themes:
            rows.append(
                {
                    "note_id": n.note_id,
                    "rep_id": n.rep_id,
                    "hcp_id": n.hcp_id or "",
                    "site_id": n.site_id,
                    "territory": territory_of.get(n.hcp_id or "", territory_of.get(n.site_id, ""))
                    or "unassigned",
                    "month": n.occurred_at.strftime("%Y-%m"),
                    "available_at": n.available_at.isoformat(),
                    "theme_type": t.theme_type.value,
                    "topic": t.topic,
                    "label": t.label,
                    "speaker_role": t.speaker_role.value,
                    "mentions_earlier_request": t.mentions_earlier_request,
                    "competitor_as_documented": t.competitor_as_documented or "",
                    "evidence": t.evidence,
                }
            )
    return rows


# ---------- aggregation with suppression (A14) ----------


@dataclass(frozen=True)
class Threshold:
    min_notes: int = A14_MIN_NOTES
    min_reps: int = A14_MIN_REPS
    min_hcps: int = A14_MIN_HCPS

    @property
    def is_a14(self) -> bool:
        return (self.min_notes >= A14_MIN_NOTES and self.min_reps >= A14_MIN_REPS
                and self.min_hcps >= A14_MIN_HCPS)  # fmt: skip

    def describe(self) -> str:
        tag = "A14" if self.is_a14 else "DEMO ONLY, below A14"
        return (f">= {self.min_notes} notes from >= {self.min_reps} reps about >= {self.min_hcps} "
                f"HCPs ({tag})")  # fmt: skip


def aggregate(rows: list[dict], by: list[str], threshold: Threshold) -> list[dict]:
    """Count distinct notes, reps and HCPs per group; suppress groups below the threshold.

    A suppressed group keeps its keys and `suppressed=True` but its counts are None, so the
    screen can say "suppressed" without leaking how small the group was.

    Complementary suppression (A18, revised 2026-12-07): with two or more keys, the cells are
    grouped by the first key (e.g. theme type). If a group would show all but one of its cells,
    the smallest shown cell is suppressed too (`secondary=True`), so the hidden cell cannot be
    worked out by subtracting the shown cells from a total seen elsewhere on the page (CMS cell
    suppression policy, S077). Simple one-step rule, not an optimal suppression pattern.
    """
    groups: dict[tuple, dict[str, set]] = {}
    for r in rows:
        key = tuple(r[k] for k in by)
        g = groups.setdefault(key, {"notes": set(), "reps": set(), "hcps": set()})
        g["notes"].add(r["note_id"])
        g["reps"].add(r["rep_id"])
        g["hcps"].add(r["hcp_id"] or r["site_id"])
    out = []
    for key, g in sorted(groups.items()):
        ok = (len(g["notes"]) >= threshold.min_notes and len(g["reps"]) >= threshold.min_reps
              and len(g["hcps"]) >= threshold.min_hcps)  # fmt: skip
        row = dict(zip(by, key, strict=True))
        row.update({"_n": len(g["notes"]), "_r": len(g["reps"]), "_h": len(g["hcps"]),
                    "suppressed": not ok, "secondary": False})  # fmt: skip
        out.append(row)
    if len(by) >= 2:
        families: dict = {}
        for row in out:
            families.setdefault(row[by[0]], []).append(row)
        for cells in families.values():
            hidden = [c for c in cells if c["suppressed"]]
            shown = [c for c in cells if not c["suppressed"]]
            if len(hidden) == 1 and shown:
                victim = min(shown, key=lambda c: (c["_n"], str(c[by[-1]])))
                victim["suppressed"] = victim["secondary"] = True
    for row in out:
        n, r, h = row.pop("_n"), row.pop("_r"), row.pop("_h")
        ok = not row["suppressed"]
        row["notes"], row["reps"], row["hcps"] = (n, r, h) if ok else (None, None, None)
    return out


def suppression_summary(rows: list[dict], by: list[str], threshold: Threshold) -> dict:
    agg = aggregate(rows, by, threshold)
    shown = [a for a in agg if not a["suppressed"]]
    return {
        "threshold": threshold.describe(),
        "groups_total": len(agg),
        "groups_shown": len(shown),
        "groups_suppressed": len(agg) - len(shown),
    }


# ---------- reading saved runs (used by the Command Center) ----------


def load_run(run_dir: Path) -> dict:
    """Read one saved insights run: manifest, usage, extraction records and theme rows."""
    run_dir = Path(run_dir)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    usage = json.loads((run_dir / "usage.json").read_text(encoding="utf-8"))
    records = [
        json.loads(line)
        for line in (run_dir / "extractions.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    themes = json.loads((run_dir / "themes.json").read_text(encoding="utf-8"))
    return {
        "dir": run_dir,
        "manifest": manifest,
        "usage": usage,
        "records": records,
        "themes": themes,
    }


def latest_run(runs_root: Path, include_mock: bool = False) -> Path | None:
    """Most recent run folder (by run_id, which starts with a timestamp)."""
    runs_root = Path(runs_root)
    if not runs_root.exists():
        return None
    cands = []
    for d in sorted(runs_root.iterdir()):
        mf = d / "manifest.json"
        if not mf.exists():
            continue
        if not include_mock and json.loads(mf.read_text(encoding="utf-8")).get("backend") == "mock":
            continue
        cands.append(d)
    return cands[-1] if cands else None
