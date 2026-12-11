from datetime import datetime, time

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, how_it_works, page_setup, require, ui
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
    revenue_at_risk,
    rx_as_of,
    safety_kpis,
    safety_queue,
    scores_by_version,
    territory_month_rx,
    territory_of,
    value_protected,
)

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
# ---- 1. Scorecard: the numbers a sales leader opens first (NBRx goals are used in incentive plans, S025) ----
trm = pd.DataFrame(territory_month_rx(as_of))
gg_all = pd.DataFrame(goal_gap(as_of))
sk = safety_kpis([i for i in safety_queue(latest_case_runs())
                  if i.get("occurred_at") is None or i["occurred_at"] <= as_of])  # fmt: skip
st.subheader("Scorecard")
with ui.card("fl-scorecard"):
    s = st.columns(5)
    pub = gg_all[gg_all["actual"].notna()] if not gg_all.empty else gg_all
    if not pub.empty:
        att = pub["actual"].sum() / pub["goal"].sum()
        s[0].metric("NBRx attainment, year to date", f"{att:.0%}",
                    help="New-to-brand patients vs goal, all published months (goal = fictional forecast split, "
                         "T7/T8). NBRx goals are used in incentive-compensation plans (S025); quotas are set "
                         "top-down from the forecast (S045).")  # fmt: skip
    has_class = not trm.empty and "class_nbrx" in trm
    if has_class:
        s[1].metric("Kisqali share of new CDK4/6 patients", f"{trm.nbrx.sum() / trm.class_nbrx.sum():.0%}",
                    help="Year to date. Real-world reference: Novartis says Kisqali has above 60% of new "
                         "adjuvant CDK4/6 patients in the US (manufacturer claim, S084).")  # fmt: skip
    if not trm.empty:
        by_m = trm.groupby("month")[["trx"]].sum()
        if len(by_m) >= 4:
            g = by_m.trx.iloc[-2:].sum() / by_m.trx.iloc[:2].sum() - 1
            s[2].metric(
                "TRx trend", f"{g:+.0%}", help="Last two published months vs the first two."
            )
    s[3].metric("Revenue at risk (estimate)", f"${revenue_at_risk(n_open, abandon, value):,.0f}",
                help="Open or unknown access issues x abandonment x lifetime value (A10). Detail below.")  # fmt: skip
    if sk["flags"]:
        s[4].metric("Safety flags forwarded on time", f"{sk['on_time']} of {sk['flags']}",
                    help="Flags forwarded to drug safety within one business day (A4), out of all flags; a flag "
                         "never forwarded counts as late (same basis as the Overview). Detail below.")  # fmt: skip
    st.caption(
        "Who: district and regional sales leaders. Decision: where to coach, where to send access support. "
        "Results (NBRx, share, TRx) arrive with a lag; field execution below is what the team controls now "
        "(calls are a proxy for engagement, not an outcome, S085)."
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
            "Synthetic data shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: new patients "
            "level off at a high share while TRx keeps rising, because patients stay on therapy for up to 3 years "
            "(S009, S039) and abemaciclib has been approved for adjuvant use longer (S007, S010). Direction only: "
            "Novartis reports global Kisqali sales (all settings) still growing in early 2026 but more slowly (S083) "
            "and a US new-patient share above 60% (manufacturer claim, S084). Values are synthetic and projected "
            "(S026, A13). "
            if has_class
            else "Older brand set without the market trend or the CDK4/6 class. "
        )
        + "Published monthly, about two weeks after month end. Territories are listed, never ranked (R2)."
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
            "Orange line: 100% of goal. Who: the district manager. Decision: which territory needs coaching or "
            "access support this month. Goals are fictional forecast splits (T7/T8); attainment drives incentive "
            "plans (S025). Territories in fixed order, not ranked (R2)."
        )

# ---- 2b. Adoption segments (PROPOSED A37): where each territory's target doctors are on Kisqali ----
st.subheader("Adoption segments (proposed)")
seg_rows, no_rx = adoption_segments(as_of)
if not seg_rows:
    st.write("No published class data on this date (needs a brand set with the CDK4/6 class).")
