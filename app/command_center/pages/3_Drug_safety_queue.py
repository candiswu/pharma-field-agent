import pandas as pd
import streamlit as st
from cc_common import footer, page_setup, require
from cc_data import INSIGHTS_RUNS, latest_case_runs, safety_queue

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

items = safety_queue(latest_case_runs())
flags = [i for i in items if i["kind"] == "flag"]
incomplete = [i for i in items if i["kind"] == "incomplete"]

c1, c2, c3 = st.columns(3)
c1.metric("Flagged source records", len(flags))
c2.metric("Incomplete runs (manual review)", len(incomplete))
c3.metric(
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
        "This is a cross-check between two independent model passes, not the planned dual "
        "safety screen (ROADMAP A4)."
    )
footer()
