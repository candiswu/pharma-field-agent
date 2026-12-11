"""Visit prep (B2): the pre-call brief, ordered for a two-minute read (R4).

Safety first and separate, then 3 talking points (with their evidence), then open items (including anything that
arrived after the saved brief, shown inline: R6). Recap, questions, prescriptions and payer access
sit below in collapsed sections. Empty sections are hidden (R5).
"""

from __future__ import annotations

import common
import pandas as pd
import pfna_ui as ui
import streamlit as st

from pfna import followups as fu
from pfna.schemas import PreCallBrief

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

ui.header("Visit prep", "What to cover with this doctor, from your own notes.")
hcp_id = common.pick_hcp()
if hcp_id is None:
    st.stop()

try:
    view = fu.brief_view(user["rep_id"], hcp_id, now, ds, plan, runs)
except PermissionError:  # defense in depth: the selector only offers the rep's own HCPs
    st.error("This doctor is not on your call plan.")
    st.stop()

checked = view.checked
brief = checked.result if checked and checked.ok else None
hcp = ds.hcps[hcp_id]
followups = fu.followups_for_hcp(hcp_id, now, ds, runs)

with ui.card("hcp"):
    ui.row(ui.name(hcp["hcp_name"]), ui.meta(f"{hcp['specialty']} · {hcp['site_name']}"))
    if brief is not None:
        st.caption(f"Brief prepared {common.fmt_day(checked.run.decision_at)} · quotes re-checked")
    elif checked is None:
        st.caption(f"No saved brief on or before {common.fmt_day(now)}.")

if brief is None:
    if checked is not None:
        st.warning(
            "The saved brief is **incomplete** (it failed validation or re-checking), so it is not "
            "shown. This does not mean there is nothing to do: the open items below come from "
            "your notes."
        )
    common.safety_unavailable("no valid saved brief")
else:
    assert isinstance(brief, PreCallBrief)
    # Safety first and separate: a commercial item never replaces it.
    common.show_safety(brief.safety, ds, where="records up to the brief date")

    # Mentor, Dec 4: three talking points, and the rep can open the evidence behind them.
    st.subheader("3 talking points")
    if brief.discussion_objectives:
        st.markdown(
            "\n".join(
                f"{i}. {common.esc(o)}" for i, o in enumerate(brief.discussion_objectives[:3], 1)
            )
        )
        ev = [e for oi in brief.outstanding_items for e in oi.evidence] + list(brief.recap_evidence)
        if ev:
            with st.expander("Why these points: open the evidence", icon=":material/search:"):
                st.caption("The records the brief is built on, quoted word for word.")
                common.show_evidence(common.evidence_views(ev, ds))
        st.caption(
            "Use only MLR-approved materials and on-label messages. These points are what to "
            "follow up on, not words to say to the doctor."
        )
    else:
        st.caption("None proposed.")

# Open items: the brief's own, plus anything newer (R6) checked with the same rules as Today.
st.subheader("Open items")
shown_any = False
if brief is not None:
    for n_oi, oi in enumerate(brief.outstanding_items):
        shown_any = True
        status = (
            common.STATUS_LABEL.get(oi.known_status.value, oi.known_status.value)
            if oi.known_status
            else "status unknown"
        )
        with ui.card(f"oi-{n_oi}"):
            ui.row(ui.chip(status, "gray"))
            st.markdown(common.esc(oi.description))
            if oi.uncertainty:
                st.caption(f"Unknown: {oi.uncertainty}")
            with st.expander("Why"):
                common.show_evidence(common.evidence_views(oi.evidence, ds))
newer = [i for i in followups.items if i.source == "rule_based"]
since = "New since the brief" if brief is not None else "From your notes"
for n_new, item in enumerate(newer):
    shown_any = True
    if item.urgency == fu.Urgency.safety:  # D2: safety is a banner, never an item row
        st.error(
            f"**Safety** · {since.lower()} · {item.age_days} days  \n{common.esc(item.reason)}  \n"
            "Follow your company's drug-safety process. This is not a sales to-do.",
            icon=":material/health_and_safety:",
        )
        with st.expander("Why: safety evidence"):
            common.show_evidence(item.evidence)
        continue
    with ui.card(f"new-{n_new}"):
        ui.row(
            ui.chip(since, "amber"),
            ui.chip(fu.URGENCY_LABEL[item.urgency], "gray"),
            ui.meta(f"{item.age_days} days"),
        )
        st.markdown(common.esc(item.reason))
        with st.expander("Why"):
            if item.uncertainty:
                st.caption(f"Unknown: {item.uncertainty}")
            common.show_evidence(item.evidence)
if not shown_any:
    st.caption("None documented.")
