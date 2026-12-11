from datetime import datetime, time

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    STATUS_LABELS,
    access_issues,
    adoption,
    demo_day,
    dollar_defaults,
    field_execution,
    followthrough,
    goal_gap,
    hcp_names,
    load_insights,  # noqa: E402
    revenue_at_risk,
    rx_as_of,
    safety_demo_as_of,
    safety_summary,
    scores_by_version,
    territory_month_rx,
    territory_of,
    value_protected,
)

from pfna import geo
from pfna.context import load_context
from pfna.insights import latest_run

page_setup(
    "Field leadership",
    "District and regional sales leaders: are we on goal, is the field executing the plan, where are starts at risk, "
    "are safety reports on time, and is the assistant being used.",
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

as_of_date = st.columns([1, 3])[0].date_input(
    "Data as of", value=demo_day(),
    min_value=datetime(2026, 1, 1).date(), max_value=demo_day(),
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
# ---- 1. Scorecard: the numbers a sales leader opens first (NBRx goals are used in incentive plans, S025) ----
trm = pd.DataFrame(territory_month_rx(as_of))
gg_all = pd.DataFrame(goal_gap(as_of))
# Same safety numbers as the Overview and the Safety queue on the same day (one summary function).
sk = safety_summary(safety_demo_as_of() if as_of_date == demo_day() else as_of)
st.subheader("Scorecard")
with ui.card("fl-scorecard"):
    s = st.columns(5)
    pub = gg_all[gg_all["actual"].notna()] if not gg_all.empty else gg_all
    if not pub.empty:
        att = pub["actual"].sum() / pub["goal"].sum()
        s[0].metric("NBRx attainment, year to date", f"{att:.0%}",
                    help="New-to-brand patients vs goal, all published months. Goals are the brand forecast "
                         "split across territories, the basis of incentive pay.")  # fmt: skip
    has_class = not trm.empty and "class_nbrx" in trm
    if has_class:
        s[1].metric("Kisqali share of new CDK4/6 patients", f"{trm.nbrx.sum() / trm.class_nbrx.sum():.0%}",
                    help="Year to date. For reference, Novartis reports more than 60% of new adjuvant "
                         "CDK4/6 patients in the US (company figure).")  # fmt: skip
    if not trm.empty:
        by_m = trm.groupby("month")[["trx"]].sum()
        if len(by_m) >= 4:
            g = by_m.trx.iloc[-2:].sum() / by_m.trx.iloc[:2].sum() - 1
            s[2].metric(
                "TRx trend", f"{g:+.0%}", help="Last two published months vs the first two."
            )
    s[3].metric("Revenue at risk (estimate)", f"${revenue_at_risk(n_open, abandon, value):,.0f}",
                help="Open access issues × 18% chance a patient never starts × lifetime value per "
                     "patient. Detail below.")  # fmt: skip
    if sk["judged"]:
        s[4].metric("Safety reports forwarded on time", f"{sk['on_time']} of {sk['judged']}",
                    help="Forwarded to drug safety within one business day, out of reports whose deadline "
                         "has passed. A report never forwarded counts as late. Detail below.")  # fmt: skip
    st.caption(
        "Results (new patients, share, prescriptions) arrive with a lag; field execution below is what the "
        "team controls now. Calls show engagement, not outcomes."
    )

# ---- 2. Brand performance: does the territory follow the brand's real trend? ----
st.subheader("Brand performance")
if trm.empty:
    st.write("No published prescription data on this date.")
else:
    month = trm.groupby("month").sum(numeric_only=True).reset_index()
    goals_m = pub.groupby("month")["goal"].sum() if not pub.empty else pd.Series(dtype=float)
    month["goal"] = month["month"].map(goals_m)
    left, right = st.columns(2)
    with left:
        st.markdown("**New-to-brand patients vs goal** (district, monthly)")
        bars = (
            alt.Chart(month)
            .mark_bar(color="#1F6B5A", opacity=0.85)
            .encode(
                x=alt.X("month:N", title=None),
                y=alt.Y("nbrx:Q", title="Patients"),
                tooltip=["month", alt.Tooltip("nbrx:Q", format=".1f"), "goal"],
            )
        )
        goal_line = (
            alt.Chart(month.dropna(subset=["goal"]))
            .mark_line(color="#C8833A", point=True)
            .encode(x="month:N", y="goal:Q")
        )
        st.altair_chart((bars + goal_line).properties(height=220), width="stretch")
        st.caption("Bars: Kisqali NBRx. Orange line: goal.")
    with right:
        cols = [c for c in ("trx", "abemaciclib_trx") if c in month]
        long = month.melt("month", cols, "measure", "value")
        long["measure"] = long["measure"].map(
            {"trx": "Kisqali TRx", "abemaciclib_trx": "Abemaciclib TRx"}
        )
        st.markdown("**Total prescriptions: Kisqali vs abemaciclib**")
        st.altair_chart(
            alt.Chart(long)
            .mark_line(point=True)
            .encode(
                x=alt.X("month:N", title=None),
                y=alt.Y("value:Q", title="Prescriptions"),
                color=alt.Color(
                    "measure:N", title=None, scale=alt.Scale(range=["#1F6B5A", "#9A5B4F"])
                ),
                tooltip=["month", "measure", alt.Tooltip("value:Q", format=".1f")],
            )
            .properties(height=220),
            width="stretch",
        )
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
    pct = st.column_config.NumberColumn(format="percent")
    st.dataframe(tt[show].rename(columns={"territory": "Territory"}), hide_index=True, width="stretch",
                 column_config={c: pct for c in show if "Attainment" in c or "Share" in c} |
                 {c: st.column_config.NumberColumn(format="%.1f") for c in ("NBRx YTD", "Kisqali TRx (3 mo)")})  # fmt: skip
    st.caption(
        (
            "Fictional data shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: new patients "
            "level off at a high share while total prescriptions keep rising, because patients stay on therapy "
            "for up to 3 years and abemaciclib has been approved for adjuvant use longer. "
            if has_class
            else "This data set has no CDK4/6 class totals. "
        )
        + "Published monthly, about two weeks after month end. Territories are listed, never ranked."
    )
    if "Attainment YTD" in tt and tt["Attainment YTD"].notna().any():
        st.markdown("**NBRx attainment by territory, year to date**")
        att_df = tt[["territory", "Attainment YTD"]].dropna()
        att_bars = (
            alt.Chart(att_df)
            .mark_bar(color="#1F6B5A", opacity=0.85)
            .encode(
                y=alt.Y("territory:N", title=None, sort=None),
                x=alt.X("Attainment YTD:Q", title="Actual vs goal", axis=alt.Axis(format="%")),
                tooltip=["territory", alt.Tooltip("Attainment YTD:Q", format=".0%")],
            )
        )
        att_rule = (
            alt.Chart(pd.DataFrame({"x": [1.0]}))
            .mark_rule(color="#C8833A", strokeDash=[4, 3], size=2)
            .encode(x="x:Q")
        )
        st.altair_chart((att_bars + att_rule).properties(height=130), width="stretch")
        st.caption(
            "Orange line: 100% of goal. Use it to decide which territory needs coaching or access support this "
            "month. Territories in fixed order, not ranked."
        )

# ---- 2b. Segments live on Brand insights (potential x adoption, Dec 11) ----
st.subheader("HCP segments")
st.caption(
    "Which groups of target doctors hold the opportunity (prescription volume × Kisqali use), what "
    "reps hear from them, and the support each group needs: Brand insights → HCP segments."
)
try:
    st.page_link(
        "pages/1_Brand_insights.py", label="Open Brand insights", icon=":material/arrow_forward:"
    )
except st.errors.StreamlitAPIException:  # page opened on its own (tests): no menu to link into
    st.caption("Open **Brand insights** in the menu.")

# ---- 3. Field execution: leading indicators from the CRM call log ----
st.subheader("Field execution (leading indicators)")
fe = pd.DataFrame(field_execution(as_of))
if fe.empty:
    st.write("No call plan for this date.")
else:
    fe_show = fe.rename(columns={"territory": "Territory", "cycle": "Cycle", "targets": "Target doctors",
                                 "reached": "Reached", "reach": "Reach", "planned_calls": "Planned calls to date",
                                 "calls_on_targets": "Calls on targets", "adherence": "Call-plan adherence"})  # fmt: skip
    st.dataframe(
        fe_show[["Territory", "Cycle", "Target doctors", "Reached", "Reach", "Planned calls to date",
                 "Calls on targets", "Call-plan adherence"]],
        hide_index=True, width="stretch",
        column_config={"Reach": st.column_config.NumberColumn(format="percent"),
                       "Call-plan adherence": st.column_config.NumberColumn(format="percent")},
    )  # fmt: skip
    st.caption(
        "Reach = target doctors with at least one call this cycle; adherence = calls on targets / planned calls to "
        "date. Leaders use these to act before results arrive; calls show engagement, not outcomes. "
        "Calls come from the CRM call log; call content is never shown here."
    )

st.subheader("Access: starts at risk")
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
        f"Estimates. Each open access issue is one patient start at stake: about {abandon:.0%} of approved "
        f"oral cancer prescriptions are never picked up × ${value:,.0f} lifetime value per patient "
        f"(list price) = ${abandon * value:,.0f} per issue. Resolved issues count the same "
        f"amount as value protected. With the conservative ${low:,.0f} per patient: "
        f"${revenue_at_risk(n_open, abandon, low):,.0f} at risk. The share never picked up ranges "
        f"{float(d['abandon_rate_low']):.0%}–{float(d['abandon_rate_high']):.0%} with the patient's "
        "out-of-pocket cost. "
        f"Prescription data through {rx_month or 'none yet'} (published about two weeks after month end)."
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

# ---- Where the open access issues are (A40, Candis Dec 11: fictional Ohio geography) ----
locs = geo.site_locations()
terr_name = {t.territory_id: t.territory_name for t in load_context().territories}
if locs:
    st.subheader("Where the open access issues are")
    open_df = df[df["open"]]
    by_city: dict[str, dict] = {}
    for loc in locs.values():
        c = by_city.setdefault(
            loc["city"],
            {
                "lat": [],
                "lon": [],
                "sites": 0,
                "open": 0,
                "territory": terr_name.get(loc["territory_id"], ""),
            },
        )
        c["lat"].append(loc["lat"])
        c["lon"].append(loc["lon"])
        c["sites"] += 1
    for site_id in open_df["site_id"]:
        if site_id in locs:
            by_city[locs[site_id]["city"]]["open"] += 1
    pts = []
    for city, c in sorted(by_city.items()):
        pts.append({
            "lat": sum(c["lat"]) / len(c["lat"]), "lon": sum(c["lon"]) / len(c["lon"]),
            "radius": 5 + 5 * c["open"] ** 0.5,  # area grows with the count
            "color": ui.TERRITORY_COLORS.get(c["territory"], "#5B6B7A"),
            "city": city, "territory": c["territory"], "sites": str(c["sites"]),
            "open": str(c["open"]), "risk": f"${revenue_at_risk(c['open'], abandon, value):,.0f}",
        })  # fmt: skip
    ui.legend(ui.TERRITORY_COLORS)
    ui.map_points(
        pts,
        tooltip="<b>{city}</b> · {territory}<br/>{sites} practices<br/>{open} open access issues"
        "<br/>about {risk} at risk (estimate)",
        key="district-map",
        height=380,
    )
    st.caption(
        "One dot per city, colored by territory (blue North, orange Central, green South); a bigger "
        "dot means more open access issues. Use it to plan the access & reimbursement contact's "
        "route. " + geo.CAPTION
    )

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

# ---- 5. Safety reporting compliance: counts and timeliness only ----
st.subheader("Safety reporting compliance")
k = st.columns(4)
k[0].metric(
    "Forwarded within one business day",
    f"{sk['on_time']} of {sk['judged']}" if sk["judged"] else "–",
)
k[1].metric("Forwarded late", sk["late"])
k[2].metric("Never forwarded by the rep", sk["never"],
            help="No forward on record from the rep. Reps should forward anything that might be safety "
                 "information; drug safety decides.")  # fmt: skip
k[3].metric("Reached drug safety on time",
            f"{sk['reached_on_time']} of {sk['reach_judged']}" if sk["reach_judged"] else "–",
            help="By the rep's forward or by drug safety taking it in from the assistant's flag.")  # fmt: skip
st.caption(
    "Target: reps forward potential safety information to drug safety within one business day. Use this to "
    f"plan training where reports are late or missed. {sk['caught']} report(s) the rep never forwarded "
    "still reached drug safety through the assistant's flag. Counts only: case details stay with drug safety."
)

# ---- 6. AI assistant adoption: real usage, never filled in ----
st.subheader("Assistant adoption")
ad = adoption()
heldout = [b for b in scores_by_version() if b["split"] == "heldout"]
a = st.columns(4)
a[0].metric("Calls logged in the assistant", ad["live_notes"])
a[1].metric("Suggestions rated helpful",
            f"{ad['helpful']}/{ad['ratings']}" if ad["ratings"] else "no ratings yet")  # fmt: skip
a[2].metric("Next steps done or handed off", ad["marked_done"] + ad["marked_handed_off"])
if heldout:
    a[3].metric("Accuracy on test cases it never saw", f"{heldout[-1]['pass_rate']:.0%}",
                help="Share of unseen test cases where the assistant passed every check.")  # fmt: skip
st.caption(
    "Use it to keep, coach or change the rollout. Usage is measured directly; time saved is not measured yet "
    "(one vendor reports 27% less call preparation and follow-up time with a field assistant)."
)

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

footer()
