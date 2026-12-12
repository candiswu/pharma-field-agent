"""First sign-in tour (Candis, Dec 11: "how would onboarding work?"). Three short steps.

In a real company the rep fills in almost nothing: the account comes from company sign-in, and the
territory and call plan come from sales operations' alignment, already loaded. So the tour
1. shows what is already set up, and where to report a wrong doctor list;
2. asks the two things only the rep can say (how they like to log calls, and that they know the
   safety rule), and
3. shows the three moments in a day the app is for, and who sees what.

Shown once per rep (remembered in the demo CRM, so a reset shows it again) and any time from the
sidebar's "App tour". Tests skip it (PFNA_SKIP_TOUR).
"""

from __future__ import annotations

import os

import common
import streamlit as st

from pfna import crm

STEPS = 3


def _finish(rep_id: str) -> None:
    crm.mark_onboarded(rep_id)
    st.session_state.pop("show_tour", None)
    st.session_state["tour_step"] = 0
    st.rerun()


def _dismissed() -> None:
    """Closing the window counts as done: it never reopens on every click."""
    crm.mark_onboarded(common.current_user()["rep_id"])
    st.session_state.pop("show_tour", None)
    st.session_state["tour_step"] = 0


@st.dialog("Welcome to the Rep Assistant", width="medium", on_dismiss=_dismissed)
def tour() -> None:
    user = common.current_user()
    _, plan, _ = common.data()
    step = st.session_state.setdefault("tour_step", 0)
    st.progress((step + 1) / STEPS, text=f"Step {step + 1} of {STEPS}")
    if step == 0:
        n = len(plan.hcps_for(user["rep_id"]))
        st.markdown(
            f"**Hi {common.first_name()}, you're already set up.**\n\n"
            f"- Your territory and your **{n} doctors** come from your company's call plan, so "
            "there's nothing to type in.\n"
            "- The app reads only **your own** notes and follow-up log.\n"
            "- A doctor missing or wrong? Tell sales operations; the list updates each quarter."
        )
    elif step == 1:
        st.markdown("**Two quick choices**")
        st.radio(
            "How do you like to log a call?",
            ["Talk (voice to text)", "Type"],
            key="pref_log",
            horizontal=True,
            help="You can always switch on the Log a call page.",
        )
        st.checkbox(
            "I know the safety rule: anything that might be a side effect or safety problem for a "
            "patient goes to drug safety within 1 business day. The assistant flags it; I still "
            "report it.",
            key="pref_safety_ack",
        )
    else:
        st.markdown(
            "**Your day with the assistant**\n\n"
            "1. **Morning, Today:** safety first, then up to 5 to-dos from your notes. Mark each "
            "Done, Handed off or Not needed.\n"
            "2. **Before a visit, Visit prep:** up to 3 talking points and the open items, each with the "
            "words from your notes.\n"
            "3. **After a visit, Log a call:** talk for 30 seconds, check what the assistant read, "
            "confirm. Your next steps come back in about 15 seconds.\n\n"
            "**Who sees what:** your next steps and ratings are yours. Drug safety sees safety "
            "flags right away. Your manager sees counts, never your notes. No patient names in "
            "notes, ever."
        )
    c1, c2 = st.columns(2)
    if step > 0 and c1.button("Back", width="stretch"):
        st.session_state["tour_step"] = step - 1
        st.rerun()
    if step < STEPS - 1:
        ok = step != 1 or st.session_state.get("pref_safety_ack")
        if c2.button("Next", type="primary", width="stretch", disabled=not ok):
            st.session_state["tour_step"] = step + 1
            st.rerun()
    elif c2.button("Start", type="primary", width="stretch"):
        _finish(user["rep_id"])


def maybe_show() -> None:
    if os.environ.get("PFNA_SKIP_TOUR"):
        return
    rep_id = common.current_user()["rep_id"]
    if st.session_state.get("show_tour") or not crm.onboarded(rep_id):
        tour()
