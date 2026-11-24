"""Quality (ROADMAP_V2 C5): how good is the assistant, measured on cases it was not tuned on?

Reads only derived score files in runs/ (no answer files, no model calls).
"""

import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import (
    baseline_comparison,
    eval_gate_status,
    safety_screen_scores,
    scores_by_version,
)

page_setup(
    "Quality",
    "Commercial / AI operations and compliance decide whether a prompt or model version may become "
    "the default, and whether the assistant is good enough to put in front of more reps.",
)
require("quality")

st.markdown(
    """
**How to read this page.** Each test case is a fictional note history with a reviewed reference
answer. A case *passes* when the assistant's output meets every check for it (right actions, real
evidence, speaker kept, no future records, correct safety result).

- **Dev cases** are the ones we looked at while improving the prompt. Scores there are optimistic.
- **Held-out cases** are kept aside and run rarely, so they behave like new notes. They are the
  honest number.
"""
)

# ---- pass rate per prompt version ----
st.subheader("Pass rate per prompt version")
sv = pd.DataFrame(scores_by_version())
if sv.empty:
    st.info("No scored batches saved yet.")
else:
    table = sv.pivot_table(
        index="prompt_version", columns="split", values="pass_rate", aggfunc="last"
    )
    cases = sv.pivot_table(index="prompt_version", columns="split", values="cases", aggfunc="last")
    order = sorted(table.index, key=lambda v: int(v.lstrip("v")) if v.lstrip("v").isdigit() else 0)
    out = pd.DataFrame(index=order)
    for split in ("dev", "heldout"):
        if split in table.columns:
            out[f"{split} pass rate"] = table[split]
            out[f"{split} cases"] = cases[split]
    out["model"] = sv.groupby("prompt_version")["model"].last()
    st.dataframe(
        out.reset_index(names="prompt version"),
        hide_index=True,
        width="stretch",
        column_config={
            "dev pass rate": st.column_config.NumberColumn(format="percent"),
            "heldout pass rate": st.column_config.NumberColumn(format="percent"),
        },
    )
    st.caption(
        "Latest scored batch per prompt version. Dev grew from 30 to 41 cases at v8, so earlier dev "
        "numbers are not comparable with later ones. Held-out was run only for v2 and v9 (it is "
        "kept rare on purpose). Blank model = not recorded in older batches."
    )

# ---- rule-based baseline ----
st.subheader("How much does the model add over simple rules?")
st.markdown(
    "A **rule-based baseline** answers the same cases with keyword rules only (no model): "
    "e.g. 'prior auth' → access support, 'study' → medical information, the trust layer's safety "
    "keywords for the safety result. Same inputs, same scorer. The gap is what the model adds. "
    "The rules are in `scripts/baseline_rules.py`, so anyone can read why a case was missed."
)
comp = pd.DataFrame(baseline_comparison())
if comp.empty:
    st.warning(
        "No rule-based baseline has been scored yet. Until it is, we can show how often the "
        "assistant is right, but not how much it adds over simple keyword rules."
    )
else:
    for split in ("dev", "heldout"):
        part = comp[comp["split"] == split]
        if part.empty:
            continue
        top = part[part["check"] == "Passed every check"].iloc[0]
        c1, c2, c3 = st.columns(3)
        name = "Held-out" if split == "heldout" else "Dev"
        c1.metric(f"{name}: rule baseline passes", f"{top['rule baseline']:.0%}")
        c2.metric(f"{name}: model passes", f"{top['model']:.0%}")
        c3.metric(f"{name}: model adds", f"{top['model adds (points)']:+d} points")
        st.dataframe(
            part.drop(columns=["split"]),
            hide_index=True,
            width="stretch",
            column_config={
                "rule baseline": st.column_config.NumberColumn(format="percent"),
                "model": st.column_config.NumberColumn(format="percent"),
            },
        )
    st.caption(
        "Each split is compared with the model batch named in the table (dev: the newest prompt; "
        "held-out: the last held-out run, an older prompt). The baseline costs nothing and runs in "
        "milliseconds; the model costs a few cents per case (AI operations page). "
        "The baseline's safety keywords come from the trust layer and were written after reading the "
        "dev notes, so its dev safety score is optimistic; held-out is the honest comparison, and "
        "it rests on only 15 cases."
    )

