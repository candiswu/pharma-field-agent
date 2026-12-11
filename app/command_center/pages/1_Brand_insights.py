"""Brand insights: what doctors and their offices are telling the field, for the brand team.

Executive feedback (Kira, Dec 10): the page was text heavy and opened on a privacy control. Now it
opens on four theme tiles (how many notes, how many doctors, change vs last quarter, colour-coded),
then one ranked chart of the most common topics, then brand performance. Privacy settings, tables and
method notes are folded into expanders. The privacy rule (A14) still applies to every number shown.

Kira's review (Dec 11): one storyline, what we hear -> which doctors (HCP segments, moved here from
their own page: segmentation is owned by brand and commercial analytics) -> how the brand is doing.
Theme tiles compare quarters as a share of notes analysed, so a quarter with fewer notes doesn't look
like a falling theme.
"""

from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import details, footer, kpi, legend_line, page_setup, require, ui
from cc_data import (
    BRAND,
    INSIGHTS_RUNS,
    NOT_CALLED_DAYS,
    analysed_notes_by_quarter,
    load_insights,
    segment_summary,
    territory_rx,
)

from pfna import segments as sg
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
per_q = analysed_notes_by_quarter(run)  # every note read, with or without a theme
with ui.card("bi-tiles"):
    cols = st.columns(len(TILES))
    for col, (tt, better, label) in zip(cols, TILES, strict=True):
        a = by_type.get(tt.value)
        if not a or a["suppressed"]:
            col.metric(label, "Too few", help="Fewer notes than the privacy minimum, so not shown.")
            continue
        q1, q2 = by_q.get((tt.value, "Q1")), by_q.get((tt.value, "Q2"))
        top = top_topic.get(tt.value)
        hint = f"{a['hcps']} doctors" + (
            f"; top topic: {top['topic'].replace('_', ' ')}" if top else ""
        )
        # Compare the SHARE of notes analysed: Q2 has fewer notes than Q1 (June is partly published), so a
        # raw count would show almost every theme falling. Shown only when both quarters pass the privacy
        # minimum (which also keeps tiny counts from producing an arrow).
        if (
            q1
            and q2
            and not q1["suppressed"]
            and not q2["suppressed"]
            and per_q.get("Q1")
            and per_q.get("Q2")
        ):
            r1, r2 = q1["notes"] / per_q["Q1"], q2["notes"] / per_q["Q2"]
            pts = round((r2 - r1) * 100)
            kpi(col, label, f"{a['notes']} notes", pts, f"{pts:+d} pts", better=better,
                since="share, Q2 vs Q1",
                help=f"Distinct notes, Jan–Jun ({hint}). Q1: {q1['notes']} of {per_q['Q1']} notes "
                f"({r1:.0%}); Q2: {q2['notes']} of {per_q['Q2']} ({r2:.0%}). Directional: pilot counts are small.")  # fmt: skip
        else:
            col.metric(label, f"{a['notes']} notes",
                       help=f"Distinct notes, Jan–Jun ({hint}). Quarter change hidden: too few notes in a quarter.")  # fmt: skip
    legend_line()

