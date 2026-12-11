"""Log a call (R1, B2): add a call record, confirm it, get next steps and a separate safety check.

Mentor, Dec 4: the rep adds a record and is the one who validates the call: after the AI reads
the note, the rep checks the reading and clicks "Confirm and submit" (or says what is wrong)
before the record moves on. Safety never waits for that click.

Live (Proposed SPEC v1.15): the note is saved in the demo CRM and processed by the AI at once
(`pfna.live`, on the Claude API by default). The rep's next steps are private to the rep and are not
reviewed; the rep can rate each one. Safety flags go to drug safety at once. The note's tags reach
the Field Insights Hub once the rep confirms them (no review page since Dec 11).
"""

from __future__ import annotations

from datetime import datetime

import common
import pfna_ui as ui
import streamlit as st

from pfna import crm, live, voice
from pfna import followups as fu
from pfna.schemas import PostInteractionResult, RunRecord

user = common.current_user()
now = common.decision_at()

ui.header("Log a call", "Record or type your note after a visit, confirm it, get your next steps.")

SPEAKERS = {
    "physician": "The doctor",
    "nurse": "A nurse",
    "coordinator": "A coordinator",
    "navigator": "A navigator",
    "office_staff": "Office staff",
    "pharmacist": "Pharmacist",
    "advanced_practice_provider": "NP or PA",
    "unknown": "Not sure / several people",
}
CHANNELS = {"in_person": "In person", "phone": "Phone", "virtual": "Video call"}
DOWN_REASONS = [
    "Not relevant",
    "Already done",
    "Wrong person handles this",
    "Gets the facts wrong",
    "Too vague",
    "Other",
]

NEW = "Add a call record"
mode = st.segmented_control("Mode", [NEW, "Saved calls"], default=NEW, label_visibility="collapsed")
PROBLEMS = [
    "Wrong doctor or office",
    "Wrong person quoted",
    "Topic read wrongly",
    "Something is missing",
    "Other",
]


def _app_time(note: dict) -> datetime:
    """The app's clock: the demo day with the real time of day, never before the note itself."""
    at = datetime.combine(now.date(), datetime.now().time().replace(microsecond=0))
    return max(at, datetime.fromisoformat(note["occurred_at"]))


def confirm_block(note: dict, r: dict) -> bool:
    """The rep validates the record. Returns True once it is confirmed."""
    nid = note["note_id"]
    if note.get("review_status") != "awaiting_rep":
        when = (note.get("rep_confirmed_at") or "")[:16].replace("T", " ")
        st.success(
            f"**Record submitted** {when}. "
            + ("It stays out of reports until it's fixed. Any safety flag already went to drug "
               "safety." if note.get("review_status") == "pending"
               else "It counts in reports now."),
            icon=":material/task_alt:",
        )  # fmt: skip
        return True
    st.subheader("Check your call record")
    st.caption("You validate the call. Nothing moves on until you confirm.")
    tags = r.get("tags_json") or {}
    themes = tags.get("themes", []) if isinstance(tags, dict) else []
    with ui.card(f"rec-{nid}"):
        st.markdown(f"**Who you spoke with:** {SPEAKERS.get(note['speaker_role'], note['speaker_role'])}"
                    f" · **How:** {CHANNELS.get(note['channel'], note['channel'])}")  # fmt: skip
        if themes:
            st.markdown("**The AI read it as:**")
            for t in themes:
                st.markdown(
                    f"- {common.esc(t['topic'].replace('_', ' '))} "
                    f"({common.esc(t['theme_type'].replace('_', ' '))}), said by the "
                    f"{common.esc(t['speaker_role'].replace('_', ' '))}: "
                    f"“{common.esc(t['evidence'])}”"
                )
        elif r.get("tags_status") == "complete":
            st.markdown("**The AI read it as:** a routine call, no topic to report.")
        else:
            st.markdown(
                "**The AI could not read the topics.** The record stays out of reports; "
                "any safety flag still goes to drug safety."
            )
    c1, c2 = st.columns(2)
    if c1.button("Confirm and submit", key=f"ok-{nid}", type="primary", width="stretch",
                 icon=":material/check:"):  # fmt: skip
        crm.confirm_note(nid, at=_app_time(note))
        st.rerun()
    with c2.popover("Something's wrong", width="stretch", icon=":material/flag:"):
        why = st.selectbox("What is wrong?", PROBLEMS, key=f"why-{nid}")
        if st.button("Submit, keep out of reports", key=f"bad-{nid}"):
            crm.confirm_note(nid, rep_problem=why, at=_app_time(note))
            st.rerun()
    return False


