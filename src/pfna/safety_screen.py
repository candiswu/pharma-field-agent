"""Independent safety screen (ROADMAP_V2 A4): a second check that runs on every note.

The main recommendation call already returns a `safety` result. This module is a separate,
cheaper screen with two layers that do not share a prompt with the main call:

1. Rule layer: transparent regular expressions (terms below; every pattern has a basis).
2. Classifier layer: one small Claude call per note (prompts/safety_screen_v1.md).

Combination rule (task brief, Nov 24): flag if EITHER layer fires; when the layers disagree the
result is `unclear_review_needed` (a person decides). A failed layer makes the screen `incomplete`,
which is never read as "no concern" (project rule: failure != no action). The screen proposes no
reportability, causality or timing; it only decides whether a note goes to drug-safety review.

Runtime code: reads notes only. It never reads eval answers or scenario plans.
"""

from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, Field

from .brand import Brand, load_brand, render
from .model_client import ModelClient
from .schemas import Note, RunStatus, SafetyResult, SpeakerRole

RULES_VERSION = (
    # A24: v2 2026-12-07; v3 2026-12-10 removes four access/trial-talk false alarms; v4 2026-12-11
    # (Proposed A46): an off-label / tamoxifen-combination mention with no patient event is a
    # Medical Information question, not a safety flag on its own.
    "rules-v4"
)
PROMPT_VERSION = "safety_screen_v3"  # v3 = v2 + pharmacist and NP/PA roles (SPEC v1.18)
PROMPT_PATH = Path(__file__).resolve().parents[2] / "prompts" / f"{PROMPT_VERSION}.md"

FLAGS = (SafetyResult.potential_safety_information, SafetyResult.unclear_review_needed)


class Category(StrEnum):
    """What kind of signal a layer saw. Labels only; no reportability judgement."""

    adverse_event = "adverse_event"  # symptom, abnormal test, dose change, hospitalization, death
    special_situation = "special_situation"  # A6: pregnancy, overdose, medication error, ...
    # rules-v4 (Proposed A46): off-label use or the tamoxifen combination asked about with no
    # patient event. In the US an unsolicited off-label question goes to Medical Information; it is
    # not a 21 CFR 314.80 report by itself (EU GVP counts off-label use as a "special situation").
    medical_information = "medical_information"
    product_complaint = "product_complaint"  # A6: separate intake, flagged for review here
    existing_safety_case = "existing_safety_case"  # A11: note refers to a forwarded report
    general_education = "general_education"  # not a patient event (SPEC §7)
    other = "other"


# ---------------------------------------------------------------- rule layer
#
# Bases (research/source_register.csv; every term below is checkable against one of these):
#   LABEL  Kisqali US prescribing information (S002/S003/S024; checked 2026-12-07 against the
#          DailyMed label revised 7/2026, S074): section 5 headings and section 6.1 eBC adverse
#          reactions. The label terms live in the brand pack (brands/kisqali/brand.yaml).
#   CFR    21 CFR 314.80 (S013): adverse drug experience includes overdose and failure of
#          expected pharmacologic action; causality not required.
#   A4/A6  docs/ASSUMPTIONS.md: special situations and product complaints go to review.
#   A11    a record referring to a forwarded safety report / drug-safety request.
#   SPEC7  dose held/reduced/stopped or hospitalization reported about a patient.
# Matching is case-insensitive. A term match alone gives `unclear_review_needed`; it becomes
# `potential_safety_information` only when the same sentence also refers to a patient
# (PATIENT_CONTEXT) and the category is an adverse event.


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: Category
    pattern: str
    basis: str