# ---- 2. The most common topics, ranked ----
n_hidden = sum(1 for t in aggregate(rows, ["theme_type", "topic"], th) if t["suppressed"])
st.subheader(
    "Most common topics",
    help=f"Number of notes per topic, Jan–Jun. {n_hidden} smaller topics are hidden: a topic shows only "
    "when enough reps and doctors are behind it, so one rep's notes never become a trend and no rep or "
    "doctor can be singled out. More reps in the field means more topics.",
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
st.markdown(
    ui.chip(
        f"{len(topics)} of {len(topics) + n_hidden} topics shown (privacy minimum: {th.min_notes} notes, "
        f"{th.min_reps} reps, {th.min_hcps} doctors)"
        + ("" if th.is_a14 else ": pilot view, not for decisions"),
        "green" if th.is_a14 else "amber",
    ),
    unsafe_allow_html=True,
)

# ---- 3. Which doctors: HCP segments from prescription data, with what reps hear from each ----
# Moved here from the separate HCP segments page (Candis, Dec 11; Kira's review): segmentation is the
# brand and commercial analytics team's tool, so it sits with the brand's view of the field.
SEG_COLOURS = {  # meaning: green = Kisqali-first, amber = opportunity, gray = low or unknown (validated
    sg.GROW: "#B8691F",  # for colour-blind separation in this order; bars also carry their names)
    sg.DEFEND: "#1F6B5A",
    sg.DEVELOP: "#E3A857",
    sg.MAINTAIN: "#5DB394",
    sg.LIGHT: "#6B6F76",
    sg.EARLY: "#C9C5BC",
}
seg_as_of = datetime.fromisoformat(m["as_of"])  # same as-of date as the notes: no future data
s = segment_summary(seg_as_of, run, th)
seg_rows = {r["segment"]: r for r in s["segments"]}


def _months(ms: list[str]) -> str:
    return f"{_mon(ms[0])}–{_mon(ms[-1])} {ms[-1][:4]}" if ms else "none"


st.subheader(
    "Which doctors",
    help="Segments the way commercial teams build them: potential = the doctor's share of all CDK4/6 "
    "prescriptions (top half of volume = high, next 30% = medium, rest = low); adoption = Kisqali's "
    f"share of the doctor's new CDK4/6 patients (60%+ = Kisqali-first; under {sg.MIN_CLASS_STARTS} new "
    "patients = too early to tell). Rebuilt twice a year and held in between. Counts only: no doctor "
    "is listed, and reps never see segments.",
)
if not seg_rows:
    st.info(
        "No segment build with prescription data yet"
        + (f"; the next rebuild is {s['next']:%b %-d, %Y}." if s["next"] else ".")
    )
else:
    st.markdown(
        ui.chip(f"Segments built {s['build']:%b %-d, %Y} from {_months(s['months'])} prescription data", "gray"),
        unsafe_allow_html=True,
    )  # fmt: skip

    def _heard(seg: str) -> str:
        shown = sorted(
            (b for b in s["barriers"] if b["segment"] == seg and not b["suppressed"]),
            key=lambda b: -b["notes"],
        )
        return ", ".join(
            f"{THEME_TYPE_LABELS[ThemeType(b['theme_type'])].lower()}s ({b['notes']})"
            for b in shown
        )

    with ui.card("bi-seg-act"):
        ui.eyebrow("Where to act")
        g = seg_rows.get(sg.GROW)
        if g:
            district = (
                sum(d["nbrx"] for d in s["doctor_totals"])
                / sum(d["class_nbrx"] for d in s["doctor_totals"])
                if s.get("doctor_totals") and sum(d["class_nbrx"] for d in s["doctor_totals"])
                else None
            )
            share = (
                f", Kisqali has {g['kisqali_new_share']:.0%} of their new patients"
                + (f" (all doctors: {district:.0%})" if district is not None else "")
                if g["kisqali_new_share"] is not None
                else ""
            )
            vol = (
                f" write {g['volume_share']:.0%} of CDK4/6 prescriptions"
                if g["volume_share"] is not None
                else ""
            )
            st.markdown(f"**Grow:** {g['doctors']} doctors{vol}{share}.")
            steps = []
            if g["open_access_issues"]:
                steps.append(
                    f"access team to {g['open_access_issues']} open or unknown access issue(s), est. ${g['starts_at_risk_usd']:,.0f} at risk"
                )
            if "education need" in _heard(sg.GROW):
                steps.append(
                    "education with approved materials; data questions to Medical Information"
                )
            if g["not_called"]:
                steps.append(f"{g['not_called']} not called in {NOT_CALLED_DAYS}+ days")
            heard = _heard(sg.GROW)
            st.markdown(
                (f"Reps hear: {heard}. " if heard else "")
                + ("Next: " + "; ".join(steps) + "." if steps else "")
            )
        lt = seg_rows.get(sg.LIGHT)
        if lt and lt["open_access_issues"]:
            vol = (
                f"only {lt['volume_share']:.0%} of"
                if lt["volume_share"] is not None
                else "a small share of"
            )
            st.markdown(
                f"**Prescription data alone would miss:** Light touch doctors write {vol} CDK4/6 "
                f"prescriptions, yet hold {lt['open_access_issues']} open or unknown access issues "
                f"(est. ${lt['starts_at_risk_usd']:,.0f} at risk). Access support follows the issue, not the segment."
            )  # fmt: skip

    sdf = pd.DataFrame(s["segments"])
    sdf["label"] = [
        f"{r.doctors} doctor{'' if r.doctors == 1 else 's'} · "
        + ("numbers hidden (small segment)" if r.volume_share is None or pd.isna(r.volume_share)
           else f"{r.volume_share:.0%} of volume · Kisqali {r.kisqali_new_share:.0%} of new patients")
        for r in sdf.itertuples()
    ]  # fmt: skip
    sdf["bar"] = sdf["volume_share"].fillna(0) * 100
    sdf["Starts at risk (est.)"] = [
        "hidden" if v is None or pd.isna(v) else f"${v:,.0f}" for v in sdf["starts_at_risk_usd"]
    ]
    sdf["Open or unknown access issues"] = [
        "hidden" if v is None or pd.isna(v) else f"{v:.0f}" for v in sdf["open_access_issues"]
    ]
    base = alt.Chart(sdf).encode(
        y=alt.Y("segment:N", sort=list(sg.SEGMENTS), title=None, axis=alt.Axis(labelLimit=200)),
    )
    bars = base.mark_bar(cornerRadiusEnd=4, height={"band": 0.7}).encode(
        x=alt.X("bar:Q", title="Share of CDK4/6 prescriptions (%)", scale=alt.Scale(domain=[0, 100])),
        color=alt.Color("segment:N", scale=alt.Scale(domain=list(SEG_COLOURS), range=list(SEG_COLOURS.values())),
                        legend=None),
        tooltip=[alt.Tooltip("segment:N", title="Segment"), alt.Tooltip("doctors:Q", title="Doctors"),
                 alt.Tooltip("label:N", title="Detail"),
                 alt.Tooltip("Open or unknown access issues:N"),
                 alt.Tooltip("Starts at risk (est.):N")],
    )  # fmt: skip
    text = base.mark_text(align="left", dx=6, color="#4A4E54").encode(x="bar:Q", text="label:N")
    st.altair_chart((bars + text).properties(height={"step": 34}), width="stretch")

    with st.expander("Segment table and how segments are built", icon=":material/table:"):
        st.dataframe(
            pd.DataFrame([{
                "Segment": r["segment"], "Who": sg.DESCRIPTION[r["segment"]], "Doctors": r["doctors"],
                "Share of CDK4/6 prescriptions": r["volume_share"],
                "Kisqali share of new patients": r["kisqali_new_share"],
                f"Not called {NOT_CALLED_DAYS}+ days": r["not_called"],
                "Open or unknown access issues": r["open_access_issues"], "Starts at risk (est.)": r["starts_at_risk_usd"],
                "What reps hear": _heard(r["segment"]) or "too few notes to show",
                "Typical support": sg.TYPICAL_SUPPORT[r["segment"]],
            } for r in s["segments"]]),
            hide_index=True, width="stretch",
            column_config={
                "Share of CDK4/6 prescriptions": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
                "Kisqali share of new patients": st.column_config.ProgressColumn(format="percent", min_value=0, max_value=1),
                "Starts at risk (est.)": st.column_config.NumberColumn(format="dollar"),
            },
        )  # fmt: skip
        grid = pd.DataFrame([
            {"Potential": tier, "Kisqali use": ad, "Doctors": n, "Segment": sg.segment_of(tier, ad)}
            for (tier, ad), n in s["grid"].items()
        ])  # fmt: skip
        gb = alt.Chart(grid).encode(
            x=alt.X("Kisqali use:N", sort=list(sg.ADOPTION), title=None,
                    axis=alt.Axis(labelAngle=0, labelLimit=150, orient="top")),
            y=alt.Y("Potential:N", sort=list(sg.POTENTIAL), title="Potential"),
            tooltip=["Potential", "Kisqali use", "Segment", "Doctors"],
        )  # fmt: skip
        st.markdown("**How doctors fall into segments** (doctors per cell)")
        st.altair_chart(
            (gb.mark_rect(cornerRadius=4, stroke="#FFFFFF", strokeWidth=2).encode(
                color=alt.Color("Segment:N", scale=alt.Scale(domain=list(SEG_COLOURS), range=list(SEG_COLOURS.values())),
                                legend=alt.Legend(orient="bottom", title=None)))
             + gb.mark_text(fontSize=13, fontWeight=600, color="#FFFFFF").encode(text="Doctors:Q")
            ).properties(height={"step": 44}),
            width="stretch",
        )  # fmt: skip
        terr = pd.DataFrame(
            [
                {"Territory": tt, "Segment": sgm, "Doctors": n}
                for (tt, sgm), n in s["by_territory"].items()
            ]
        )
        st.markdown(
            "**Segments by territory** (target doctors; territories in fixed order, not ranked)"
        )
        st.altair_chart(
            alt.Chart(terr).mark_bar(stroke="#FFFFFF", strokeWidth=2).encode(
                y=alt.Y("Territory:N", title=None),
                x=alt.X("Doctors:Q", title="Target doctors", stack="zero"),
                color=alt.Color("Segment:N", scale=alt.Scale(domain=list(SEG_COLOURS), range=list(SEG_COLOURS.values())),
                                legend=alt.Legend(orient="bottom", title=None)),
                order=alt.Order("o:Q"),
                tooltip=["Territory", "Segment", "Doctors"],
            ).transform_calculate(o=f"indexof({list(SEG_COLOURS)}, datum.Segment)").properties(height={"step": 34}),
            width="stretch",
        )  # fmt: skip
        if s["no_data"]:
            st.caption(
                f"{s['no_data']} target doctors have no prescription data in this build: unknown, not zero."
            )

# ---- 4. Brand performance (Rx data) next to what the field heard ----
st.subheader("Brand performance: territory prescriptions by month")
# Only Rx months published by the insights run's date: the notes and the Rx data share one as-of date.
perf = pd.DataFrame(territory_rx(BRAND, datetime.fromisoformat(m["as_of"])))
if perf.empty:
    st.write("No brand data.")
else:
    # One baseline for every tile (reviewer, Dec 11): the last two published months vs the first two, as a monthly
    # average or a share of the two-month totals. Single months swing (Kisqali's new-patient share ran 51-60% a month).
    first, last = perf.iloc[:2], perf.iloc[-2:]
    w_last = f"{_mon(last.month.iloc[0])}–{_mon(last.month.iloc[-1])}"
    w_first = f"{_mon(first.month.iloc[0])}–{_mon(first.month.iloc[-1])}"
    since = f"vs {w_first}"
    with ui.card("bi-rx"):
        k = st.columns(4)
        g = last.trx.sum() / first.trx.sum() - 1
        kpi(k[0], f"TRx / month · {w_last}", f"{last.trx.mean():,.0f}", g, f"{g:+.0%}",
            better="up", since=since, trend=list(perf.trx),
            help="Total Kisqali prescriptions a month in the district (monthly average of the last two published "
            "months). TRx rises partly by itself: patients stay on therapy up to 3 years.")  # fmt: skip
        g = last.nbrx.sum() / max(1, first.nbrx.sum()) - 1
        kpi(k[1], f"NBRx / month · {w_last}", f"{last.nbrx.mean():,.0f}", g, f"{g:+.0%}",
            better="up", since=since, trend=list(perf.nbrx),
            help="New-to-brand prescriptions: patients starting Kisqali (includes switches and restarts), monthly "
            "average. Compare with NBRx share: if the whole CDK4/6 market grows, NBRx grows without any share gain.")  # fmt: skip
        has_class = "class_trx" in perf
        if has_class:
            s0 = first.nbrx.sum() / first.class_nbrx.sum()
            s1 = last.nbrx.sum() / last.class_nbrx.sum()
            pts = round((s1 - s0) * 100)
            kpi(k[2], f"NBRx share · {w_last}", f"{s1:.0%}", pts, f"{pts:+d} pts", better="up", since=since,
                trend=[100 * n / cn for n, cn in zip(perf.nbrx, perf.class_nbrx, strict=True)],
                help="Kisqali's share of new-to-brand CDK4/6 prescriptions (Kisqali + abemaciclib) in the two months. "
                f"Year to date: {perf.nbrx.sum() / perf.class_nbrx.sum():.0%}.")  # fmt: skip
            t0 = first.trx.sum() / first.class_trx.sum()
            t1 = last.trx.sum() / last.class_trx.sum()
            pts = round((t1 - t0) * 100)
            kpi(k[3], f"TRx share · {w_last}", f"{t1:.0%}", pts, f"{pts:+d} pts", better="up", since=since,
                trend=[100 * v for v in perf.trx_share],
                help="Kisqali's share of CDK4/6 prescriptions (Kisqali + abemaciclib) in the two months.")  # fmt: skip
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
            msg = f"The TRx gap to the competitor is narrowing: {gap0:,.0f} → {gap1:,.0f} prescriptions a month."
        else:
            msg = f"The TRx gap to the competitor is widening: {gap0:,.0f} → {gap1:,.0f} prescriptions a month."
        if has_class:  # TRx moves with the longer course; new-patient share is the adoption signal
            s0 = first.nbrx.sum() / first.class_nbrx.sum()
            s1 = last.nbrx.sum() / last.class_nbrx.sum()
            trend = "flat" if abs(s1 - s0) < 0.02 else ("up" if s1 > s0 else "down")
            msg += f" New-patient share is {trend} at about {s1:.0%}."
        st.markdown(
            f"**{msg}**",
            help="TRx counts every fill, so it grows as patients stay on a 3-year course; NBRx share shows whether "
            "Kisqali is winning new patients. Syndicated Rx data arrives about two weeks after month end.",
        )

# ---- 5. By territory (shown only if the privacy minimum lets anything through) ----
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
        "Brand data is fictional, shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: "
        "Kisqali's share of new patients holds steady while total prescriptions keep rising, because patients stay "
        "on therapy for up to 3 years. Novartis reports a US new-patient share above 60% (company claim). "
        "Volumes are not calibrated to real per-doctor numbers: read trends and shares, not absolute size.",
        "Dollars are estimates at list price (A10, A19): each open or unknown access issue × 18% chance the patient "
        "never starts × lifetime value per patient. 'Open or unknown' includes issues handed off with no outcome "
        "logged.",
        "Topic labels come from an AI model; each is checked against the note's exact words, not for meaning.",
        "Theme tiles compare quarters as a share of all notes analysed in each quarter (with or without a theme), "
        "because later quarters have fewer published notes; the change shows only when both quarters pass the "
        "privacy minimum.",
        "Segments (A38) follow common industry practice (volume tiers on CDK4/6 prescriptions plus Kisqali's share of "
        "new patients; S091, S095, S097), rebuilt twice a year and held in between (S090, S098). Limits: the synthetic "
        "Rx data is adjuvant-only by design; real prescriber Rx data has no diagnosis, so it mixes adjuvant and "
        "metastatic use (and includes palbociclib), and an adjuvant team would add claims-based estimates of eligible "
        "early breast cancer patients. Potential uses class TRx (including Kisqali's own); new-patient flow is an "
        "alternative. With few new patients per doctor, one patient can move a doctor between adoption groups. The "
        "cut points (50/80% of volume, 60/30% share, 5 new patients) and build dates "
        "are our convention, not company policy; the pilot has no 2025 prescription data.",
        "Segment barriers use the same privacy minimum as topics, so few show with 3 reps. A segment under 3 "
        "doctors hides its shares, access issues and dollars (pooled with the next smallest if needed), so no "
        "doctor's own numbers appear.",
    ],
)
footer()
