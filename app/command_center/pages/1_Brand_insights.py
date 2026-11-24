import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import INSIGHTS_RUNS

from pfna.insights import (
    A14_MIN_NOTES,
    A14_MIN_REPS,
    DEMO_MIN_NOTES,
    DEMO_MIN_REPS,
    THEME_TYPE_LABELS,
    ThemeType,
    Threshold,
    aggregate,
    latest_run,
    load_run,
)

page_setup(
    "Brand insights",
    "The brand team sees which access barriers, objections, education needs and competitor "
    "mentions recur across all field notes, and decides where to fix access, what education to "
    "build, and how the competitive story is shifting.",
)
require("brand_insights")

run_dir = latest_run(INSIGHTS_RUNS)
if run_dir is None:
    st.warning("No insights run yet. Run `python scripts/run_insights.py --backend claude-code`.")
    footer()
    st.stop()
run = load_run(run_dir)
m, u = run["manifest"], run["usage"]
# Never display note text, rep IDs or HCP IDs on this page: drop them right away.
rows = [{k: v for k, v in t.items() if k not in ("evidence", "label")} for t in run["themes"]]

st.caption(
    f"Run `{m['run_id']}` · notes available by {m['as_of'][:10]} · model `{m['model_requested']}` · "
    f"prompt `{m['prompt_version']}` · region = "
    + (
        "data-spine territory alignment (ctx_v1, same as Field leadership; itself a proposal)"
        if m.get("territories_source", "").startswith("ctx_v1")
        else f"older proposed mapping `{m.get('territories_file')}` (may differ from Field "
        "leadership)"
    )
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Notes analysed", u["notes"])
c2.metric("Themes found", len(rows))
c3.metric("Incomplete (kept, not dropped)", u["incomplete"])
c4.metric("Reps in data", len({r["rep_id"] for r in rows}))

st.subheader("Privacy threshold")
mode = st.radio(
    "Minimum group size before a theme is shown",
    [
        f"A14: at least {A14_MIN_NOTES} notes from {A14_MIN_REPS} reps (the rule)",
        f"Demo: at least {DEMO_MIN_NOTES} notes from {DEMO_MIN_REPS} rep (pilot has only 2 reps)",
        "Custom",
    ],
)
if mode.startswith("A14"):
    th = Threshold()
elif mode.startswith("Demo"):
    th = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS)
else:
    a, b = st.columns(2)
    th = Threshold(
        a.number_input("min notes", 1, 50, A14_MIN_NOTES),
        b.number_input("min reps", 1, 20, A14_MIN_REPS),
    )
if not th.is_a14:
    st.warning(
        f"DEMO VIEW, below A14 ({th.describe()}). With only 2 fictional reps in the pilot, every "
        "theme is suppressed under A14. This view exists only to show what the page would look "
        "like at scale; it would not be allowed with real notes."
    )
else:
    st.info(f"A14 in force: {th.describe()}. Smaller groups are suppressed and show no counts.")

level = st.radio("Group by", ["Theme type", "Topic"], horizontal=True)
key = ["theme_type"] if level == "Theme type" else ["theme_type", "topic"]


def nice(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["theme_type"] = df["theme_type"].map(lambda x: THEME_TYPE_LABELS[ThemeType(x)])
    if "topic" in df:
        df["topic"] = df["topic"].str.replace("_", " ")
    return df


st.subheader("Themes overall")
agg = pd.DataFrame(aggregate(rows, key, th))
shown, hidden = agg[~agg.suppressed], agg[agg.suppressed]
st.caption(f"{len(shown)} groups shown, {len(hidden)} suppressed (counts withheld).")
table = nice(agg)
table["notes"] = table["notes"].astype("object").where(~table.suppressed, "suppressed")
table["reps"] = table["reps"].astype("object").where(~table.suppressed, "suppressed")
table["hcps"] = table["hcps"].astype("object").where(~table.suppressed, "suppressed")
st.dataframe(table.drop(columns="suppressed"), hide_index=True, width="stretch")

order = [THEME_TYPE_LABELS[t] for t in ThemeType]
# Fixed color per theme type, so a type keeps its color whichever types a chart contains.
PALETTE = ["#4c78a8", "#f58518", "#54a24b", "#b279a2", "#e45756", "#9d9da0"]


def trend_chart(by: str, title: str):
    st.subheader(title)
    a = pd.DataFrame(aggregate(rows, ["theme_type", by], th))
    vis = nice(a[~a.suppressed])
    st.caption(
        f"{int(a.suppressed.sum())} of {len(a)} cells suppressed. Theme type level (topics are "
        "too sparse per cell). Distinct notes per cell."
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
        st.dataframe(vis.drop(columns="suppressed"), hide_index=True)


trend_chart("month", "Trend by month (month of the interaction)")
trend_chart("territory", "By region")

st.caption(
    "Counts are distinct notes, not mentions. Safety themes are counts only: each case goes to "
    "drug safety separately and a count here is not a signal assessment. Competitor themes come "
    "only from what HCPs volunteered. Limits: small fictional pilot; labels by a model and "
    "validated for verbatim evidence, not for meaning; totals and cells could be combined to "
    "back out a suppressed cell (complementary suppression is not implemented yet)."
)
footer()
