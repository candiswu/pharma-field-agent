"""Data contracts (SPEC §5). Proposed minimum — finalize through worked examples.

Inputs: Note, FollowUpEvent. Outputs: PostInteractionResult, PreCallBrief, wrapped in RunRecord.
Enums are fixed vocabularies so the model can't invent new labels.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field, model_validator

# ---------- vocabularies ----------


class SpeakerRole(StrEnum):
    physician = "physician"
    nurse = "nurse"
    coordinator = "coordinator"
    navigator = "navigator"
    office_staff = "office_staff"
    pharmacist = (
        "pharmacist"  # pharmacist or in-house pharmacy staff, e.g. a technician (SPEC v1.18)
    )
    advanced_practice_provider = "advanced_practice_provider"  # NP or PA (same source)
    rep = "rep"  # e.g. a rep-recorded follow-up
    unknown = "unknown"


class ActionType(StrEnum):  # SPEC §6
    clarify_missing_information = "clarify_missing_information"
    plan_follow_up = "plan_follow_up"
    provide_requested_resource = "provide_requested_resource"
    request_medical_follow_up = "request_medical_follow_up"
    request_access_support = "request_access_support"
    check_existing_assistance = "check_existing_assistance"
    no_additional_action = "no_additional_action"


class StatusLevel(StrEnum):  # SPEC §5 — these are NOT interchangeable
    assistance_recommended = "assistance_recommended"
    request_submitted = "request_submitted"
    contact_made = "contact_made"
    request_addressed = "request_addressed"
    ultimate_outcome = "ultimate_outcome"


class SafetyResult(StrEnum):  # SPEC §7
    potential_safety_information = "potential_safety_information"
    unclear_review_needed = "unclear_review_needed"
    none_detected = "none_detected"


class HandledBy(StrEnum):  # A8 — who a proposed action is handed to
    rep = "rep"  # the rep can do it directly (e.g. schedule, deliver an approved resource)
    medical_information = "medical_information"
    msl = "msl"
    access_reimbursement = "access_reimbursement"  # FRM-type field role; includes financial needs
    # Hypothetical prototype pathway (A12, SPEC v1.8): practical oral-therapy education for office
    # staff. Not verified for Novartis/Kisqali; awaiting mentor review.
    clinical_educator = "clinical_educator"
    # "patient_support" removed (SPEC v1.8): financial patient support routes to access_reimbursement.
    # Drug safety is not a handler here: forwarding appears only in the separate safety result
    # (decision 2026-11-17, SPEC v1.6).


class MinimumCaseElement(StrEnum):  # A4 — minimum elements of a valid safety case (S015)
    identifiable_patient = "identifiable_patient"
    identifiable_reporter = "identifiable_reporter"
    suspect_product = "suspect_product"
    adverse_event = "adverse_event"


class RunStatus(StrEnum):
    complete = "complete"
    incomplete = "incomplete"  # execution/validation failure — never means "no action"


# ---------- runtime inputs ----------


class Note(BaseModel):
    note_id: str
    hcp_id: str | None = None  # None = site-level note (assumption A5)
    site_id: str
    rep_id: str
    speaker_role: SpeakerRole
    occurred_at: datetime
    available_at: datetime
    channel: str
    text: str

    @model_validator(mode="after")
    def _available_after_occurred(self):
        if self.available_at < self.occurred_at:
            raise ValueError(f"{self.note_id}: available_at precedes occurred_at")
        return self


class FollowUpEvent(BaseModel):
    event_id: str
    hcp_id: str | None = None
    site_id: str
    originating_record_id: str | None = None  # only when a real workflow would record it
    description: str
    status_level: StatusLevel | None = None
    occurred_at: datetime
    available_at: datetime
    information_source: str

    @model_validator(mode="after")
    def _available_after_occurred(self):
        if self.available_at < self.occurred_at:
            raise ValueError(f"{self.event_id}: available_at precedes occurred_at")
        return self


# ---------- model outputs ----------


class Evidence(BaseModel):
    record_id: str
    excerpt: str = Field(min_length=3, description="Verbatim text from the cited record")


class Finding(BaseModel):
    summary: str
    speaker_role: SpeakerRole
    evidence: list[Evidence] = Field(min_length=1)


class ProposedAction(BaseModel):
    action_type: ActionType
    recipient: str | None = None  # only when justified
    handled_by: HandledBy | None = (
        None  # A8; None when no handoff applies (e.g. no additional action)
    )
    timing: str | None = None  # only when supported by evidence
    rationale: str
    evidence: list[Evidence] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list, description="A# IDs relied on")


class SafetyScreen(BaseModel):
    result: SafetyResult
    evidence: list[Evidence] = Field(default_factory=list)
    product_or_event_as_documented: str | None = None
    missing_details: list[str] = Field(default_factory=list)
    proposed_pathway: str | None = None
    minimum_elements_documented: list[MinimumCaseElement] = Field(
        default_factory=list,
        description="A4: which minimum case elements the records document; the rest are missing",
    )

    @model_validator(mode="after")
    def _flag_needs_evidence(self):
        if self.result != SafetyResult.none_detected and not self.evidence:
            raise ValueError("a safety flag must cite evidence")
        return self


class PostInteractionResult(BaseModel):
    findings: list[Finding]
    proposed_actions: list[ProposedAction] = Field(min_length=1)
    missing_information: list[str] = Field(default_factory=list)
    safety: SafetyScreen  # required, separate from actions


class OutstandingItem(BaseModel):
    description: str
    known_status: StatusLevel | None = None  # None = unknown
    uncertainty: str | None = None
    evidence: list[Evidence] = Field(min_length=1)


class PreCallBrief(BaseModel):
    recap: str
    recap_evidence: list[Evidence] = Field(default_factory=list)
    outstanding_items: list[OutstandingItem] = Field(default_factory=list)
    discussion_objectives: list[str] = Field(default_factory=list, max_length=3)
    clarification_questions: list[str] = Field(default_factory=list)
    safety: SafetyScreen


class RunRecord(BaseModel):
    """Everything saved for one run — including failures (SPEC §4 step 6–7)."""

    run_id: str
    mode: str
    hcp_id: str | None
    decision_at: datetime
    status: RunStatus
    result: PostInteractionResult | PreCallBrief | None = None
    raw_output: str
    validation_errors: list[str] = Field(default_factory=list)
    input_record_ids: list[str]
    prompt_version: str | None = None
    schema_version: str = "0.1"
    model_id: str | None = None
    model_settings: dict = Field(default_factory=dict)
    usage: dict = Field(default_factory=dict)
    estimated_cost_usd: float | None = None
    latency_s: float | None = None
