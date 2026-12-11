"""As-of loader for the context datasets (ROADMAP_V2 A1): calls, territory/plan/goals, formulary.

An *as-of join* answers "what did we know at `decision_at`?": every row has an `available_at` (when it
reached the company's systems), and only rows with `available_at <= decision_at` are returned — the same
no-future-leakage rule `pfna.retrieval` applies to notes. A call that happened yesterday but was synced
today is hidden yesterday; a payer policy posted in March is visible in March even if it takes effect
in April (and is marked "not yet in effect").

Scope follows BUSINESS_CASE R1: a rep sees only their own territory. Nothing here is inferred: a missing
call means "no call recorded", never "no contact", and calls carry no content.

Runtime code only. It never reads eval/ or imports the synthetic-data generator.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from pydantic import BaseModel, model_validator

from .retrieval import _rows, _visible

DEFAULT_SET = Path(__file__).resolve().parents[2] / "data/pilot/context/ctx_v3"


# ---------- row schemas (validated on load) ----------
class _Published(BaseModel):
    published_at: datetime
    available_at: datetime

    @model_validator(mode="after")
    def _available_after_published(self):
        if self.available_at < self.published_at:
            raise ValueError(f"{self}: available_at precedes published_at")
        return self


class Call(BaseModel):
    call_id: str
    rep_id: str
    hcp_id: str | None = None  # None = site-level (account) call, A5
    site_id: str
    occurred_at: datetime
    channel: str
    duration_min: int | None = None
    contact_role: str
    note_id: str | None = None
    origin: str
    available_at: datetime

    @model_validator(mode="after")
    def _available_after_occurred(self):
        if self.available_at < self.occurred_at:
            raise ValueError(f"{self.call_id}: available_at precedes occurred_at")
        return self


class Territory(_Published):
    territory_id: str
    territory_name: str
    region: str
    district_id: str
    district_name: str
    rep_id: str


class Alignment(_Published):
    hcp_id: str
    site_id: str
    territory_id: str


class PlanRow(_Published):
    cycle: str
    month_start: str
    month_end: str
    rep_id: str
    territory_id: str
    hcp_id: str
    site_id: str
    planned_calls_per_month: int


class Forecast(_Published):
    cycle: str
    month: str
    district_id: str
    metric: str
    unit: str
    forecast: int


class Goal(_Published):
    cycle: str
    month: str
    territory_id: str
    rep_id: str
    metric: str
    unit: str
    goal: int
    allocation_share: float
    district_forecast: int


class PayerShare(_Published):
    region: str
    payer_id: str
    lives_share: float


class Policy(_Published):
    policy_id: str
    payer_id: str
    region: str
    version: int
    effective_from: date
    effective_to: date
    pa_required: bool
    criteria_themes: str | None = None
    initial_auth_months: int | None = None
    reauth_max_total_months: int | None = None
    specialty_pharmacy_required: bool | None = None
    basis: str

    def in_effect(self, on: date) -> bool:
        return self.effective_from <= on <= self.effective_to


@dataclass
class ContextData:
    calls: list[Call]
    territories: list[Territory]
    alignment: list[Alignment]
    call_plan: list[PlanRow]
    forecast: list[Forecast]
    goals: list[Goal]
    payers: dict[str, dict]
    payer_mix: list[PayerShare]
    policies: list[Policy]


def load_context(set_dir: Path = DEFAULT_SET) -> ContextData:
    set_dir = Path(set_dir)

    def rows(name, model):
        return [model(**r) for r in _rows(set_dir / f"{name}.csv")]

    return ContextData(
        calls=rows("calls", Call),
        territories=rows("territories", Territory),
        alignment=rows("alignment", Alignment),
        call_plan=rows("call_plan", PlanRow),
        forecast=rows("forecast", Forecast),
        goals=rows("goals", Goal),
        payers={r["payer_id"]: r for r in _rows(set_dir / "payers.csv")},
        payer_mix=rows("payer_mix", PayerShare),
        policies=rows("formulary_policies", Policy),
    )


def as_of(rows: list, decision_at: datetime) -> list:
    """The no-future-leakage rule, same as pfna.retrieval: keep rows with available_at <= decision_at."""
    return [r for r in rows if r.available_at <= decision_at]


# ---------- views ----------
@dataclass
class HcpContext:
    decision_at: datetime
    hcp_id: str
    site_id: str
    territory: Territory | None = None
    calls: list[Call] = field(default_factory=list)  # oldest first, incl. site-level calls (A5)
    plan: PlanRow | None = None  # the plan row for the cycle in force at decision_at, if published
    policies: list[Policy] = field(default_factory=list)  # visible policies for the HCP's region
    payer_mix: list[PayerShare] = field(default_factory=list)

    @property
    def last_call(self) -> Call | None:
        return self.calls[-1] if self.calls else None

    def policies_in_effect(self) -> list[Policy]:
        return [p for p in self.policies if p.in_effect(self.decision_at.date())]

    def pa_lives_share(self) -> float | None:
        """Share of the region's lives under a PA-required policy in effect at decision_at (as known then)."""
        if not self.payer_mix:
            return None
        pa = {p.payer_id for p in self.policies_in_effect() if p.pa_required}
        return round(sum(m.lives_share for m in self.payer_mix if m.payer_id in pa), 6)


