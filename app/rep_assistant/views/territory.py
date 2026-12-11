"""My territory: where the rep's doctors are, and how the rep tracks against their own goal.

Own territory only (BUSINESS_CASE R1/R2): no other rep's numbers, no comparison, no ranking. Goal
progress is context for the rep (incentive pay is set against this goal); it never orders the
follow-up list. Dec 11 (Candis): a map of the rep's own doctors, for planning visits by area (A42:
fictional practices at real New York place points).
"""

from __future__ import annotations

import common
import pandas as pd
import pfna_ui as ui
import streamlit as st

from pfna import followups as fu
from pfna import geo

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
    "Where your doctors are, and how you're tracking against your goal.",
    eyebrow="My territory",
)

# ---- Where your doctors are: plan visits by area ----
locs = geo.site_locations()
counts = common.open_counts()
mine = [h for h in common.my_hcps() if h in ds.hcps and ds.hcps[h]["site_id"] in locs]
if mine:
    st.subheader("Your doctors")
    pts = []
    for h in mine:
        row, loc = ds.hcps[h], locs[ds.hcps[h]["site_id"]]
        n = counts.get(h, 0)
        pts.append({
            "lat": loc["lat"], "lon": loc["lon"], "radius": 8 if n else 6,
            "color": "#f47230" if n else "#9AA0A6",
            "name": row["hcp_name"], "site": row["site_name"], "city": loc["city"],
            "open": f"{n} open item{'s' if n != 1 else ''}" if n else "nothing open",
        })  # fmt: skip
    ui.legend({"Has open items": "#f47230", "Nothing open": "#9AA0A6"})
    ui.map_points(pts, tooltip="<b>{name}</b><br/>{site}<br/>{city}, NY · {open}",
                  key="my-map", height=340)  # fmt: skip
    by_city = (
        pd.DataFrame(pts)
        .assign(with_open=lambda d: d["open"] != "nothing open")
        .groupby("city")
        .agg(Doctors=("name", "count"), **{"With open items": ("with_open", "sum")})
        .reset_index()
        .rename(columns={"city": "City"})
        .sort_values("City")
    )
    st.dataframe(by_city, hide_index=True, width="stretch")
    st.caption("Group visits by place to save travel time. " + geo.CAPTION)
    st.subheader("Your goal")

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
    st.caption(
        f"Your goal is {metric} ({unit}) for your territory, set from the brand forecast; incentive "
        f"pay is set against it. Actual comes from prescription data about two weeks behind (latest "
        f"month: {latest}). Only your territory is shown, and these numbers never change the order "
        "of your follow-ups."
    )
