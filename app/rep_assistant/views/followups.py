"""Today (B1): what needs the rep this week, from their own notes, in a 30-second read.

Reorganized Dec 11 (Candis: "a lot more organized"; 19 to-dos is not how a rep's day looks):

1. **Safety** first and apart (D2): a report the rep still has to forward, or a request from drug
   safety. Once drug safety has a report (A41) it leaves this list; for a week the rep sees a short
   note that drug safety picked it up, so the miss is visible without nagging.
2. **To do**: requests from the last 30 days, at most 5 on screen. A patient waiting on access
   first, then other office requests and the rep's promises, then answers due from another team;
   oldest first inside each group. Never ordered by prescribing value (no HCP ranking).
3. **Older items to check** (over 30 days, folded): nothing in the record closes them, so they stay
   listed (missing history stays unknown), but the rep decides whether each is still open.
4. **Closed**: what the rep marked Done, Handed off or Not needed, with undo.

Oncology reps make about 3 calls a day (ZS via MM&M, undated; source register), so a short list
beats a long one (IQVIA, 2025: too many suggestions get ignored). The 30-day window and the cap of 5
are proposed (A43).
"""

from __future__ import annotations

import dataclasses
from datetime import datetime

import common
import pfna_ui as ui
import streamlit as st

from pfna import crm
from pfna import followups as fu

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

RECENT_DAYS = 30  # A43 (Proposed): older open items fold into "Older items to check"
SHOW_FIRST = 5  # A43 (Proposed): at most this many to-dos on screen before "Show more"
COACH_DAYS = 7  # how long the rep sees "drug safety picked up a report you didn't forward"

# The rep's Done / Handed off marks also write a follow-up record, for the Hub and visit prep. On
# Today the mark itself closes the card (section 4, with undo), so those records stay out of this
# list: otherwise a card rebuilt from the follow-up log (no saved brief) vanished instead of moving to
# Closed, and could not be undone (Candis, Dec 14).
own = crm.mark_event_ids(user["rep_id"])
today_ds = dataclasses.replace(ds, events=[e for e in ds.events if e.event_id not in own])
rows = fu.todays_followups(user["rep_id"], now, today_ds, plan, runs)
marks = common.todo_marks()
names = {r.hcp_id: (r.hcp_name, r.site_name) for r in rows}

safety_all = [i for r in rows for i in r.items if i.urgency == fu.Urgency.safety]
safety, handled = common.split_safety(safety_all)
handled = [
    (i, d)
    for i, d in handled
    if (now.date() - datetime.fromisoformat(d["decided_at"]).date()).days <= COACH_DAYS
]
todos = [i for r in rows for i in r.items if i.urgency != fu.Urgency.safety]


def kind(i: fu.OpenItem) -> tuple[int, str, str]:
    """(order, label, tone). A patient waiting on access comes first: a delayed start hurts the
    patient and is the documented revenue at risk (A10); nothing here looks at prescribing."""
    if i.urgency == fu.Urgency.awaiting_other_team:
        if "no record shows" in i.reason.lower():  # nothing submitted yet: it is the rep's to route
            return 1, "Medical question to route", "gray"
        return 2, "Waiting on Medical Information", "gray"
    if common.is_access(i):
        return 0, "Patient access", "amber"
    return 1, "Office request", "gray"


open_items = [i for i in todos if marks.get(common.todo_key(i)) not in common.CLOSED_MARKS]
closed = [i for i in todos if marks.get(common.todo_key(i)) in common.CLOSED_MARKS]
recent = sorted(
    (i for i in open_items if i.age_days <= RECENT_DAYS), key=lambda i: (kind(i)[0], -i.age_days)
)
older = sorted((i for i in open_items if i.age_days > RECENT_DAYS), key=lambda i: -i.age_days)

ui.header(
    "Today",
    f"{common.greet('Good morning')}. Here's what needs you, from your own notes.",
    eyebrow=f"{now:%A}, {common.fmt_day(now)}",
)
parts = []
if safety:
    parts.append(ui.chip(f"{len(safety)} safety", "red"))
parts.append(ui.chip(f"{len(recent)} to do", "amber" if recent else "green"))
if older:
    parts.append(ui.chip(f"{len(older)} older to check", "gray"))
