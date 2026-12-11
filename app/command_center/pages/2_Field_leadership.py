from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, how_it_works, kpi, legend_line, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    MIN_CLASS_STARTS,
    OPEN_STATUSES,
    SEGMENT_CUTS,
    SEGMENTS,
    STATUS_LABELS,
    access_issues,
    adoption,
    adoption_segments,
    dollar_defaults,
    field_execution,
    followthrough,
    goal_gap,
    hcp_names,
    latest_case_runs,
    load_insights,  # noqa: E402
    month_ends,
    quarter_start_before,
    revenue_at_risk,
    rx_as_of,
    safety_kpis,
    safety_queue,
    territory_month_rx,
    territory_of,
    value_protected,
)

from pfna.insights import latest_run

page_setup(
    "Field leadership",
    "For district and regional sales leaders: are we on goal, where are patient starts at risk, and are safety "
    "reports on time?",
    section="Commercial",
)
require("field_leadership")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.info(
        "Field insights are not ready yet. They appear after the next analysis of field notes; check back tomorrow or ask the platform team."
    )
    footer()
    st.stop()
run = load_insights(run_dir)

# Rewind the whole page to any month end of the pilot: every number, chart and table is recomputed with
# only what was known on that date (no future leakage), so a leader can see how the district got here.
PILOT_START = datetime(2026, 1, 1)
ENDS = {f"{e:%b}": e for e in month_ends(PILOT_START, datetime(2026, 6, 30, 23, 59))}
pick = st.segmented_control(
    "Show the district as of the end of",
    list(ENDS),
    default=list(ENDS)[-1],
    key="fl_as_of",
    help="Every number below uses only what was known on that date. Pilot data runs Jan–Jun 2026.",
)
as_of = ENDS[pick or list(ENDS)[-1]]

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
# ---- 1. Scorecard: the numbers a sales leader opens first (NBRx goals are used in incentive plans, S025) ----
trm = pd.DataFrame(territory_month_rx(as_of))
gg_all = pd.DataFrame(goal_gap(as_of))
sk = safety_kpis([i for i in safety_queue(latest_case_runs())
                  if i.get("occurred_at") is None or i["occurred_at"] <= as_of])  # fmt: skip
# Comparison point for the arrows: end of the previous quarter (Jun 30 -> Mar 31), same rules as today.
prev = quarter_start_before(as_of)
since = f"vs {prev:%b %-d}"
# No arrows in Q1: the comparison point (Dec 31) is before the pilot started, so a change would be noise.
has_prev = prev >= PILOT_START
n_open_prev = sum(
    1
    for i in access_issues(run, as_of=prev, territories=territory_of(prev))
    if i.status in OPEN_STATUSES
)
sk_prev = safety_kpis([i for i in safety_queue(latest_case_runs())
                       if i.get("occurred_at") is None or i["occurred_at"] <= prev])  # fmt: skip
st.subheader("Scorecard")
with ui.card("fl-scorecard"):
    s = st.columns(5)
    pub = gg_all[gg_all["actual"].notna()] if not gg_all.empty else gg_all
    if not pub.empty:
        att = pub["actual"].sum() / pub["goal"].sum()
        pts = round((att - 1) * 100)
        kpi(s[0], "NBRx vs goal", f"{att:.0%}", pts, f"{pts:+d} pts", better="up",
            since="vs goal", help="New-to-brand patients vs goal, year to date. 100% = on goal. Goals are the "
                                  "brand forecast split across territories, the basis of incentive pay.")  # fmt: skip
    has_class = not trm.empty and "class_nbrx" in trm
    if has_class:
        s[1].metric("New-patient share", f"{trm.nbrx.sum() / trm.class_nbrx.sum():.0%}",
                    help="Kisqali's share of new CDK4/6 patients, year to date. For reference, Novartis "
                         "reports more than 60% in the US (company figure).")  # fmt: skip
    if not trm.empty:
        by_m = trm.groupby("month")[["trx"]].sum()
        if len(by_m) >= 4:
            g = by_m.trx.iloc[-2:].sum() / by_m.trx.iloc[:2].sum() - 1
            first2 = "–".join(datetime.strptime(x, "%Y-%m").strftime("%b") for x in by_m.index[:2])
            kpi(s[2], f"TRx, {datetime.strptime(by_m.index[-1], '%Y-%m'):%b}", f"{by_m.trx.iloc[-1]:,.0f}", g,
                f"{g:+.0%}", better="up", since=f"vs {first2}",
                help="Total prescriptions; last two published months vs the first two.")  # fmt: skip
    risk, risk_prev = (
        revenue_at_risk(n_open, abandon, value),
        revenue_at_risk(n_open_prev, abandon, value),
    )
    kpi(s[3], "Revenue at risk", f"${risk:,.0f}", risk - risk_prev if has_prev else None,
        f"{'+' if risk >= risk_prev else '-'}${abs(risk - risk_prev) / 1000:,.0f}k", better="down", since=since,
        help=f"{n_open} open access issues ({n_open_prev} on {prev:%b %-d}). Lower is better. Detail below.")  # fmt: skip
    if sk["flags"]:
        rate, rate_prev = sk["on_time"] / sk["flags"], (sk_prev["on_time_rate"] or 0)
        pts = round(100 * (rate - rate_prev))
        kpi(s[4], "Safety on time", f"{rate:.0%}", pts if has_prev else None, f"{pts:+d} pts", better="up",
            since=since,
            help=f"{sk['on_time']} of {sk['flags']} forwarded within one business day. Target: all.")  # fmt: skip
    legend_line()

