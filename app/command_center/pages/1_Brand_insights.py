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
from cc_common import details, footer, glossary, kpi, page_setup, require, ui
from cc_data import (
    BRAND,
    CONTEXT_SET,
    INSIGHTS_RUNS,
    REGION_THEMES,
    analysed_notes_by_quarter,
    dollar_defaults,
    load_insights,
    region_theme_rates,
    risk_range,
    segment_summary,
    territory_of,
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
    "For the brand team: are we winning new patients, what is the field hearing, and where to focus.",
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
# Safety themes never appear on this commercial page (pharmacovigilance owns them; A4, same rule as segments A38):
# each possible safety mention goes to drug safety on its own, through the Safety queue.
rows = [
    {k: v for k, v in t.items() if k not in ("evidence", "label")}
    for t in run["themes"]
    if t["theme_type"] != "safety_theme"
]
_tmap = territory_of(datetime.fromisoformat(m["as_of"]))
for r in rows:
    r["quarter"] = f"Q{(int(r['month'][5:7]) - 1) // 3 + 1}"
    # Current territory names (Dec 11 rename): saved runs carry the name as text, so look it up again.
    r["territory"] = _tmap.get(
        r.get("hcp_id") or "", _tmap.get(r.get("site_id") or "", r.get("territory"))
    )

# The privacy control sits at the bottom of the page (an expert setting); its value is read here.
STANDARD = f"Real-world rule ({A14_MIN_NOTES} · {A14_MIN_REPS} · {A14_MIN_HCPS})"
PILOT = f"Demo rule ({DEMO_MIN_NOTES} · {DEMO_MIN_REPS} · {DEMO_MIN_HCPS})"
mode = st.session_state.get("bi_privacy") or STANDARD
th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS) if mode == PILOT else Threshold()
PALETTE = ["#1F6B5A", "#C8833A", "#5B6B7A", "#9A5B4F", "#7C8F5A", "#A89F91"]  # fixed per theme type


def _mon(ym: str) -> str:
    """'2026-03' -> 'Mar' for chart axes."""
    return datetime.strptime(ym, "%Y-%m").strftime("%b")


def _months(ms: list[str]) -> str:
    return f"{_mon(ms[0])}–{_mon(ms[-1])} {ms[-1][:4]}" if ms else "none"


# One as-of date for everything on the page: the notes run's date. Rx data and segments use only what was
# published by then (no future data).
as_of = datetime.fromisoformat(m["as_of"])
perf = pd.DataFrame(territory_rx(BRAND, as_of))
s = segment_summary(as_of, run, th)
seg_rows = {r["segment"]: r for r in s["segments"]}


# ---- 0. What the page rests on, and the one-line so-what ----
from pfna.context import as_of as _visible  # noqa: E402
from pfna.context import load_context  # noqa: E402

_terr = _visible(load_context(CONTEXT_SET).territories, as_of)
st.markdown(
    ui.chip(
        f"Pilot scope: {_terr[0].district_name if _terr else 'one district'} district, "
        f"{len({x.territory_id for x in _terr})} territories, {u['notes']} field notes, {s['doctors']} target "
        "HCPs with Rx data",
        "gray",
    ),
    unsafe_allow_html=True,
)
if not perf.empty and "class_nbrx" in perf:
    _f, _l = perf.iloc[:2], perf.iloc[-2:]
    _s0 = _f.nbrx.sum() / _f.class_nbrx.sum()
    _s1 = _l.nbrx.sum() / _l.class_nbrx.sum()
    _cg = _l.class_nbrx.sum() / _f.class_nbrx.sum() - 1
    _move = "held at about" if abs(_s1 - _s0) < 0.02 else ("rose to" if _s1 > _s0 else "slipped to")
    line = (
        f"Kisqali's share of new patients {_move} {_s1:.0%} while the CDK4/6 market "
        f"{'grew' if _cg >= 0 else 'shrank'} {abs(_cg):.0%}."
    )
    # One result sentence (Kira, Dec 13: less text); what the field says is the tiles right below.
    st.markdown(
        f"**{line}**",
        help=f"NBRx share = Kisqali's share of new CDK4/6 patients, "
        f"{_mon(_l.month.iloc[0])}–{_mon(_l.month.iloc[-1])} vs {_mon(_f.month.iloc[0])}–"
        f"{_mon(_f.month.iloc[-1])}; the market = all new CDK4/6 patients in the district. Directional: "
        "it shows where to look, not what caused it. Field notes and prescription data are read side "
        "by side; neither proves the other.",
    )


