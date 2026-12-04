"""Log a call (R1, B2): note in, next steps and a separate safety check out.

Demo: the rep picks one of their own saved notes and sees its saved after-call result. No live model
call is made, and nothing is written anywhere.
"""

from __future__ import annotations

import common
import pfna_ui as ui
import streamlit as st

from pfna import followups as fu
from pfna.schemas import PostInteractionResult

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

ui.header("Log a call", "Jot what happened. Get next steps and a safety check in seconds.")
hcp_id = common.pick_hcp()
if hcp_id is None:
    st.stop()
fu.assert_on_plan(user["rep_id"], hcp_id, plan)  # defense in depth

results = fu.recent_after_call_results(hcp_id, now, runs, ds, limit=10)
if not results:
    st.info(f"No saved calls for this doctor on or before {common.fmt_day(now)}.")
    st.stop()


def _label(c: fu.CheckedRun) -> str:
    trig = ds.records_by_id.get(c.run.trigger_note_id or "")
    if trig is None:
        return f"Saved result {c.run.run_id}"
    who = trig.speaker_role.value.replace("_", " ")
    site = ", site-level" if trig.hcp_id is None else ""
    return f"{common.fmt_day(trig.occurred_at)} · talked with the {who}{site}"


by_id = {c.run.run_id: c for c in results}
run_id = st.selectbox(
    "Call",
    list(by_id),
    format_func=lambda r: _label(by_id[r]),
    help="Demo: choose one of your saved notes. A live version would start from a blank note.",
)
c = by_id[run_id]
trig = ds.records_by_id.get(c.run.trigger_note_id or "")

st.text_area(
    "Your debrief",
    value=trig.text if trig is not None else "",
    height=150,
    disabled=True,
    help="Demo: the saved note is shown read-only, and its saved result appears below.",
)
done = st.session_state.setdefault("logged_calls", set())
if st.button("Get next steps", type="primary", icon=":material/bolt:", width="stretch"):
    done.add(run_id)
if run_id not in done:
    st.caption("Demo: shows the saved result for this note. No live AI call.")
    st.stop()

if not c.ok:
    st.warning(
        "**Incomplete**: this result failed validation, so it is not shown. It does not mean no "
        "action or no safety concern; read the note yourself."
    )
    common.safety_unavailable("this note")
    st.stop()

res = c.result
assert isinstance(res, PostInteractionResult)
common.show_safety(res.safety, ds, where="this note")

st.subheader("Next steps")
st.caption("You decide; nothing is sent.")
for n_act, a in enumerate(res.proposed_actions):
    who = common.HANDLER_LABEL.get(a.handled_by.value, "") if a.handled_by else ""
    with ui.card(f"act-{n_act}"):
        ui.row(
            ui.name(common.ACTION_LABEL[a.action_type.value]),
            *([ui.chip(who, "gray")] if who else []),
            *([ui.meta(a.timing)] if a.timing else []),
        )
        st.markdown(common.esc(a.rationale))
        if a.evidence:
            with st.expander("Why"):
                common.show_evidence(common.evidence_views(a.evidence, ds))

if res.findings:
    st.subheader("What was said")
    for f in res.findings:
        ui.row(ui.chip(f"speaker: {f.speaker_role.value.replace('_', ' ')}", "gray"))
        st.markdown(common.esc(f.summary))
if res.missing_information:
    st.subheader("Still unknown")
    st.markdown("\n".join(f"- {common.esc(m)}" for m in res.missing_information))

common.feedback(f"call-{run_id}", "result")

common.how_it_works(
    [
        "In this demo you pick one of your saved notes and see the result that was saved for it. "
        "A live version would analyze the note you type; nothing here calls a model.",
        "The safety check is separate from the next steps and is never replaced by them.",
        "Each statement keeps its speaker: a nurse's or coordinator's words are never attributed "
        "to the doctor.",
        "Every quote is re-checked word for word against the note before it is shown. A result "
        "that fails is marked incomplete, never 'no action'.",
        "The assistant never writes messages to doctors and never gives patient treatment advice.",
        f"Prompt version of this result: {c.run.prompt_version or '?'}.",
    ]
)