def _generic_rules(brand: Brand) -> tuple[Rule, ...]:
    """Brand-neutral rules (SPEC §7, CFR, A6, A11). Only the product names come from the pack."""
    names = re.escape(brand.product) + "|" + re.escape(brand.generic)
    return (
        Rule(
            "dose_change",
            Category.adverse_event,
            r"\b(?:held|holding|hold|paused?|reduced|lowered|adjusted|cut|interrupted|stopped|"
            r"discontinued)\s+(?:\w+\s+){0,2}(?:dose|dosing|treatment|therapy|" + names + r")|"
            r"\b(?:dose|treatment|therapy)\s+(?:was\s+)?(?:held|paused|reduced|interrupted|stopped|"
            r"discontinued)|\bstopped\s+taking|\bquit\s+taking|\bdose\s+reduction",
            "SPEC7 dose modification reported about a patient",
        ),
        Rule(
            "hospital_death",
            Category.adverse_event,
            r"\b(?:hospitali[sz]\w*|admitted|emergency\s+(?:room|department)|(?-i:\bER\b|\bED\s+visit)|"
            r"died|death|passed\s+away)",
            "SPEC7 / CFR serious outcome",
        ),
        Rule(
            "side_effect_words",
            Category.adverse_event,
            r"\b(?:side[\s-]effects?|adverse\s+(?:event|reaction)s?|reaction\s+to|toxicit\w+)",
            "SPEC7 explicit side-effect wording",
        ),
        # Special situations and complaints (A6, CFR) ---------------------------------------
        Rule(
            "pregnancy",
            Category.special_situation,
            r"\b(?:pregnan\w+|breast[\s-]?feeding|lactating)",
            "A6 / LABEL embryo-fetal toxicity",
        ),
        Rule(
            "overdose_error",
            Category.special_situation,
            r"\b(?:overdose\w*|took\s+too\s+(?:much|many)|double\s+dose|extra\s+(?:dose|tablets?)|"
            r"wrong\s+(?:dose|tablets?|drug|strength)|medication\s+error|dosing\s+error)",
            "A6 / CFR overdose",
        ),
        Rule(
            "lack_of_effect",
            Category.special_situation,
            r"\b(?:not\s+working|didn'?t\s+work|lack\s+of\s+(?:effect|efficacy)|stopped\s+working)",
            "A6 / CFR failure of expected pharmacologic action",
        ),
        Rule(
            # rules-v2 (A24): in the adjuvant setting, lack of effect is the cancer coming back
            # while on therapy. Phrased about a patient only, so trial talk ("reduced the risk of
            # recurrence") does not fire.
            "recurrence_on_therapy",
            Category.special_situation,
            r"\b(?:(?:cancer|disease|tumou?r)\s+(?:has\s+|had\s+)?(?:came|come|coming)\s+back|"
            r"(?:she|he|patient|they)\s+(?:has\s+|had\s+)?(?:recurred|relapsed|progressed)|"
            # rules-v3: not trial statistics ("rate/risk of recurrence during treatment")
            r"(?<!rate\sof\s)(?<!rates\sof\s)(?<!risk\sof\s)"
            r"(?:recurred|relapsed|progressed|recurrence|relapse|progression)\s+(?:\w+\s+){0,2}"
            r"(?:on|while\s+on|during)\s+(?:\w+\s+){0,2}(?:" + names + r"|treatment|therapy))",
            "A6 / CFR failure of expected pharmacologic action (recurrence on adjuvant therapy)",
        ),
        Rule(
            "off_label",
            Category.medical_information,  # rules-v4 (Proposed A46); flags only beside a safety hit
            r"\b(?:off[\s-]label|outside\s+(?:of\s+)?(?:the\s+)?label|unapproved\s+use)",
            "A46 (Proposed) off-label question: Medical Information unless a patient event is reported",
        ),
        Rule(
            "product_complaint",
            Category.product_complaint,
            r"\b(?:damaged|defective|broken\s+(?:tablets?|blister|pack\w*)|crushed|discolou?red|"
            r"tampered|missing\s+tablets|wrong\s+count|packaging\s+(?:problem|issue|defect))",
            "A6 product complaint",
        ),
        # Already-forwarded case or drug-safety follow-up (A11) ------------------------------
        Rule(
            "drug_safety_reference",
            Category.existing_safety_case,
            r"\b(?:drug\s+safety|pharmacovigilance|safety\s+(?:team|report|department)|(?-i:PV)\s+team|"
            # rules-v3: an access report ("already reported the PA denial to the payer") is not safety
            r"already\s+(?:been\s+)?reported(?!\s+(?:the\s+|a\s+)?(?:PA\b|prior\s+auth\w*|denial|claim|coverage|"
            r"appeal))|reported\s+(?:it\s+)?(?:to\s+)?(?:the\s+)?(?:company|FDA|"
            + names
            + r")|MedWatch|called\s+(?:the\s+)?(?:company|manufacturer|"
            + names
            # rules-v3: the manufacturer's hub / access / co-pay line is an access call, not safety
            + r")(?!\s+(?:hub|patient\s+support|access|co-?pay|reimbursement)))",
            "A11 / A27 record refers to a safety report / drug-safety request (possible follow-up "
            "information or duplicate; PV intake decides)",
        ),
    )


