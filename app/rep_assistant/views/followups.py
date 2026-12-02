"""Today's follow-ups (B1): HCPs on your call plan with documented, time-sensitive open items."""

from __future__ import annotations

import common
import streamlit as st

from pfna import followups as fu

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

st.title("Today's follow-ups")
st.caption(
    f"{common.fmt_day(now)}, 8:00 · only records you could see by then · your call plan only"
)

rows = fu.todays_followups(user["rep_id"], now, ds, plan, runs)

if not rows:
    st.success("No documented open items for the HCPs on your call plan as of this morning.")
    st.caption(
        "This means no open item is documented, not that nothing is pending. Missing history "
        "stays unknown."
    )

for row in rows:
    with st.container(border=True):
        top = row.top_urgency
        st.markdown(
            f"#### {common.esc(row.hcp_name)}\n"
            f"{common.esc(row.site_name)} · {common.URGENCY_ICON[top]} "
            f"**{fu.URGENCY_LABEL[top]}** · oldest open item {row.oldest_age} days"
        )
        # D2 (SPEC v1.13): safety items are a separate banner, never a to-do row (SPEC v1.6:
        # forwarding lives only in the safety result, apart from commercial actions).
        safety_items = [i for i in row.items if i.urgency == fu.Urgency.safety]
        todo_items = [i for i in row.items if i.urgency != fu.Urgency.safety]
        for item in safety_items:
            st.error(
                f"**Safety** · {item.age_days} days  \n{common.esc(item.reason)}  \n"
                "Follow your company's drug-safety process. This is not a sales to-do.",
                icon=":material/health_and_safety:",
            )
            with st.expander("Why: safety evidence"):
                if item.uncertainty:
                    st.caption(f"Unknown: {item.uncertainty}")
                common.show_evidence(item.evidence)
        if todo_items:
            st.markdown(f"**To-dos ({len(todo_items)})**")
        for item in todo_items:
            src = "saved brief" if item.source == "saved_brief" else "rule-based"
            status = (
                f" · status: {common.STATUS_LABEL.get(item.known_status, item.known_status)}"
                if item.known_status
                else ""
            )
            st.markdown(
                f"{common.URGENCY_ICON[item.urgency]} **{fu.URGENCY_LABEL[item.urgency]}** · "
                f"{item.age_days} days{status}  \n{common.esc(item.reason)}"
            )
            with st.expander(f"Why: evidence ({src})"):
                if item.uncertainty:
                    st.caption(f"Unknown: {item.uncertainty}")
                common.show_evidence(item.evidence)
        st.caption(f"Source: {row.source_note}")
        if st.button("Open pre-call brief", key=f"open-{row.hcp_id}", type="primary"):
            st.session_state["hcp_id"] = row.hcp_id
            st.switch_page("views/brief.py")

with st.expander("How this list is built"):
    st.markdown(
        "- **Who:** only HCPs on your own call plan. Nobody else's HCPs are loaded.\n"
        "- **Safety is not a to-do.** Unforwarded potential safety information (or a drug-safety "
        "request) shows as a red banner above the to-dos, never as a task to check off.\n"
        "- **Order:** HCPs with a safety banner first, then requests from the office (or your own "
        "promises) with no documented completion, then items waiting on another team "
        "(e.g. Medical Information). Within each, the oldest first.\n"
        "- **Not a ranking of HCP value.** Prescription data is never used to order this list.\n"
        "- **Where items come from:** the saved pre-call brief for each HCP (its quotes are "
        "re-checked word for word against your notes). Where there is no saved brief, or records "
        "arrived after it, these transparent rules are used:"
    )
    for r in fu.RULES:
        st.markdown(f"  - {common.esc(r)}")
    st.markdown(
        "- A drug-safety flag already forwarded to drug safety (per your follow-up log) is not "
        "a to-do here; drug safety owns it. It still shows on the pre-call brief."
    )
