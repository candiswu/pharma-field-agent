import altair as alt
import pandas as pd
import streamlit as st
from cc_common import footer, glossary, page_setup, require
from cc_data import (
    INSIGHTS_RUNS,
    REC_RUNS,
    annual_cost,
    batch_stats,
    load_insights,  # noqa: E402
    stage_latency,
)

from pfna.insights import latest_run

page_setup(
    "Cost and scale",
    "Commercial ops, IT and data science: cost per brief, latency and versions, and what scaling to more reps would cost.",
    section="AI operations",
)
require("ai_ops")

st.caption(
    "All costs are cost-equivalents: runs used the Claude subscription through `claude -p`, which "
    "is not billed per call. The figure is what the CLI reports for the same tokens."
)

stats = pd.DataFrame(batch_stats())
dev = stats[stats.split == "dev"]
latest = dev.iloc[-1] if not dev.empty else stats.iloc[-1]
run_dir = latest_run(INSIGHTS_RUNS)
ins = load_insights(run_dir) if run_dir else None

st.subheader("Latency and cost by stage")
st.caption(f"Recommendation stages from batch `{latest['batch']}`; insights from the latest run.")
stages = pd.DataFrame(stage_latency(REC_RUNS / latest["batch"], ins["usage"] if ins else None))
st.dataframe(
    stages, hide_index=True, width="stretch",
    column_config={"cost_per_run_usd": st.column_config.NumberColumn(format="$%.4f")},
)  # fmt: skip
st.caption(
    "Model call = time inside `claude -p`. End-to-end adds retrieval, validation and saving. "
    "Per-stage tracing inside a run (retrieve → call → validate → safety) is ROADMAP D5."
)

st.subheader("Versions and quality over time")
st.caption(
    "Pass = all automatic checks passed on reviewed eval cases. Dev cases were used to "
    "tune prompts; held-out cases were not."
)
show = stats[["created_at", "batch", "split", "prompt_version", "model", "cases", "pass_rate",
              "mean_cost_usd", "median_latency_s"]]  # fmt: skip
chart = (
    alt.Chart(stats.dropna(subset=["pass_rate"]))
    .mark_line(point=alt.OverlayMarkDef(size=64))
    .encode(
        x=alt.X(
            "created_at:N", title="Batch (time order)", sort=None, axis=alt.Axis(labels=False)
        ),  # fmt: skip
        y=alt.Y("pass_rate:Q", title="Pass rate", scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("split:N", title="Split"),
        tooltip=["batch", "split", "prompt_version", "model", "cases", "pass_rate"],
    )
    .properties(height=260)
)
st.altair_chart(chart, width="stretch")
st.dataframe(show, hide_index=True, width="stretch")
if ins:
    m = ins["manifest"]
    st.caption(
        f"Insights: run `{m['run_id']}`, prompt `{m['prompt_file']}`, model "
        f"`{m['model_requested']}`, {ins['usage']['complete']}/{ins['usage']['notes']} notes "
        f"complete, {ins['usage']['speaker_warnings']} speaker warnings."
    )

st.subheader("Live notes on the Claude API (measured)")
from pfna import crm  # noqa: E402
from pfna.budget import BudgetConfig, Ledger  # noqa: E402

lc = crm.live_costs()
led = Ledger().state()
limit = (BudgetConfig.load().phases.get("live_demo") or {}).get("limit_usd")
spent = led.spent(phase="live_demo")
k = st.columns(4)
k[0].metric("Live notes", lc["notes"], help="Notes reps wrote in the Rep Assistant.")
k[1].metric("Per note", f"${lc['mean_usd']:.3f}" if lc["mean_usd"] is not None else "—",
            help="All three steps: safety check (Haiku), next steps (Opus), tags (Sonnet).")  # fmt: skip
k[2].metric("Time", f"{lc['mean_latency_s']:.0f} s" if lc["mean_latency_s"] else "—")
k[3].metric("API spent", f"${spent:.2f}" + (f" of ${limit:.2f}" if limit else ""),
            help="From the budget ledger (runs/budget/ledger.jsonl), phase live_demo.")  # fmt: skip
st.caption(
    "Billed on the Claude API at list price with a hard cap (config/budget.yaml). Each note runs "
    "three model calls; a call is reserved at its worst-case cost before it is sent, so the cap "
    "can never be passed. The cost per note includes any repair attempts."
)

st.subheader("Projected cost for N reps per year")
pre = stages[stages.stage == "Pre-call brief"]["cost_per_run_usd"]
post = stages[stages.stage == "After-call result"]["cost_per_run_usd"]
ins_cost = stages[stages.stage.str.startswith("Insights")]["cost_per_run_usd"]
measured_brief = float(pd.concat([pre, post]).mean()) if len(pre) + len(post) else 0.05
measured_ins = float(ins_cost.iloc[0]) if len(ins_cost) else 0.0

a, b, c = st.columns(3)
reps = a.number_input("Reps (N)", 1, 20000, 500, step=50)
calls = b.number_input("Documented calls per rep per week (placeholder)", 1.0, 60.0, 10.0, 1.0)
weeks = c.number_input("Working weeks per year (placeholder)", 1.0, 52.0, 46.0, 1.0)
d, e, f = st.columns(3)
bpc = d.number_input("Briefs per call (pre-call + after-call)", 0.0, 4.0, 2.0, 0.5)
cpb = e.number_input("Cost per brief, USD (measured)", 0.0, 2.0, round(measured_brief, 4), 0.001,
                     format="%.4f")  # fmt: skip
cpn = f.number_input("Insights cost per note, USD (measured)", 0.0, 1.0, round(measured_ins, 4),
                     0.001, format="%.4f")  # fmt: skip
batch = st.checkbox("Run nightly insights through the Message Batches API (50% off list price)",
                    value=True)  # fmt: skip
r = annual_cost(reps, calls, weeks, bpc, cpb, cpn, 0.5 if batch else 0.0)
st.code(
    "annual cost = reps × calls/week × weeks × (briefs/call × cost/brief + insights/note × "
    "(1 − batch discount))\n"
    f"            = {reps} × {calls:g} × {weeks:g} × ({bpc:g} × ${cpb:.4f} + ${cpn:.4f} × "
    f"{1 - (0.5 if batch else 0):g})\n"
    f"            = ${r['total_usd']:,.0f} per year  (${r['per_rep_per_month_usd']:,.2f} per rep "
    "per month)",
    language=None,
)
if lc["mean_usd"]:
    live_year = reps * calls * weeks * lc["mean_usd"]
    st.markdown(
        f"**Check against live notes:** {reps} × {calls:g} × {weeks:g} notes × "
        f"${lc['mean_usd']:.3f} measured per live note (after-call steps only, no pre-call brief) "
        f"= **${live_year:,.0f} per year** (${live_year / reps / 12:,.2f} per rep per month)."
    )
st.caption(
    "Calls per week and working weeks are unsourced placeholders (assumption A16 in "
    "docs/ASSUMPTIONS.md); change them. Cost per brief is measured on the current "
    "default model (Opus 5.5) without prompt caching (ROADMAP A6 would lower it). Model cost "
    "only: no hosting, CRM integration or people. Return on investment needs a sourced figure for "
    "rep admin time, which we don't have yet (BUSINESS_CASE §8a), so it is not shown."
)
glossary(
    [
        "Agentic AI",
        "Human in the loop",
        "NLP topic extraction",
        "MLR review",
        "Pharmacovigilance (PV)",
    ]
)
footer()
