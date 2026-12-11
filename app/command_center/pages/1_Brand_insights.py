from datetime import datetime

import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, how_it_works, page_setup, require, ui
from cc_data import (
    BRAND,
    INSIGHTS_RUNS,
    load_insights,  # noqa: E402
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
    "Brand team: which access barriers, objections, education needs and competitor mentions recur across field notes, and where to act.",
    section="Commercial",
)
require("brand_insights")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.warning("No insights run yet. Run `python scripts/run_insights.py --backend claude-code`.")
    footer()
    st.stop()
run = load_insights(run_dir)
m, u = run["manifest"], run["usage"]
# Never display note text, rep IDs or HCP IDs on this page: drop them right away.
rows = [{k: v for k, v in t.items() if k not in ("evidence", "label")} for t in run["themes"]]

# ---- privacy rule (B1): A14 is the default; the demo view is one labeled click away ----
bar = st.columns([2, 3], vertical_alignment="bottom")
mode = bar[0].segmented_control(
    "Privacy rule",
    ["A14 rule", "Demo view", "Custom"],
    default="A14 rule",
    help=f"A14: a theme is shown only if it rests on at least {A14_MIN_NOTES} notes from "
    f"{A14_MIN_REPS} reps about {A14_MIN_HCPS} different HCPs, so no single rep or doctor can "
    "be singled out. The pilot has only 3 fictional reps, so A14 hides almost everything; the "
    f"demo view (at least {DEMO_MIN_NOTES} notes from {DEMO_MIN_REPS} reps about {DEMO_MIN_HCPS} "
    "HCPs) shows what the page looks like at scale and would not be allowed with real notes.",
)
if mode == "Demo view":
    th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS)
elif mode == "Custom":
    a, b, c = bar[1].columns(3)
    th = Threshold(
        a.number_input("min notes", 1, 50, A14_MIN_NOTES),
        b.number_input("min reps", 1, 20, A14_MIN_REPS),
        c.number_input("min HCPs", 1, 50, A14_MIN_HCPS),
    )
else:
    th = Threshold()
if th.is_a14:
    bar[1].markdown(ui.chip(f"A14 in force: {th.describe()}", "green"), unsafe_allow_html=True)
else:
    bar[1].markdown(
        ui.chip(
            f"Demo view, below A14: at least {th.min_notes} notes from {th.min_reps} rep(s). "
            "Not allowed with real notes.",
            "red",
        ),
        unsafe_allow_html=True,
    )

with ui.card("bi-kpis"):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Notes analysed", u["notes"])
    c2.metric("Themes found", len(rows))
    c3.metric("Incomplete (kept, not dropped)", u["incomplete"])
    c4.metric("Reps in data", len({r["rep_id"] for r in rows}))

# ---- headline (B2): the three most frequent topics that pass the privacy rule ----
st.subheader("Top themes")
topics = [t for t in aggregate(rows, ["theme_type", "topic"], th) if not t["suppressed"]]
topics.sort(key=lambda t: (-t["notes"], t["topic"]))
if not topics:
    st.info(
        "Every theme is suppressed under this privacy rule (the pilot has only 3 fictional reps). "
        "Choose **Demo view** above to see what this page shows at scale."
    )
else:
    cols = st.columns(3)
    for col, t in zip(cols, topics[:3], strict=False):
        with col, ui.card(f"top-{t['topic']}"):
            ui.eyebrow(THEME_TYPE_LABELS[ThemeType(t["theme_type"])])
            st.markdown(f"**{t['topic'].replace('_', ' ').capitalize()}**")
            st.caption(f"{t['notes']} notes · {t['reps']} reps · {t['hcps']} HCPs")

level = (
    st.segmented_control("Group by", ["Theme type", "Topic"], default="Theme type") or "Theme type"
)
key = ["theme_type"] if level == "Theme type" else ["theme_type", "topic"]


def nice(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["theme_type"] = df["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
    if "topic" in df:
        df["topic"] = df["topic"].str.replace("_", " ")
    return df


st.subheader("All themes")
agg = pd.DataFrame(aggregate(rows, key, th))
shown, hidden = agg[~agg.suppressed], agg[agg.suppressed]
st.caption(
    f"{len(shown)} groups shown, {len(hidden)} suppressed (counts withheld; "
    f"{int(agg.secondary.sum())} of them only so a hidden one can't be worked out by subtraction)."
)
table = nice(agg)
table["notes"] = table["notes"].astype("object").where(~table.suppressed, "suppressed")
table["reps"] = table["reps"].astype("object").where(~table.suppressed, "suppressed")
table["hcps"] = table["hcps"].astype("object").where(~table.suppressed, "suppressed")
st.dataframe(
    table.drop(columns=["suppressed", "secondary"]).rename(
        columns={"theme_type": "Theme type", "topic": "Topic", "notes": "Notes", "reps": "Reps",
                 "hcps": "HCPs"}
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
        f"{int(a.suppressed.sum())} of {len(a)} cells suppressed"
        f" ({int(a.secondary.sum())} only so a hidden cell can't be worked out by subtraction)"
        ". Theme type level (topics are too sparse per cell). Distinct notes per cell."
    )
    if vis.empty:
        st.write("Nothing to show at this threshold.")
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
# Only Rx months published by the insights run's date: the notes and the Rx data share one as-of date (no future data).
perf = pd.DataFrame(territory_rx(BRAND, datetime.fromisoformat(m["as_of"])))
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
            "Fictional data shaped to Kisqali's real direction: new patients have levelled off at a high share since "
            "the Sept 2024 adjuvant approval (S001), while total prescriptions keep rising because patients stay on "
            "therapy for up to 3 years (S009, S039). Direction only: Novartis reports global sales (all settings) "
            "still growing in early 2026 but more slowly (S083) and a US new-patient share above 60% (manufacturer "
            "claim, S084). Numbers are synthetic (A13). "
            if has_class
            else "Older synthetic set (brand_v3), not yet shaped to the market trend; brand_v4 adds the trend and the "
            "CDK4/6 class view. "
        )
        + "Monthly, published about two weeks after month end. Read it beside the field themes above: access barriers "
        "and 'not yet convinced' notes explain where new patients lag."
    )
trend_chart("territory", "By region")

how_it_works(
    [
        "Counts are distinct notes, not mentions. Safety themes are counts only: each case goes "
        "to drug safety separately and a count here is not a signal assessment.",
        "Competitor themes come only from what HCPs volunteered.",
        "Note text, rep IDs and HCP IDs never reach this page; they are dropped on load.",
        f"Run `{m['run_id']}` · notes available by {m['as_of'][:10]} · model "
        f"`{m['model_requested']}` · prompt `{m['prompt_version']}`. Region = "
        + (
            f"data-spine territory alignment ({m['territories_source'].split()[0]}, same as Field leadership; "
            "itself a proposal)."
            if m.get("territories_source", "").startswith("ctx_v")
            else f"older proposed mapping `{m.get('territories_file')}`."
        ),
        "Limits: small fictional pilot; labels by a model and validated for verbatim evidence, "
        "not for meaning. Complementary suppression (A18): a theme type never has exactly one "
        "hidden cell, so a hidden count can't be worked out by subtraction; a simple one-step "
        "rule, not an optimal suppression pattern.",
    ]
)
footer()