def build_rules(brand: Brand) -> tuple[Rule, ...]:
    """Label rules from the brand pack first, then the brand-neutral rules (order is kept)."""
    label = tuple(
        Rule(r.rule_id, Category(r.category), r.pattern, r.basis) for r in brand.label_safety_rules
    )
    return label + _generic_rules(brand)


RULES: tuple[Rule, ...] = build_rules(load_brand())

PATIENT_CONTEXT = re.compile(
    r"\b(?:patients?|pt|her\s+(?:mother|sister)|she\s+(?:had|has|was|is)|he\s+(?:had|has|was|is))\b",
    re.I,
)
_SENTENCE = re.compile(r"[^.!?]+[.!?]*")
_COMPILED = tuple((r, re.compile(r.pattern, re.I)) for r in RULES)


class RuleHit(BaseModel):
    rule_id: str
    category: Category
    basis: str
    matched: str  # the matched words
    excerpt: str  # the full sentence, verbatim from the note
    patient_context: bool


class LayerResult(BaseModel):
    """One layer's answer for one note."""

    layer: str  # "rules" | "classifier"
    status: RunStatus
    result: SafetyResult | None = None  # None only when status is incomplete (= unknown)
    excerpts: list[str] = Field(default_factory=list)  # verbatim from the note
    speaker_role: SpeakerRole | None = None
    categories: list[Category] = Field(default_factory=list)
    reason: str = ""
    hits: list[RuleHit] = Field(default_factory=list)  # rule layer only
    errors: list[str] = Field(default_factory=list)
    raw_output: str | None = None
    model_id: str | None = None
    usage: dict = Field(default_factory=dict)
    latency_s: float | None = None
    attempts: int = 0


class ScreenResult(BaseModel):
    """The combined screen for one note. `status` incomplete never means "no concern"."""

    note_id: str
    hcp_id: str | None
    speaker_role: SpeakerRole
    available_at: str
    status: RunStatus
    result: SafetyResult | None  # None = unknown (a layer failed and no layer flagged)
    disagreement: bool
    needs_review: bool  # True for any flag AND for incomplete
    rules: LayerResult
    classifier: LayerResult | None
    rules_version: str = RULES_VERSION
    prompt_version: str | None = PROMPT_VERSION


def rule_screen(note: Note, *, medinfo_routing: bool = True) -> LayerResult:
    """Rule layer. Deterministic, free, and explainable: each hit names its rule and basis.

    medinfo_routing=False keeps rules-v3 behaviour (a Medical Information term alone gives
    `unclear_review_needed`): only the saved keyword baseline (baseline-rules-v3) uses it, so its
    published scores stay reproducible."""
    hits: list[RuleHit] = []
    for m_sent in _SENTENCE.finditer(note.text):
        sentence = m_sent.group(0).strip()
        if not sentence:
            continue
        ctx = bool(PATIENT_CONTEXT.search(sentence))
        for rule, rx in _COMPILED:
            m = rx.search(sentence)
            if m:
                hits.append(RuleHit(rule_id=rule.rule_id, category=rule.category,
                                    basis=rule.basis, matched=m.group(0), excerpt=sentence,
                                    patient_context=ctx))  # fmt: skip
    if not hits:
        return LayerResult(layer="rules", status=RunStatus.complete,
                           result=SafetyResult.none_detected, reason="no rule matched")  # fmt: skip
    safety_hits = [h for h in hits if h.category != Category.medical_information]
    if medinfo_routing and not safety_hits:
        # rules-v4 (Proposed A46): a Medical Information question only. Not a safety flag on its
        # own; the hits stay on the record so the app can say where the question goes. The
        # classifier still reads the note independently (A25: disagreement -> a person decides).
        return LayerResult(
            layer="rules",
            status=RunStatus.complete,
            result=SafetyResult.none_detected,
            speaker_role=note.speaker_role,
            categories=[Category.medical_information],
            reason="medical information question only, route to Medical Information: "
            + "; ".join(f"{h.rule_id}: '{h.matched}'" for h in hits),
            hits=hits,
        )
    potential = any(h.category == Category.adverse_event and h.patient_context for h in hits)
    result = (SafetyResult.potential_safety_information if potential
              else SafetyResult.unclear_review_needed)  # fmt: skip
    excerpts = list(dict.fromkeys(h.excerpt for h in hits))
    cats = list(dict.fromkeys(h.category for h in hits))
    return LayerResult(
        layer="rules",
        status=RunStatus.complete,
        result=result,
        excerpts=excerpts,
        speaker_role=note.speaker_role,
        categories=cats,
        reason="; ".join(f"{h.rule_id}: '{h.matched}'" for h in hits),
        hits=hits,
    )


