"""Compliance check on the rep's own note: a free keyword aid, not a compliance review (Proposed, A45).

Industry mentor review, Dec 11: real CRM free text drifts (patient-level access status, comparative
claims, meals, coverage promises, off-label talk), and spotting that drift is a main reason companies
buy field-AI tools. This check reads the text the rep typed and returns coaching prompts with
compliant wording. It never blocks saving, never sends anything, never changes the safety result
(safety stays separate), and never ranks or scores a rep.

Policy basis: A45 (Proposed, company interaction policy to confirm). Reimbursement help and coverage
promises: OIG compliance guidance (S075; A2). Patient-level access status out of rep notes follows
R4 (reps never see PA status per patient; hub/FRM data stays walled off, BUSINESS_CASE §4).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .brand import Brand, load_brand


@dataclass(frozen=True)
class Prompt:
    category: str
    label: str
    matched: str  # the words that triggered it, verbatim from the note
    suggestion: str


_PATIENT = r"(?:the |a |her |his |this |that )?(?:new )?(?:patient|pt)(?:'s)?"

RULES: list[tuple[str, str, re.Pattern, str]] = [
    (
        "patient_access_status",
        "Patient-level access status",
        re.compile(
            r"\b(?:" + _PATIENT + r"\s+(?:has|had|got|is set to|has now|now has)\s+"
            r"(?:started|(?:her |his |the )?first fill|her first|been approved)"
            r"|" + _PATIENT + r"\s+(?:is\s+)?(?:set to start|has started|started treatment)"
            r"|(?:prior auth\w*|PA|coverage|benefits check)\s+(?:\w+\s+){0,6}?(?:came through|came back|"
            r"was approved|went through)\b[^.]{0,60}?\b(?:patient|pt)\b"
            r"|(?:first |the )fill\s+(?:is\s+)?(?:still\s+)?(?:stuck|on hold)"
            r"|(?:patient|pt)(?:'s)?\s+first fill\s+is\s+(?:stuck|on hold)"
            r")",
            re.I,
        ),
        "Keep CRM notes office-level: record that the office no longer needs (or still needs) access "
        "help. A patient's coverage or fill status stays with the access team (hub/FRM), not in your "
        "call notes.",
    ),
    (
        "comparative_claim",
        "Comparative or superiority claim",
        re.compile(
            r"\b(?:better than|superior to|safer than|more effective than|works better|beats|"
            r"outperforms?|worse than)\b",
            re.I,
        ),
        "Use only the approved materials for any comparison. Questions comparing efficacy or safety "
        "with another product go to Medical Information.",
    ),
    (
        "hospitality",
        "Meal, gift or hospitality",
        re.compile(
            r"\b(?:lunch|dinner|breakfast|coffee for|gift cards?|gifts?|tickets?|drinks)\b"
            r"(?![- ](?:and[- ]learn|program|talk))",
            re.I,
        ),
        "Follow your company's interactions policy for meals and items of value, and record them "
        "where that policy says.",
    ),
    (
        "coverage_promise",
        "Promise about coverage or outcomes",
        re.compile(
            r"\b(?:guarantee[sd]?|promised? (?:that )?(?:it|coverage|approval|the plan|they)|"
            r"will (?:definitely )?be (?:approved|covered)|(?:it|coverage) (?:is|will be) guaranteed)\b",
            re.I,
        ),
        "Don't promise coverage, approval or outcomes. Offer to connect the office with the access "
        "contact instead.",
    ),
    (
        "off_label",
        "Off-label discussion",
        re.compile(
            r"\b(?:off[- ]label|unapproved (?:use|dose|indication)|not (?:yet )?approved for)\b",
            re.I,
        ),
        "Don't discuss uses outside the label. An unsolicited question goes to Medical Information.",
    ),
]


def _competitor_claim(text: str, brand: Brand) -> re.Match | None:
    if not brand.competitors:
        return None
    names = "|".join(re.escape(c) for c in brand.competitors)
    own = "|".join(re.escape(x) for x in (brand.product, brand.generic))
    return re.search(
        rf"\b(?:{own})\b[^.]{{0,40}}\b(?:better|safer|stronger|more effective)\b[^.]{{0,25}}\b(?:{names})\b"
        rf"|\b(?:{names})\b[^.]{{0,40}}\b(?:worse|weaker|less effective)\b",
        text,
        re.I,
    )


# A sentence that reports someone's question ("he asked whether ribociclib works better than
# abemaciclib") is not the rep making a claim; the rep declining to compare is the right answer.
_QUESTION = re.compile(
    r"\b(?:asked|wondered|wanted to know|question|can't compare|cannot compare)\b", re.I
)
_SENT = re.compile(r"(?<!\bDr\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bMrs\.)(?<=[.!?])\s+")
_CLAIMS = {"comparative_claim", "coverage_promise", "off_label"}


def check(text: str, brand: Brand | None = None) -> list[Prompt]:
    """Coaching prompts for one note, at most one per category, in a fixed order."""
    brand = brand or load_brand()
    sentences = _SENT.split(text or "")
    out = []
    for cat, label, pat, suggestion in RULES:
        for sent in sentences:
            if cat in _CLAIMS and _QUESTION.search(sent):
                continue  # someone else's question, reported: not the rep's claim
            m = pat.search(sent)
            if cat == "comparative_claim" and m is None:
                m = _competitor_claim(sent, brand)
            if m:
                out.append(Prompt(cat, label, m.group(0).strip(), suggestion))
                break
    return out