# ---- 2. Brand performance: does the territory follow the brand's real trend? ----
st.subheader("Brand performance")
if trm.empty:
    st.write("No published prescription data on this date.")
else:
    month = trm.groupby("month").sum(numeric_only=True).reset_index()
    goals_m = pub.groupby("month")["goal"].sum() if not pub.empty else pd.Series(dtype=float)
    month["goal"] = month["month"].map(goals_m)
    # "2026-03" -> "Mar": short month names, kept in calendar order.
    month["Month"] = month["month"].map(lambda ym: datetime.strptime(ym, "%Y-%m").strftime("%b"))
    m_order = list(month["Month"])
    x_month = alt.X("Month:N", title=None, sort=m_order, axis=alt.Axis(labelAngle=0))
    left, right = st.columns(2)
    with left:
        st.markdown("**New patients vs goal** · bars = patients, dashed line = goal")
        bars = (
            alt.Chart(month)
            .mark_bar(color="#1F6B5A", opacity=0.85, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=x_month,
                y=alt.Y("nbrx:Q", title="Patients (NBRx)"),
                tooltip=["Month", alt.Tooltip("nbrx:Q", format=".0f", title="Patients"),
                         alt.Tooltip("goal:Q", format=".0f", title="Goal")],
            )
        )  # fmt: skip
        goal_line = (
            alt.Chart(month.dropna(subset=["goal"]))
            .mark_line(color="#4A4E54", strokeDash=[4, 3], point=True)
            .encode(x=x_month, y="goal:Q")
        )
        st.altair_chart((bars + goal_line).properties(height=220), width="stretch")
    with right:
        cols = [c for c in ("trx", "abemaciclib_trx") if c in month]
        long = month.melt(["month", "Month"], cols, "measure", "value")
        long["measure"] = long["measure"].map(
            {"trx": "Kisqali", "abemaciclib_trx": "Abemaciclib (competitor)"}
        )
        st.markdown("**Total prescriptions: Kisqali vs competitor**")
        st.altair_chart(
            alt.Chart(long)
            .mark_line(point=True, strokeWidth=2.5)
            .encode(
                x=x_month,
                y=alt.Y("value:Q", title="Prescriptions (TRx)"),
                # Same colours as Brand insights: Kisqali green, competitor gray.
                color=alt.Color("measure:N", title=None, legend=alt.Legend(orient="top"),
                                scale=alt.Scale(domain=["Kisqali", "Abemaciclib (competitor)"],
                                                range=["#1F6B5A", "#A89F91"])),
                tooltip=["Month", "measure", alt.Tooltip("value:Q", format=",.0f")],
            )
            .properties(height=220),
            width="stretch",
        )  # fmt: skip
    last3 = sorted(trm["month"].unique())[-3:]
    tt = (
        trm[trm.month.isin(last3)]
        .groupby(["territory_id", "territory"])
        .sum(numeric_only=True)
        .reset_index()
    )
    ytd = trm.groupby("territory_id").sum(numeric_only=True)
    tt["NBRx YTD"] = tt["territory_id"].map(ytd["nbrx"])
    if not pub.empty:
        gy = pub.groupby("territory_id")[["goal", "actual"]].sum()
        tt["Attainment YTD"] = tt["territory_id"].map(gy["actual"] / gy["goal"])
    if "class_trx" in tt:
        tt["Share of CDK4/6 TRx (3 mo)"] = tt["trx"] / tt["class_trx"]
        tt["Share of new CDK4/6 patients (3 mo)"] = tt["nbrx"] / tt["class_nbrx"]
    tt["Kisqali TRx (3 mo)"] = tt["trx"]
    show = [c for c in ("territory", "NBRx YTD", "Attainment YTD", "Kisqali TRx (3 mo)",
                        "Share of CDK4/6 TRx (3 mo)", "Share of new CDK4/6 patients (3 mo)") if c in tt]  # fmt: skip
    for c in show:  # whole percentages read faster than 74.90%
        if "Attainment" in c or "Share" in c:
            tt[c] = tt[c] * 100
    pct = st.column_config.NumberColumn(format="%.0f%%")
    st.dataframe(tt[show].rename(columns={"territory": "Territory"}), hide_index=True, width="stretch",
                 column_config={c: pct for c in show if "Attainment" in c or "Share" in c} |
                 {c: st.column_config.NumberColumn(format="%.0f") for c in ("NBRx YTD", "Kisqali TRx (3 mo)")})  # fmt: skip
    if "Attainment YTD" in tt and tt["Attainment YTD"].notna().any():
        st.markdown("**New patients vs goal by territory, year to date** · dashed line = 100%")
        att_df = tt[["territory", "Attainment YTD"]].dropna()
        att_df["Attainment YTD"] = att_df["Attainment YTD"] / 100
        att_df["Label"] = att_df["Attainment YTD"].map(lambda a: f"{a:.0%} of goal")
        enc = {"y": alt.Y("territory:N", title=None, sort=None)}
        att_bars = (
            alt.Chart(att_df)
            .mark_bar(cornerRadiusEnd=4, color="#1F6B5A", opacity=0.85)
            .encode(
                **enc,
                x=alt.X("Attainment YTD:Q", title="Actual vs goal", axis=alt.Axis(format="%"),
                        scale=alt.Scale(domain=[0, max(1.1, float(att_df["Attainment YTD"].max()) + 0.15)])),
                tooltip=["territory", alt.Tooltip("Attainment YTD:Q", format=".0%", title="Of goal")],
            )
        ) + alt.Chart(att_df).mark_text(align="left", dx=6, color="#1E2124").encode(
            **enc, x="Attainment YTD:Q", text="Label:N"
        )  # fmt: skip
        att_rule = (
            alt.Chart(pd.DataFrame({"x": [1.0]}))
            .mark_rule(color="#4A4E54", strokeDash=[4, 3], size=2)
            .encode(x="x:Q")
        )
        st.altair_chart((att_bars + att_rule).properties(height={"step": 36}), width="stretch")