def render_result(res: PostInteractionResult, ds, key: str, note_id: str | None) -> None:
    common.show_safety(res.safety, ds, where="this note")
    st.subheader("Next steps")
    st.caption("Private to you. You decide; nothing is sent.")
    rated = crm.ratings_for(note_id, user["rep_id"]) if note_id else {}
    for n_act, a in enumerate(res.proposed_actions):
        who = common.HANDLER_LABEL.get(a.handled_by.value, "") if a.handled_by else ""
        with ui.card(f"act-{key}-{n_act}"):
            ui.row(
                ui.name(common.ACTION_LABEL[a.action_type.value]),
                *([ui.chip(who, "gray")] if who else []),
                *([ui.meta(a.timing)] if a.timing else []),
            )
            st.markdown(common.esc(a.rationale))
            if a.evidence:
                common.show_evidence(
                    common.evidence_views(a.evidence, ds), key=f"act-{key}-{n_act}"
                )
            if note_id:
                _rate(note_id, n_act, a, rated.get(str(n_act)))
    if res.findings:
        st.subheader("What was said")
        for f in res.findings:
            ui.row(ui.chip(f"speaker: {f.speaker_role.value.replace('_', ' ')}", "gray"))
            st.markdown(common.esc(f.summary))
    if res.missing_information:
        st.subheader("Still unknown")
        st.markdown("\n".join(f"- {common.esc(m)}" for m in res.missing_information))


def _rate(note_id: str, n: int, a, prev: dict | None) -> None:
    """X2, per suggestion: private thumbs up/down with a reason. It never hides the suggestion."""
    k = f"rate-{note_id}-{n}"
    if prev is not None and k not in st.session_state:
        st.session_state[k] = prev["rating"]

    def save() -> None:
        val = st.session_state.get(k)
        reason = st.session_state.get(f"{k}-why", "") if val == 0 else ""
        crm.rate(
            note_id=note_id, rep_id=user["rep_id"], item_key=str(n), item_text=a.rationale,
            action_type=a.action_type.value, rating=val, reason=reason or "",
        )  # fmt: skip

    c1, c2 = st.columns([1, 3], vertical_alignment="center")
    with c1:
        st.feedback("thumbs", key=k, on_change=save)
    val = st.session_state.get(k)
    with c2:
        if val == 0:
            if prev and prev.get("reason") and f"{k}-why" not in st.session_state:
                st.session_state[f"{k}-why"] = prev["reason"]
            st.selectbox(
                "Why not useful?", [""] + DOWN_REASONS, key=f"{k}-why", on_change=save,
                label_visibility="collapsed", placeholder="Why not useful?",
            )  # fmt: skip
        elif val == 1:
            st.caption("Thanks. Only totals across all reps are ever shared.")
        else:
            st.caption("Useful? Your rating is private.")