@dataclass
class RepContext:
    decision_at: datetime
    rep_id: str
    territory: Territory | None = None
    plan: list[PlanRow] = field(default_factory=list)
    goals: list[Goal] = field(default_factory=list)
    calls: list[Call] = field(default_factory=list)


def _cycle_rows(rows: list[PlanRow], on: date) -> list[PlanRow]:
    m = on.strftime("%Y-%m")
    return [r for r in rows if r.month_start <= m <= r.month_end]


def territory_of_hcp(ctx: ContextData, hcp_id: str, decision_at: datetime) -> Territory | None:
    al = [a for a in as_of(ctx.alignment, decision_at) if a.hcp_id == hcp_id]
    if not al:
        return None
    return next(
        (t for t in as_of(ctx.territories, decision_at) if t.territory_id == al[-1].territory_id),
        None,
    )


def context_for_hcp(
    ctx: ContextData,
    *,
    hcp_id: str,
    site_id: str,
    decision_at: datetime,
    include_site_level: bool = True,
) -> HcpContext:
    """Everything the company knew about this HCP's calls, plan and payer landscape at decision_at."""
    terr = territory_of_hcp(ctx, hcp_id, decision_at)
    calls = sorted(
        (c for c in as_of(ctx.calls, decision_at)
         if _visible(c, hcp_id, site_id, include_site_level)),
        key=lambda c: (c.occurred_at, c.call_id),
    )  # fmt: skip
    plan = [p for p in _cycle_rows(as_of(ctx.call_plan, decision_at), decision_at.date())
            if p.hcp_id == hcp_id]  # fmt: skip
    region = terr.region if terr else None
    pols = [p for p in as_of(ctx.policies, decision_at) if p.region == region]
    mix = [m for m in as_of(ctx.payer_mix, decision_at) if m.region == region]
    return HcpContext(decision_at, hcp_id, site_id, terr, calls, plan[-1] if plan else None,
                      sorted(pols, key=lambda p: (p.payer_id, p.version)), mix)  # fmt: skip


def context_for_rep(ctx: ContextData, *, rep_id: str, decision_at: datetime) -> RepContext:
    """A rep's own territory, current call plan, goals and calls as known at decision_at (R1 scope)."""
    terr = next((t for t in as_of(ctx.territories, decision_at) if t.rep_id == rep_id), None)
    if terr is None:
        return RepContext(decision_at, rep_id)
    plan = [p for p in _cycle_rows(as_of(ctx.call_plan, decision_at), decision_at.date())
            if p.territory_id == terr.territory_id]  # fmt: skip
    goals = [g for g in as_of(ctx.goals, decision_at) if g.territory_id == terr.territory_id]
    calls = [c for c in as_of(ctx.calls, decision_at) if c.rep_id == rep_id]
    return RepContext(decision_at, rep_id, terr, plan, sorted(goals, key=lambda g: g.month),
                      sorted(calls, key=lambda c: (c.occurred_at, c.call_id)))  # fmt: skip
