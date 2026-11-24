"""My territory: the signed-in rep's own territory, call plan size and goal progress.

Own territory only (BUSINESS_CASE R1/R2): no other rep's numbers, no comparison, no ranking. Goal
progress is context for the rep; it never orders the follow-up list.
"""

from __future__ import annotations

import common
import pandas as pd
import streamlit as st

from pfna import followups as fu

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

st.title("My territory")
view = fu.territory_view(user["rep_id"], now, common.context())
if view.territory_id is None:
    st.info("No territory is assigned to you on this date.")
    st.stop()

st.markdown(
    f"**{common.esc(view.territory_name)}** territory ({view.territory_id}) · "
    f"{common.esc(view.district_name)}  \n"
    f"{view.plan_size} HCPs on your current call plan · {common.esc(plan.source)}"
)
extra = len(plan.without_records.get(user["rep_id"], set()))
if extra:
    st.caption(
        f"{extra} of them have no notes in this prototype's data set, so the assistant has nothing "
        "to show for them."
    )

metric = (view.metric or "").upper().replace("RX", "Rx")  # nbrx -> NBRx
st.subheader("Goal progress")
published = [m for m in view.months if m.actual is not None]
if not view.months:
    st.caption("No goals published for your territory as of this date.")
else:
    unit = view.months[0].unit
    if published:
        goal_sum = sum(m.goal for m in published)
        act_sum = sum(m.actual for m in published)
        a, b, c = st.columns(3)
        span = f"{published[0].month} to {published[-1].month}"
        a.metric(f"{metric}, {span}", f"{act_sum:,.0f}")
        b.metric("Goal for the same months", f"{goal_sum:,}")
        c.metric("Attainment", f"{act_sum / goal_sum:.0%}" if goal_sum else "—")
    df = pd.DataFrame(
        [
            {
                "Month": m.month,
                "Goal": m.goal,
                "Actual": m.actual,
                "Difference": m.gap,
            }
            for m in view.months
        ]
    )
    st.dataframe(df, hide_index=True, width="stretch")
    latest = published[-1].month if published else "none yet"
    st.caption(
        f"Goal metric: {metric} ({unit}), your territory only. Goals come from the "
        "(fictional) brand forecast split across territories. Actual = synthetic prescription data "
        f"for HCPs aligned to your territory; latest month published: {latest} (about 2 weeks' "
        "lag). Blank = not published yet. Context only: this never orders your follow-ups, and "
        "nobody else's numbers are shown here."
    )
