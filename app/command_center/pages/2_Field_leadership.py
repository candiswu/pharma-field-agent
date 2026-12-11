from datetime import datetime, time

import pandas as pd
import streamlit as st
from cc_common import footer, how_it_works, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    STATUS_LABELS,
    access_issues,
    dollar_defaults,
    followthrough,
    goal_gap,
    hcp_names,
    load_insights,  # noqa: E402
    revenue_at_risk,
    rx_as_of,
    territory_of,
    value_protected,
)

from pfna.insights import latest_run

page_setup(
    "Field leadership",
    "District and regional managers: where open access issues sit, and where to send access support first.",
    section="Commercial",
)
require("field_leadership")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.warning("No insights run yet.")
    footer()
    st.stop()
run = load_insights(run_dir)

as_of_date = st.columns([1, 3])[0].date_input(
    "Data as of", value=datetime(2026, 6, 30).date(),
    min_value=datetime(2026, 1, 1).date(), max_value=datetime(2026, 7, 31).date(),
)  # fmt: skip
as_of = datetime.combine(as_of_date, time(23, 59))

terr = territory_of(as_of)
issues = access_issues(run, as_of=as_of, territories=terr)
rx, rx_month = rx_as_of(as_of)
# ---- dollar assumptions (A10): fixed values, range stated (L1) ----
d = dollar_defaults()
abandon = float(d["abandon_rate"])
value = float(d["value_per_patient_usd"])

df = pd.DataFrame([i.__dict__ for i in issues])
if df.empty:
    st.info("No access issues on or before this date.")
    footer()
    st.stop()
df["open"] = df["status"].isin(OPEN_STATUSES)
df["status_label"] = df["status"].map(STATUS_LABELS)
df["nbrx_latest"] = df["hcp_id"].map(lambda h: rx.get(h, {}).get("nbrx_latest"))
df["trx_3m"] = df["hcp_id"].map(lambda h: rx.get(h, {}).get("trx_3m"))
df["share_3m"] = df["hcp_id"].map(lambda h: rx.get(h, {}).get("share_3m"))

