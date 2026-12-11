"""Today (B1): HCPs on your call plan with documented, time-sensitive open items.

Built for a 30-second read on a phone: one card per doctor, safety banner first (D2), then to-dos
the rep can mark done / handed off / waiting (R2, session-only demo store).
"""

from __future__ import annotations

import common
import pfna_ui as ui
import streamlit as st

from pfna import crm
from pfna import followups as fu

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

rows = fu.todays_followups(user["rep_id"], now, ds, plan, runs)
marks = common.todo_marks()

n_safety = sum(1 for r in rows for i in r.items if i.urgency == fu.Urgency.safety)
todos = [i for r in rows for i in r.items if i.urgency != fu.Urgency.safety]
n_left = sum(1 for i in todos if common.todo_key(i) not in marks)

ui.header(
    "Today",
    f"Good morning, {user['display_name']} · "
    + (
        f"{len(rows)} doctor{'s' if len(rows) != 1 else ''} with open items"
        if rows
        else "all clear"
    ),
    eyebrow=f"{now:%A}, {common.fmt_day(now)}",
)

if rows:
    parts = []
    if n_safety:
        parts.append(ui.chip(f"{n_safety} safety", "red"))
    parts.append(ui.chip(f"{n_left} to-do{'s' if n_left != 1 else ''} left", "gray"))
    if len(todos) - n_left:
        parts.append(ui.chip(f"{len(todos) - n_left} marked", "green"))
    ui.row(*parts)
    st.write("")
else:
    st.success("No documented open items for the doctors on your call plan as of this morning.")
    st.caption("No open item is documented; that doesn't prove nothing is pending.")


def _set_mark(key: str, item: fu.OpenItem) -> None:
    """Runs only when the rep taps a mark, before the page re-renders (R2). Saved in the CRM."""
    common.save_mark(key, item, st.session_state.get(f"mark-{key}") or None)


TONE = {
    fu.Urgency.safety: "red",
    fu.Urgency.office_request: "amber",
    fu.Urgency.awaiting_other_team: "gray",
}

for row in rows:
    with ui.card(f"hcp-{row.hcp_id}"):
        top = row.top_urgency
        # Mentor, Dec 4: click the doctor to see what is happening, then talk it through.
        if st.button(
            f"**{row.hcp_name}**",
            key=f"name-{row.hcp_id}",
            type="tertiary",
            icon=":material/person:",
            help="Open this doctor's visit prep: safety, 3 talking points, open items.",
        ):
            st.session_state["hcp_id"] = row.hcp_id
            st.switch_page("views/brief.py")
        ui.row(ui.meta(row.site_name), ui.chip(fu.URGENCY_LABEL[top], TONE[top]))
        st.caption(f"Oldest open item {row.oldest_age} days")

        # D2 (SPEC v1.13): safety items are a separate banner, never a to-do row (SPEC v1.6:
        # forwarding lives only in the safety result, apart from commercial actions).
        safety_items = [i for i in row.items if i.urgency == fu.Urgency.safety]
        todo_items = [i for i in row.items if i.urgency != fu.Urgency.safety]
        for n, item in enumerate(safety_items):
            when = (
                fu.safety_status(item, now)
                if fu.needs_forwarding(item)
                else f"open {item.age_days} day{'s' if item.age_days != 1 else ''}"
            )
            st.error(
                f"**Safety** · {when}  \n{common.esc(item.reason)}  \n"
                "Follow your company's drug-safety process. This is not a sales to-do.",
                icon=":material/health_and_safety:",
            )
            with st.expander("Why: safety evidence"):
                if item.uncertainty:
                    st.caption(f"Unknown: {item.uncertainty}")
                common.show_evidence(item.evidence)
            # Mentor feedback (Dec 4): the rep records the forward in one click; drug safety then
            # owns it and the banner leaves this list (A4, A11). A request FROM drug safety needs
            # a reply instead, so it gets no button. Keys include the position: items can repeat.
            if fu.needs_forwarding(item) and st.button(
                "I forwarded it to drug safety",
                key=f"fwd-{row.hcp_id}-{n}-{common.todo_key(item)}",
                type="primary",
                icon=":material/forward_to_inbox:",
            ):
                for ev in item.evidence:
                    if crm.get_note(ev.record_id) is not None:
                        crm.record_safety_forward(note_id=ev.record_id, at=now)
                st.rerun()

        # Unmarked to-dos first; marked ones sink to the bottom of the card.
        todo_items.sort(key=lambda i: common.todo_key(i) in marks)
        for n, item in enumerate(todo_items):
            key = common.todo_key(item)
            mark = marks.get(key)
            ui.hr()
            status = (
                f" · {common.STATUS_LABEL.get(item.known_status, item.known_status)}"
                if item.known_status
                else ""
            )
            text, ctl = st.columns([3, 2], vertical_alignment="top")
            with text:
                ui.row(
                    ui.chip(fu.URGENCY_LABEL[item.urgency], TONE[item.urgency]),
                    ui.meta(f"{item.age_days} days{status}"),
                    *([ui.chip(mark, common.TODO_TONE[mark])] if mark else []),
                )
                body = common.esc(item.reason)
                st.markdown(f"~~{body}~~" if mark == "Done" else body)
            with ctl:
                st.segmented_control(
                    "Mark",
                    common.TODO_STATES,
                    default=mark,
                    key=f"mark-{row.hcp_id}-{n}-{key}",  # unique even if two items are identical
                    label_visibility="collapsed",
                    on_change=_set_mark,
                    args=(key, item),
                )
            with st.expander("Why"):
                if item.uncertainty:
                    st.caption(f"Unknown: {item.uncertainty}")
                common.show_evidence(item.evidence)

        if st.button(
            "Prep this visit: 3 talking points",
            key=f"open-{row.hcp_id}",
            icon=":material/arrow_forward:",
        ):
            st.session_state["hcp_id"] = row.hcp_id
            st.switch_page("views/brief.py")

st.write("")
common.how_it_works(
    [
        "**Your doctors only.** This list covers the doctors on your call plan.",
        "**Red banner = potential safety information** that hasn't been forwarded yet. Report it "
        "through your company's drug-safety process within 1 business day, then tap **I "
        "forwarded it to drug safety**. Drug safety owns it from then on and the banner goes away.",
        "**Then your to-dos:** things the office asked for or you promised, then items waiting "
        "on another team (like Medical Information). Oldest first.",
        "**Mark each to-do** Done, Handed off or Waiting. Done and Handed off are saved to your "
        "call history. An item stays open until you say it's done.",
        "Tap **Why** to see the exact words in your notes that an item comes from.",
    ]
)
