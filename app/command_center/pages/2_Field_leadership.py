from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, glossary, how_it_works, kpi, page_setup, require, ui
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
    "For district sales leaders: are territories on goal, is the field executing the call plan, where are patient "
    "starts at risk, and are AE reports on time?",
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
        f"{n_open - n_open_prev:+d} open issues", better="down", since=since,
        help=f"{n_known} known open, up to {n_open} open or unknown access issues ({n_open_prev} on {prev:%b %-d}); "
             "list price, before rebates. Lower is better. Detail below.")  # fmt: skip
    if sk["flags"]:
        rate, rate_prev = sk["on_time"] / sk["flags"], sk_prev["on_time_rate"]
        pts = None if rate_prev is None or not has_prev else round(100 * (rate - rate_prev))
        kpi(s[2], "AE reports forwarded on time", f"{rate:.0%}", pts, None if pts is None else f"{pts:+d} pts", better="up",
            since=since,
            help=f"{sk['on_time']} of {sk['flags']} forwarded by the rep within one business day. Target: all.")  # fmt: skip

# ---- 2. Are we on goal? District by month, then one territory scorecard (goal + leading indicators) ----
# Dec 11 (Kira): one cohesive page, one table per question. The territory scorecard merges what used to be
# three tables (NBRx/attainment, quarter goal gap, field execution); access by territory sits in the access
# section, apart from prescription volume (A2: volume never steers access help).
st.subheader(
    "Goal attainment: are we on goal?",
    help="NBRx (new-to-brand patients) vs the IC goal: the brand forecast split across territories. Market share "
    "and Kisqali vs the competitor are on Brand insights.",
)
gg = pd.DataFrame(goal_gap(as_of))
with_data = gg[gg["actual"].notna()] if not gg.empty else gg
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
    left, right = st.columns(2, gap="large")
    with left:
        st.markdown("**District NBRx vs goal by month** · bars = NBRx, dashed line = goal")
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
        st.altair_chart((bars + goal_line).properties(height=300), width="stretch")

    last3 = sorted(trm["month"].unique())[-3:]
    sc = (
        trm[trm.month.isin(last3)]
        .groupby(["territory_id", "territory"])
        .sum(numeric_only=True)
        .reset_index()
    )
    sc["nbrx_ytd"] = sc["territory_id"].map(trm.groupby("territory_id")["nbrx"].sum())
    if not pub.empty:
        gy = pub.groupby("territory_id")[["goal", "actual"]].sum()
        sc["attain"] = sc["territory_id"].map(gy["actual"] / gy["goal"])
    if "class_nbrx" in sc:
        sc["share3"] = sc["nbrx"] / sc["class_nbrx"]
    qlabel = ""
    if not with_data.empty:
        cycle = with_data["cycle"].max()  # the latest quarter with any published month
        cur = with_data[with_data["cycle"] == cycle]
        q = cur.groupby("territory_id")[["goal", "actual"]].sum()
        sc["qgap"] = sc["territory_id"].map(q["actual"] - q["goal"])
        qmonths = ", ".join(
            datetime.strptime(x, "%Y-%m").strftime("%b") for x in sorted(cur["month"].unique())
        )
        qlabel = f"{' '.join(reversed(str(cycle).split('-')))} to date ({qmonths})"
    fe = pd.DataFrame(field_execution(as_of))
    if not fe.empty:
        sc = sc.merge(
            fe[["territory", "targets", "reach", "adherence"]], on="territory", how="left"
        )
    sc = sc.sort_values("territory_id")

    with right:
        if "attain" in sc and sc["attain"].notna().any():
            st.markdown(
                "**NBRx goal attainment by territory, YTD** · "
                "<span style='color:#1F7A4D;font-weight:600'>green = on or above goal</span> · "
                "<span style='color:#B42318;font-weight:600'>red = below</span>",
                unsafe_allow_html=True,
            )
            att_df = sc[["territory", "attain"]].dropna()
            # Same two colours as the gap column below, so "below goal" reads the same everywhere on the page.
            # The label also says it in words (not colour alone, for colour-blind readers).
            att_df["Status"] = att_df["attain"].map(
                lambda a: "On or above goal" if a >= 1 else "Below goal"
            )
            att_df["Label"] = att_df["attain"].map(
                lambda a: f"{a:.0%}" + ("" if a >= 1 else " · below")
            )
            enc = {"y": alt.Y("territory:N", title=None, sort=list(att_df["territory"]))}
            att_bars = (
                alt.Chart(att_df)
                .mark_bar(cornerRadiusEnd=4, opacity=0.85)
                .encode(
                    **enc,
                    x=alt.X("attain:Q", title="Actual vs goal", axis=alt.Axis(format="%"),
                            scale=alt.Scale(domain=[0, max(1.1, float(att_df["attain"].max()) + 0.2)])),
                    color=alt.Color("Status:N", legend=None,
                                    scale=alt.Scale(domain=["On or above goal", "Below goal"],
                                                    range=["#1F7A4D", "#B42318"])),
                    tooltip=[alt.Tooltip("territory:N", title="Territory"),
                             alt.Tooltip("attain:Q", format=".0%", title="Of goal"), "Status:N"],
                )
            ) + alt.Chart(att_df).mark_text(align="left", dx=6, color="#1E2124").encode(
                **enc, x="attain:Q", text="Label:N"
            )  # fmt: skip
            att_rule = (
                alt.Chart(pd.DataFrame({"x": [1.0]}))
                .mark_rule(color="#4A4E54", strokeDash=[4, 3], size=2)
                .encode(x="x:Q")
            )
            st.altair_chart((att_bars + att_rule).properties(height=300), width="stretch")

    st.markdown(
        "**Territory scorecard** · goal results, then the leading indicators that move before prescriptions",
        help="Reach = share of target HCPs called at least once this quarter. Calls vs plan = calls made on "
        "target HCPs vs planned so far. Gap to goal QTD = NBRx minus goal this quarter, published months only. "
        "Goals split the brand forecast across territories by market potential. Rx data arrives about two "
        "weeks after month end. Listed in territory order, not ranked.",
    )
    view = pd.DataFrame({"Territory": sc["territory"]})
    view["NBRx YTD"] = sc["nbrx_ytd"]
    if "attain" in sc:
        view["Goal attainment YTD"] = sc["attain"] * 100
    if "qgap" in sc:
        view["Gap to goal QTD"] = sc["qgap"].map(
            lambda g: (
                ""
                if pd.isna(g)
                else (
                    "0 · on goal"
                    if round(g) == 0
                    else f"{round(g):+d} · {'below' if g < 0 else 'above'}"
                )
            )
        )
    if "share3" in sc:
        view["NBRx share (3 mo)"] = sc["share3"] * 100
    if "reach" in sc:
        view["Target HCPs"] = sc["targets"]
        view["Reach"] = sc["reach"] * 100
        view["Calls vs plan"] = sc["adherence"] * 100

    def _gap_colour(v: str) -> str:
        if not isinstance(v, str) or not v:
            return ""
        return (
            "color: #B42318; font-weight: 600"
            if "below" in v
            else "color: #1F7A4D; font-weight: 600"
        )

    pct = st.column_config.NumberColumn(format="%.0f%%")
    bar = st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100)
    st.dataframe(
        view.style.map(_gap_colour, subset=["Gap to goal QTD"]) if "Gap to goal QTD" in view else view,
        hide_index=True,
        width="stretch",
        column_config={"NBRx YTD": st.column_config.NumberColumn(format="%.0f"),
                       "Goal attainment YTD": pct, "NBRx share (3 mo)": pct,
                       "Reach": bar, "Calls vs plan": bar},
    )  # fmt: skip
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

