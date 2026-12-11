"""Field data review (Proposed SPEC v1.15): a person checks the AI's tags before a note counts.

Who: an insights analyst or data steward in commercial operations. Decision: is the AI's reading of
this note (who said it, theme, topic, access status) right, so it may enter Brand insights and Field
leadership? Metric it protects: the accuracy of every number the Field Insights Hub shows.

The reviewer sees the note and the territory, never the rep (project privacy choice, Candis
2026-12-04), and never the rep's private suggestions or ratings. Safety is not reviewed here: any
flag already went to drug safety when the note was saved.
"""

import streamlit as st
from cc_common import current_role, footer, how_it_works, page_setup, require, ui
from cc_data import territory_of

from pfna import crm
from pfna.insights import TOPICS, NoteExtraction, ThemeType
from pfna.schemas import SpeakerRole

page_setup(
    "Field data review",
    "Check the AI's reading of each new note before it reaches any report.",
    section="Data quality",
)
require("data_review")

summary = crm.review_summary()
dec = summary["decisions"]
m = st.columns(6)
m[0].metric("Need a person", summary["pending"])
m[1].metric("Auto-accepted", dec.get("auto_accept", 0),
            help="The rep confirmed it and every certainty rule passed (A36).")  # fmt: skip
m[2].metric("Approved", dec.get("approve", 0))
m[3].metric("Corrected", dec.get("correct", 0))
m[4].metric("Rejected", dec.get("reject", 0))
m[5].metric("Rep yet to confirm", summary.get("awaiting_rep", 0))
ui.row(
    ui.chip("A person checks only uncertain or safety notes + 1 in 10 at random", "gray"),
    ui.meta("Rep names hidden · safety handled by drug safety"),
)
st.write("")

SPEAKERS = [s.value for s in SpeakerRole]
THEMES = [t.value for t in ThemeType if t != ThemeType.safety_theme]  # safety: not here
ACCESS = ["(none)", "resolved_per_office", "still_open_per_office"]


def nice(x: str) -> str:
    return x.replace("_", " ")


queue = crm.review_queue(territories=territory_of())
if not queue:
    st.success("Nothing waiting. New notes appear here as soon as a rep saves one.")

