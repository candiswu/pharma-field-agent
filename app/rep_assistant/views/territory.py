"""My territory: the signed-in rep's own territory, call plan size and goal progress.

Own territory only (BUSINESS_CASE R1/R2): no other rep's numbers, no comparison, no ranking. Goal
progress is context for the rep; it never orders the follow-up list.
"""

from __future__ import annotations

import common
import pandas as pd
import pfna_ui as ui
import streamlit as st

from pfna import followups as fu

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

view = fu.territory_view(user["rep_id"], now, common.context())
if view.territory_id is None:
    ui.header("My territory")
    st.info("No territory is assigned to you on this date.")
    st.stop()

ui.header(
    f"{view.territory_name} territory",
    f"{view.district_name} · {view.plan_size} doctors on your call plan",
    eyebrow="My territory",
)

metric = (view.metric or "").upper().replace("RX", "Rx")  # nbrx -> NBRx
published = [m for m in view.months if m.actual is not None]
if not view.months:
    st.caption("No goals published for your territory as of this date.")
else:
    unit = view.months[0].unit
    if published:
        goal_sum = sum(m.goal for m in published)
        act_sum = sum(m.actual for m in published)
        with ui.card("goal"):
            a, b, c = st.columns(3)
            a.metric(f"{metric} so far", f"{act_sum:,.0f}")
            b.metric("Goal, same months", f"{goal_sum:,}")
            c.metric("Attainment", f"{act_sum / goal_sum:.0%}" if goal_sum else "—")
            st.caption(f"{published[0].month} to {published[-1].month} · your territory only")
    chart = pd.DataFrame(
        [{"Month": m.month, "Goal": m.goal, "Actual": m.actual} for m in view.months]
    ).set_index("Month")
    st.bar_chart(chart, stack=False, height=220, color=["#C9C4B8", "#1F6B5A"])
    with st.expander("Month by month"):
        st.dataframe(
            pd.DataFrame(
                [
                    {"Month": m.month, "Goal": m.goal, "Actual": m.actual, "Difference": m.gap}
                    for m in view.months
                ]
            ),
            hide_index=True,
            width="stretch",
        )
    latest = published[-1].month if published else "none yet"
    common.how_it_works(
        [
            f"Goal metric: {metric} ({unit}), your territory only. Goals come from the "
            "(fictional) brand forecast split across territories.",
            "Actual = synthetic prescription data for doctors aligned to your territory; latest "
            f"month published: {latest} (about 2 weeks' lag). Blank = not published yet.",
            "Context only: this never orders your follow-ups, and nobody else's numbers are shown.",
            f"Your {plan.source}.",
        ]
        + (
            [
                f"{n} doctors on your plan have no notes in this prototype's data set, so the "
                "assistant has nothing to show for them."
            ]
            if (n := len(plan.without_records.get(user["rep_id"], set())))
            else []
        )
    )
