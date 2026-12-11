"""Quality (ROADMAP_V2 C5): how good is the assistant, measured on cases it was not tuned on?

Reads only derived score files in runs/ (no answer files, no model calls).
"""

import pandas as pd
import streamlit as st
from cc_common import footer, glossary, page_setup, require
from cc_data import (
    baseline_comparison,
    dual_check,
    eval_gate_status,
    latest_case_runs,
    safety_screen_scores,
    scores_by_version,
    screen_notes,
)

page_setup(
    "Quality",
    "AI operations and compliance: may a prompt or model version become the default, and is it good enough for more reps?",
    section="AI operations",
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
        if split == "heldout":
            st.caption(
                "Held-out baseline caveat: its safety keywords are post hoc (rules-v2 added lay terms "
                "after a held-out miss was known, A24). That can only help the keyword baseline, so "
                "the held-out gap shown here is, if anything, understated."
            )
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

- **Recall** = of the real safety signals, how many were flagged. Target: no misses (reported as
  "no misses on N positives", A29).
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
        f"**{ho['expected_flags']} expected safety flags**. No misses on {ho['expected_flags']} "
        "positives is weak evidence: small samples cannot prove a low miss rate. The second screen has "
        "already earned its place: in the first held-out run on approved_v4 (v13) it caught a flag the "
        "main assistant missed (H032). More "
        "and harder safety cases are needed before claiming this works.",
        icon=":material/warning:",
    )

# ---- Two independent checks per note (moved from the safety queue, Kira S1) ----
dual = dual_check(latest_case_runs(), screen_notes())
st.subheader("Two independent checks per note")
st.markdown(
    "Every note is read by **two separate checks**: the main assistant (large model, full "
    "history) and a **second screen** (keyword rules + a small model, this note only). A note goes "
    "to safety review if *either* check flags it. If one flags and the other doesn't, the result "
    "is **unclear, review needed**: a person decides. If a check failed, the note is "
    "**incomplete** and goes to manual review: a failure never counts as 'no concern'."
)
LABEL = {
    "potential_safety_information": "potential safety information",
    "unclear_review_needed": "unclear, review needed",
    "none_detected": "none detected",
    "incomplete": "incomplete: manual review",
    "not run": "not run",
}
only_review = st.toggle("Show only notes that need review", True)
drows = []
for d in dual:
    if only_review and not d["needs_review"]:
        continue
    why = (
        "checks disagree → a person decides"
        if d["checks_disagree"]
        else "one check did not run"
        if d["partial"]
        else "a check failed"
        if d["decision"] == "incomplete"
        else "both checks agree"
    )
    drows.append(
        {
            "note": d["note_id"],
            "HCP / site": d["hcp_id"] or d["site_id"],
            "speaker": d["speaker_role"],
            "main assistant": LABEL.get(d["main"], d["main"]),
            "keyword rules": LABEL.get(d["rules"], d["rules"]),
            "small model": LABEL.get(d["classifier"], d["classifier"]),
            "second screen (combined)": LABEL.get(d["screen"], d["screen"]),
            "which layer fired": ", ".join(d["fired"]) or "none",
            "queue decision": LABEL.get(d["decision"], d["decision"]),
            "why": why,
            "test split": d["screen_split"] or "-",
        }
    )
if drows:
    st.dataframe(pd.DataFrame(drows), hide_index=True, width="stretch")
else:
    st.info("No per-note screen results saved yet (runs/safety_screen).")
for d in dual:
    if d["checks_disagree"] or d["screen_layers_disagree"]:
        with st.expander(f"{d['note_id']}: why the checks disagree"):
            st.markdown(f"- **Keyword rules:** {d['rules_reason'] or 'no rule fired'}")
            st.markdown(f"- **Small model:** {d['classifier_reason'] or '-'}")
            st.markdown(f"- **Main assistant:** {LABEL.get(d['main'], d['main'])}")
            for ex in dict.fromkeys(d["screen_excerpts"]):
                st.markdown(f"  - “{ex}”")
st.warning(
    "**Caveat.** These notes are the pilot's dev and held-out test notes, so the screen was tuned "
    "on dev. The honest test is held-out, and held-out has only **2 cases with an expected safety "
    "flag** (1 distinct event). That is far too few to claim the two checks catch everything; "
    "more and harder safety cases are needed. The main assistant's column is its after-call run "
    "on that note. When both checks flag at different levels, the higher level is kept "
    "(assumption A25).",
    icon=":material/warning:",
)


# ---- eval gate ----
st.subheader("Signals from live use (totals across all reps)")
from pfna import crm  # noqa: E402

rs = crm.review_summary()
rt = crm.ratings_summary()
q = st.columns(2)
with q[0]:
    st.markdown("**Reps' thumbs on suggestions, by suggestion type**")
    if rt:
        st.dataframe(
            pd.DataFrame(rt).rename(
                columns={
                    "action_type": "Suggestion type",
                    "ratings": "Ratings",
                    "thumbs_up": "Useful",
                    "thumbs_down": "Not useful",
                }  # fmt: skip
            ),
            hide_index=True,
            width="stretch",
        )
        why = crm.down_reasons()
        if why:
            st.caption("Why not useful: " + ", ".join(f"{w['reason']} ({w['n']})" for w in why))
    else:
        st.caption("No ratings yet.")
with q[1]:
    st.markdown("**Field data review: how often the AI's tags were right**")
    d = {k: v for k, v in rs["decisions"].items() if k != "auto_accept"}  # people only
    total = sum(d.values())
    if rs["decisions"].get("auto_accept"):
        st.caption(
            f"{rs['decisions']['auto_accept']} record(s) were accepted without a person (A36: no "
            "uncertainty found) and are not counted below. There is no random audit since Dec 11, "
            "so their error rate is not measured; the rep's own check is the guard."
        )
    if total:
        st.metric("Approved without change", f"{d.get('approve', 0)} / {total}")
        if rs["corrected_fields"]:
            st.caption(
                "Corrected: "
                + ", ".join(
                    f"{k.replace('_', ' ')} ({v})" for k, v in rs["corrected_fields"].items()
                )
            )
    else:
        st.caption("No reviews yet.")
st.caption(
    "Never shown per rep or per note: ratings are private to the rep, and this page sees only "
    "totals. These signals guide the next prompt version, which must still pass the eval gate "
    "below before it becomes the default. The model is not trained on notes."
)

st.subheader("Eval gate: can a new version become the default?")
st.markdown(
    "The gate compares a *candidate* (new prompt, model or check) with the current *baseline* on "
    "the saved scores. Any drop in safety recall fails it; pass rates may drop at most 5 points "
    "(4 of 80 held-out cases) and a drop above 2.5 points is flagged; a precision drop only warns "
    "(extra review work, not a missed event). It runs in CI on every change. Because one run is "
    "noisy, a change of the default compares the mean of 3 runs each way (A29, team decision "
    "Dec 7)."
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
