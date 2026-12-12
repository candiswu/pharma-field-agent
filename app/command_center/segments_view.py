"""HCP segments, a tab of Brand insights (Candis, Dec 11; A38 Proposed): potential x adoption,
with the barriers reps documented.

Who: brand and sales leadership. Decision: which kind of support each group of target doctors gets
(access team, medical information, education with approved materials, rep call time, remote
contact). Metrics they track: new-patient share by segment, call coverage, starts at risk.
Counts only: no doctor is listed, reps never see segments, and segments never order a rep's day.
"""

from datetime import datetime, time

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import ui
from cc_data import NOT_CALLED_DAYS, demo_day, segment_summary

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
)

# Validated categorical order (colorblind-checked); "Too early to tell" is unclassified, so gray.
COLORS = {
    sg.GROW: "#257de0",
    sg.DEFEND: "#f47230",
    sg.DEVELOP: "#00b894",
    sg.MAINTAIN: "#f2a600",
    sg.LIGHT: "#ee7fac",
    sg.EARLY: "#B8B4AA",
}
STANDARD, PILOT = "Standard", "Pilot view"


def render(run: dict) -> None:
    """The segments tab. `run` is the loaded insights run (Brand insights already checked it)."""
    bar = st.columns([1.4, 2, 3], vertical_alignment="bottom")
    as_of_date = bar[0].date_input(
        "Data as of", value=demo_day(),
        min_value=datetime(2026, 1, 1).date(), max_value=demo_day(), key="seg_as_of",
    )  # fmt: skip
    as_of = datetime.combine(as_of_date, time(23, 59))
    mode = bar[1].segmented_control(
        "Privacy minimum",
        [STANDARD, PILOT],
        default=STANDARD,
        key="seg_privacy",
        help=f"Barriers appear once at least {A14_MIN_NOTES} notes from {A14_MIN_REPS} reps about "
        f"{A14_MIN_HCPS} doctors in a segment mention them, so no rep or doctor can be singled out. "
        f"The pilot view lowers this to {DEMO_MIN_NOTES} notes from {DEMO_MIN_REPS} reps about "
        f"{DEMO_MIN_HCPS} doctors so the small pilot has something to show.",
    )
    th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS) if mode == PILOT else Threshold()
    bar[2].markdown(
        ui.chip(f"Barriers shown from {A14_MIN_NOTES}+ notes, {A14_MIN_REPS}+ reps, {A14_MIN_HCPS}+ doctors", "green")
        if th.is_a14
        else ui.chip("Pilot view: smaller groups shown for the demo, not for real decisions", "amber"),
        unsafe_allow_html=True,
    )  # fmt: skip

    s = segment_summary(as_of, run, th)
    rows = {r["segment"]: r for r in s["segments"]}
    if not rows:
        st.info("No prescription data is published on this date yet. Pick a later date.")
        return

    def barriers(segment: str) -> list[tuple[str, int]]:
        """Barrier types reps documented for this segment that pass the privacy minimum, most first."""
        shown = [b for b in s["barriers"] if b["segment"] == segment and not b["suppressed"]]
        shown.sort(key=lambda b: -b["notes"])
        return [(THEME_TYPE_LABELS[ThemeType(b["theme_type"])].lower(), b["notes"]) for b in shown]

    def barrier_text(segment: str) -> str:
        found = barriers(segment)
        if found:
            return ", ".join(f"{label}s ({n} notes)" for label, n in found)
        return "not enough notes yet to show without singling out a rep"

    # ---- where to act: the Grow segment first, in plain words ----
    grow = rows.get(sg.GROW)
    with ui.card("seg-act"):
        ui.eyebrow("Where to act")
        if grow:
            share = grow["kisqali_new_share"]
            st.markdown(
                f"**Grow: {grow['doctors']} doctors write {grow['volume_share']:.0%} of CDK4/6 "
                f"prescriptions; Kisqali has {share:.0%} of their new patients.**"
                if share is not None
                else f"**Grow: {grow['doctors']} doctors write {grow['volume_share']:.0%} of CDK4/6 "
                "prescriptions.**"
            )
            steps = []
            if grow["open_access_issues"]:
                steps.append(
                    f"send the access & reimbursement contact to their {grow['open_access_issues']} "
                    f"open access issue(s), about ${grow['starts_at_risk_usd']:,.0f} in starts at risk"
                )
            if any(label == "education need" for label, _ in barriers(sg.GROW)):
                steps.append(
                    "plan education with approved materials; route data questions to Medical Information"
                )
            if grow["not_called"]:
                steps.append(
                    f"reach the {grow['not_called']} not called in {NOT_CALLED_DAYS}+ days"
                )
            st.markdown(f"What reps hear from them: {barrier_text(sg.GROW)}.")
            if steps:
                st.markdown("Next: " + "; ".join(steps) + ".")
        else:
            st.markdown("No doctor is in the Grow segment on this date.")

    # ---- the segment table ----
    st.subheader("Segments")
    table = pd.DataFrame(
        [
            {
                "Segment": seg,
                "Who": sg.DESCRIPTION[seg],
                "Doctors": r["doctors"],
                "Share of CDK4/6 prescriptions": r["volume_share"],
                "Kisqali share of new patients": r["kisqali_new_share"],
                f"Not called {NOT_CALLED_DAYS}+ days": r["not_called"],
                "Open access issues": r["open_access_issues"],
                "Starts at risk": r["starts_at_risk_usd"],
                "What reps hear": barrier_text(seg),
                "Typical support": sg.TYPICAL_SUPPORT[seg],
            }
            for seg, r in rows.items()
        ]
    )
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Share of CDK4/6 prescriptions": st.column_config.NumberColumn(format="percent"),
            "Kisqali share of new patients": st.column_config.NumberColumn(format="percent"),
            "Starts at risk": st.column_config.NumberColumn(format="dollar"),
        },
    )
    st.caption(
        f"Starts at risk: open access issues × ${s['per_issue_usd']:,.0f} each (the chance a patient "
        "never starts when access fails × lifetime value at list price): an estimate, not revenue."
    )

    # ---- the grid: how the segments are built ----
    with st.container():
        st.markdown("**How doctors fall into segments**")
        grid = pd.DataFrame(
            [
                {"Potential": tier, "Kisqali use": adoption, "Doctors": n,
                 "Segment": sg.segment_of(tier, adoption)}
                for (tier, adoption), n in s["grid"].items()
            ]
        )  # fmt: skip
        base = alt.Chart(grid).encode(
            x=alt.X("Kisqali use:N", sort=list(sg.ADOPTION), title=None,
                    axis=alt.Axis(labelAngle=0, labelLimit=170, orient="top")),
            y=alt.Y("Potential:N", sort=list(sg.POTENTIAL), title="Potential"),
            tooltip=["Potential", "Kisqali use", "Segment", "Doctors"],
        )  # fmt: skip
        cells = base.mark_rect(
            cornerRadius=4, stroke="#FFFFFF", strokeWidth=2, opacity=0.35
        ).encode(
            color=alt.Color(
                "Segment:N",
                scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                legend=alt.Legend(orient="bottom", direction="horizontal", title=None),
            )
        )
        counts = base.mark_text(fontSize=13, fontWeight=600, color="#1E2124").encode(
            text="Doctors:Q"
        )
        st.altair_chart((cells + counts).properties(height=alt.Step(48)), width="stretch")
        st.caption(
            "Potential: doctors writing the top half of CDK4/6 prescriptions are high, the next 30% "
            "medium, the rest low. Kisqali use: its share of the doctor's new CDK4/6 patients this "
            f"year (60%+ Kisqali-first; fewer than {sg.MIN_CLASS_STARTS} new patients is too few to judge)."
        )
    with st.container():
        st.markdown("**Segments by territory**")
        terr = pd.DataFrame(
            [
                {"Territory": t, "Segment": seg, "Doctors": n}
                for (t, seg), n in s["by_territory"].items()
            ]
        )
        st.altair_chart(
            alt.Chart(terr)
            .mark_bar(cornerRadiusEnd=4, stroke="#FFFFFF", strokeWidth=2)
            .encode(
                y=alt.Y("Territory:N", title=None, sort=None),
                x=alt.X("Doctors:Q", title="Target doctors"),
                color=alt.Color(
                    "Segment:N",
                    scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values())),
                    legend=alt.Legend(orient="bottom", direction="horizontal", title=None),
                ),
                order=alt.Order("seg_order:Q"),
                tooltip=["Territory", "Segment", "Doctors"],
            )
            .transform_calculate(seg_order=f"indexof({list(COLORS)}, datum.Segment)")
            .properties(height=alt.Step(34)),
            width="stretch",
        )
        st.caption(
            "Use it to balance call time and access support across territories. Territories in fixed "
            "order, not ranked."
        )

    st.caption(
        "Built from prescription data published by the date above, refreshed as new months arrive "
        "(real companies rebuild segments once or twice a year). Counts only: no doctor is listed or "
        "ranked, reps don't see segments, and segments never change the order of a rep's follow-ups. "
        "What reps hear comes from field notes, counted with the privacy minimum; safety reports go "
        "to drug safety, not here."
        + (
            f" Not shown: {s['no_data']} target doctors with no prescription data yet (unknown, not zero)."
            if s["no_data"]
            else ""
        )
    )