# ---- 2b. Adoption segments (thresholds still to confirm with the team): target doctors by Kisqali use ----
st.subheader(
    "Adoption segments",
    help="Where each territory's target doctors stand on Kisqali; decides where reps spend call time. A grouping for planning, not a ranking of doctors.",
)
seg_rows, no_rx = adoption_segments(as_of)
if not seg_rows:
    st.info("No published CDK4/6 class data on this date yet. Pick a later date.")
else:
    seg = pd.DataFrame(seg_rows)
    seg_colors = ["#1F6B5A", "#7FB3A3", "#9A5B4F", "#C8833A", "#D8CBB0", "#BDBDBD"]
    seg["order"] = seg["segment"].map({x: n for n, x in enumerate(SEGMENTS)})
    st.altair_chart(
        alt.Chart(seg[seg.doctors > 0])
        .mark_bar()
        .encode(
            y=alt.Y("territory:N", title=None),
            x=alt.X("doctors:Q", title="Target doctors", stack="zero"),
            color=alt.Color("segment:N", title=None, scale=alt.Scale(domain=list(SEGMENTS), range=seg_colors),
                            legend=alt.Legend(orient="top", columns=3, labelLimit=260)),
            order=alt.Order("order:Q"),
            tooltip=["territory", "segment", "doctors", alt.Tooltip("not_called:Q", title="Not called 60+ days")],
        )
        .properties(height={"step": 36}),
        width="stretch",
    )  # fmt: skip
    piv = seg.pivot_table(
        index="territory", columns="segment", values="doctors", aggfunc="sum", fill_value=0
    )
    piv = piv[[s for s in SEGMENTS if s in piv.columns]]
    nc = seg.groupby("territory")["not_called"].sum()
    piv["Not called in 60+ days"] = nc
    st.dataframe(
        piv.reset_index().rename(columns={"territory": "Territory"}),
        hide_index=True,
        width="stretch",
    )

