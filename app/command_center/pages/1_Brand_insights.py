"""Brand insights: what doctors and their offices are telling the field, for the brand team.

Executive feedback (Kira, Dec 10): the page was text heavy and opened on a privacy control. Now it
opens on four theme tiles (how many notes, how many doctors, change vs last quarter, colour-coded),
then one ranked chart of the most common topics, then brand performance. Privacy settings, tables and
method notes are folded into expanders. The privacy rule (A14) still applies to every number shown.
"""

from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import details, footer, kpi, legend_line, page_setup, require, ui
from cc_data import BRAND, INSIGHTS_RUNS, load_insights, territory_rx

from pfna.insights import (
    A14_MIN_HCPS,
    A14_MIN_NOTES,
    A14_MIN_REPS,
    DEMO_MIN_HCPS,
    DEMO_MIN_NOTES,
    DEMO_MIN_REPS,
    THEME_TYPE_LABELS,
    ThemeType,
    Threshold,
    aggregate,
    latest_run,
)

page_setup(
    "Brand insights",
    "What doctors and their offices are telling the field, Jan–Jun 2026, and how the brand is doing.",
    section="Commercial",
)
require("brand_insights")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.info(
        "Field insights are not ready yet. They appear after the next analysis of field notes; "
        "check back tomorrow or ask the platform team."
    )
    footer()
    st.stop()
run = load_insights(run_dir)
m, u = run["manifest"], run["usage"]
# Never display note text, rep IDs or HCP IDs on this page: drop them right away.
rows = [{k: v for k, v in t.items() if k not in ("evidence", "label")} for t in run["themes"]]
for r in rows:
    r["quarter"] = f"Q{(int(r['month'][5:7]) - 1) // 3 + 1}"

# The privacy control sits at the bottom of the page (an expert setting); its value is read here.
STANDARD, PILOT = "Standard", "Pilot view"
mode = st.session_state.get("bi_privacy") or STANDARD
th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS) if mode == PILOT else Threshold()
if th.is_a14:
    st.markdown(
        ui.chip(
            f"Topics shown from {A14_MIN_NOTES}+ notes, {A14_MIN_REPS}+ reps, {A14_MIN_HCPS}+ doctors",
            "green",
        ),
        unsafe_allow_html=True,
    )  # fmt: skip
else:
    st.markdown(
        ui.chip("Pilot view: smaller groups shown for the demo, not for real decisions", "amber"),
        unsafe_allow_html=True,
    )  # fmt: skip

PALETTE = ["#1F6B5A", "#C8833A", "#5B6B7A", "#9A5B4F", "#7C8F5A", "#A89F91"]  # fixed per theme type


def _mon(ym: str) -> str:
    """'2026-03' -> 'Mar' for chart axes."""
    return datetime.strptime(ym, "%Y-%m").strftime("%b")


# ---- 1. What the field is hearing: one tile per theme type, Q2 vs Q1 ----
st.subheader("What the field is hearing")
by_type = {a["theme_type"]: a for a in aggregate(rows, ["theme_type"], th)}
by_q = {(a["theme_type"], a["quarter"]): a for a in aggregate(rows, ["theme_type", "quarter"], th)}
topics = [t for t in aggregate(rows, ["theme_type", "topic"], th) if not t["suppressed"]]
top_topic = {}
for t in sorted(topics, key=lambda t: -t["notes"]):
    top_topic.setdefault(t["theme_type"], t)
# (theme, what a rise means): access barriers, objections and competitor use rising are bad news for
# the brand; education needs rising is demand for approved material, so no good/bad judgement.
TILES = [
    (ThemeType.access_barrier, "down", "Access barriers"),
    (ThemeType.education_need, None, "Education requests"),
    (ThemeType.competitor_mention, "down", "Competitor mentions"),
    (ThemeType.objection, "down", "Objections"),
]
with ui.card("bi-tiles"):
    cols = st.columns(len(TILES))
    for col, (tt, better, label) in zip(cols, TILES, strict=True):
        a = by_type.get(tt.value)
        if not a or a["suppressed"]:
            col.metric(label, "Hidden", help="Too few notes to show under the privacy rule.")
            continue
        q1, q2 = by_q.get((tt.value, "Q1")), by_q.get((tt.value, "Q2"))
        top = top_topic.get(tt.value)
        hint = f"{a['hcps']} doctors" + (
            f"; top topic: {top['topic'].replace('_', ' ')}" if top else ""
        )
        if q1 and q2 and not q1["suppressed"] and not q2["suppressed"]:
            diff = q2["notes"] - q1["notes"]
            kpi(col, label, f"{a['notes']} notes", diff, f"{diff:+d}", better=better,
                since="Q2 vs Q1", help=f"Distinct notes, Jan–Jun ({hint}). Q1 {q1['notes']}, Q2 {q2['notes']}.")  # fmt: skip
        else:
            col.metric(label, f"{a['notes']} notes",
                       help=f"Distinct notes, Jan–Jun ({hint}). Quarter trend hidden for privacy.")  # fmt: skip
    legend_line()