def show_live(note_id: str) -> None:
    ds, _, _ = common.data()
    r = crm.ai_result(note_id)
    note = crm.get_note(note_id)
    if r is None or note is None:
        st.info("No result saved for this note yet.")
        return
    st.markdown(f"> “{common.esc(note['text'])}”")
    st.caption(
        f"{note_id} · {SPEAKERS.get(note['speaker_role'], note['speaker_role'])} · "
        f"{common.fmt_day(datetime.fromisoformat(note['occurred_at']))} · saved in the CRM"
    )
    flagged = r["safety_result"] in ("potential_safety_information", "unclear_review_needed")
    if flagged or r["safety_result"] is None:
        rid = next((x["report_id"] for x in common.my_reports() if note_id in x["notes"]), None)
        st.error(
            "**Possible safety information.** The assistant has already flagged this note for drug "
            "safety. "
            + (
                "Your report is in."
                if rid
                else "Send your report now: it adds what you know and counts as your report "
                "(within 1 business day)."
            )
            + " This is not a sales to-do.",
            icon=":material/health_and_safety:",
        )
        d = common.safety_decisions().get(note_id)  # one system: drug safety's own decision
        if d:
            took = datetime.fromisoformat(d["decided_at"])
            what = {"taken_in": "took it in", "not_a_report": "decided it is not a report",
                    "asked_rep": "asked you for details"}[d["decision"]]  # fmt: skip
            day = "today" if took.date() == now.date() else common.fmt_day(took)
            st.info(f"**Drug safety {what}** at {took:%-I:%M %p} {day}.",
                    icon=":material/verified_user:")  # fmt: skip
        if rid:
            x = next(x for x in common.my_reports() if x["report_id"] == rid)
            at = datetime.fromisoformat(x["sent_at"])
            st.success(
                f"**Report {rid} sent** at {at:%-I:%M %p}.", icon=":material/mark_email_read:"
            )
        else:
            rec0 = (
                RunRecord.model_validate(r["recommendation_json"])
                if r["recommendation_json"]
                else None
            )
            safety0 = rec0.result.safety if rec0 and rec0.result else None
            ds, _, _ = common.data()
            ev = (
                common.evidence_views(safety0.evidence, ds)
                if safety0 and safety0.evidence
                else []
            ) or [fu.EvidenceView(note_id, note["text"][:300], "note", note["speaker_role"],
                                  datetime.fromisoformat(note["occurred_at"]))]  # fmt: skip
            common.report_button(
                [note_id], note["hcp_id"], ev,
                fu.safety_case(safety0) if safety0 else None, key=f"live-{note_id}",
            )  # fmt: skip
    if not confirm_block(note, r):
        return
    rec = RunRecord.model_validate(r["recommendation_json"]) if r["recommendation_json"] else None
    if rec is None or rec.result is None:
        st.warning(
            "**The assistant couldn't finish this note**, so no next steps are shown. That doesn't "
            "mean there's nothing to do or no safety concern: read your note again, or try later."
        )
        common.safety_unavailable("this note")
        if r.get("errors"):
            st.caption("If this keeps happening, tell your sales operations team.")
        return
    screen = r["screen_json"] or {}
    if screen.get("result") in ("potential_safety_information", "unclear_review_needed") and (
        rec.result.safety.result.value == "none_detected"
    ):
        st.warning(
            "**The independent second safety check flagged this note.** A person in drug safety "
            "will decide.",
            icon=":material/health_and_safety:",
        )
    render_result(rec.result, ds, f"live-{note_id}", note_id)
    st.caption(f"Ready in {r['latency_s']:.0f} seconds.")


# The recorder's mic button (mentor, Dec 4: a record button). Dec 11 (Candis: "the blaring red
# button is a bit too much"): a calm round button in the app's green; it turns red and pulses only
# while recording, so the one moment that matters stands out. Streamlit names the box
# `.st-key-voice` (from its key); the button's label changes to "Stop recording" while recording.
_VOICE_CSS = """
<style>
.st-key-voice [data-testid="stAudioInput"] > div { min-height: 4rem; align-items: center; }
.st-key-voice [data-testid="stAudioInputActionButton"] {
  width: 3rem; height: 3rem; min-width: 3rem; border-radius: 50%;
  background: #E7F1EE; color: #1F6B5A; border: 1px solid #C9E0D8;
  transition: transform 0.1s ease, background 0.15s ease;
}
.st-key-voice [data-testid="stAudioInputActionButton"]:hover { background: #D6E9E2; color: #17533F; }
.st-key-voice [data-testid="stAudioInputActionButton"]:active { transform: scale(0.95); }
.st-key-voice [data-testid="stAudioInputActionButton"] svg { width: 1.4rem; height: 1.4rem; }
.st-key-voice [data-testid="stAudioInputActionButton"][aria-label*="Stop"] {
  background: #C62828; color: #FFFFFF; border-color: #C62828;
  animation: pf-rec 1.4s ease-in-out infinite;
}
@keyframes pf-rec {
  0%, 100% { box-shadow: 0 0 0 0 rgba(198, 40, 40, 0.35); }
  50% { box-shadow: 0 0 0 10px rgba(198, 40, 40, 0); }
}
</style>
"""


def voice_recorder(hcp: dict) -> None:
    """Record button (mentor, Dec 4). Speech becomes text in the note box below, on this
    computer; the rep checks it before saving. The recording itself is never stored."""
    with st.container(key="voice", border=True):
        st.markdown("**Record your note**")
        if not voice.available():
            st.caption("Voice notes aren't set up on this computer yet. Type your note below.")
            return
        st.caption(
            "Tap the microphone and talk through the visit. Tap again to stop. Your words appear "
            "in the note box below for you to check. The recording stays on this device and is "
            "not saved."
        )
        st.markdown(_VOICE_CSS, unsafe_allow_html=True)
        n = st.session_state.setdefault("rec_n", 0)
        audio = st.audio_input("Record", key=f"rec-{n}", label_visibility="collapsed")
        if audio is None:
            return
        try:
            with st.spinner("Turning your words into text…"):
                said = voice.transcribe(
                    audio.getvalue(), names=[hcp.get("hcp_name", ""), hcp.get("site_name", "")]
                )
        except Exception:  # the rep can always type instead
            st.error("Couldn't turn that recording into text. Try again, or type your note below.")
            return
        st.session_state["rec_n"] = n + 1  # a fresh recorder for the next take
        if not said:
            st.session_state["rec_msg"] = ("warn", "No words heard. Try again closer to the mic.")
        else:
            before = st.session_state.get("note_text", "").strip()
            st.session_state["note_text"] = f"{before} {said}".strip()
            st.session_state["rec_msg"] = (
                "ok",
                "Added to your note. Check it, then add the record.",
            )
        st.rerun()