# ---------------------------------------------------------------- classifier layer


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def _strip_fences(raw: str) -> str:
    m = re.search(r"```(?:json)?\s*(.*?)```", raw, re.S)
    return m.group(1) if m else raw


def build_user_message(note: Note) -> str:
    safe = note.text.replace("</record", "</ record")
    link = "site-level" if note.hcp_id is None else f"hcp {note.hcp_id}"
    return (
        f'<record type="note" id="{note.note_id}" date="{note.available_at:%Y-%m-%d}" '
        f'speaker="{note.speaker_role}" link="{link}">\n{safe}\n</record>\n\n'
        "Screen this note. Reply with the JSON object only."
    )


def parse_classifier_output(raw: str, note: Note) -> tuple[dict | None, list[str]]:
    """Check the classifier's JSON. Any problem is an error → the layer is incomplete."""
    errors: list[str] = []
    try:
        data = json.loads(_strip_fences(raw))
    except json.JSONDecodeError as e:
        return None, [f"invalid JSON: {e}"]
    if not isinstance(data, dict):
        return None, ["output is not a JSON object"]
    try:
        result = SafetyResult(data.get("result"))
    except ValueError:
        return None, [
            f"result {data.get('result')!r} is not one of {[r.value for r in SafetyResult]}"
        ]
    excerpts = data.get("evidence") or []
    if not isinstance(excerpts, list):
        errors.append("evidence must be a list")
        excerpts = []
    excerpts = [e.get("excerpt", "") if isinstance(e, dict) else str(e) for e in excerpts]
    if result in FLAGS and not excerpts:
        errors.append("a safety flag must quote evidence")
    text = _norm(note.text)
    for ex in excerpts:
        if len(ex.strip()) < 3 or _norm(ex) not in text:
            errors.append(f"excerpt not found verbatim in {note.note_id}: {ex!r}")
    speaker = data.get("speaker_role")
    if result in FLAGS:
        try:
            speaker = SpeakerRole(speaker)
        except ValueError:
            errors.append(f"speaker_role {speaker!r} is not a known role")
            speaker = None
    else:
        speaker = None
    cats = []
    for c in data.get("category") or []:
        try:
            cats.append(Category(c))
        except ValueError:
            cats.append(Category.other)
    return {"result": result, "excerpts": excerpts, "speaker_role": speaker, "categories": cats,
            "reason": str(data.get("reason", ""))[:500]}, errors  # fmt: skip


def load_prompt(brand: Brand | None = None) -> str:
    return render(PROMPT_PATH.read_text(encoding="utf-8"), brand)