# ---- 3. Field execution: leading indicators from the CRM call log ----
st.subheader(
    "Field execution (leading indicators)",
    help="Reach = share of target doctors called this quarter; adherence = calls made vs planned. They move before prescriptions do.",
)
fe = pd.DataFrame(field_execution(as_of))
if fe.empty:
    st.write("No call plan for this date.")
else:
    fe = fe.assign(reach=fe["reach"] * 100, adherence=fe["adherence"] * 100)
    fe_show = fe.rename(columns={"territory": "Territory", "cycle": "Cycle", "targets": "Target doctors",
                                 "reached": "Reached", "reach": "Reach", "planned_calls": "Planned calls to date",
                                 "calls_on_targets": "Calls on targets", "adherence": "Call-plan adherence"})  # fmt: skip
    st.dataframe(
        fe_show[["Territory", "Cycle", "Target doctors", "Reached", "Reach", "Planned calls to date",
                 "Calls on targets", "Call-plan adherence"]],
        hide_index=True, width="stretch",
        column_config={"Reach": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                       "Call-plan adherence": st.column_config.ProgressColumn(format="%.0f%%", min_value=0,
                                                                              max_value=100)},
    )  # fmt: skip

st.subheader("Access: starts at risk")
with ui.card("fl-kpis"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Access issues raised", len(df))
    c2.metric("Open or unknown", n_open)
    c3.metric(
        "Revenue at risk (estimate)",
        f"${revenue_at_risk(n_open, abandon, value):,.0f}",
        help=f"${abandon * value:,.0f} per open issue. Conservative case: ${revenue_at_risk(n_open, abandon, low):,.0f}.",
    )
    c4.metric(
        "Value protected (estimate)",
        f"${value_protected(n_resolved, abandon, value):,.0f}",
        help=f"{n_resolved} issue(s) the office reports resolved.",
    )

st.subheader(
    "Goal gap and access issues by territory",
    help="Current quarter, published months only. Gap = new patients vs goal. Listed by territory ID, not ranked.",
)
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
    names = ", ".join(datetime.strptime(x, "%Y-%m").strftime("%b") for x in months)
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
table = by_t.sort_values("territory_id" if "territory_id" in by_t.columns else "territory")[
    cols
].rename(columns=TERR_LABELS)
if "Gap" in table:
    table["Gap"] = table["Gap"].map(
        lambda g: "" if pd.isna(g) else f"{g:+.0f} · {'below' if g < 0 else 'on or above'} goal"
    )


def _gap_colour(v: str) -> str:
    if not isinstance(v, str) or not v:
        return ""
    return (
        "color: #B42318; font-weight: 600" if "below" in v else "color: #1F7A4D; font-weight: 600"
    )


st.dataframe(
    table.style.map(_gap_colour, subset=["Gap"]) if "Gap" in table else table,
    hide_index=True,
    width="stretch",
    column_config={c: st.column_config.NumberColumn(format="%.0f")
                   for c in ("Goal", "Actual", "Access issues", "Open / unknown", "TRx, last 3 months")},
)  # fmt: skip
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
st.subheader(
    "Open access issues",
    help="Highest-volume prescribers first, so access support goes where most patient starts are at stake.",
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

st.subheader(
    "Follow-through time",
    help="Time from a call note to the rep's first recorded follow-up. By territory, never by rep.",
)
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
        summ.assign(**{"Median days": summ["Median days"] * 24, "Longest (days)": summ["Longest (days)"] * 24})
        .rename(columns={"Median days": "Median (hours)", "Longest (days)": "Longest (hours)"}),
        hide_index=True,
        width="stretch",
        column_config={
            "Median (hours)": st.column_config.NumberColumn(format="%.0f h"),
            "Longest (hours)": st.column_config.NumberColumn(format="%.0f h"),
        },
    )  # fmt: skip

# ---- 5. Safety reporting compliance: counts and timeliness only ----
st.subheader(
    "Safety reporting compliance",
    help="Target: every report forwarded within one business day. Late reports show where training is needed. "
    "Case details stay with drug safety.",
)
k = st.columns(4)
k[0].metric("Potential safety reports from field notes", sk["flags"])
k[1].metric("Forwarded to drug safety", sk["forwarded"])
k[2].metric("Forwarded within one business day",
            f"{sk['on_time_rate']:.0%}" if sk["on_time_rate"] is not None else "–")  # fmt: skip
k[3].metric("Not yet forwarded", sk["not_forwarded"] + sk["incomplete"],
            help="Includes AI checks that could not finish: a failed check is never 'no concern'.")  # fmt: skip

# ---- 6. AI assistant adoption: real usage, never filled in ----
st.subheader(
    "Assistant adoption",
    help="Is the assistant being used and trusted? Zero until reps use the app; never filled in.",
)
ad = adoption()
a = st.columns(3)
a[0].metric("Calls logged in the assistant", ad["live_notes"])
a[1].metric("Suggestions rated helpful",
            f"{ad['helpful']}/{ad['ratings']}" if ad["ratings"] else "no ratings yet")  # fmt: skip
a[2].metric("Next steps done or handed off", ad["marked_done"] + ad["marked_handed_off"])

with st.expander("How the dollar estimates work", icon=":material/help:"):
    st.markdown(
        f"- **Revenue at risk** = open or unknown access issues × {abandon:.0%} (share of approved oral "
        f"cancer prescriptions never picked up) × ${value:,.0f} lifetime value per patient.\n"
        "- **Lifetime value per patient** = $15,280 list price per 28-day cycle × about 25 expected "
        "cycles (most patients finish 3 years of treatment; about 1 in 5 stop early for side effects). "
        "Net revenue after rebates is lower.\n"
        "- **Value protected** = access issues the office reports resolved × the same rate × the same "
        "value. Both are estimates of what is at stake, not proof of what the assistant caused.\n"
        "- One access issue is treated as one patient start; prescription volume is shown beside it to "
        "prioritise, not multiplied in."
    )
st.caption(
    "No note text and no rep names on this page. Missing records stay unknown, never assumed."
)

how_it_works(
    [
        "Territories are listed in fixed order, not ranked. Each territory has one rep in this pilot, so "
        "the territory table is a manager view only, never shown to reps.",
        "**Brand data** is fictional, shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: "
        "new patients level off at a high share while total prescriptions keep rising, because patients stay on "
        "therapy for up to 3 years and abemaciclib has been approved for adjuvant use longer. Published monthly, "
        "about two weeks after month end. Arrows on the scorecard compare with the end of the previous quarter.",
        "**Goals** are fictional: the brand forecast split across territories by market potential. Actual = "
        "new-to-brand patients of the doctors aligned to the territory.",
        f"**Adoption segments** (thresholds still to confirm): Kisqali's share of the doctor's new CDK4/6 "
        f"patients, year to date: {SEGMENT_CUTS[0]:.0%} or more Kisqali-first, {SEGMENT_CUTS[1]:.0%}–"
        f"{SEGMENT_CUTS[0]:.0%} uses both, under that mainly abemaciclib. Doctors with fewer than "
        f"{MIN_CLASS_STARTS} CDK4/6 starts are shown as too few to judge; doctors with no prescription data "
        "are left out (unknown, not zero).",
        f"**Dollar estimates:** with the conservative ${low:,.0f} per patient, "
        f"${revenue_at_risk(n_open, abandon, low):,.0f} is at risk. The share never picked up "
        f"ranges {float(d['abandon_rate_low']):.0%}–{float(d['abandon_rate_high']):.0%} with the patient's "
        "out-of-pocket cost. Revenue at risk sits next to the goal gap, not subtracted from it: an open access "
        "issue is a start at stake, not a start lost.",
        "**Field execution** comes from the CRM call log; calls show engagement, not outcomes. Call content is "
        "never shown here.",
        "**Access issue status** comes only from records (follow-up events, or a later note where the office "
        "states the status). Notes with no follow-up event appear as 'No follow-up logged (unknown)'.",
        "**Safety target:** one business day, a company convention; the regulatory clock is separate.",
        "**Assistant adoption** is usage measured directly; time saved is not measured yet (one vendor reports "
        f"27% less call preparation and follow-up time with a field assistant). {ad['reviews']} AI tag reviews "
        f"so far, {ad['reviews_kept']} kept unchanged.",
    ]
)

footer()
