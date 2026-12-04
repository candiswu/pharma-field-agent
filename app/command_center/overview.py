"""Overview: the landing page after sign-in. One card per page the role may open, each with the
decision it supports and one headline number, so each person knows where to start."""

from datetime import datetime

import streamlit as st
from cc_common import PAGE_ROLES, ROLES, current_role, footer, page_setup, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    access_issues,
    batch_stats,
    latest_case_runs,
    load_insights,  # noqa: E402
    safety_worklist,
    screen_notes,
    territory_of,
)

from pfna.insights import latest_run

role = current_role()
page_setup(
    "Overview",
    f"Signed in as {ROLES[role]}. Start with the page for your decision.",
    section="PFNA Command Center",
)

END = datetime(2026, 6, 30, 23, 59)  # end of the fictional pilot period
SAFETY_DAY = datetime(2026, 5, 5, 9, 0)  # the safety queue's default demo clock
run_dir = latest_run(INSIGHTS_RUNS)
ins = load_insights(run_dir) if run_dir else None


def _safety() -> str:
    w = safety_worklist(latest_case_runs(), screen_notes(), SAFETY_DAY)
    late = sum(1 for i in w if i["state"] == "overdue")
    due = sum(1 for i in w if i["state"] == "due")
    return f"{late} past target · {due} due today (as of May 5)"


def _access() -> str:
    if not ins:
        return "No insights run yet"
    issues = access_issues(ins, as_of=END, territories=territory_of(END))
    n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
    return f"{n_open} open or unknown access issues (Jun 30)"


def _brand() -> str:
    if not ins:
        return "No insights run yet"
    return f"{ins['usage']['notes']} notes analysed · {len(ins['themes'])} themes"


def _review() -> str:
    from pfna import crm

    return f"{crm.review_summary()['pending']} new notes waiting"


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
    ("data_review", "pages/8_Field_data_review.py", "Field data review",
     "Is the AI's reading of each new note right before it reaches any report?", _review),
    ("ai_ops", "pages/4_AI_operations.py", "Cost and scale",
     "What would PFNA cost for N reps, and how fast is it?", _ops),
    ("quality", "pages/5_Quality.py", "Quality",
     "May a new prompt or model version become the default?", None),
    ("lineage", "pages/6_Lineage.py", "Data lineage",
     "Which rule and dated source sit behind a number?", None),
]  # fmt: skip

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