for item in queue:
    nid = item["note_id"]
    with ui.card(f"rv-{nid}"):
        ui.row(
            ui.name(item["hcp_name"] or "Site-level note"),
            ui.meta(
                f"{item['site_name'] or ''} · {item['territory']} · {item['occurred_at'][:10]}"
            ),
            ui.chip(nice(item["channel"]), "gray"),
        )
        st.caption(f"{nid} · recorded speaker: {nice(item['speaker_role'])}")
        if item.get("reasons"):
            st.markdown("**Why a person checks this:** " + "; ".join(item["reasons"]) + ".")
        st.markdown(f"> {ui.e(item['text'])}")
        if item["safety_result"] in ("potential_safety_information", "unclear_review_needed"):
            ui.row(ui.chip("Safety flag: already with drug safety, not reviewed here", "red"))
        elif item["safety_result"] is None:
            ui.row(ui.chip("A safety check failed: already queued for drug safety", "amber"))

        tags = item["tags"]
        if not tags:
            st.warning(
                "The AI could not produce valid tags for this note. Reject it (nothing goes "
                "downstream; missing stays unknown) or ask AI operations to re-run it."
            )
            if st.button("Reject: not usable", key=f"rej-{nid}"):
                crm.review(note_id=nid, reviewer=current_role(), decision="reject")
                st.rerun()
            continue

        st.markdown("**AI proposed**")
        themes = tags.get("themes", [])
        if not themes:
            st.caption("No theme found (e.g. a routine call). Approve if that is right.")
        edited = []
        for i, t in enumerate(themes):
            if t["theme_type"] == ThemeType.safety_theme.value:
                # Safety is drug safety's call: shown, passed through unchanged, never edited here.
                ui.row(
                    ui.chip("safety theme", "red"),
                    ui.meta(f"{nice(t['topic'])} · kept as is; drug safety owns it"),
                )
                edited.append(t)
                continue
            c = st.columns([1.1, 1.3, 1, 0.6], vertical_alignment="bottom")
            tt = c[0].selectbox("Theme", THEMES, index=THEMES.index(t["theme_type"]),
                                format_func=nice, key=f"{nid}-tt-{i}")  # fmt: skip
            topics = list(TOPICS[ThemeType(tt)])
            topic = c[1].selectbox(
                "Topic", topics, index=topics.index(t["topic"]) if t["topic"] in topics else 0,
                format_func=nice, key=f"{nid}-tp-{i}-{tt}",
            )  # fmt: skip
            sp = c[2].selectbox("Said by", SPEAKERS, index=SPEAKERS.index(t["speaker_role"]),
                                format_func=nice, key=f"{nid}-sp-{i}")  # fmt: skip
            keep = c[3].checkbox("Keep", value=True, key=f"{nid}-keep-{i}")
            st.caption(f"Evidence: “{t['evidence']}”")
            if keep:
                edited.append({**t, "theme_type": tt, "topic": topic, "speaker_role": sp})
        upd = tags.get("access_status_update")
        cur = upd["status"] if upd else "(none)"
        acc = st.selectbox(
            "Access status reported by the office", ACCESS, index=ACCESS.index(cur),
            format_func=nice, key=f"{nid}-acc",
        )  # fmt: skip
        after = {
            "note_id": nid,
            "themes": edited,
            "access_status_update": ({**upd, "status": acc} if upd and acc != "(none)" else None),
        }
        if acc != "(none)" and not upd:
            st.caption(
                "To add an access status, the AI must quote the office; reject or keep none."
            )
        changed = after != {"note_id": nid, "themes": themes, "access_status_update": upd}

        b = st.columns(3)
        if b[0].button("Approve as proposed", key=f"ok-{nid}", type="primary",
                       disabled=changed, icon=":material/check:"):  # fmt: skip
            crm.review(note_id=nid, reviewer=current_role(), decision="approve")
            st.rerun()
        if b[1].button("Save corrections", key=f"fix-{nid}", disabled=not changed,
                       icon=":material/edit:"):  # fmt: skip
            try:
                NoteExtraction.model_validate(after)  # the taxonomy still applies
            except Exception as e:  # noqa: BLE001
                st.error(f"Not a valid correction: {e}")
            else:
                crm.review(note_id=nid, reviewer=current_role(), decision="correct", after=after)
                st.rerun()
        if b[2].button("Reject: not usable", key=f"rej-{nid}", icon=":material/block:"):
            crm.review(note_id=nid, reviewer=current_role(), decision="reject")
            st.rerun()

how_it_works(
    [
        "**Who does this in a company:** an insights analyst or data steward in commercial "
        "operations. Nobody can read every note (mentor, Dec 4), so a person sees only a subset "
        "(A36): after the rep confirms the call record, it comes here if the AI run or its tags "
        "failed, any safety check flagged it, the two safety checks disagree, it changes an access "
        "status, the speaker is unclear or differs from the rep's record, the rep said something "
        "is wrong, or it falls in the 1-in-10 random audit. Everything else is accepted "
        "automatically and counted as auto-accepted.",
        "The random audit measures how often the auto-accepted records would have been "
        "corrected; if that rate rises, the rules get stricter.",
        "**Approve:** the AI's tags enter the validated layer; Brand insights (subject to A14) and "
        "Field leadership count the note from then on.",
        "**Correct:** your tags enter instead. The AI's original is kept, so AI operations can see "
        "where it is wrong (totals only).",
        "**Reject:** nothing goes downstream. The note stays in the rep's own record. Missing "
        "stays unknown: nothing is guessed.",
        "**Not shown here:** the rep's name (a privacy choice of this project, so notes never "
        "become a way to monitor reps; many US companies do show it), the rep's private next "
        "steps and ratings, and safety (drug safety already has any flag).",
        "Quotes are verbatim from the note; a correction can change labels but not invent quotes.",
    ]
)
footer()