if closed:
    parts.append(ui.chip(f"{len(closed)} closed", "green"))
ui.row(*parts)
st.write("")


def doctor_link(hcp_id: str, key: str) -> None:
    """Mentor, Dec 4: click the doctor to see what is happening, then talk it through."""
    name, site = names.get(hcp_id, (hcp_id, ""))
    c1, c2 = st.columns([3, 2], vertical_alignment="center")
    if c1.button(f"**{name}**", key=f"name-{hcp_id}--{key}", type="tertiary",
                 icon=":material/person:", help="Open this doctor's visit prep"):  # fmt: skip
        st.session_state["hcp_id"] = hcp_id
        st.switch_page("views/brief.py")
    c2.markdown(ui.meta(site), unsafe_allow_html=True)


def _set_mark(widget: str, key: str, item: fu.OpenItem) -> None:
    """Runs only when the rep taps a mark, before the page re-renders (R2). Saved in the CRM."""
    common.save_mark(key, item, st.session_state.get(widget) or None)


def todo_row(i: fu.OpenItem, where: str, n: int) -> None:
    key = common.todo_key(i)
    order, label, tone = kind(i)
    with ui.card(f"{where}-{n}"):
        doctor_link(i.hcp_id, f"{where}-{n}")
        status = (
            f" · {common.STATUS_LABEL.get(i.known_status, i.known_status)}"
            if i.known_status
            else ""
        )
        ui.row(ui.chip(label, tone), ui.meta(f"opened {i.age_days} days ago{status}"))
        st.markdown(common.esc(i.reason))
        common.show_evidence(i.evidence, key=f"{where}-{n}-{key}")
        if i.uncertainty:
            st.caption(f"Unknown: {common.esc(i.uncertainty)}")
        widget = f"mark-{i.hcp_id}-{where}-{n}-{key}"  # unique even if two items are identical
        mark = marks.get(key)
        st.segmented_control(
            "Mark",
            common.TODO_STATES,
            default=mark if mark in common.TODO_STATES else None,
            key=widget,
            label_visibility="collapsed",
            on_change=_set_mark,
            args=(widget, key, i),
        )


# ---- 1. Safety ----
st.subheader("Safety")
sent = common.my_reports(days=COACH_DAYS)
just = st.session_state.pop("report_sent", None)
if just:
    st.toast(f"Report {just['id']} sent to drug safety", icon=":material/send:")
# Candis, Dec 14: drug safety can ask for details about a call the assistant flagged even when the
# rep sent no report. That call is newer than Today's 8:00 list and has no receipt, so the request
# gets its own card here: a follow-up question from drug safety must always reach the rep.
on_list = {e.record_id for i in safety for e in i.evidence}
reported = {n for r in common.my_reports() for n in r["notes"]}
asked_live = [
    n
    for n in crm.live_notes(user["rep_id"])
    if n["note_id"] not in on_list
    and n["note_id"] not in reported
    and common.awaiting_details(n["note_id"])
]
if not safety and not handled and not sent and not asked_live:
    st.caption("No safety reports are waiting on you.")
for n, item in enumerate(safety):
    with ui.card(f"safety-{n}"):
        doctor_link(item.hcp_id, f"safety-{n}")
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
        common.show_evidence(item.evidence, key=f"safety-{n}-{common.todo_key(item)}", show=2)
        if item.uncertainty:
            st.caption(f"Unknown: {common.esc(item.uncertainty)}")
        # Candis, Dec 11 (A44): the rep sends the report from here, filled in from the note; drug
        # safety's queue gets it with the send time. A request FROM drug safety for details gets
        # "Send more details". Keys include the position: items can repeat.
        cited = [e.record_id for e in item.evidence if crm.get_note(e.record_id) is not None]
        if fu.needs_forwarding(item) and cited:
            asked = item.reason.startswith("Drug safety asked")
            common.report_button(
                cited, item.hcp_id, item.evidence, item.case,
                key=f"{item.hcp_id}-{n}-{common.todo_key(item)}",
                label="Send more details" if asked else "Send to drug safety",
            )  # fmt: skip
