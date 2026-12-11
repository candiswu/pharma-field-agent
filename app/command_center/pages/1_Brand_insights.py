from datetime import datetime, time

import altair as alt
import pandas as pd
import segments_view
import streamlit as st
from cc_common import footer, page_setup, require, ui
from cc_data import (
    BRAND,
    INSIGHTS_RUNS,
    demo_day,
    load_insights,  # noqa: E402
    notes_meta,
    territory_rx,
)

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
    "Brand team: which access barriers, objections, education needs and competitor mentions recur "
    "across field notes, and which groups of doctors hold the opportunity (HCP segments).",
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

# Two tabs, one brand team (Candis, Dec 11): what the field hears, and which groups of doctors
# hold the opportunity (HCP segments, formerly its own page).
tab_field, tab_segments = st.tabs(["What the field hears", "HCP segments"])
with tab_field:
    m, u = run["manifest"], run["usage"]
    # One "today" for every page, the same day as the Rep Assistant: only notes known by that evening.
    AS_OF = datetime.combine(demo_day(), time(23, 59))
    # Never display note text, rep IDs or HCP IDs on this page: drop them right away.
    rows = [
        {k: v for k, v in t.items() if k not in ("evidence", "label")}
        for t in run["themes"]
        if (t.get("available_at") or "") <= AS_OF.isoformat()
    ]
    n_notes = sum(
        1 for n in notes_meta().values() if (n.get("available_at") or "") <= AS_OF.isoformat()
    )
    n_notes += len({r["note_id"] for r in rows if str(r["note_id"]).startswith("LIVE-")})

    # ---- privacy minimum: the standard rule is the default; the pilot view is one labeled click away ----
    STANDARD, PILOT = "Standard", "Pilot view"
    bar = st.columns([2, 3], vertical_alignment="bottom")
    mode = bar[0].segmented_control(
        "Privacy minimum",
        [STANDARD, PILOT],
        default=STANDARD,
        help=f"A topic appears once at least {A14_MIN_NOTES} notes from {A14_MIN_REPS} reps about "
        f"{A14_MIN_HCPS} doctors mention it, so one person's notes never become a trend and no rep or "
        f"doctor can be singled out. The pilot view lowers this to {DEMO_MIN_NOTES} notes from "
        f"{DEMO_MIN_REPS} reps about {DEMO_MIN_HCPS} doctors so the small pilot has something to show.",
    )
    th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS) if mode == PILOT else Threshold()
    if th.is_a14:
        bar[1].markdown(
            ui.chip(
                f"Topics shown from {A14_MIN_NOTES}+ notes, {A14_MIN_REPS}+ reps, {A14_MIN_HCPS}+ doctors",
                "green",
            ),
            unsafe_allow_html=True,
        )
    else:
        bar[1].markdown(
            ui.chip(
                "Pilot view: smaller groups shown for the demo, not for real decisions", "amber"
            ),
            unsafe_allow_html=True,
        )

    with ui.card("bi-kpis"):
        c1, c2, c3 = st.columns(3)
        c1.metric("Notes analysed", n_notes, help=f"Notes known by {AS_OF:%a %b} {AS_OF.day}.")
        c2.metric("Topic mentions", len(rows), help="One note can mention several topics.")
        c3.metric("Reps contributing", len({r["rep_id"] for r in rows}))
        if u.get("incomplete"):
            st.caption(
                f"{u['incomplete']} note(s) could not be read automatically; the platform team checks them."
            )

    # ---- headline (B2): the three most frequent topics that pass the privacy rule ----
    st.subheader("Top themes")
    topics = [t for t in aggregate(rows, ["theme_type", "topic"], th) if not t["suppressed"]]
    topics.sort(key=lambda t: (-t["notes"], t["topic"]))
    if not topics:
        st.info(
            "No topic has enough notes yet to show without singling out a rep. Topics fill in as more "
            "reps log calls; choose **Pilot view** above to preview the page."
        )
    else:
        cols = st.columns(3)
        for col, t in zip(cols, topics[:3], strict=False):
            with col, ui.card(f"top-{t['topic']}"):
                ui.eyebrow(THEME_TYPE_LABELS[ThemeType(t["theme_type"])])
                st.markdown(f"**{t['topic'].replace('_', ' ').capitalize()}**")
                st.caption(f"{t['notes']} notes · {t['reps']} reps · {t['hcps']} doctors")

    level = (
        st.segmented_control("Group by", ["Theme type", "Topic"], default="Theme type")
        or "Theme type"
    )
    key = ["theme_type"] if level == "Theme type" else ["theme_type", "topic"]

    def nice(df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        df["theme_type"] = df["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
        if "topic" in df:
            df["topic"] = df["topic"].str.replace("_", " ")
        return df

    st.subheader("All topics")
    agg = pd.DataFrame(aggregate(rows, key, th))
    shown, hidden = agg[~agg.suppressed], agg[agg.suppressed]
    st.caption(
        f"{len(shown)} shown · {len(hidden)} held back until enough notes mention them "
        "(a few extra are held back so a hidden count can't be worked out by subtraction)."
    )
    table = nice(agg)
    table["notes"] = (
        table["notes"]
        .map(lambda v: "" if v is None else f"{v:.0f}")
        .where(~table.suppressed, "too few yet")
    )  # text: one type per column
    table["reps"] = (
        table["reps"].map(lambda v: "" if v is None else f"{v:.0f}").where(~table.suppressed, "–")
    )  # text: one type per column
    table["hcps"] = (
        table["hcps"].map(lambda v: "" if v is None else f"{v:.0f}").where(~table.suppressed, "–")
    )  # text: one type per column
    st.dataframe(
        table.drop(columns=["suppressed", "secondary"]).rename(
            columns={"theme_type": "Theme type", "topic": "Topic", "notes": "Notes", "reps": "Reps",
                     "hcps": "Doctors"}
        ),
        hide_index=True,
        width="stretch",
    )  # fmt: skip

    order = [THEME_TYPE_LABELS[t] for t in ThemeType]
    # Fixed color per theme type, so a type keeps its color whichever types a chart contains.
    PALETTE = ["#1F6B5A", "#C8833A", "#5B6B7A", "#9A5B4F", "#7C8F5A", "#A89F91"]

    def trend_chart(by: str, title: str):
        st.subheader(title)
        a = pd.DataFrame(aggregate(rows, ["theme_type", by], th))
        vis = nice(a[~a.suppressed])
        st.caption(
            f"Notes per theme type. {int(a.suppressed.sum())} of {len(a)} groups held back until enough "
            "notes mention them."
        )
        if vis.empty:
            st.info(
                "Not enough notes per group yet to show this without singling out a rep. It fills in as "
                "more reps log calls."
            )
            return
        chart = (
            alt.Chart(vis)
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X(f"{by}:N", title=by.capitalize()),
                xOffset=alt.XOffset("theme_type:N", sort=order),
                y=alt.Y("notes:Q", title="Notes"),
                color=alt.Color(
                    "theme_type:N",
                    title="Theme type",
                    scale=alt.Scale(domain=order, range=PALETTE),
                ),
                tooltip=[by, "theme_type", "notes", "reps", "hcps"],
            )
            .properties(height=280)
        )
        st.altair_chart(chart, width="stretch")
        with st.expander("Table"):
            st.dataframe(vis.drop(columns=["suppressed", "secondary"]), hide_index=True)

    trend_chart("month", "Trend by month (month of the interaction)")

    # ---- brand performance (Rx data) next to what the field heard: does the trend match the notes? ----
    st.subheader("Brand performance: territory prescriptions by month")
    # Only Rx months published by the demo day: the notes and the Rx data share one as-of date (no future data).
    perf = pd.DataFrame(territory_rx(BRAND, AS_OF))
    if perf.empty:
        st.write("No brand data.")
    else:
        first, last = perf.iloc[:2], perf.iloc[-2:]
        k = st.columns(4)
        k[0].metric(f"Kisqali TRx, {perf.month.iloc[-1]}", f"{perf.trx.iloc[-1]:,.1f}",
                    f"{last.trx.sum() / first.trx.sum() - 1:+.0%} vs first two months")  # fmt: skip
        k[1].metric(f"New-to-brand patients, {perf.month.iloc[-1]}", f"{perf.nbrx.iloc[-1]:,.1f}",
                    f"{last.nbrx.sum() / max(1, first.nbrx.sum()) - 1:+.0%} vs first two months")  # fmt: skip
        has_class = "class_trx" in perf
        if has_class:
            k[2].metric(
                "Kisqali share of new CDK4/6 patients, year to date",
                f"{perf.nbrx.sum() / perf.class_nbrx.sum():.0%}",
            )
            k[3].metric("Kisqali share of CDK4/6 TRx", f"{perf.trx_share.iloc[-1]:.0%}",
                        f"{(perf.trx_share.iloc[-1] - perf.trx_share.iloc[0]) * 100:+.0f} pts since {perf.month.iloc[0]}")  # fmt: skip
        long = perf.melt(
            "month",
            [c for c in ("trx", "abemaciclib_trx", "class_trx", "nbrx") if c in perf],
            "measure",
            "value",
        )
        long["measure"] = long["measure"].map({"trx": "Kisqali TRx", "abemaciclib_trx": "Abemaciclib TRx",
                                               "class_trx": "All adjuvant CDK4/6 TRx",
                                               "nbrx": "Kisqali new-to-brand patients"})  # fmt: skip
        st.altair_chart(
            alt.Chart(long)
            .mark_line(point=True)
            .encode(
                x=alt.X("month:N", title="Month"),
                y=alt.Y("value:Q", title="Prescriptions / patients"),
                color=alt.Color(
                    "measure:N",
                    title=None,
                    scale=alt.Scale(range=["#1F6B5A", "#9A5B4F", "#A89F91", "#C8833A"]),
                ),
                tooltip=["month", "measure", "value"],
            )
            .properties(height=260),
            width="stretch",
        )
        st.caption(
            (
                "Fictional data shaped to Kisqali's real direction since the Sept 2024 adjuvant approval: new "
                "patients have levelled off at a high share, while total prescriptions keep rising because patients "
                "stay on therapy for up to 3 years. "
                if has_class
                else "This data set has no CDK4/6 class totals. "
            )
            + "Monthly, published about two weeks after month end. Read it beside the field themes above: access barriers "
            "and 'not yet convinced' notes explain where new patients lag."
        )
    trend_chart("territory", "By territory")

    st.caption(
        "Counts are distinct notes. Note text, rep names and doctor names never reach this page. Safety "
        "topics are counts only: each case goes to drug safety separately. Competitor mentions come only "
        "from what doctors volunteered."
    )

with tab_segments:
    segments_view.render(run)

footer()