if brief is not None and view.newer_records and not newer:
    st.caption(
        f"{len(view.newer_records)} record(s) arrived after this brief; none of them opens a new "
        "item by the rules."
    )

if brief is not None:
    common.feedback(f"brief-{checked.run.run_id}", "brief")

st.subheader("Background")
if brief is not None:
    with st.expander("Recap of past visits", expanded=False):
        st.markdown(common.esc(brief.recap))
        if brief.recap_evidence:
            st.caption("Evidence")
            common.show_evidence(common.evidence_views(brief.recap_evidence, ds))
    if brief.clarification_questions:
        with st.expander(f"Questions to clarify ({len(brief.clarification_questions)})"):
            st.markdown("\n".join(f"- {common.esc(q)}" for q in brief.clarification_questions))

access = fu.payer_access(user["rep_id"], hcp_id, now, ds, plan, common.context())
if access.policies:
    pa = [p for p in access.policies if p.pa_required and p.in_effect]
    themes = sorted({c.replace("_", " ") for p in pa for c in p.criteria})
    share = f"{access.pa_lives_share:.0%}" if access.pa_lives_share is not None else "some"
    title = f"Payer access · {share} of lives need prior authorization"
    with st.expander(title):
        st.markdown(
            f"In the **{access.region}** region, about **{share}** of covered lives are in plans "
            f"that require prior authorization (PA) for {common.product()} today."
            + (f" Common criteria: {', '.join(themes)}." if themes else "")
        )
        rows = []
        for p in access.policies:
            when = "" if p.in_effect else f" from {common.fmt_day(p.effective_from)}"
            rows.append(
                {
                    "Payer": p.payer_name,
                    "Type": p.channel.replace("_", " "),
                    "Share of lives": p.lives_share,
                    "PA": ("PA required" if p.pa_required else "No PA") + when,
                    "Criteria": ", ".join(c.replace("_", " ") for c in p.criteria) or "—",
                    "Approval (months)": p.initial_auth_months,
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
            "Plan-level policies only (fictional payers); never any patient's coverage. If the "
            "office raises a PA problem, offer the access & reimbursement contact (A2)."
        )

trend = fu.rx_trend(hcp_id, now)
# CDK4/6 class total and the competing product by itself (brand_v4 on; A9, mentor S059)
klass = fu.rx_trend(hcp_id, now, measure="class_trx")
abema = fu.rx_trend(hcp_id, now, measure="abemaciclib_trx")
if trend.points:
    with st.expander(f"Prescriptions · data as of {trend.as_of_month}"):
        df = pd.DataFrame(trend.points, columns=["month", "Kisqali TRx"]).set_index("month")
        if klass.points:
            c3 = pd.Series(dict(klass.points)).iloc[-3:].sum()
            k3 = df["Kisqali TRx"].iloc[-3:].sum()
            st.metric("Kisqali share of this doctor's CDK4/6 prescriptions, last 3 months",
                      f"{k3 / c3:.0%}" if c3 else "–")  # fmt: skip
            if abema.points:
                df["Abemaciclib TRx"] = pd.Series(dict(abema.points))
            st.line_chart(df, height=180, color=["#5B6B7A", "#9A5B4F"][: len(df.columns)])
        else:
            st.bar_chart(df, height=160, color="#5B6B7A")
        st.caption(
            f"Total prescriptions, {trend.source_label}, published "
            f"{common.fmt_day(trend.published_at)}. Context only: never used to order your work. "
            "A trend only: don't quote the numbers to the doctor or read a patient event into a change (A9)."
            + (
                " The adjuvant CDK4/6 class is Kisqali plus abemaciclib. Competitor volume is context for "
                "your planning, never for comparative claims (approved messaging only). Synthetic data (A13)."
                if klass.points
                else ""
            )
        )

common.how_it_works(
    [
        "The brief is read from a saved run; every quote is re-checked word for word against your "
        "notes before it is shown. A brief that fails is marked incomplete, never 'nothing to do'.",
        "Only records you could see by 8:00 on the demo day are used. Items that arrived after "
        "the brief are checked with the same rules as Today and shown as *New since the brief*.",
        "The safety result is separate from the objectives and is never replaced by them.",
        "Prescription data here is synthetic and monthly, about two weeks behind (A13); real syndicated data "
        "is refreshed weekly (A9). It is context only.",
        "Payer access is plan-level (fictional payers; criteria modeled on one public commercial "
        "policy whose Jan–Jun 2026 version is unconfirmed). Reps never see patient-level PA status.",
        "The assistant never writes messages to doctors; use only MLR-approved materials. No "
        "approved resource library is in the prototype data yet, so none is named.",
        f"Prompt version of this brief: {checked.run.prompt_version or '?'}."
        if checked
        else "No saved brief for this date.",
    ]
)
