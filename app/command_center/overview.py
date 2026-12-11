"""Overview: the landing page after sign-in, written for business stakeholders (mentor, Dec 4).

Top: four plain numbers (call records, safety items and the 24-hour target, revenue at risk, value
protected). Then "What to act on": at most a few concrete items. Then one card per page the role
may open. Data quality and lineage are the platform owner's job (AI operations), not shown here."""

from datetime import datetime

import streamlit as st
from cc_common import PAGE_ROLES, ROLES, current_role, footer, page_setup, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    access_issues,
    batch_stats,
    dollar_defaults,
    latest_case_runs,
    load_insights,  # noqa: E402
    notes_meta,
    revenue_at_risk,
    safety_demo_as_of,
    safety_worklist,
    screen_notes,
    territory_of,
    value_protected,
)

from pfna.insights import latest_run

role = current_role()
page_setup(
    "Overview",
    f"Signed in as {ROLES[role]}. Start with what needs action, then open your pages.",
    section="PFNA Field Insights Hub",
)

END = datetime(2026, 6, 30, 23, 59)  # end of the fictional pilot period
SAFETY_DAY = (
    safety_demo_as_of()
)  # the safety queue's default clock: Apr 13, or a newer live note's day
run_dir = latest_run(INSIGHTS_RUNS)
ins = load_insights(run_dir) if run_dir else None


def _kpis() -> None:
    """Mentor, Dec 4: what a business stakeholder wants first: records, safety, dollars."""
    from pfna import crm

    n_hist = len(notes_meta())
    n_live = len(crm.live_notes())
    items = safety_worklist(latest_case_runs(), screen_notes(), END)
    judged = [i for i in items if i["state"] in ("forwarded_on_time", "forwarded_late", "overdue")]
    on_time = sum(1 for i in judged if i["state"] == "forwarded_on_time")
    d = dollar_defaults()
    value, rate = float(d["value_per_patient_usd"]), float(d["abandon_rate"])
    n_open = n_resolved = 0
    if ins:
        issues = access_issues(ins, as_of=END, territories=territory_of(END))
        n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
        n_resolved = sum(1 for i in issues if i.status == "resolved_per_office")
    with ui.card("ov-kpis"):
        k = st.columns(4)
        k[0].metric("Call records", f"{n_hist + n_live}", help="Pilot notes plus live notes.")
        k[1].metric(
            "Safety items",
            len(items),
            f"{on_time} of {len(judged)} forwarded within one business day" if judged else None,
            delta_color="off",
        )
        k[2].metric("Revenue at risk", f"${revenue_at_risk(n_open, rate, value):,.0f}",
                    f"{n_open} open access issues", delta_color="off")  # fmt: skip
        k[3].metric("Value protected", f"${value_protected(n_resolved, rate, value):,.0f}",
                    f"{n_resolved} resolved per office", delta_color="off")  # fmt: skip
        st.caption(
            f"Pilot period, as of Jun 30. Dollar figures are estimates: open access issues × "
            f"{rate:.0%} chance a patient never starts × ${value / 1000:,.0f}k lifetime value per "
            "patient (list price). The pilot notes include more safety cases than real field notes "
            "(about 1 in 100) so the safety workflow can be shown."
        )


def _actions() -> list[tuple[str, str, str]]:
    """'What to act on': (page key, text, page path). Only items the role may open."""
    from pfna import crm

    out = []
    # Same day as the safety queue opens on, so the numbers match after "Open".
    items = safety_worklist(latest_case_runs(), screen_notes(), SAFETY_DAY)
    late = [i for i in items if i["state"] == "overdue"]
    recent = [i for i in late if (SAFETY_DAY - i["due"]).days <= 7]
    review = [i for i in items if i["state"] in ("review", "incomplete")]
    if late or review:
        lead = (
            f"{len(recent)} report(s) from the past week are past the one-business-day target"
            + (
                f" ({len(late) - len(recent)} older ones also open)"
                if len(late) > len(recent)
                else ""
            )
            if recent
            else f"{len(late)} report(s) past the one-business-day target"
        )
        out.append((
            "drug_safety",
            f"**Drug safety, {SAFETY_DAY:%a %b} {SAFETY_DAY.day}:** {lead}, with no forward on "
            f"record; {len(review)} waiting for a person to decide.",
            "pages/3_Drug_safety_queue.py",
        ))  # fmt: skip
    if ins:
        d = dollar_defaults()
        per = float(d["abandon_rate"]) * float(d["value_per_patient_usd"])
        issues = access_issues(ins, as_of=END, territories=territory_of(END))
        by_t: dict[str, int] = {}
        for i in issues:
            if i.status in OPEN_STATUSES:
                by_t[i.territory] = by_t.get(i.territory, 0) + 1
        for t, n in sorted(by_t.items(), key=lambda x: -x[1])[:2]:
            out.append((
                "field_leadership",
                f"**Access support:** {t} has {n} open or unknown access issue(s), about "
                f"${n * per:,.0f} at risk. Send the access & reimbursement contact there first.",
                "pages/2_Field_leadership.py",
            ))  # fmt: skip
    from pfna.insights import Threshold

    g = _grow(Threshold())
    if g and g["kisqali_new_share"] is not None:
        out.append((
            "segments",
            f"**Grow segment:** {g['doctors']} doctors write {g['volume_share']:.0%} of CDK4/6 "
            f"prescriptions, but Kisqali has {g['kisqali_new_share']:.0%} of their new patients. "
            "See what reps hear from them and where support should go.",
            "pages/9_HCP_segments.py",
        ))  # fmt: skip
    rs = crm.review_summary()
    if rs.get("pending"):
        out.append((
            "data_review",
            f"**Field data review:** {rs['pending']} new note(s) need a person's check "
            "(the AI was unsure about them).",
            "pages/8_Field_data_review.py",
        ))  # fmt: skip
    return [a for a in out if role in PAGE_ROLES[a[0]]]