# ---- 2. The most common topics, ranked ----
n_hidden = sum(1 for t in aggregate(rows, ["theme_type", "topic"], th) if t["suppressed"])
st.subheader(
    "Most common topics",
    help=f"Number of notes per topic, Jan–Jun. {n_hidden} smaller topics are hidden for privacy.",
)
if topics:
    tdf = pd.DataFrame(sorted(topics, key=lambda t: -t["notes"])[:10])
    tdf["Topic"] = tdf["topic"].str.replace("_", " ").str.capitalize()
    tdf["Theme"] = tdf["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
    # Fixed colour per theme type (a type keeps its colour whatever else is shown); legend lists only
    # the types present.
    colour = dict(zip([THEME_TYPE_LABELS[t] for t in ThemeType], PALETTE, strict=True))
    present = [t for t in colour if t in set(tdf["Theme"])]
    base = alt.Chart(tdf).encode(
        y=alt.Y(
            "Topic:N",
            sort=list(tdf["Topic"]),
            title=None,
            axis=alt.Axis(labelLimit=320, labelOverlap=False),
        )
    )
    bars = base.mark_bar(cornerRadiusEnd=4).encode(
        x=alt.X("notes:Q", title="Notes", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("Theme:N", scale=alt.Scale(domain=present, range=[colour[t] for t in present]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Topic", "Theme", alt.Tooltip("notes:Q", title="Notes"), alt.Tooltip("hcps:Q", title="Doctors")],
    )  # fmt: skip
    labels = base.mark_text(align="left", dx=4, color="#4A4E54").encode(x="notes:Q", text="notes:Q")
    st.altair_chart((bars + labels).properties(height={"step": 30}), width="stretch")
else:
    st.info("Every topic is too small to show under the privacy rule.")

# ---- 3. Brand performance (Rx data) next to what the field heard ----
st.subheader("Brand performance: territory prescriptions by month")
# Only Rx months published by the insights run's date: the notes and the Rx data share one as-of date.
perf = pd.DataFrame(territory_rx(BRAND, datetime.fromisoformat(m["as_of"])))
if perf.empty:
    st.write("No brand data.")
else:
    first, last = perf.iloc[:2], perf.iloc[-2:]
    month = perf.month.iloc[-1]
    with ui.card("bi-rx"):
        k = st.columns(4)
        g = last.trx.sum() / first.trx.sum() - 1
        kpi(k[0], f"Kisqali TRx, {month}", f"{perf.trx.iloc[-1]:,.0f}", g, f"{g:+.0%}",
            better="up", since="vs first two months", trend=list(perf.trx),
            help="Total prescriptions in the district, latest published month.")  # fmt: skip
        g = last.nbrx.sum() / max(1, first.nbrx.sum()) - 1
        kpi(k[1], f"New-to-brand patients, {month}", f"{perf.nbrx.iloc[-1]:,.0f}", g, f"{g:+.0%}",
            better="up", since="vs first two months", trend=list(perf.nbrx),
            help="Patients starting Kisqali, latest published month.")  # fmt: skip
        has_class = "class_trx" in perf
        if has_class:
            k[2].metric(
                "Share of new CDK4/6 patients",
                f"{perf.nbrx.sum() / perf.class_nbrx.sum():.0%}",
                help="Kisqali's share of patients starting any adjuvant CDK4/6 inhibitor, year to date.",
            )
            pts = round((perf.trx_share.iloc[-1] - perf.trx_share.iloc[0]) * 100)
            kpi(k[3], "Share of CDK4/6 prescriptions", f"{perf.trx_share.iloc[-1]:.0%}", pts,
                f"{pts:+d} pts", better="up", since=f"since {perf.month.iloc[0]}",
                trend=[100 * v for v in perf.trx_share],
                help="Kisqali's share of all adjuvant CDK4/6 prescriptions.")  # fmt: skip
    long = perf.melt(
        "month", [c for c in ("trx", "abemaciclib_trx") if c in perf], "measure", "value"
    )
    long["measure"] = long["measure"].map(
        {"trx": "Kisqali", "abemaciclib_trx": "Abemaciclib (competitor)"}
    )
    long["Month"] = long["month"].map(_mon)
    st.altair_chart(
        alt.Chart(long)
        .mark_line(point=True, strokeWidth=2.5)
        .encode(
            x=alt.X("Month:N", title=None, sort=[_mon(x) for x in perf.month], axis=alt.Axis(labelAngle=0)),
            y=alt.Y("value:Q", title="Prescriptions (TRx)"),
            color=alt.Color("measure:N", title=None, legend=alt.Legend(orient="top"),
                            scale=alt.Scale(domain=["Kisqali", "Abemaciclib (competitor)"],
                                            range=["#1F6B5A", "#A89F91"])),
            tooltip=["Month", "measure", alt.Tooltip("value:Q", format=",.0f")],
        )
        .properties(height=240),
        width="stretch",
    )  # fmt: skip
    # Said from the data, so the sentence can't go stale when the brand set changes.
    if "abemaciclib_trx" in perf:
        gap0 = perf.abemaciclib_trx.iloc[0] - perf.trx.iloc[0]
        gap1 = perf.abemaciclib_trx.iloc[-1] - perf.trx.iloc[-1]
        if gap1 <= 0:
            msg = "Kisqali now leads the competitor in total prescriptions."
        elif gap1 < gap0:
            msg = f"Kisqali is closing the gap on the competitor: {gap0:,.0f} → {gap1:,.0f} prescriptions a month."
        else:
            msg = f"The gap to the competitor is widening: {gap0:,.0f} → {gap1:,.0f} prescriptions a month."
        st.markdown(
            f"**{msg}**", help="Syndicated Rx data arrives about two weeks after month end."
        )

# ---- 4. By territory (shown only if the privacy minimum lets anything through) ----
reg = pd.DataFrame(aggregate(rows, ["theme_type", "territory"], th))
vis = reg[~reg.suppressed]
if not vis.empty:  # in this small pilot every region is under the privacy floor, so it stays hidden
    st.subheader("By territory")
    vis = vis.assign(Theme=vis.theme_type.map(lambda x: THEME_TYPE_LABELS[ThemeType(x)]))
    st.altair_chart(
        alt.Chart(vis)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            y=alt.Y("territory:N", title=None),
            x=alt.X("notes:Q", title="Notes", stack=True),
            color=alt.Color("Theme:N", title=None, legend=alt.Legend(orient="top")),
            tooltip=["territory", "Theme", "notes"],
        )
        .properties(height=160),
        width="stretch",
    )

# ---- fine print: tables, privacy setting, method ----
with st.expander("Tables: every theme and month", icon=":material/table:"):
    for key, title in ((["theme_type"], "By theme"), (["theme_type", "topic"], "By topic"),
                       (["theme_type", "month"], "By month")):  # fmt: skip
        t = pd.DataFrame(aggregate(rows, key, th))
        t["theme_type"] = t["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
        if "topic" in t:
            t["topic"] = t["topic"].str.replace("_", " ")
        for c in ("notes", "reps", "hcps"):
            t[c] = [
                ("too few yet" if s else f"{int(v)}")
                for v, s in zip(t[c], t.suppressed, strict=True)
            ]
        st.markdown(f"**{title}**")
        st.dataframe(
            t.drop(columns=["suppressed", "secondary"]).rename(
                columns={"theme_type": "Theme", "topic": "Topic", "month": "Month", "notes": "Notes",
                         "reps": "Reps", "hcps": "Doctors"}),
            hide_index=True, width="stretch",
        )  # fmt: skip

with st.expander("Privacy minimum", icon=":material/lock:"):
    st.segmented_control(
        "Privacy minimum",
        [STANDARD, PILOT],
        default=STANDARD,
        key="bi_privacy",
        help=f"A topic appears once at least {A14_MIN_NOTES} notes from {A14_MIN_REPS} reps about "
        f"{A14_MIN_HCPS} doctors mention it, so one person's notes never become a trend and no rep or "
        f"doctor can be singled out. The pilot view lowers this to {DEMO_MIN_NOTES} notes from "
        f"{DEMO_MIN_REPS} reps about {DEMO_MIN_HCPS} doctors so the small pilot has something to show.",
    )

details(
    "How this works",
    [
        f"{u['notes']} notes analysed by the AI; {u['incomplete']} could not be read automatically and the "
        "platform team checks them (kept, not dropped). Counts are distinct notes, not mentions.",
        "A by-territory view appears only when a territory clears the privacy minimum; in this small pilot "
        "none does.",
        "Safety topics are counts only: each case goes to drug safety separately, and a count here is not a "
        "safety assessment. Competitor mentions come only from what doctors volunteered.",
        "Note text, rep names and doctor names never reach this page. A few extra groups are held back so a "
        "hidden count can't be worked out by subtraction.",
        "Brand data is fictional, shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: new "
        "patients level off at a high share while total prescriptions keep rising, because patients stay on "
        "therapy for up to 3 years. Novartis reports a US new-patient share above 60% (company claim).",
        "Topic labels come from an AI model; each is checked against the note's exact words, not for meaning.",
    ],
)
footer()