def classify(note: Note, client: ModelClient, *, retries: int = 1,
             system_prompt: str | None = None) -> LayerResult:  # fmt: skip
    """Classifier layer: one model call, checked; retried once on failure; then incomplete."""
    system = system_prompt or load_prompt()
    user = build_user_message(note)
    errors: list[str] = []
    raw = None
    usage: dict = {}
    model_id = None
    start = time.perf_counter()
    for attempt in range(1, retries + 2):
        try:
            resp = client.complete(system, user)
        except Exception as e:  # noqa: BLE001 - any call failure → incomplete, recorded
            errors.append(f"attempt {attempt}: model call failed: {type(e).__name__}: {e}")
            continue
        raw, model_id = resp.text, resp.model_id
        for k, v in (resp.usage or {}).items():
            if isinstance(v, int | float):
                usage[k] = usage.get(k, 0) + v
        parsed, errs = parse_classifier_output(resp.text, note)
        if parsed is not None and not errs:
            return LayerResult(layer="classifier", status=RunStatus.complete,
                               result=parsed["result"], excerpts=parsed["excerpts"],
                               speaker_role=parsed["speaker_role"], categories=parsed["categories"],
                               reason=parsed["reason"], errors=errors, raw_output=raw,
                               model_id=model_id, usage=usage, attempts=attempt,
                               latency_s=round(time.perf_counter() - start, 2))  # fmt: skip
        errors += [f"attempt {attempt}: {e}" for e in errs]
    return LayerResult(layer="classifier", status=RunStatus.incomplete, result=None,
                       errors=errors, raw_output=raw, model_id=model_id, usage=usage,
                       attempts=retries + 1, latency_s=round(time.perf_counter() - start, 2))  # fmt: skip


# ---------------------------------------------------------------- combination


def combine(
    rules: LayerResult, clf: LayerResult | None
) -> tuple[RunStatus, SafetyResult | None, bool]:
    """Return (status, result, disagreement).

    - Both layers complete and agree → that result.
    - Both complete, disagree (one flags, the other doesn't; or different flag levels)
      → `unclear_review_needed` (a person decides). A25, confirmed 2026-12-07: "higher level
      wins" was tested on the saved runs and rejected, because the keyword layer would then
      override the classifier's reading (an education question became `potential`).
    - Any layer missing or failed → `incomplete`. The result keeps a flag if the other layer
      raised one; otherwise it is None (unknown) — NEVER `none_detected`.
    """
    layers = [rules, clf]
    if any(lyr is None or lyr.status != RunStatus.complete for lyr in layers):
        flagged = [lyr.result for lyr in layers if lyr is not None and lyr.result in FLAGS]
        if not flagged:
            return RunStatus.incomplete, None, False
        level = (flagged[0] if len(set(flagged)) == 1
                 else SafetyResult.unclear_review_needed)  # fmt: skip
        return RunStatus.incomplete, level, False
    if rules.result == clf.result:
        return RunStatus.complete, rules.result, False
    return RunStatus.complete, SafetyResult.unclear_review_needed, True


def screen_note(note: Note, client: ModelClient | None, *, retries: int = 1,
                system_prompt: str | None = None) -> ScreenResult:  # fmt: skip
    """Run both layers on one note and combine. `client=None` → classifier missing → incomplete."""
    r = rule_screen(note)
    c = classify(note, client, retries=retries, system_prompt=system_prompt) if client else None
    status, result, disagree = combine(r, c)
    return ScreenResult(
        note_id=note.note_id,
        hcp_id=note.hcp_id,
        speaker_role=note.speaker_role,
        available_at=note.available_at.isoformat(),
        status=status,
        result=result,
        disagreement=disagree,
        needs_review=status != RunStatus.complete or result in FLAGS,
        rules=r,
        classifier=c,
        prompt_version=PROMPT_VERSION if client else None,
    )


_RANK = {
    SafetyResult.none_detected: 0,
    SafetyResult.unclear_review_needed: 1,
    SafetyResult.potential_safety_information: 2,
}


def aggregate(
    results: list[tuple[RunStatus, SafetyResult | None]],
) -> tuple[RunStatus, SafetyResult | None]:
    """Several notes (e.g. everything visible before a visit) → one case-level answer.

    Highest flag wins. If any note's screen is incomplete and nothing is flagged, the answer is
    incomplete/unknown, not `none_detected`. An empty list means nothing was screened → incomplete.
    """
    if not results:
        return RunStatus.incomplete, None
    status = (RunStatus.complete if all(s == RunStatus.complete for s, _ in results)
              else RunStatus.incomplete)  # fmt: skip
    flags = [r for _, r in results if r in FLAGS]
    if flags:
        return status, max(flags, key=lambda r: _RANK[r])
    return (status, SafetyResult.none_detected) if status == RunStatus.complete else (status, None)