# ---- safety screen ----
st.subheader("Safety: does anything get missed?")
st.markdown(
    """
For drug safety, a **miss** (a potential adverse event not flagged) is the failure that matters: it is
a compliance finding and a patient-safety risk. A **false flag** costs a reviewer a few minutes.

- **Recall** = of the real safety signals, how many were flagged. Target: 100%.
- **Precision** = of everything flagged, how much was real.

Two independent checks run on each note: the main assistant and a separate screen (keyword rules plus
a small model). A note goes to safety review if *either* flags it.
"""
)
LAYERS = {
    "rules": "Keyword rules alone",
    "classifier": "Small model alone",
    "screen": "Screen (rules OR small model)",
    "main": "Main assistant alone",
    "system": "Main assistant OR screen (what we use)",
}
scores = safety_screen_scores()
if not scores:
    st.info("No safety-screen scores saved yet.")
for split in ("dev", "heldout"):
    sc = scores.get(split)
    if not sc:
        continue
    rows = [
        {
            "check": label,
            "recall": m.get("recall"),
            "precision": m.get("precision"),
            "caught": m.get("tp"),
            "missed": m.get("fn"),
            "false flags": m.get("fp"),
            "incomplete": m.get("incomplete"),
        }
        for key, label in LAYERS.items()
        if (m := sc["metrics"].get(key))
    ]
    st.markdown(
        f"**{'Held-out' if split == 'heldout' else 'Dev'}**: {sc['cases']} cases, "
        f"{sc['expected_flags']} expected safety flags · screen `{sc['versions'].get('screen_prompt')}`,"
        f" rules `{sc['versions'].get('rules')}`, main assistant prompt "
        f"`{sc['versions'].get('main_agent_prompt')}`"
    )
    st.dataframe(
        pd.DataFrame(rows),
        hide_index=True,
        width="stretch",
        column_config={
            "recall": st.column_config.NumberColumn(format="percent"),
            "precision": st.column_config.NumberColumn(format="percent"),
        },
    )
    cl = sc.get("cost_latency") or {}
    if cl:
        st.caption(
            f"Screen cost: about ${cl.get('api_equivalent_cost_usd_per_note', 0):.4f} per note "
            f"(API-equivalent), median {cl.get('latency_median_s')} s. Incomplete counts as "
            "'sent to review', never as 'no concern'."
        )

ho = scores.get("heldout")
if ho:
    st.error(
        f"**Honest caveat.** Held-out has only {ho['cases']} cases and just "
        f"**{ho['expected_flags']} expected safety flags**. 100% recall on {ho['expected_flags']} "
        "cases is weak evidence: one more miss would halve it. The main assistant has not missed a "
        "flag on this data yet, so the second screen is insurance we have not needed so far. More "
        "and harder safety cases are needed before claiming this works.",
        icon=":material/warning:",
    )

# ---- eval gate ----
st.subheader("Eval gate: can a new version become the default?")
st.markdown(
    "The gate compares a *candidate* (new prompt, model or check) with the current *baseline* on "
    "the saved scores. Any drop in safety recall fails it; pass rates may drop at most 5 points; a "
    "precision drop only warns (extra review work, not a missed event). It runs in CI on every "
    "change. Thresholds are a proposal awaiting agreement."
)
gate = eval_gate_status()
if not gate.get("available"):
    st.info("No eval-gate scorecards saved yet.")
else:
    if gate["passed"]:
        st.success("Gate PASSED: the candidate may become the default.")
    else:
        st.error("Gate FAILED: the candidate must not become the default.")
    st.code("\n".join(gate["lines"]), language=None)
    b, c = gate["baseline"], gate["candidate"]
    st.caption(
        f"Baseline: {b.get('safety_source')}. Candidate: {c.get('safety_source')}. Result "
        f"{gate['how']}. Dev uses prompt "
        f"{c['versions'].get('dev_main_agent', {}).get('prompt')}, held-out uses prompt "
        f"{c['versions'].get('heldout_main_agent', {}).get('prompt')}: there is no held-out run "
        "of the newest prompt yet, so the two splits are not the same version."
    )
footer()