def _safety() -> str:
    w = safety_worklist(latest_case_runs(), screen_notes(), SAFETY_DAY)
    late = sum(1 for i in w if i["state"] == "overdue")
    due = sum(1 for i in w if i["state"] == "due")
    return f"{late} past target · {due} due today ({SAFETY_DAY:%b} {SAFETY_DAY.day})"


def _access() -> str:
    if not ins:
        return "Field insights not ready yet"
    issues = access_issues(ins, as_of=END, territories=territory_of(END))
    n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
    return f"{n_open} open or unknown access issues (Jun 30)"


def _brand() -> str:
    if not ins:
        return "Field insights not ready yet"
    return f"{ins['usage']['notes']} notes analysed · {len(ins['themes'])} topic mentions"


def _segments() -> str:
    from pfna.insights import Threshold

    g = _grow(Threshold())
    return (
        f"Grow: {g['doctors']} doctors, {g['volume_share']:.0%} of CDK4/6 volume"
        if g
        else "No Grow doctors yet"
    )


def _grow(threshold) -> dict | None:
    if not ins:
        return None
    from cc_data import segment_summary

    rows = segment_summary(END, ins, threshold)["segments"]
    return next((r for r in rows if r["segment"] == "Grow"), None)


def _review() -> str:
    from pfna import crm

    return f"{crm.review_summary()['pending']} notes need a person"


def _ops() -> str:
    stats = [b for b in batch_stats() if b.get("mean_cost_usd") is not None]
    return f"${stats[-1]['mean_cost_usd']:.3f} per case, latest batch" if stats else "No runs yet"


CARDS = [
    ("drug_safety", "pages/3_Drug_safety_queue.py", "Safety queue",
     "Is each field-sourced report complete and forwarded on time?", _safety),
    ("field_leadership", "pages/2_Field_leadership.py", "Field leadership",
     "Where should access support go first, next to each territory's goal gap?", _access),
    ("brand_insights", "pages/1_Brand_insights.py", "Brand insights",
     "Which access barriers, questions and competitor mentions recur?", _brand),
    ("segments", "pages/9_HCP_segments.py", "HCP segments",
     "Which groups of doctors hold the opportunity, and what support does each need?", _segments),
    ("data_review", "pages/8_Field_data_review.py", "Field data review",
     "Is the AI's reading right on the notes it was not sure about?", _review),
    ("ai_ops", "pages/4_AI_operations.py", "Cost and scale",
     "What would PFNA cost for N reps, and how fast is it?", _ops),
    ("quality", "pages/5_Quality.py", "Quality",
     "May a new prompt or model version become the default?", None),
    ("lineage", "pages/6_Lineage.py", "Data lineage",
     "Which rule and dated source sit behind a number?", None),
]  # fmt: skip

try:
    _kpis()
except Exception:  # noqa: BLE001 - a missing file must not break the landing page
    st.info("Headline numbers are not available right now. The pages below still work.")

st.subheader("What to act on")
try:
    acts = _actions()
except Exception:  # noqa: BLE001
    acts = []
if acts:
    for _key, text, path in acts:
        c1, c2 = st.columns([5, 1], vertical_alignment="center")
        c1.markdown(text)
        c2.page_link(path, label="Open", icon=":material/arrow_forward:")
else:
    st.success("Nothing needs action for your role right now.")

st.subheader("Your pages")
mine = [c for c in CARDS if role in PAGE_ROLES[c[0]]]
for start in range(0, len(mine), 3):
    cols = st.columns(3)
    for col, (key, path, title, question, headline) in zip(
        cols, mine[start : start + 3], strict=False
    ):
        with col, ui.card(f"ov-{key}"):
            st.markdown(f"**{title}**")
            st.caption(question)
            if headline:
                try:
                    st.markdown(ui.chip(headline(), "gray"), unsafe_allow_html=True)
                except Exception:  # noqa: BLE001 - a missing file must not break the landing page
                    st.caption("Number unavailable.")
            st.page_link(path, label="Open", icon=":material/arrow_forward:")

st.caption(
    "Back office only. Field reps use the separate Rep Assistant and cannot sign in here. "
    "Managers and brand teams never see note text."
)
footer()