else:
    seg = pd.DataFrame(seg_rows)
    seg_colors = ["#1F6B5A", "#7FB3A3", "#9A5B4F", "#C8833A", "#D8CBB0", "#BDBDBD"]
    st.altair_chart(
        alt.Chart(seg)
        .mark_bar()
        .encode(
            y=alt.Y("territory:N", title=None, sort=None),
            x=alt.X("doctors:Q", title="Target doctors"),
            color=alt.Color(
                "segment:N",
                title=None,
                sort=list(SEGMENTS),
                scale=alt.Scale(domain=list(SEGMENTS), range=seg_colors),
                legend=alt.Legend(orient="bottom", columns=3),
            ),  # fmt: skip
            order=alt.Order("seg_order:Q"),
            tooltip=[
                "territory",
                "segment",
                "doctors",
                alt.Tooltip("not_called:Q", title="Not called 60+ days"),
            ],
        )
        .transform_calculate(seg_order=f"indexof({list(SEGMENTS)}, datum.segment)")
        .properties(height=150),
        width="stretch",
    )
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
    st.caption(
        "Segment = Kisqali's share of the doctor's new CDK4/6 patients, year to date in published data: "
        f"{SEGMENT_CUTS[0]:.0%} or more Kisqali-first, {SEGMENT_CUTS[1]:.0%} to {SEGMENT_CUTS[0]:.0%} uses both, "
        "under that mainly abemaciclib (proposed thresholds, A37); fewer than "
        f"{MIN_CLASS_STARTS} CDK4/6 starts = too few to judge (a share on one or two patients swings on a single "
        "patient). Who: district manager and brand team. "
        "Decision: where reps spend call time and which access or medical questions to prepare for. "
        "Metric that moves: share of new CDK4/6 patients and reach on the target list. "
        "Counts only: a descriptive grouping for planning, not a ranking of doctors (v1 scope)."
        + (
            f" Not shown: {sum(no_rx.values())} target doctors with no prescription data in the demo set "
            f"({', '.join(f'{t} {n}' for t, n in sorted(no_rx.items()))}); unknown, not zero."
            if no_rx
            else ""
        )
    )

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
        "date. Leaders use these to act before results arrive; calls are a proxy for engagement, not an outcome "
        "(S085). "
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
        f"Each open access issue is one patient start at stake: {abandon:.0%} of approved oral cancer "
        f"prescriptions were abandoned within 90 days (S066: all oral oncology drugs, 2014-15; applied per "
        f"open issue, A19) × ${value:,.0f} lifetime value per patient (A10, list "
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

# ---- 5. Safety reporting compliance (A4): counts and timeliness only ----
st.subheader("Safety reporting compliance")
k = st.columns(4)
k[0].metric("Potential safety reports from field notes", sk["flags"])
k[1].metric("Forwarded to drug safety", sk["forwarded"])
k[2].metric("Forwarded within one business day",
            f"{sk['on_time_rate']:.0%}" if sk["on_time_rate"] is not None else "–")  # fmt: skip
k[3].metric("Not yet forwarded", sk["not_forwarded"] + sk["incomplete"],
            help="Includes AI checks that could not finish: a failed check is never 'no concern'.")  # fmt: skip
st.caption(
    "Who: sales leadership and compliance. Decision: training or follow-up where reports are late. Target: one "
    "business day (A4, company convention confirmed by the mentor; the regulatory clock is separate). Case details "
    "stay with drug safety (Drug safety queue page). No public benchmark exists for field timeliness."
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
    a[3].metric("Accuracy on held-out test cases", f"{heldout[-1]['pass_rate']:.0%}",
                help=f"Latest held-out batch {heldout[-1]['batch']}, prompt {heldout[-1]['prompt_version']}.")  # fmt: skip
st.caption(
    "Who: sales leadership and AI operations. Decision: keep, coach or change the rollout. The industry frames "
    "adoption as usage, satisfaction and time (vendor-reported example: 27% less call preparation and follow-up time, S087; reps "
    "spend about two-thirds of their time away from customers, S088). This prototype measures usage directly; "
    f"time saved is not measured yet. {ad['reviews']} AI tag reviews so far, {ad['reviews_kept']} kept unchanged."
)

with st.expander("Not on this page on purpose"):
    st.markdown(
        "- **Time to first fill, prior-authorization approval and abandonment rates.** Consultancies propose time to "
        "fill as a field measure (S085) and specialty pharmacies track it (S086); these come from hub, "
        "pharmacy and claims data that is kept away from sales (hub firewall, S081). Leadership would see only aggregated, lagged versions; this prototype uses "
        "field-reported access issues instead.\n"
        "- **Rep rankings or rep names.** Territories only (R2).\n"
        "- **Note text and safety case details.** They stay with the rep and with drug safety."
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
        "cycles = $15,280 (Novartis list price, S094) × (62.8% who finish 39 cycles + 19.7% who stop for side effects after "
        "about 4.5) ≈ 25 cycles ≈ "
        f"${value:,.0f}. Patients who stop for other reasons count as 0, so it is a lower bound; "
        "net revenue after rebates is lower and not public. **Value protected** = issues the "
        "office reports resolved × the same rate × the same value: an estimate of what the "
        "follow-through protected, not proof that PFNA caused the start.",
        "Revenue at risk is shown next to the goal gap, not subtracted from it: an open access "
        "issue is a start at stake, not a start lost.",
        "Goals are fictional: the brand forecast split across territories by a market-potential "
        "index (data spine, PROPOSED T7/T8). Actual = synthetic NBRx for doctors aligned "
        "to the territory (data-spine alignment).",
        "Each territory has one rep in this pilot, so the territory table is a manager view only, "
        "never shown to reps.",
        "Follow-through counts hand-offs to access or medical information and safety forwards. "
        "Notes with no follow-up event are not counted there; they appear as 'No follow-up "
        "logged (unknown)' in the issue status.",
    ]
)
footer()
