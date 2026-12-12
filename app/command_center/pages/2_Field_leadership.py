from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, glossary, how_it_works, kpi, legend_line, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    KNOWN_OPEN_STATUSES,
    OPEN_STATUSES,
    STATUS_LABELS,
    access_issues,
    adoption,
    dollar_defaults,
    field_execution,
    followthrough,
    goal_gap,
    hcp_names,
    load_insights,  # noqa: E402
    month_ends,
    quarter_start_before,
    revenue_at_risk,
    risk_range,
    rx_as_of,
    safety_summary,
    territory_month_rx,
    territory_of,
    value_protected,
)

from pfna import geo
from pfna.insights import latest_run

page_setup(
    "Field leadership",
    "For district and regional sales leaders (sales-force effectiveness): are we on goal, where are patient starts at risk, and are safety "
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
n_known = int(df["status"].isin(KNOWN_OPEN_STATUSES).sum())
n_resolved = int((df["status"] == "resolved_per_office").sum())
low = float(d["value_conservative_usd"])


def _safety(when):
    """Leadership's safety numbers from the same summary as the Overview and Safety queue (live
    reports included), in this page's shape (Candis, Dec 11: one set of numbers on every page)."""
    s = safety_summary(when)
    fwd = s["on_time"] + s["late"]
    return {"flags": s["judged"], "forwarded": fwd, "on_time": s["on_time"],
            "on_time_rate": s["on_time"] / s["judged"] if s["judged"] else None,
            "not_forwarded": s["never"], "incomplete": s["decide"]}  # fmt: skip


# ---- 1. Scorecard: the numbers a sales leader opens first (NBRx goals are used in incentive plans, S025) ----
trm = pd.DataFrame(territory_month_rx(as_of))
gg_all = pd.DataFrame(goal_gap(as_of))
sk = _safety(as_of)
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
sk_prev = _safety(prev)
st.subheader("Scorecard")
with ui.card("fl-scorecard"):
    # Three numbers a sales leader owns (Kira, Dec 11: one question per page). Market share and TRx vs the
    # competitor live on Brand insights, so the board never sees the same measure twice with two windows.
    s = st.columns(3)
    pub = gg_all[gg_all["actual"].notna()] if not gg_all.empty else gg_all
    if not pub.empty:
        att = pub["actual"].sum() / pub["goal"].sum()
        pts = round((att - 1) * 100)
        # Gray gap to goal, not a red/green arrow: the Overview's arrow for this number compares with
        # last quarter, and two opposite arrows on one number confused readers (QA review, Dec 11).
        kpi(s[0], "NBRx goal attainment (YTD)", f"{att:.0%}", pts, f"{pts:+d} pts to goal", better=None,
            since="", help="New-to-brand patients vs goal, year to date. 100% = on goal. Goals are the "
                                  "brand forecast split across territories, the basis of incentive pay.")  # fmt: skip
    risk, risk_prev = (
        revenue_at_risk(n_open, abandon, value),
        revenue_at_risk(n_open_prev, abandon, value),
    )
    kpi(s[1], "Revenue at risk (est., WAC)", risk_range(n_known, n_open, abandon, value),
        risk - risk_prev if has_prev else None,
        f"{'+' if risk >= risk_prev else '-'}${abs(risk - risk_prev):,.0f}", better="down", since=since,
        help=f"{n_known} known open, up to {n_open} open or unknown access issues ({n_open_prev} on {prev:%b %-d}); "
             "list price, before rebates. Lower is better. Detail below.")  # fmt: skip
    if sk["flags"]:
        rate, rate_prev = sk["on_time"] / sk["flags"], sk_prev["on_time_rate"]
        pts = None if rate_prev is None or not has_prev else round(100 * (rate - rate_prev))
        kpi(s[2], "AE reports forwarded on time", f"{rate:.0%}", pts, None if pts is None else f"{pts:+d} pts", better="up",
            since=since,
            help=f"{sk['on_time']} of {sk['flags']} forwarded by the rep within one business day. Target: all.")  # fmt: skip
    legend_line()

# ---- 2. Goal attainment: new patients vs goal, district and territory ----
st.subheader(
    "NBRx goal attainment (IC goals)",
    help="Market share and Kisqali vs the competitor are on Brand insights; this page is about goal and execution.",
)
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
    st.markdown("**NBRx vs goal by month** · bars = NBRx (new patients), dashed line = goal")
    bars = (
        alt.Chart(month)
        .mark_bar(color="#1F6B5A", opacity=0.85, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=x_month,
            y=alt.Y("nbrx:Q", title="NBRx (new patients)"),
            tooltip=["Month", alt.Tooltip("nbrx:Q", format=".0f", title="NBRx"),
                     alt.Tooltip("goal:Q", format=".0f", title="Goal")],
        )
    )  # fmt: skip
    goal_line = (
        alt.Chart(month.dropna(subset=["goal"]))
        .mark_line(color="#4A4E54", strokeDash=[4, 3], point=True)
        .encode(x=x_month, y="goal:Q")
    )
    st.altair_chart((bars + goal_line).properties(height=220), width="stretch")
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
    show = [
        c
        for c in (
            "territory_id",
            "territory",
            "NBRx YTD",
            "Attainment YTD",
            "Share of new CDK4/6 patients (3 mo)",
        )
        if c in tt
    ]
    for c in show:  # whole percentages read faster than 74.90%
        if "Attainment" in c or "Share" in c:
            tt[c] = tt[c] * 100
    pct = st.column_config.NumberColumn(format="%.0f%%")
    st.dataframe(tt[show].rename(columns={"territory_id": "ID", "territory": "Territory",
                                          "Attainment YTD": "NBRx goal attainment YTD",
                                          "Share of new CDK4/6 patients (3 mo)": "NBRx share (last 3 mo)"}),
                 hide_index=True, width="stretch",
                 column_config={c: pct for c in ("NBRx goal attainment YTD", "NBRx share (last 3 mo)")} |
                 {c: st.column_config.NumberColumn(format="%.0f") for c in ("NBRx YTD",)})  # fmt: skip
    if "Attainment YTD" in tt and tt["Attainment YTD"].notna().any():
        st.markdown(
            "**NBRx goal attainment by territory, year to date** · dashed line = 100% of goal · "
            "<span style='color:#1F7A4D;font-weight:600'>green = on or above goal</span> · "
            "<span style='color:#B42318;font-weight:600'>red = below goal</span>",
            unsafe_allow_html=True,
        )
        att_df = tt[["territory", "Attainment YTD"]].dropna()
        att_df["Attainment YTD"] = att_df["Attainment YTD"] / 100
        # Same two colours as the goal-gap table below, so "below goal" reads the same everywhere on the page.
        # The label also says it in words (not colour alone, for colour-blind readers).
        att_df["Status"] = att_df["Attainment YTD"].map(
            lambda a: "On or above goal" if a >= 1 else "Below goal"
        )
        att_df["Label"] = att_df["Attainment YTD"].map(
            lambda a: f"{a:.0%} of goal" + ("" if a >= 1 else " · below")
        )
        enc = {"y": alt.Y("territory:N", title=None, sort=None)}
        att_bars = (
            alt.Chart(att_df)
            .mark_bar(cornerRadiusEnd=4, opacity=0.85)
            .encode(
                **enc,
                x=alt.X("Attainment YTD:Q", title="Actual vs goal", axis=alt.Axis(format="%"),
                        scale=alt.Scale(domain=[0, max(1.1, float(att_df["Attainment YTD"].max()) + 0.15)])),
                color=alt.Color("Status:N", legend=None,
                                scale=alt.Scale(domain=["On or above goal", "Below goal"],
                                                range=["#1F7A4D", "#B42318"])),
                tooltip=["territory", alt.Tooltip("Attainment YTD:Q", format=".0%", title="Of goal"), "Status:N"],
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

# ---- 3. Field execution: leading indicators from the CRM call log ----
st.subheader(
    "Field execution: reach and call plan adherence (leading indicators)",
    help="Reach = share of target HCPs called at least once this cycle; call plan adherence = calls made on targets vs "
    "planned so far. They move before prescriptions do.",
)
fe = pd.DataFrame(field_execution(as_of))
if fe.empty:
    st.write("No call plan for this date.")
else:
    fe = fe.assign(
        reach=fe["reach"] * 100,
        adherence=fe["adherence"] * 100,
        cycle=fe["cycle"].map(lambda c: " ".join(reversed(str(c).split("-")))),
    )  # 2026-Q2 -> Q2 2026
    fe_show = fe.rename(columns={"territory": "Territory", "cycle": "Cycle", "targets": "Target HCPs",
                                 "reached": "Reached", "reach": "Reach", "planned_calls": "Planned calls to date",
                                 "calls_on_targets": "Calls on targets", "adherence": "Call plan adherence"})  # fmt: skip
    st.dataframe(
        fe_show[["Territory", "Cycle", "Target HCPs", "Reached", "Reach", "Planned calls to date",
                 "Calls on targets", "Call plan adherence"]],
        hide_index=True, width="stretch",
        column_config={"Reach": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
                       "Call plan adherence": st.column_config.ProgressColumn(format="%.0f%%", min_value=0,
                                                                              max_value=100)},
    )  # fmt: skip

st.subheader(
    "Access: patient starts at risk",
    help="Prior authorization (PA), benefits or cost barriers reps hear about; unresolved ones risk abandonment.",
)
with ui.card("fl-kpis"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Access issues raised", len(df))
    c2.metric("Known open · unknown", f"{n_known} · {n_open - n_known}",
              help="Known open: handed to the access contact, or the office says still open. Unknown: nothing "
                   "logged since, or an office update whose topic is unclear.")  # fmt: skip
    c3.metric(
        "Starts at stake (estimate)",
        f"${abandon * value:,.0f} each",
        help=f"Per open issue: {abandon:.0%} never picked up × ${value:,.0f} lifetime value at list price. "
        f"Conservative case: ${abandon * low:,.0f} each.",
    )
    c4.metric(
        "Access issues resolved",
        f"{n_resolved} of {len(df)}",
        help=f"Issues the office reports resolved. Value at stake in them: "
        f"${value_protected(n_resolved, abandon, value):,.0f} at list price, not proof of cause.",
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
    "goal": "NBRx goal",
    "actual": "NBRx actual",
    "gap": "Gap",
    "access_issues": "Access issues",
    "open_or_unknown": "Open / unknown",
    "revenue_at_risk_estimate": "Revenue at risk (est.)",
}  # no TRx column beside access issues: volume never steers access help (A2, final review Dec 11)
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
                   for c in ("NBRx goal", "NBRx actual", "Access issues", "Open / unknown")},
)  # fmt: skip
if not with_data.empty:
    st.caption(f"NBRx goal, actual and gap: {' '.join(reversed(str(cycle).split('-')))} to date ({names}), "
               "published months only. Goals split the brand forecast across territories by market potential.")  # fmt: skip
with st.expander("NBRx goal vs actual by month"):
    if not gg.empty:
        st.dataframe(
            gg.assign(
                cycle=gg["cycle"].map(lambda c: " ".join(reversed(str(c).split("-")))),
                month=gg["month"].map(lambda ym: datetime.strptime(ym, "%Y-%m").strftime("%b %Y")),
            )[["territory", "cycle", "month", "goal", "actual", "gap"]].rename(
                columns={"territory": "Territory", "cycle": "Quarter", "month": "Month",
                         "goal": "NBRx goal", "actual": "NBRx actual", "gap": "Gap"}
            ),
            hide_index=True,
            width="stretch",
            column_config={c: st.column_config.NumberColumn(format="%.1f")
                           for c in ("NBRx goal", "NBRx actual", "Gap")},
        )  # fmt: skip
        st.caption("Blank actual = that month's Rx data is not published yet on this date.")

# ---- where to send access support first (L2: names, practice, topic, days open) ----
st.subheader(
    "Open access issues",
    help="Oldest first. Every open issue gets access support, whatever the doctor prescribes, so this list "
    "deliberately shows no prescription volumes (OIG inducement concern).",
)
names = hcp_names()
df["Doctor"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("hcp_name", h or "site-level"))
df["Practice"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("site_name", ""))
df["Topic"] = df["topic"].str.replace("_", " ").str.capitalize()
df["Days open"] = df["raised_at"].map(lambda t: max(0, (as_of - t).days))
df["Status"] = df["status_label"]
# "H030-E01 (rep recorded)" -> "Rep recorded": who the status comes from; record IDs stay in the back end.
df["Status from"] = (
    df["status_source"]
    .fillna("")
    .map(lambda s: (s[s.find("(") + 1 : s.rfind(")")] if "(" in s else s).capitalize() or "–")
)
df["Also raised in"] = df["also_raised_in"].map(
    lambda ids: f"{len(ids)} later note{'s' if len(ids) != 1 else ''}" if ids else ""
)
df["Territory"] = df["territory"]
df["Raised"] = df["raised_at"].map(
    lambda t: f"{t:%b} {t.day}, {t:%Y}"
)  # "Jan 9, 2026", like every page
# Access support never follows prescribing volume (Kira, Dec 11, after the compliance review): offering
# reimbursement help by how much a doctor prescribes is the inducement pattern OIG warns about (A2, S075).
# Oldest issue first; no Rx columns in this worklist.
# Issues from notes a rep logged live in the Rep Assistant get a tag, so a new one is easy to find
# in the oldest-first list (Candis, Dec 11; no note text or rep names here).
df["New"] = (
    df["note_id"].astype(str).str.startswith("LIVE-").map({True: "New · live call", False: ""})
)
n_live = int((df.open & (df["New"] != "")).sum())
if n_live:
    st.markdown(
        ui.chip(
            f"{n_live} open issue{'s' if n_live != 1 else ''} from live calls in the Rep Assistant",
            "green",
        ),
        unsafe_allow_html=True,
    )

# Where the open issues are (Candis, Dec 11; A42): a district manager sends access and reimbursement
# support by area. One dot per place, sized by open issues; counts only, no doctor names on the map.
locs = geo.site_locations()
open_df = df[df.open & df["site_id"].isin(locs)]
if not open_df.empty:
    LIVE_C, OPEN_C = "#3B5BA9", "#f47230"
    open_df = open_df.assign(
        city=open_df["site_id"].map(lambda s: locs[s]["city"]),
        lat=open_df["site_id"].map(lambda s: locs[s]["lat"]),
        lon=open_df["site_id"].map(lambda s: locs[s]["lon"]),
        live=open_df["New"] != "",
    )
    by_place = (
        open_df.groupby("city")
        .agg(
            lat=("lat", "mean"),
            lon=("lon", "mean"),
            n=("note_id", "count"),
            live=("live", "sum"),
            territory=("Territory", lambda t: ", ".join(sorted(set(t)))),
        )
        .reset_index()
        # Biggest dots first and live-call places last: deck.gl draws in order, so a small new dot
        # next to a busy place (Mount Vernon beside New Rochelle) stays visible on top.
        .sort_values(["live", "n"], ascending=[True, False])
    )
    # Dot area grows with the count, scaled to the busiest place (5 px for 1 issue up to 22 px for the
    # most). The old 6 + 3n capped at 18 px, so every place with 4+ issues looked the same.
    max_n = max(int(by_place["n"].max()), 2)
    pts = [
        {
            "lat": r.lat, "lon": r.lon, "radius": 5 + 17 * ((r.n - 1) / (max_n - 1)) ** 0.5,
            "color": LIVE_C if r.live else OPEN_C, "city": r.city, "territory": r.territory,
            "count": f"{r.n} open access issue{'s' if r.n != 1 else ''}",
            "new": f"{int(r.live)} new from a live call" if r.live else "",
        }
        for r in by_place.itertuples()
    ]  # fmt: skip
    # Blue only exists once a rep logs an access issue in the Rep Assistant (a live call); show its
    # legend entry only then, so the legend never names a colour that isn't on the map.
    legend = {"Open access issues": OPEN_C}
    if by_place["live"].any():
        legend["Includes a new one a rep just logged in the Rep Assistant"] = LIVE_C
    ui.legend(legend)
    ui.map_points(
        pts,
        tooltip="<b>{city}, NY</b><br/>{territory}<br/>{count}<br/>{new}",
        key="fl-access-map",
        height=340,
    )
    st.caption(
        "Bigger dot = more open issues at practices in that place. Use it to send access and "
        "reimbursement support by area. " + geo.CAPTION
    )
open_cols = [
    "New",
    "Doctor",
    "Practice",
    "Territory",
    "Topic",
    "Days open",
    "Status",
    "Status from",
]
st.dataframe(
    df[df.open].sort_values(["raised_at", "note_id"])[open_cols],
    hide_index=True,
    width="stretch",
)
with st.expander("All issues, including resolved"):
    st.caption(
        "One row per access problem. A later note at the same office about the same kind of "
        'problem, while it is still open, updates that row ("Raised again") instead of '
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
        ].rename(columns={"Also raised in": "Raised again"}),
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
    ft["kind"] = ft["kind"].astype(str).str.capitalize()  # "hand-off" -> "Hand-off"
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
k[0].metric("Potential AEs in field notes", sk["flags"])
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
        f"- **Revenue at risk** = access issues × {abandon:.0%} (share of approved oral cancer "
        f"prescriptions never picked up) × ${value:,.0f} lifetime value per patient, shown as a range: known "
        "open issues up to all open or unknown. A sized opportunity for a pilot to test, not a forecast.\n"
        "- **Lifetime value per patient** = $15,280 list price per 28-day cycle × about 25 expected "
        "cycles (most patients finish 3 years of treatment; about 1 in 5 stop early for side effects). "
        "Net revenue after rebates is lower.\n"
        "- **Access issues resolved** is a count; the value at stake in them (same rate × same value) is in "
        "its help, not a headline: the office, the access team and the payer did the work.\n"
        "- One access issue is treated as one patient start. Prescription volume is not multiplied in "
        "and never decides which issues get access help: every open issue does."
    )
st.caption(
    "No note text and no rep names on this page. Missing records stay unknown, never assumed."
)

how_it_works(
    [
        "Territories are listed in fixed order, not ranked. Each territory has one rep in this pilot, so "
        "the territory table is a manager view only, never shown to reps.",
        "**Brand data** is modelled on Kisqali's real direction since the Sept 2024 adjuvant approval: "
        "Kisqali's share of new patients holds steady while total prescriptions keep rising, because patients stay on "
        "therapy for up to 3 years and abemaciclib has been approved for adjuvant use longer. Published monthly, "
        "about two weeks after month end. Arrows on the scorecard compare with the end of the previous quarter.",
        "**Goals** split the brand forecast across territories by market potential. Actual = "
        "new-to-brand patients of the doctors aligned to the territory.",
        f"**Dollar estimates:** with the conservative ${low:,.0f} per patient, "
        f"{risk_range(n_known, n_open, abandon, low)} is at risk. The share never picked up "
        f"ranges {float(d['abandon_rate_low']):.0%}–{float(d['abandon_rate_high']):.0%} with the patient's "
        "out-of-pocket cost. Revenue at risk sits next to the goal gap, not subtracted from it: an open access "
        "issue is a start at stake, not a start lost.",
        "**Field execution** comes from the CRM call log; calls show engagement, not outcomes. Call content is "
        "never shown here.",
        "**Access issue status** comes only from records (follow-up events, or a later note where the office "
        "states the status). Notes with no follow-up event appear as 'No follow-up logged (unknown)'. If one office "
        "note says it's handled while issues on different topics are open, none counts as resolved: 'Office update, "
        "topic unclear' (A19).",
        "**Safety target:** one business day, a company convention; the regulatory clock is separate.",
        "**Assistant adoption** is usage measured directly; time saved is not measured yet (one vendor reports "
        f"27% less call preparation and follow-up time with a field assistant). {ad['reviews']} AI tag reviews "
        f"so far, {ad['reviews_kept']} kept unchanged.",
    ]
)

glossary(["Field force / SFE", "NBRx", "Goal attainment / IC", "Leading vs lagging indicators",
          "Reach and frequency", "Call / detail", "Hub / patient services", "Utilization management (PA, step edit)",
          "Specialty pharmacy", "Abandonment", "WAC / gross-to-net", "Lifetime value", "Compliance / anti-kickback",
          "Pharmacovigilance (PV)"])  # fmt: skip
footer()