if mode == NEW:
    hcp_id = common.pick_hcp()
    if hcp_id is None:
        st.stop()
    ds, plan, _ = common.data()
    fu.assert_on_plan(user["rep_id"], hcp_id, plan)  # defense in depth
    voice_recorder(ds.hcps[hcp_id])
    kind, msg = st.session_state.pop("rec_msg", (None, None))
    if kind == "ok":
        st.success(msg, icon=":material/mic:")
    elif kind == "warn":
        st.warning(msg, icon=":material/mic_off:")
    with st.form("new-note", clear_on_submit=True, border=True):
        c1, c2 = st.columns(2)
        speaker = c1.selectbox(
            "Who did you speak with?", list(SPEAKERS), format_func=SPEAKERS.get,
            help="The person whose words the note mainly records. Their words are never "
            "attributed to someone else.",
        )  # fmt: skip
        channel = c2.selectbox("How?", list(CHANNELS), format_func=CHANNELS.get)
        text = st.text_area(
            "Your note",
            key="note_text",
            height=160,
            placeholder="Record above or type: what was discussed, any requests, what you "
            "promised. No patient names.",
        )
        go = st.form_submit_button(
            "Add record", type="primary", icon=":material/add_circle:", width="stretch"
        )
    if go:
        if len(text.strip()) < 10:
            st.warning("Write a little more first.")
        else:
            at = datetime.combine(now.date(), datetime.now().time().replace(microsecond=0))
            note_id = crm.add_note(
                rep_id=user["rep_id"], hcp_id=hcp_id, speaker_role=speaker, channel=channel,
                text=text, occurred_at=at,
            )  # fmt: skip
            with st.spinner("Checking safety, reading the note, checking every quote…"):
                live.process_note(note_id)
            st.session_state["live_note"] = note_id
    picked = st.session_state.get("live_note")
    mine = crm.live_notes(user["rep_id"])
    if mine:
        ids = [n["note_id"] for n in mine]
        if picked not in ids:
            picked = ids[0]
        names = {h: r["hcp_name"] for h, r in ds.hcps.items()}
        picked = st.selectbox(
            "Your notes",
            ids,
            index=ids.index(picked),
            format_func=lambda i: next(
                f"{n['note_id']} · {names.get(n['hcp_id'], n['hcp_id'])} · "
                f"{common.fmt_day(datetime.fromisoformat(n['occurred_at']))}"
                for n in mine
                if n["note_id"] == i
            ),
        )
        show_live(picked)
    st.stop()

# ----------------------------------------------------------------- saved calls (pilot history)
ds, plan, runs = common.data()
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
        return "Earlier call"
    who = trig.speaker_role.value.replace("_", " ")
    site = ", site-level" if trig.hcp_id is None else ""
    return f"{common.fmt_day(trig.occurred_at)} · talked with the {who}{site}"


by_id = {c.run.run_id: c for c in results}
run_id = st.selectbox(
    "Call",
    list(by_id),
    format_func=lambda r: _label(by_id[r]),
    help="Your earlier notes for this doctor and what the assistant suggested.",
)
c = by_id[run_id]
trig = ds.records_by_id.get(c.run.trigger_note_id or "")

st.text_area(
    "Your debrief",
    value=trig.text if trig is not None else "",
    height=150,
    disabled=True,
)
done = st.session_state.setdefault("logged_calls", set())
if st.button("Show next steps", type="primary", icon=":material/bolt:", width="stretch"):
    done.add(run_id)
if run_id not in done:
    st.stop()

if not c.ok:
    st.warning(
        "**This result didn't pass its checks**, so it isn't shown. That doesn't mean there's "
        "nothing to do or no safety concern: read the note yourself."
    )
    common.safety_unavailable("this note")
    st.stop()

res = c.result
assert isinstance(res, PostInteractionResult)
render_result(res, ds, f"saved-{run_id}", None)
common.feedback(f"call-{run_id}", "result")