for n, note in enumerate(asked_live):
    d = common.safety_decisions()[note["note_id"]]
    asked_at = datetime.fromisoformat(d["decided_at"])
    called = datetime.fromisoformat(note["occurred_at"])
    name = ds.hcps.get(note["hcp_id"], {}).get("hcp_name", "the doctor")
    with ui.card(f"asked-{n}"):
        doctor_link(note["hcp_id"], f"asked-{n}")
        st.error(
            f"**Safety** · drug safety asked you for details at {asked_at:%-I:%M %p}  \n"
            f"About your call with {common.esc(name)} on {common.fmt_day(called)} at "
            f"{called:%-I:%M %p}. The assistant's flag reached drug safety; you haven't sent a "
            "report yet. Send what you know. This is not a sales to-do.",
            icon=":material/health_and_safety:",
        )
        ev, case = common.report_evidence(note["note_id"])
        common.report_button([note["note_id"]], note["hcp_id"], ev, case,
                             key=f"asked-{note['note_id']}", label="Send more details")  # fmt: skip
for r in sent:
    name = names.get(r["hcp_id"], ("the doctor", ""))[0]
    at = datetime.fromisoformat(r["sent_at"])
    st.success(
        f"**Report {r['report_id']} sent** about {name} at {at:%-I:%M %p}"
        + ("" if at.date() == now.date() else f" on {common.fmt_day(at)}")
        + f". Now: {common.report_status(r)}.",
        icon=":material/mark_email_read:",
    )
    # A live note logged after 8:00 isn't on today's list, so the request for details is answered
    # from its receipt (Candis, Dec 11: the demo's drug safety ↔ rep round trip).
    asked = [n for n in r["notes"] if n not in on_list and common.awaiting_details(n)]
    if asked:
        ev, case = common.report_evidence(asked[0])
        common.report_button(asked, r["hcp_id"], ev, case, key=f"more-{r['report_id']}",
                             label="Send more details")  # fmt: skip
for item, d in handled:
    took = datetime.fromisoformat(d["decided_at"])
    name = names.get(item.hcp_id, ("the doctor", ""))[0]
    st.info(
        f"**Drug safety has it.** The possible safety report in your "
        f"{common.fmt_day(item.opened_at)} note about {name} reached drug safety on "
        f"{common.fmt_day(took)} through the assistant's flag. You hadn't sent a report yet: next "
        "time, send it within 1 business day. Nothing more to do unless drug safety asks.",
        icon=":material/verified_user:",
    )

# ---- 2. To do ----
st.subheader("To do")
if not recent:
    st.caption(
        f"Nothing opened in the last {RECENT_DAYS} days is still waiting on you."
        + (" That doesn't prove nothing is pending: check the older items below." if older else "")
    )
else:
    st.caption(
        "A patient waiting on access first, then other requests and your promises, then answers "
        "you're waiting on from other teams. Oldest first in each group."
    )
for n, item in enumerate(recent[:SHOW_FIRST]):
    todo_row(item, "todo", n)
if len(recent) > SHOW_FIRST:
    with st.expander(f"Show {len(recent) - SHOW_FIRST} more to-dos", key="more-todos"):
        for n, item in enumerate(recent[SHOW_FIRST:], start=SHOW_FIRST):
            todo_row(item, "todo", n)

# ---- 3. Older items to check ----
if older:
    span = f"{min(i.age_days for i in older)}–{max(i.age_days for i in older)} days old"
    with st.expander(f"{len(older)} older items to check ({span})", key="older"):
        st.caption(
            "Nothing in your notes or follow-up log closes these, so they stay listed. Most are "
            "probably settled: mark each one Done, Handed off or Not needed, or leave it open."
        )
        for n, item in enumerate(older):
            todo_row(item, "older", n)

# ---- 4. Closed ----
if closed:
    with st.expander(f"Closed ({len(closed)})", key="closed"):
        st.caption("Tap the mark again to undo.")
        for n, item in enumerate(closed):
            todo_row(item, "closed", n)

st.caption(
    f"Covers the {len(plan.hcps_for(user['rep_id']))} doctors on your call plan, from your notes "
    "and follow-up log as of 8:00 this morning."
)
