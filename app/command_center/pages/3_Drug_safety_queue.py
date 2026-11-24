import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import INSIGHTS_RUNS, dual_check, latest_case_runs, safety_queue, screen_notes

from pfna.insights import latest_run, load_run

page_setup(
    "Drug-safety queue",
    "Drug safety intake (simulated) sees every potential safety information flag from field "
    "notes with verbatim evidence and missing case elements, and decides whether a field-sourced "
    "report is complete and on time.",
)
require("drug_safety")

st.caption(
    "Source: the latest saved recommendation run per case (runs/recommendation, safety field). "
    "This page shows no commercial actions and no Rx data. A run that failed validation is "
    "queued for manual review: a failed screen never means 'no concern'. Timing target: rep "
    "forwards within 1 business day (A4, company convention, not regulation)."
)

case_runs = latest_case_runs()
items = safety_queue(case_runs)
flags = [i for i in items if i["kind"] == "flag"]
incomplete = [i for i in items if i["kind"] == "incomplete"]
screens = screen_notes()
dual = dual_check(case_runs, screens)
dual_by_note = {d["note_id"]: d for d in dual}

c1, c2, c3, c4 = st.columns(4)
c1.metric("Flagged source records (main agent)", len(flags))
c2.metric("Notes sent to review by either check", sum(d["needs_review"] for d in dual))
c3.metric("Incomplete runs (manual review)", len(incomplete))
c4.metric(
    "Forwarded within 1 business day",
    f"{sum(1 for i in flags if i['forwarded_within_1bd'])} / {len(flags)}",
)

rows = []
for i in flags:
    rows.append(
        {
            "source record": i["key"],
            "HCP": i["hcp_id"],
            "result": i["result"].replace("_", " "),
            "speaker": i["speaker_role"],
            "interaction": i["occurred_at"],
            "flagged (simulated)": i["flagged_at"],
            "hours to flag": i["hours_to_flag"],
            "forwarded (rep record)": i["forwarded_at"],
            "within 1 business day": {True: "yes", False: "no", None: "not recorded"}[
                i["forwarded_within_1bd"]
            ],
            "missing elements": len(i["elements_missing"]),
            "second screen": dual_by_note[i["key"]]["screen"].replace("_", " ")
            if i["key"] in dual_by_note
            else "not run",
        }
    )
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
st.caption(
    "'Flagged' = the simulated time the agent ran on the note (when it became available in the "
    "CRM), not when the batch was executed."
)

st.subheader("Case details")
for i in flags:
    with st.expander(f"{i['key']} · {i['hcp_id']} · {i['result'].replace('_', ' ')}"):
        st.markdown("**Evidence (verbatim from the record)**")
        for rid, ex in i["evidence"]:
            st.markdown(f"- `{rid}`: “{ex}”")
        st.markdown(f"**Product / event as documented:** {i['product_or_event'] or 'not stated'}")
        a, b = st.columns(2)
        a.markdown("**Minimum case elements documented**")
        a.write(", ".join(x.replace("_", " ") for x in i["elements_documented"]) or "none")
        b.markdown("**Missing (to collect via drug safety)**")
        b.write(", ".join(x.replace("_", " ") for x in i["elements_missing"]) or "none")
        if i["missing_details"]:
            st.markdown("**Other missing details:** " + "; ".join(i["missing_details"]))
        st.caption(
            f"Pathway: {i['pathway'] or '-'} · flagged in cases {', '.join(i['cases'])} · "
            f"batch {i['batch']} · prompt {i['prompt_version']}"
        )

# ---- Second, independent check (trust layer, A4) ----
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
    "(trust-layer proposal PROPOSED-A#S2).",
    icon=":material/warning:",
)

if incomplete:
    st.subheader("Incomplete runs: review manually")
    st.dataframe(
        pd.DataFrame(
            [{"case": i["key"], "HCP": i["hcp_id"], "batch": i["batch"],
              "errors": "; ".join(i["errors"])} for i in incomplete]
        ),
        hide_index=True,
    )  # fmt: skip

# Second look: safety themes the insights run saw in notes that no queue item covers.
run_dir = latest_run(INSIGHTS_RUNS)
if run_dir:
    run = load_run(run_dir)
    covered = {i["key"] for i in flags} | {rid for i in flags for rid, _ in i["evidence"]}
    extra = sorted(
        {t["note_id"] for t in run["themes"] if t["theme_type"] == "safety_theme"} - covered
    )
    st.subheader("Second look from the insights run")
    if extra:
        st.warning(
            "The insights run labeled a safety theme in these notes, but no recommendation run "
            f"flagged them (or none was run on them): {', '.join(extra)}. Review them."
        )
    else:
        st.success("Every note with an insights safety theme is covered by a queue item.")
    st.caption(
        "A third, informal cross-check: the brand insights pass also labels safety themes. The "
        "formal second check is the dual screen above."
    )
footer()