# ---- 1. The result: brand performance from prescription data (Kira, Dec 11: result -> why -> where to act) ----
# Only Rx months published by the insights run's date: the notes and the Rx data share one as-of date.
st.subheader(
    "Brand performance: NBRx and TRx"
    + (f", {_months(list(perf.month))}" if not perf.empty else ""),
    help="Syndicated Rx data (NBRx, TRx) is published about two weeks after month end, so on "
    f"{datetime.fromisoformat(m['as_of']):%b %-d} the latest month is the one before last. Adjuvant (early "
    "breast cancer) prescriptions only in this pilot data; real pharmacy data cannot separate adjuvant from "
    "metastatic Kisqali use.",
)
if perf.empty:
    st.write("No brand data.")
else:
    # One baseline for every tile (reviewer, Dec 11): the last two published months vs the first two, as a monthly
    # average or a share of the two-month totals. Single months swing (Kisqali's new-patient share ran 51-60% a month).
    first, last = perf.iloc[:2], perf.iloc[-2:]
    w_last = f"{_mon(last.month.iloc[0])}–{_mon(last.month.iloc[-1])}"
    w_first = f"{_mon(first.month.iloc[0])}–{_mon(first.month.iloc[-1])}"
    since = f"{w_last} avg vs {w_first}"
    has_class = "class_trx" in perf
    # Candis, Dec 11: two tiles the room can follow (new patients and their share: the adoption signal);
    # total prescriptions, their share and the competitor chart fold away for questions.
    with ui.card("bi-rx"):
        k = st.columns(2)
        g = last.nbrx.sum() / max(1, first.nbrx.sum()) - 1
        kpi(k[0], "NBRx (new patients / month)", f"{last.nbrx.mean():,.0f}", g, f"{g:+.0%}",
            better="up", since=since, trend=list(perf.nbrx),
            help="New-to-brand prescriptions: patients starting Kisqali (includes switches and restarts), monthly "
            "average. Compare with the share: if the whole CDK4/6 market grows, new patients grow without any share gain.")  # fmt: skip
        if has_class:
            s0 = first.nbrx.sum() / first.class_nbrx.sum()
            s1 = last.nbrx.sum() / last.class_nbrx.sum()
            pts = round((s1 - s0) * 100)
            kpi(k[1], "NBRx share (of new CDK4/6 patients)", f"{s1:.0%}", pts, f"{pts:+d} pts",
                better="up", since=since,
                trend=[100 * n / cn for n, cn in zip(perf.nbrx, perf.class_nbrx, strict=True)],
                help="Kisqali's share of new-to-brand CDK4/6 prescriptions (Kisqali + abemaciclib) in the two months. "
                f"Year to date: {perf.nbrx.sum() / perf.class_nbrx.sum():.0%}.")  # fmt: skip
    with st.expander("TRx: total prescriptions and the competitor", icon=":material/show_chart:"):
        k = st.columns(2)
        g = last.trx.sum() / first.trx.sum() - 1
        kpi(k[0], "TRx (total prescriptions / month)", f"{last.trx.mean():,.0f}", g, f"{g:+.0%}",
            better="up", since=since, trend=list(perf.trx),
            help="Total Kisqali prescriptions a month in the district (monthly average of the last two published "
            "months). TRx rises partly by itself: patients stay on therapy up to 3 years.")  # fmt: skip
        if has_class:
            t0 = first.trx.sum() / first.class_trx.sum()
            t1 = last.trx.sum() / last.class_trx.sum()
            pts = round((t1 - t0) * 100)
            kpi(k[1], "TRx share (of CDK4/6 prescriptions)", f"{t1:.0%}", pts, f"{pts:+d} pts", better="up", since=since,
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
                y=alt.Y("value:Q", title="TRx (prescriptions / month)"),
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
                msg = f"The TRx gap to the competitor is narrowing ({gap0:,.0f} → {gap1:,.0f} a month), partly because Kisqali's course is longer (3 vs 2 years)."
            else:
                msg = f"The TRx gap to the competitor is widening: {gap0:,.0f} → {gap1:,.0f} prescriptions a month."
            if (
                has_class
            ):  # TRx moves with the longer course; new-patient share is the adoption signal
                s0 = first.nbrx.sum() / first.class_nbrx.sum()
                s1 = last.nbrx.sum() / last.class_nbrx.sum()
                trend = "flat" if abs(s1 - s0) < 0.02 else ("up" if s1 > s0 else "down")
                msg += f" New-patient share is {trend} at about {s1:.0%}."
            st.markdown(
                f"**{msg}**",
                help="TRx counts every fill, so it grows as patients stay on a 3-year course; NBRx share shows whether "
                "Kisqali is winning new patients. Syndicated Rx data arrives about two weeks after month end.",
            )


# ---- 2. Why: what the field is hearing, one tile per theme type, Q2 vs Q1 ----
st.subheader("What the field is hearing")
by_type = {a["theme_type"]: a for a in aggregate(rows, ["theme_type"], th)}
by_q = {(a["theme_type"], a["quarter"]): a for a in aggregate(rows, ["theme_type", "quarter"], th)}
topics = [t for t in aggregate(rows, ["theme_type", "topic"], th) if not t["suppressed"]]
# Catch-all buckets ("Other topic", "Other education", ...) tell the brand team nothing to act on (Kira, Dec 13):
# they stay in the tables, not in the tiles' top topic or the ranked chart.
topics = [t for t in topics if t["theme_type"] != "other" and not t["topic"].startswith("other_")]
top_topic = {}
for t in sorted(topics, key=lambda t: -t["notes"]):
    top_topic.setdefault(t["theme_type"], t)
# (theme, what a rise means): access barriers, objections and competitor use rising are bad news for
# the brand; education needs rising is demand for approved material, so no good/bad judgement.
TILES = [
    (ThemeType.access_barrier, "down", "Access barriers"),
    (ThemeType.education_need, None, "Education needs"),
    (ThemeType.competitor_mention, None, "Competitor mentions"),
    (ThemeType.objection, "down", "Objections"),
]
per_q = analysed_notes_by_quarter(run)  # every note read, with or without a theme
with ui.card("bi-tiles"):
    cols = st.columns(len(TILES))
    for col, (tt, better, label) in zip(cols, TILES, strict=True):
        a = by_type.get(tt.value)
        if not a or a["suppressed"]:
            col.metric(
                label,
                "Suppressed",
                help="Below the reporting minimum (5 notes from 3 reps about 3 HCPs), so not shown; standard "
                "small-cell suppression. It does not mean the count is low.",
            )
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
                since="of notes, Q2 vs Q1",
                help=f"Distinct notes, Jan–Jun ({hint}). Q1: {q1['notes']} of {per_q['Q1']} notes "
                f"({r1:.0%}); Q2: {q2['notes']} of {per_q['Q2']} ({r2:.0%}). Directional: pilot counts are small.")  # fmt: skip
        else:
            col.metric(label, f"{a['notes']} notes",
                       help=f"Distinct notes, Jan–Jun ({hint}). No quarter change: one quarter is below the reporting minimum.")  # fmt: skip

