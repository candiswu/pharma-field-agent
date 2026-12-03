from datetime import datetime, time

import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    STATUS_LABELS,
    access_issues,
    dollar_defaults,
    followthrough,
    goal_gap,
    revenue_at_risk,
    rx_as_of,
    territory_of,
)

from pfna.insights import latest_run, load_run

page_setup(
    "Field leadership",
    "District and regional managers see where open access issues sit next to prescriber volume, "
    "and decide where to send access support (field reimbursement managers) first.",
)
require("field_leadership")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.warning("No insights run yet.")
    footer()
    st.stop()
run = load_run(run_dir)

st.caption(
    "No note text and no rep names here. Access issues come from the insights run; status comes "
    "only from records (follow-up events, or a later note where the office states the status). "
    "Missing records stay unknown."
)

as_of_date = st.date_input(
    "Decision date (data as of)", value=datetime(2026, 6, 30).date(),
    min_value=datetime(2026, 1, 1).date(), max_value=datetime(2026, 7, 31).date(),
)  # fmt: skip
as_of = datetime.combine(as_of_date, time(23, 59))

terr = territory_of(as_of)
issues = access_issues(run, as_of=as_of, territories=terr)
rx, rx_month = rx_as_of(as_of)
st.caption(
    f"Rx data (synthetic brand_v3) as of {as_of_date}: latest available month "
    f"**{rx_month or 'none yet'}** (about 14 days' lag, A13)."
)

# ---- assumptions (A10) ----
d = dollar_defaults()
st.subheader("Revenue at risk (ESTIMATE)")
a, b = st.columns(2)
abandon = a.slider(
    "Chance a patient with an unresolved access issue never starts",
    float(d["abandon_rate_low"]), float(d["abandon_rate_high"]), float(d["abandon_rate"]), 0.01,
    help=d["abandon_source"],
)  # fmt: skip
value = b.number_input(
    "Value per patient who starts (USD, A10)", 10000, 600000, int(d["value_per_patient_usd"]),
    step=10000, help=d["value_source"],
)  # fmt: skip
st.code(
    "revenue at risk = open access issues × chance patient never starts × value per patient\n"
    f"                = open issues × {abandon:.0%} × ${value:,.0f}",
    language=None,
)
st.caption(
    "Estimate, not a finding (A10). Abandonment default 18% (range 10–49%) is from Doshi et al. "
    "JCO 2018 as summarised in docs/dashboard/CALCULATIONS.md (all oral cancer drugs, not yet "
    "registered). Rx volume is shown beside the estimate to prioritise, not multiplied in: one "
    "access issue is about one patient start, so multiplying by volume would double count."
)

df = pd.DataFrame([i.__dict__ for i in issues])
if df.empty:
    st.info("No access issues on or before this date.")
    footer()
    st.stop()
df["open"] = df["status"].isin(OPEN_STATUSES)
df["status_label"] = df["status"].map(STATUS_LABELS)
df["nbrx_latest"] = df["hcp_id"].map(lambda h: rx.get(h, {}).get("nbrx_latest"))
df["trx_3m"] = df["hcp_id"].map(lambda h: rx.get(h, {}).get("trx_3m"))

c1, c2, c3 = st.columns(3)
n_open = int(df.open.sum())
c1.metric("Access issues raised", len(df))
c2.metric("Open or unknown", n_open)
c3.metric("Revenue at risk (estimate)", f"${revenue_at_risk(n_open, abandon, value):,.0f}")

st.subheader("Goal gap and access issues by territory")
gg = pd.DataFrame(goal_gap(as_of))
with_data = gg[gg["actual"].notna()] if not gg.empty else gg
if with_data.empty:
    st.info("No goals with published Rx data yet on this date.")
    by_t = pd.DataFrame(columns=["territory"])
