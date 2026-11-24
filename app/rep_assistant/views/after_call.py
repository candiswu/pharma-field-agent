"""After-call results (B2): saved post-interaction results for your most recent notes."""

from __future__ import annotations

import common
import streamlit as st

from pfna import followups as fu
from pfna.schemas import PostInteractionResult

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

st.title("After-call results")
hcp_id = common.pick_hcp()
if hcp_id is None:
    st.stop()
fu.assert_on_plan(user["rep_id"], hcp_id, plan)  # defense in depth

results = fu.recent_after_call_results(hcp_id, now, runs, ds, limit=3)
if not results:
    st.info(f"No saved after-call results for this HCP on or before {common.fmt_day(now)}.")

for c in results:
    run = c.run
    trig = ds.records_by_id.get(run.trigger_note_id or "")
    with st.container(border=True):
        if trig is not None:
            who = trig.speaker_role.value.replace("_", " ")
            site = " (site-level)" if trig.hcp_id is None else ""
            st.markdown(f"#### Note {trig.note_id} · {common.fmt_day(trig.occurred_at)}{site}")
            st.caption(f"Conversation with the {who} · {trig.channel.replace('_', ' ')}")
            with st.expander("Your note"):
                st.markdown(common.esc(trig.text))
        else:
            st.markdown(f"#### Result {run.run_id}")

        if not c.ok:
            st.warning(
                "**Incomplete**: this result failed validation, so it is not shown. It does not "
                "mean no action or no safety concern; read the note yourself."
            )
            common.safety_unavailable("this note")
            continue
        res = c.result
        assert isinstance(res, PostInteractionResult)
        common.show_safety(res.safety, ds, where="this note")

        st.markdown("**What was said**")
        for f in res.findings:
            st.markdown(f"- {common.esc(f.summary)}  \n  *speaker: {f.speaker_role.value}*")
        st.markdown("**Suggested next steps** (you decide; nothing is sent)")
        for a in res.proposed_actions:
            who = common.HANDLER_LABEL.get(a.handled_by.value, "") if a.handled_by else ""
            st.markdown(
                f"- **{common.ACTION_LABEL[a.action_type.value]}**"
                + (f" · handled by {who}" if who else "")
                + (f" · timing: {common.esc(a.timing)}" if a.timing else "")
                + f"  \n  {common.esc(a.rationale)}"
            )
            if a.evidence:
                with st.expander("Evidence"):
                    common.show_evidence(common.evidence_views(a.evidence, ds))
        if res.missing_information:
            st.markdown(
                "**Missing information:** "
                + "; ".join(common.esc(m) for m in res.missing_information)
            )
        st.caption(f"Saved result · prompt {run.prompt_version or '?'} · quotes re-checked")