# ---- 3. The most common topics, ranked ----
n_hidden = sum(1 for t in aggregate(rows, ["theme_type", "topic"], th) if t["suppressed"])
st.subheader(
    "Most common topics",
    help=f"Number of notes per topic, Jan–Jun. {n_hidden} smaller topics are suppressed: a topic shows only "
    "when enough reps and doctors are behind it, so one rep's notes never become a trend and no rep or "
    "doctor can be singled out. More reps in the field means more topics. Catch-all 'other' topics are "
    "left out here (they are in the tables at the bottom). Safety mentions never appear on this page: each "
    "goes to drug safety through the Safety queue."
    + ("" if th.is_a14 else " Demo privacy rule on: for illustration, not decisions."),
)
if topics:
    tdf = pd.DataFrame(sorted(topics, key=lambda t: -t["notes"])[:10])
    tdf["Topic"] = tdf["topic"].str.replace("_", " ").str.capitalize()
    tdf["Theme"] = tdf["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
    # One neutral colour (Kira, Dec 11): colouring by theme made education vs competitor read as good vs bad, and
    # the 0-16 axis added noise. The theme is in the label instead, and the bar end carries the count.
    tdf["Label"] = [f"{n} notes · {th_}" for n, th_ in zip(tdf["notes"], tdf["Theme"], strict=True)]
    base = alt.Chart(tdf).encode(
        y=alt.Y("Topic:N", sort=list(tdf["Topic"]), title=None,
                axis=alt.Axis(labelLimit=320, labelOverlap=False, ticks=False, domain=False)),
    )  # fmt: skip
    bars = base.mark_bar(cornerRadiusEnd=4, color="#1F6B5A", opacity=0.85, height={"band": 0.7}).encode(
        x=alt.X("notes:Q", axis=None, scale=alt.Scale(domain=[0, float(tdf["notes"].max()) * 1.6])),
        tooltip=["Topic", "Theme", alt.Tooltip("notes:Q", title="Notes"), alt.Tooltip("hcps:Q", title="Doctors")],
    )  # fmt: skip
    labels = base.mark_text(align="left", dx=6, color="#4A4E54").encode(x="notes:Q", text="Label:N")
    st.altair_chart((bars + labels).properties(height={"step": 30}), width="stretch")
else:
    st.info("Every topic is too small to show under the privacy rule.")

# ---- 3b. Access and education by payer region (Brief 9: themes by region; business case: "where to fix access") ----
# A territory is one rep, so it can never pass the privacy minimum; a payer region has three reps (A39). Access by
# region is allowed: the OIG rule (A2) is about prescriber value, not geography. Only themes shown in every region
# are charted, so no bar is missing; the others are named in one line.
rr = region_theme_rates(run, as_of, th)
dd = dollar_defaults()
n_all = s["open_issues_total"]
rng = (
    risk_range(
        s["open_known_total"], n_all, float(dd["abandon_rate"]), float(dd["value_per_patient_usd"])
    )
    if n_all
    else None
)
full = [t for t in REGION_THEMES if [r for r in rr if r["theme_type"] == t] and all(
    r["rate"] is not None for r in rr if r["theme_type"] == t)]  # fmt: skip
if n_all or full:
    st.subheader(
        "Access and education by payer region",
        help="Share of each payer region's field notes with the theme, Jan–Jun. A payer region groups three reps' "
        "territories, so it passes the privacy minimum; a single territory is one rep, so it is never shown. "
        "Access is shown by region and never by doctor segment: offering access help according to how much a "
        "doctor prescribes is the inducement pattern OIG warns about.",
    )
    left, right = st.columns([1, 2])
    if n_all:
        with left:
            st.metric(
                "Unresolved insurance problems",
                f"{n_all}",
                help=f"Prior authorization and coverage problems reps logged with no fix recorded: "
                f"{s['open_known_total']} still open (sent to the access team, or the office says still open) + "
                f"{n_all - s['open_known_total']} with no follow-up logged. Each goes to the access & reimbursement "
                "team, for every doctor alike.",
            )
            st.metric(
                "Revenue at risk (est., WAC)",
                rng,
                help=f"Revenue at risk {rng} = problems × {float(dd['abandon_rate']):.0%} of patients who abandon "
                f"therapy when access fails × ${float(dd['value_per_patient_usd']) / 1e3:,.0f}K lifetime value per "
                f"patient; low end the {s['open_known_total']} still open, high end all {n_all}. At list price "
                "(WAC), before discounts (gross-to-net): an estimate, not a forecast.",
            )
    if full:
        rdf = pd.DataFrame([r for r in rr if r["theme_type"] in full])
        rdf["Theme"] = rdf.theme_type.map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
        rdf["Pct"] = rdf["rate"] * 100
        rdf["Label"] = rdf["Pct"].map(lambda v: f"{v:.0f}%")
        regions = [g for g in ("North", "Central", "South") if g in set(rdf.region)]
        base = alt.Chart(rdf).encode(
            y=alt.Y("region:N", sort=regions, title=None, axis=alt.Axis(ticks=False, domain=False)),
            yOffset=alt.YOffset("Theme:N"),
        )
        bars = base.mark_bar(cornerRadiusEnd=4, height={"band": 0.8}).encode(
            x=alt.X("Pct:Q", axis=None, scale=alt.Scale(domain=[0, float(rdf.Pct.max()) * 1.25])),
            color=alt.Color("Theme:N", title=None, legend=alt.Legend(orient="top"),
                            scale=alt.Scale(range=["#B8691F", "#1F6B5A"])),
            tooltip=[alt.Tooltip("region:N", title="Region"), "Theme", alt.Tooltip("Label:N", title="Of notes"),
                     alt.Tooltip("notes_read:Q", title="Notes read")],
        )  # fmt: skip
        labels = base.mark_text(align="left", dx=4, color="#4A4E54").encode(
            x="Pct:Q", text="Label:N"
        )
        with right:
            st.altair_chart((bars + labels).properties(height=200), width="stretch")
            rest = [THEME_TYPE_LABELS[ThemeType(t)].lower() for t in REGION_THEMES if t not in full]
            if rest:
                st.caption(f"Not shown by region: {' and '.join(rest)} (too few notes per region).")

# ---- 4. Where to act: HCP segments from prescription data, with what reps hear from each ----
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


st.subheader(
    "HCP segmentation: where to focus",
    help="Segments the way commercial teams build them: potential = the doctor's share of all CDK4/6 "
    "prescriptions (top half of volume = high, next 30% = medium, rest = low); adoption = Kisqali's "
    f"share of the doctor's new CDK4/6 patients (60%+ = Kisqali-first; under {sg.MIN_CLASS_STARTS} new "
    "patients = too early to tell). Illustrative cut points: brand analytics sets the real ones. Built "
    + (f"{s['build']:%b %-d, %Y} from {_months(s['months'])} prescriptions; " if seg_rows else "")
    + "rebuilt twice a year and held in between. A segment under 3 doctors is a count only, left out of every "
    "share. Counts only: no doctor is listed, and reps never see segments.",
)
if not seg_rows:
    st.info(
        "No segment build with prescription data yet"
        + (f"; the next rebuild is {s['next']:%b %-d, %Y}." if s["next"] else ".")
    )
else:
    # The segment card table (Week 4, slides 21 and 28): who they are, what they are worth, what reps hear (a rate,
    # not a count, so big segments don't win by size), how often they are called, and one play per segment.
    def _edu(seg: str, notes: int | None) -> float | None:
        hit = [
            b for b in s["barriers"] if b["segment"] == seg and b["theme_type"] == "education_need"
        ]
        return hit[0]["notes"] / notes if hit and not hit[0]["suppressed"] and notes else None

    cards = pd.DataFrame(
        [{"Segment": r["segment"], "Play": sg.TYPICAL_SUPPORT[r["segment"]], "Moves when": sg.EXIT_TRIGGER[r["segment"]], "HCPs": r["doctors"],
          "Share of CDK4/6 market": r["volume_share"],
          "Kisqali share of new patients": r["kisqali_new_share"],
          "Notes asking for education": _edu(r["segment"], r["notes"])}
         for r in s["segments"] if r["volume_share"] is not None]
    )  # fmt: skip
    for c in (
        "Share of CDK4/6 market",
        "Kisqali share of new patients",
        "Notes asking for education",
    ):
        cards[c] = cards[c] * 100  # whole percents on screen
    pct = {"format": "%.0f%%", "min_value": 0, "max_value": 100}
    st.dataframe(
        cards, hide_index=True, width="stretch",
        column_config={
            "Share of CDK4/6 market": st.column_config.ProgressColumn(
                "% of market",                 help="The segment's share of all CDK4/6 prescriptions (TRx) in the segment build.", width=135, **pct),
            "Kisqali share of new patients": st.column_config.ProgressColumn(
                "Kisqali share (new)",                 help="Kisqali's share of the segment's new CDK4/6 patients (NBRx share).", width=135, **pct),
            "Notes asking for education": st.column_config.ProgressColumn(
                "% notes: education",                 help="Share of the segment's field notes with an education need (theme agent). Blank = below "
                "the reporting minimum.", width=135, **pct),
            "HCPs": st.column_config.NumberColumn(width=55),
            "Play": st.column_config.TextColumn(width=165),
            "Segment": st.column_config.TextColumn(width=90),
            "Moves when": st.column_config.TextColumn(
                width=205, help="Exit trigger (Week 4): the segment cut point that moves a doctor to another "
                "segment at the next build: Kisqali's share of the doctor's new CDK4/6 patients crossing 60%, or, for "
                "Light touch, the doctor's volume leaving the bottom 20% of the market. Each doctor's own share "
                "is never shown here."),
        },
    )  # fmt: skip
    g = seg_rows.get(sg.GROW)
    if g and g["volume_share"] is not None:
        district = (
            sum(d["nbrx"] for d in s["doctor_totals"])
            / sum(d["class_nbrx"] for d in s["doctor_totals"])
            if s.get("doctor_totals") and sum(d["class_nbrx"] for d in s["doctor_totals"])
            else None
        )
        edu = _edu(sg.GROW, g["notes"])
        # Trend only when every quarter passes the reporting minimum (no hidden cell, no missing quarter).
        gq = sorted(
            (t for t in s.get("edu_trend", []) if t["segment"] == sg.GROW),
            key=lambda t: t["quarter"],
        )
        ok = len(gq) >= 2 and all(t["edu_notes"] is not None and t["notes"] for t in gq)
        rates = [t["edu_notes"] / t["notes"] for t in gq] if ok else []
        trend = (
            f", education asks {'up' if rates[-1] > rates[0] else 'down'} "
            + " → ".join(f"{r:.0%}" for r in rates)
            + f" ({gq[0]['quarter']} → {gq[-1]['quarter']})"
            if rates
            else (f", {edu:.0%} of their notes ask for education" if edu is not None else "")
        )
        # One line (Kira, Dec 13: less text); the table already carries the rest, the help the denominators.
        st.markdown(
            f"→ **Grow doctors ({g['doctors']}):** focus here. {g['volume_share']:.0%} of the market, Kisqali only "
            f"{g['kisqali_new_share']:.0%} of their new patients{trend}.",
            help=(f"All doctors: Kisqali {district:.0%} of new patients (Jan–May; the headline's figure is Apr–May). "
                  if district is not None else "")
            + (f"Education: {edu:.0%} of Grow's notes Jan–Jun"
               + ("; by quarter " + ", ".join(f"{t['quarter']} {t['edu_notes']} of {t['notes']} notes" for t in gq)
                  if rates else "") + ". " if edu is not None else "")
            + "Play: more calls with approved education materials; unsolicited questions beyond them go to Medical "
            "Information (A3). Directional: notes show where to look, not why share moved.",
        )  # fmt: skip

    with st.expander("How segments are built", icon=":material/table:"):
        grid = pd.DataFrame([
            {"Potential": tier, "Kisqali use": ad, "HCPs": n, "Segment": sg.segment_of(tier, ad)}
            for (tier, ad), n in s["grid"].items()
        ])  # fmt: skip
        gb = alt.Chart(grid).encode(
            x=alt.X("Kisqali use:N", sort=list(sg.ADOPTION), title=None,
                    axis=alt.Axis(labelAngle=0, labelLimit=150, orient="top")),
            y=alt.Y("Potential:N", sort=list(sg.POTENTIAL), title="Potential"),
            tooltip=["Potential", "Kisqali use", "Segment", "HCPs"],
        )  # fmt: skip
        st.markdown("**How HCPs fall into segments** (HCPs per cell)")
        st.altair_chart(
            (gb.mark_rect(cornerRadius=4, stroke="#FFFFFF", strokeWidth=2).encode(
                color=alt.Color("Segment:N", scale=alt.Scale(domain=list(SEG_COLOURS), range=list(SEG_COLOURS.values())),
                                legend=alt.Legend(orient="bottom", title=None)))
             + gb.mark_text(fontSize=13, fontWeight=600, color="#FFFFFF").encode(text="HCPs:Q")
            ).properties(height={"step": 44}),
            width="stretch",
        )  # fmt: skip
        _tid = {x.territory_name: x.territory_id for x in _terr}
        terr = pd.DataFrame(
            [
                {"Territory": f"{_tid.get(tt, '')} {tt}".strip(), "Segment": sgm, "HCPs": n}
                for (tt, sgm), n in s["by_territory"].items()
            ]
        )
        st.markdown(
            "**Segments by territory** (target HCPs per territory, in territory ID order, not ranked)"
        )
        st.altair_chart(
            alt.Chart(terr).mark_bar(stroke="#FFFFFF", strokeWidth=2).encode(
                y=alt.Y("Territory:N", title=None, sort=sorted(set(terr["Territory"])),
                        axis=alt.Axis(labelLimit=260)),
                x=alt.X("HCPs:Q", title="Target HCPs", stack="zero"),
                color=alt.Color("Segment:N", scale=alt.Scale(domain=list(SEG_COLOURS), range=list(SEG_COLOURS.values())),
                                legend=alt.Legend(orient="bottom", title=None)),
                order=alt.Order("o:Q"),
                tooltip=["Territory", "Segment", "HCPs"],
            ).transform_calculate(o=f"indexof({list(SEG_COLOURS)}, datum.Segment)").properties(height={"step": 34}),
            width="stretch",
        )  # fmt: skip
        if s["no_data"]:
            st.caption(
                f"{s['no_data']} target doctors have no prescription data in this build: unknown, not zero."
            )

# ---- fine print: tables, privacy setting, method ----
with st.expander("Tables: every theme and month", icon=":material/table:"):
    for key, title in ((["theme_type"], "By theme"), (["theme_type", "topic"], "By topic"),
                       (["theme_type", "month"], "By month")):  # fmt: skip
        t = pd.DataFrame(aggregate(rows, key, th))
        t["theme_type"] = t["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
        if "topic" in t:
            t["topic"] = t["topic"].str.replace("_", " ").str.capitalize()
        if "month" in t:  # "2026-03" -> "Mar 2026"
            t["month"] = t["month"].map(lambda ym: datetime.strptime(ym, "%Y-%m").strftime("%b %Y"))
        t = t[~t.suppressed]  # small groups are left out (reporting minimum), not shown as blanks
        st.markdown(f"**{title}**")
        st.dataframe(
            t.drop(columns=["suppressed", "secondary"]).rename(
                columns={"theme_type": "Theme", "topic": "Topic", "month": "Month", "notes": "Notes",
                         "reps": "Reps", "hcps": "HCPs"}),
            hide_index=True, width="stretch",
            column_config={c: st.column_config.NumberColumn(format="%d") for c in ("Notes", "Reps", "HCPs")},
        )  # fmt: skip

with st.expander("Reporting minimum: why some groups are suppressed", icon=":material/lock:"):
    st.markdown(
        f"A topic or theme is shown only when at least **{A14_MIN_NOTES} notes** from **{A14_MIN_REPS} reps** about "
        f"**{A14_MIN_HCPS} doctors** are behind it, so one rep's notes never become a trend and no rep or doctor "
        "can be picked out. That is the **real-world rule**. The pilot has "
        f"{len({r['rep_id'] for r in rows})} reps and a few hundred notes, so thin topics and quiet months stay "
        f"hidden; the **demo rule** lowers the bar to {DEMO_MIN_NOTES} · {DEMO_MIN_REPS} · {DEMO_MIN_HCPS} to "
        "show what a full district would look like. Demo numbers are for illustration, not decisions. This is "
        "standard small-cell suppression, as in syndicated data and HR reporting.\n\n"
        f"Segments follow their own rule in both views: a segment with fewer than {sg.MIN_SEGMENT_DOCTORS} doctors "
        "shows its size only and is left out of every share, because its numbers would be one or two doctors' "
        "own prescribing and could otherwise be worked out from the others. More doctors in the data make it appear."
    )
    st.segmented_control("Rule", [STANDARD, PILOT], default=STANDARD, key="bi_privacy")

details(
    "How this works",
    [
        f"{u['notes']} notes analysed by the AI; {u['incomplete']} could not be read automatically and the "
        "platform team checks them (kept, not dropped). Counts are distinct notes, not mentions.",
        "A by-territory view appears only when a territory clears the privacy minimum; in this small pilot "
        "none does.",
        "Possible safety information is not shown on this page: pharmacovigilance owns it, and each note goes to "
        "drug safety on its own through the Safety queue (A4). Competitor mentions come only from what doctors "
        "volunteered; tiles give them no good/bad colour.",
        "Note text, rep names and doctor names never reach this page. A few extra groups are held back so a "
        "hidden count can't be worked out by subtraction.",
        "Brand data is modelled on Kisqali's real direction since the Sept 2024 adjuvant approval: "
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
        "new patients; S091, S095, S097), rebuilt twice a year and held in between (S090, S098). Limits: the pilot "
        "Rx data is adjuvant-only by design; real prescriber Rx data has no diagnosis, so it mixes adjuvant and "
        "metastatic use (and includes palbociclib), and an adjuvant team would add claims-based estimates of eligible "
        "early breast cancer patients. Potential uses class TRx (including Kisqali's own); new-patient flow is an "
        "alternative. With few new patients per doctor, one patient can move a doctor between adoption groups. The "
        "cut points (50/80% of volume, 60/30% share, 5 new patients) and build dates "
        "are our convention, not company policy; the pilot has no 2025 prescription data.",
        "Segment barriers use the same privacy minimum as topics. A segment under 3 doctors shows its size only "
        "and is left out of every share's denominator, so no doctor's own numbers appear or can be worked out.",
        "Call allocation: each segment's share of rep calls on target doctors (CRM, Jan 1 to today) next to its "
        "share of CDK4/6 prescriptions. A gap shows where call time and the market disagree; the call plan stays "
        "the sales operations team's decision.",
    ],
)
glossary(["Brand team", "NBRx", "TRx", "Share", "Rx panel / syndicated data", "NLP topic extraction",
          "MLR review", "Targeting / segmentation", "Decile", "Writer", "Reach and frequency", "Market access",
          "Hub / patient services", "Utilization management (PA, step edit)", "WAC / gross-to-net",
          "Medical affairs / MSL", "Pharmacovigilance (PV)", "Compliance / anti-kickback"])  # fmt: skip
footer()