else:
    cycle = with_data["cycle"].max()  # the latest cycle with any published month
    cur = with_data[with_data["cycle"] == cycle]
    months = sorted(cur["month"].unique())
    by_t = (
        cur.groupby(["territory_id", "territory"])
        .agg(goal=("goal", "sum"), actual=("actual", "sum"))
        .reset_index()
    )
    by_t["gap"] = by_t["actual"] - by_t["goal"]
    st.caption(
        f"Cycle **{cycle}**, months with published Rx data: {', '.join(months)}. Goal metric: "
        f"{cur['metric'].iloc[0].upper().replace('RX', 'Rx')} ({cur['unit'].iloc[0]}); gap = actual − goal "
        "(negative = below goal)."
    )
iss_t = (
    df.groupby("territory")
    .agg(access_issues=("note_id", "count"), open_or_unknown=("open", "sum"))
    .reset_index()
)
by_t = by_t.merge(iss_t, on="territory", how="outer").fillna(
    {"access_issues": 0, "open_or_unknown": 0}
)
trx_t = {}
for h, v in rx.items():
    trx_t[terr.get(h, "unassigned")] = trx_t.get(terr.get(h, "unassigned"), 0) + v["trx_3m"]
by_t["trx_3_months"] = by_t["territory"].map(trx_t)
by_t["revenue_at_risk_estimate"] = by_t["open_or_unknown"].map(
    lambda n: revenue_at_risk(int(n), abandon, value)
)
cols = [c for c in ["territory_id", "territory", "goal", "actual", "gap", "access_issues",
                    "open_or_unknown", "revenue_at_risk_estimate", "trx_3_months"]
        if c in by_t.columns]  # fmt: skip
st.dataframe(
    by_t.sort_values("territory_id" if "territory_id" in by_t.columns else "territory")[cols],
    hide_index=True, width="stretch",
    column_config={"revenue_at_risk_estimate": st.column_config.NumberColumn(format="$%d")},
)  # fmt: skip
st.caption(
    "Listed by territory ID, not ranked. Goals are fictional: the brand forecast split across "
    "territories by a market-potential index (data spine, PROPOSED T7/T8). Actual = synthetic "
    "brand_v3 NBRx for HCPs aligned to the territory. Revenue at risk is the ESTIMATE above per "
    "territory; it is shown next to the gap, not subtracted from it, because an open access issue "
    "is a start at stake, not a start lost. Territory = data-spine alignment (ctx_v1). Each "
    "territory has one rep in this pilot, so this table is a manager view only, never shown to reps."
)
with st.expander("Goal vs actual by month"):
    if not gg.empty:
        st.dataframe(
            gg[["territory", "cycle", "month", "goal", "actual", "gap"]],
            hide_index=True,
            width="stretch",
        )
        st.caption("Blank actual = that month's Rx data is not published yet on this date.")

st.subheader("Open access issues by prescriber volume")
st.caption("Sorted by 3-month TRx so the highest-volume prescribers with an open issue come first.")
show = df[df.open].sort_values("trx_3m", ascending=False)[
    ["hcp_id", "territory", "raised_at", "topic", "status_label", "status_source", "nbrx_latest",
     "trx_3m"]
]  # fmt: skip
show["topic"] = show["topic"].str.replace("_", " ")
st.dataframe(show, hide_index=True, width="stretch")
with st.expander("All issues, including resolved"):
    st.dataframe(
        df[["hcp_id", "territory", "raised_at", "topic", "status_label", "status_source",
            "status_at"]],
        hide_index=True,
    )  # fmt: skip

st.subheader("Follow-through time")
ft = pd.DataFrame(followthrough(territories=terr))
if ft.empty:
    st.write("No follow-up events recorded.")
else:
    summ = (
        ft.groupby(["territory", "kind"])["days"]
        .agg(["count", "median", "max"])
        .reset_index()
        .rename(columns={"count": "notes", "median": "median_days", "max": "max_days"})
    )
    st.dataframe(summ, hide_index=True, width="stretch")
    st.caption(
        "Days from the note being saved to the first follow-up the rep recorded for it "
        "(hand-off to access or medical information, or a safety forward). By territory, never "
        "by rep (R2: no rep ranking on screen). Notes with no follow-up event are not counted "
        "here; they appear above as 'No follow-up logged (unknown)'."
    )
footer()