n_open = int(df.open.sum())
n_resolved = int((df["status"] == "resolved_per_office").sum())
low = float(d["value_conservative_usd"])
with ui.card("fl-kpis"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Access issues raised", len(df))
    c2.metric("Open or unknown", n_open)
    c3.metric("Revenue at risk (estimate)", f"${revenue_at_risk(n_open, abandon, value):,.0f}")
    c4.metric(
        "Value protected (estimate)",
        f"${value_protected(n_resolved, abandon, value):,.0f}",
        help=f"{n_resolved} issue(s) the office reports resolved.",
    )
    st.caption(
        f"Each open access issue is one patient start at stake: {abandon:.0%} of patients never "
        f"start when access stalls (S066) × ${value:,.0f} lifetime value per patient (A10, list "
        f"price, lower bound) = ${abandon * value:,.0f} per issue. Resolved issues count the same "
        f"amount as value protected. With the conservative ${low:,.0f} per patient: "
        f"${revenue_at_risk(n_open, abandon, low):,.0f} at risk. Abandonment range "
        f"{float(d['abandon_rate_low']):.0%}–{float(d['abandon_rate_high']):.0%}. "
        f"Rx data through {rx_month or 'none yet'} (about 14 days' lag, A13)."
    )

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
TERR_LABELS = {
    "territory_id": "ID",
    "territory": "Territory",
    "goal": "Goal",
    "actual": "Actual",
    "gap": "Gap",
    "access_issues": "Access issues",
    "open_or_unknown": "Open / unknown",
    "revenue_at_risk_estimate": "Revenue at risk (est.)",
    "trx_3_months": "TRx, last 3 months",
}
cols = [c for c in TERR_LABELS if c in by_t.columns]
by_t["revenue_at_risk_estimate"] = by_t["revenue_at_risk_estimate"].map(lambda v: f"${v:,.0f}")
st.dataframe(
    by_t.sort_values("territory_id" if "territory_id" in by_t.columns else "territory")[
        cols
    ].rename(columns=TERR_LABELS),
    hide_index=True,
    width="stretch",
)
st.caption("Listed by territory ID, not ranked. Gap = actual − goal; negative is below goal.")
with st.expander("Goal vs actual by month"):
    if not gg.empty:
        st.dataframe(
            gg[["territory", "cycle", "month", "goal", "actual", "gap"]].rename(
                columns=str.capitalize
            ),
            hide_index=True,
            width="stretch",
        )
        st.caption("Blank actual = that month's Rx data is not published yet on this date.")

# ---- where to send access support first (L2: names, practice, topic, days open) ----
st.subheader("Open access issues")
st.caption(
    "Highest-volume prescribers first, so access support goes where most starts are at stake."
)
names = hcp_names()
df["Doctor"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("hcp_name", h or "site-level"))
df["Practice"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("site_name", ""))
df["Topic"] = df["topic"].str.replace("_", " ").str.capitalize()
df["Days open"] = df["raised_at"].map(lambda t: max(0, (as_of - t).days))
df["Status"] = df["status_label"]
df["Status from"] = df["status_source"]
df["Also raised in"] = df["also_raised_in"].map(lambda ids: ", ".join(ids))
df["NBRx (latest month)"] = df["nbrx_latest"]
df["TRx (3 months)"] = df["trx_3m"]
df["Kisqali share of CDK4/6 (3 months)"] = df["share_3m"]
df["Territory"] = df["territory"]
df["Raised"] = df["raised_at"].dt.date
open_cols = ["Doctor", "Practice", "Territory", "Topic", "Days open", "Status", "Status from",
             "NBRx (latest month)", "TRx (3 months)"]  # fmt: skip
if (
    df["share_3m"].notna().any()
):  # CDK4/6 class total present (brand_v4 on; mentor S059, shares A13)
    open_cols.append("Kisqali share of CDK4/6 (3 months)")
st.dataframe(
    df[df.open].sort_values("trx_3m", ascending=False)[open_cols],
    hide_index=True,
    width="stretch",
    column_config={
        "Kisqali share of CDK4/6 (3 months)": st.column_config.NumberColumn(format="percent")
    },
)
with st.expander("All issues, including resolved"):
    st.caption(
        "One row per access problem. A later note at the same office about the same kind of "
        'problem, while it is still open, updates that row ("Also raised in") instead of '
        "counting again, so dollars are not double counted."
    )
    st.dataframe(
        df[
            [
                "Doctor",
                "Practice",
                "Territory",
                "Raised",
                "Topic",
                "Status",
                "Status from",
                "Also raised in",
            ]
        ],
        hide_index=True,
        width="stretch",
    )

st.subheader("Follow-through time")
ft = pd.DataFrame(followthrough(territories=terr))
if ft.empty:
    st.write("No follow-up events recorded.")
else:
    summ = (
        ft.groupby(["territory", "kind"])["days"]
        .agg(["count", "median", "max"])
        .reset_index()
        .rename(
            columns={
                "territory": "Territory",
                "kind": "Follow-up",
                "count": "Notes",
                "median": "Median days",
                "max": "Longest (days)",
            }
        )
    )
    st.dataframe(
        summ.round(2),
        hide_index=True,
        width="stretch",
        column_config={
            "Median days": st.column_config.NumberColumn(format="%.2f"),
            "Longest (days)": st.column_config.NumberColumn(format="%.2f"),
        },
    )
    st.caption(
        "Days from a note to the rep's first recorded follow-up. By territory, never by rep."
    )

how_it_works(
    [
        "No note text and no rep names on this page. Access issues come from the insights run; "
        "status comes only from records (follow-up events, or a later note where the office "
        "states the status). Missing records stay unknown.",
        "**Revenue at risk is an estimate, not a finding (A10).** Abandonment default "
        f"{abandon:.0%} (range {float(d['abandon_rate_low']):.0%}–"
        f"{float(d['abandon_rate_high']):.0%}): {d['abandon_source']}. Value per patient: "
        f"{d['value_source']}. Rx volume is shown beside the estimate to prioritise, not "
        "multiplied in: one access issue is about one patient start, so multiplying by volume "
        "would double count.",
        "**Lifetime value per patient (mentor, Dec 4):** list price per 28-day cycle × expected "
        "cycles = $15,200 × (62.8% who finish 39 cycles + 19.7% who stop for side effects after "
        "about 4.5) ≈ 25 cycles ≈ "
        f"${value:,.0f}. Patients who stop for other reasons count as 0, so it is a lower bound; "
        "net revenue after rebates is lower and not public. **Value protected** = issues the "
        "office reports resolved × the same rate × the same value: an estimate of what the "
        "follow-through protected, not proof that PFNA caused the start.",
        "Revenue at risk is shown next to the goal gap, not subtracted from it: an open access "
        "issue is a start at stake, not a start lost.",
        "Goals are fictional: the brand forecast split across territories by a market-potential "
        "index (data spine, PROPOSED T7/T8). Actual = synthetic brand_v3 NBRx for doctors aligned "
        "to the territory (ctx_v1 alignment).",
        "Each territory has one rep in this pilot, so the territory table is a manager view only, "
        "never shown to reps.",
        "Follow-through counts hand-offs to access or medical information and safety forwards. "
        "Notes with no follow-up event are not counted there; they appear as 'No follow-up "
        "logged (unknown)' in the issue status.",
    ]
)
footer()
