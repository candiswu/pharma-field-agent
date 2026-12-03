"""Pre-call brief (B2): recap, outstanding items, ≤3 objectives, questions, evidence, separate
safety result, and the Rx trend with its "data as of" date."""

from __future__ import annotations

import common
import pandas as pd
import streamlit as st

from pfna import followups as fu
from pfna.brand import load_brand
from pfna.schemas import PreCallBrief

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

st.title("Pre-call brief")
hcp_id = common.pick_hcp()
if hcp_id is None:
    st.stop()

try:
    view = fu.brief_view(user["rep_id"], hcp_id, now, ds, plan, runs)
except PermissionError:  # defense in depth: the selector only offers the rep's own HCPs
    st.error("This HCP is not on your call plan.")
    st.stop()

checked = view.checked
brief = checked.result if checked and checked.ok else None

if brief is None:
    if checked is None:
        st.info(f"No saved brief exists for this HCP on or before {common.fmt_day(now)}.")
    else:
        st.warning(
            "The saved brief is **incomplete** (it failed validation or re-checking), so it is not "
            "shown. This does not mean there is nothing to do: see Today's follow-ups and the notes."
        )
    common.safety_unavailable("no valid saved brief")
else:
    assert isinstance(brief, PreCallBrief)
    st.caption(
        f"Brief prepared for {common.fmt_day(checked.run.decision_at)} · prompt "
        f"{checked.run.prompt_version or '?'} · every quote re-checked word for word"
    )
    # Safety first and separate: a commercial item never replaces it.
    common.show_safety(brief.safety, ds, where="records up to the brief date")

    if view.newer_records:
        st.warning(
            f"{len(view.newer_records)} record(s) arrived after this brief and are not reflected: "
            f"{', '.join(view.newer_records)}. Check After-call results and Today's follow-ups."
        )

    st.subheader("Recap")
    st.markdown(common.esc(brief.recap))
    if brief.recap_evidence:
        with st.expander("Recap evidence"):
            common.show_evidence(common.evidence_views(brief.recap_evidence, ds))

    st.subheader("Outstanding items")
    if not brief.outstanding_items:
        st.caption("None documented. Missing history stays unknown.")
    for oi in brief.outstanding_items:
        with st.container(border=True):
            status = (
                common.STATUS_LABEL.get(oi.known_status.value, oi.known_status.value)
                if oi.known_status
                else "unknown"
            )
            st.markdown(f"{common.esc(oi.description)}  \n**Known status:** {status}")
            if oi.uncertainty:
                st.caption(f"Unknown: {oi.uncertainty}")
            with st.expander("Evidence"):
                common.show_evidence(common.evidence_views(oi.evidence, ds))

    st.subheader("Objectives for this visit")
    if brief.discussion_objectives:
        for i, o in enumerate(brief.discussion_objectives[:3], 1):
            st.markdown(f"{i}. {common.esc(o)}")
    else:
        st.caption("None proposed.")

    if brief.clarification_questions:
        st.subheader("Questions to clarify")
        for q in brief.clarification_questions:
            st.markdown(f"- {common.esc(q)}")

st.subheader("Prescriptions (context only)")
trend = fu.rx_trend(hcp_id, now)
if trend.points:
    df = pd.DataFrame(trend.points, columns=["month", "TRx"]).set_index("month")
    st.line_chart(df, height=140)
    st.caption(
        f"Data as of {trend.as_of_month} (published {common.fmt_day(trend.published_at)}; monthly, "
        "about 2 weeks' lag). Total prescriptions for this prescriber, "
        f"{trend.source_label}. Context only: never used to order your follow-ups. "
        "Read it as a trend: small monthly counts are noisy. Don't quote these numbers to the HCP, and "
        "don't read a patient event (a stop, a side effect, a coverage outcome) into a change (A9)."
    )
else:
    st.caption("No prescription data published for this prescriber as of this date.")

st.subheader("Payer access in this area (plan-level)")
access = fu.payer_access(user["rep_id"], hcp_id, now, ds, plan, common.context())
if not access.policies:
    st.caption("No payer policy data visible for this HCP's region on this date.")
else:
    if access.pa_lives_share is not None:
        st.markdown(
            f"In the **{access.region}** region, about **{access.pa_lives_share:.0%}** of covered "
            f"lives are in plans that require prior authorization (PA) for {load_brand().product} "
            "today."
        )
    rows = []
    for p in access.policies:
        if p.pa_required:
            pa = "PA required" + (
                "" if p.in_effect else f" from {common.fmt_day(p.effective_from)}"
            )
        else:
            pa = "No PA" + ("" if p.in_effect else f" from {common.fmt_day(p.effective_from)}")
        rows.append(
            {
                "Payer": p.payer_name,
                "Type": p.channel.replace("_", " "),
                "Share of lives": p.lives_share,
                "PA": pa,
                "Criteria themes": ", ".join(c.replace("_", " ") for c in p.criteria) or "—",
                "Initial approval (months)": p.initial_auth_months,
                "Specialty pharmacy": {True: "required", False: "no"}.get(
                    p.specialty_pharmacy_required, "—"
                ),
            }
        )
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch",
        column_config={"Share of lives": st.column_config.NumberColumn(format="percent")},
    )
    st.caption(
        "Plan-level policies only, as published in the (fictional) formulary database by this "
        "date. Nothing here is about any patient's coverage: reps never see patient-level PA status. "
        "If the office raises a PA problem, offer the access & reimbursement contact (A2). PA "
        "criteria are modeled on one public commercial policy whose Jan–Jun 2026 version is "
        "unconfirmed; fictional payers."
    )

st.subheader("Approved resources")
st.caption(
    "No approved resource library is in the prototype data yet, so none is named. "
    "The assistant never writes messages to HCPs; use only MLR-approved materials."
)