# ---- 3. Where are patient starts at risk? Access tiles, map, by territory, then the worklist ----
st.subheader(
    "Access: where are patient starts at risk?",
    help="Prior authorization (PA), benefits or cost barriers reps hear about; unresolved ones risk abandonment. "
    "Map: bigger dot = more open issues at practices in that place, to send access and reimbursement support "
    "by area. Dots sit at town or borough level, not street addresses.",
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

# ---- where to send access support first (L2: names, practice, topic, days open) ----
names = hcp_names()
df["Doctor"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("hcp_name", h or "site-level"))
df["Practice"] = df["hcp_id"].map(lambda h: names.get(h, {}).get("site_name", ""))
df["Topic"] = df["topic"].str.replace("_", " ").str.capitalize()
df["Days since raised"] = df["raised_at"].map(lambda t: max(0, (as_of - t).days))
df["Status"] = df["status_label"]
# "H030-E01 (rep recorded)" -> "Rep recorded": who the status comes from; record IDs stay in the back end.
df["Last update from"] = (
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
# Access by territory: counts, dollars at risk and hand-off speed, with no prescription volume beside them
# (A2, compliance review Dec 11). Merges the old goal-gap table's access columns and the follow-through table.
acc = (
    df.groupby("territory")
    .agg(raised=("note_id", "count"), open_unknown=("open", "sum"))
    .reset_index()
)
ft = pd.DataFrame(followthrough(territories=terr))
if not ft.empty:
    ho = (
        ft[ft["kind"].astype(str).str.lower().str.startswith("hand")]
        .groupby("territory")["days"]
        .median()
        * 24
    )
    acc["handoff_h"] = acc["territory"].map(ho)
acc["risk"] = acc["open_unknown"].map(lambda n: revenue_at_risk(int(n), abandon, value))
# Same order as the territory scorecard: by territory ID (goal data carries the IDs), never ranked.
_TERR_ORDER = (
    {
        n: i
        for i, n in enumerate(
            gg.drop_duplicates("territory").sort_values("territory_id")["territory"]
        )
    }
    if not gg.empty
    else {}
)
acc_view = pd.DataFrame({
    "Territory": acc["territory"],
    "Access issues raised": acc["raised"],
    "Open / unknown": acc["open_unknown"],
    "Revenue at risk, up to (est.)": acc["risk"].map(lambda v: f"${v:,.0f}"),
    **({"Median hand-off (hours)": acc["handoff_h"]} if "handoff_h" in acc else {}),
})  # fmt: skip
st.markdown(
    "**Access by territory**",
    help="Revenue at risk = open or unknown issues × share never picked up × lifetime value, at list price. "
    "Median hand-off = hours from the call note to the rep handing the issue to the access contact. "
    "No prescription volume here: every open issue gets access help.",
)
st.dataframe(
    acc_view.sort_values("Territory", key=lambda s: s.map(lambda n: _TERR_ORDER.get(n, 99))),
    hide_index=True,
    width="stretch",
    column_config={"Median hand-off (hours)": st.column_config.NumberColumn(format="%.0f h")},
)
st.markdown(
    "**Open access issues** · oldest first",
    help="Every open issue gets access support, whatever the doctor prescribes, so this list deliberately shows "
    "no prescription volumes (OIG inducement concern). Days since raised counts from the call note; an issue "
    "with no update logged stays open until the office or the access team records an outcome.",
)
# "New" shows only once a live-call issue exists (Dec 11): an always-empty first column read as noise.
open_cols = [
    *(["New"] if n_live else []),
    "Doctor",
    "Practice",
    "Territory",
    "Topic",
    "Days since raised",
    "Status",
    "Last update from",
]
st.dataframe(
    df[df.open].sort_values(["raised_at", "note_id"])[open_cols],
    hide_index=True,
    width="stretch",
)
with st.expander("All issues, including resolved"):
    st.dataframe(
        df[
            [
                "Doctor",
                "Practice",
                "Territory",
                "Raised",
                "Topic",
                "Status",
                "Last update from",
                "Also raised in",
            ]
        ].rename(columns={"Also raised in": "Raised again"}),
        hide_index=True,
        width="stretch",
    )

# ---- 5. Safety reporting compliance: counts and timeliness only ----
st.subheader(
    "AE reporting compliance",
    help="Target: every report forwarded within one business day. Late reports show where training is needed. "
    "Case details stay with drug safety.",
)
# The story leadership needs (Kira, Dec 13): what reps sent themselves, and what still reached drug safety in time
# because the assistant flagged it. "Not yet forwarded" read as pending; these reports' deadlines have passed.
ss = safety_summary(as_of)
k = st.columns(4)  # the rep on-time rate is the scorecard's tile, not repeated here
k[0].metric("Potential AEs in field notes", sk["flags"])
k[1].metric("Sent by the rep", sk["forwarded"])
k[2].metric("Rep did not send", sk["not_forwarded"] + sk["incomplete"],
            help="Deadline passed with no report from the rep (includes AI checks that could not finish: a failed "
            "check is never 'no concern'). The assistant's flag sends these to drug safety; training follows.")  # fmt: skip
k[3].metric("Reached drug safety on time",
            f"{ss['reached_on_time']} of {ss['reach_judged']}" if ss["reach_judged"] else "–",
            help="Within one business day of the rep hearing it, by the rep's report or by drug safety taking it in "
            "from the assistant's flag.")  # fmt: skip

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

how_it_works(
    [
        "No note text and no rep names on this page. Missing records stay unknown, never assumed.",
        "One row per access problem: a later note at the same office about the same kind of problem, while it "
        "is still open, updates that row (Raised again) instead of counting again, so dollars are not double "
        "counted.",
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
