"""Safety queue (S1): drug-safety intake's worklist, most urgent first.

Each row: what was reported (verbatim evidence), when the 1-business-day forwarding target (A4)
falls, and which minimum case elements are still missing. The comparison of the two independent
checks (main assistant vs second screen) lives on the Quality page; anything either check sends to
review is still listed here.
"""

from datetime import datetime, time

import pandas as pd
import streamlit as st
from cc_common import footer, how_it_works, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    hcp_names,
    latest_case_runs,
    load_insights,  # noqa: E402
    safety_worklist,
    screen_notes,
)

from pfna.insights import latest_run

page_setup(
    "Safety queue",
    "Drug-safety intake: which field reports need action first, and what each is still missing.",
    section="Drug safety",
)
require("drug_safety")

from pfna import crm  # noqa: E402

# Default demo clock: May 5, or the day of the newest note a rep wrote live (so it shows at once).
_live = [datetime.fromisoformat(n["occurred_at"]).date() for n in crm.live_notes()]
_default = max([datetime(2026, 5, 5).date(), *_live])
top = st.columns([1, 3])
day = top[0].date_input(
    "As of (demo clock)",
    value=_default,
    min_value=datetime(2026, 1, 1).date(),
    max_value=datetime(2026, 7, 31).date(),
    help="The fictional data runs Jan–Jun 2026. Only records known by this morning are listed.",
)
as_of = datetime.combine(day, time(23, 59)) if day in _live else datetime.combine(day, time(9, 0))

items = safety_worklist(latest_case_runs(), screen_notes(), as_of)
names = hcp_names()
by_state: dict[str, list[dict]] = {}
for i in items:
    by_state.setdefault(i["state"], []).append(i)
forwarded = by_state.get("forwarded_on_time", []) + by_state.get("forwarded_late", [])

with top[1]:
    m = st.columns(4)
    m[0].metric("Past target", len(by_state.get("overdue", [])))
    m[1].metric("Due by tonight", len(by_state.get("due", [])))
    m[2].metric(
        "Needs a decision", len(by_state.get("review", [])) + len(by_state.get("incomplete", []))
    )
    m[3].metric(
        "Forwarded on time",
        f"{len(by_state.get('forwarded_on_time', []))} / {len(forwarded)}" if forwarded else "—",
    )


def who(i: dict) -> tuple[str, str]:
    h = names.get(i.get("hcp_id") or "")
    if h:
        return h["hcp_name"], h["site_name"]
    return f"HCP {i.get('hcp_id') or '?'}", "eval case (not in the pilot data)"


def state_chip(i: dict) -> str:
    s = i["state"]
    if s == "overdue":
        days = max(1, (as_of - i["due"]).days)
        return ui.chip(f"Past target by {days} day{'s' if days != 1 else ''}", "red")
    if s == "due":
        hours = max(0, int((i["due"] - as_of).total_seconds() // 3600))
        return ui.chip(f"Due in {hours} h", "amber")
    if s == "review":
        if i.get("main_flagged"):
            return ui.chip("Flagged · needs triage", "amber")
        return ui.chip("Second check only · a person decides", "amber")
    if s == "incomplete":
        return ui.chip("Run incomplete · review manually", "amber")
    return ui.chip(s.replace("_", " "), "gray")


RESULT = {
    "potential_safety_information": "Potential safety information",
    "unclear_review_needed": "Unclear, review needed",
}

st.subheader("To do")
todo = [i for i in items if i["state"] in ("overdue", "due", "review", "incomplete")]
if not todo:
    st.success("Nothing waiting as of this morning.")
for n, i in enumerate(todo):
    with ui.card(f"sq-{n}"):
        if i["state"] == "incomplete":
            ui.row(state_chip(i), ui.name(f"Case {i['key']}"))
            st.caption("This run failed validation. A failed check never means 'no concern'.")
            st.markdown("; ".join(i.get("errors") or []) or "No error text saved.")
            continue
        name, site = who(i)
        ui.row(state_chip(i), ui.name(name), ui.meta(site))
        learned = i["learned_at"]
        speaker = (i.get("speaker_role") or "unknown speaker").replace("_", " ")
        st.caption(
            f"{RESULT.get(i['result'], i['result'])} · record {i['key']} · "
            f"reported by the {speaker} · {learned:%b %d, %Y}"
            + (f" · target {i['due']:%b %d}" if i.get("due") else "")
        )
        if i["elements_missing"]:
            ui.row(
                ui.meta("Missing:"),
                *[ui.chip(x.replace("_", " "), "gray") for x in i["elements_missing"]],
            )
        with st.expander("Evidence and case details"):
            for rid, ex in i["evidence"]:
                st.markdown(f"> “{ui.e(ex)}”")
                st.caption(rid)
            if i.get("product_or_event"):
                st.markdown(f"**Product / event as documented:** {ui.e(i['product_or_event'])}")
            if i.get("missing_details"):
                st.markdown("**Other missing details:** " + "; ".join(i["missing_details"]))
            if i.get("why"):
                st.markdown(f"**Why the second check flagged it:** {ui.e(i['why'])}")
            if i.get("pathway"):
                st.caption(f"Pathway: {i['pathway']}")

done_rows = [
    {
        "Doctor": who(i)[0],
        "Record": i["key"],
        "Reported": i["learned_at"],
        "Forwarded": i["forwarded_at"],
        "On time": "yes" if i["state"] == "forwarded_on_time" else "late",
    }
    for i in forwarded
]
if done_rows:
    with st.expander(f"Already forwarded ({len(done_rows)})"):
        st.dataframe(pd.DataFrame(done_rows), hide_index=True, width="stretch")
no_log = by_state.get("no_log", [])
if no_log:
    with st.expander(f"Forwarding unknown: no follow-up log in this data ({len(no_log)})"):
        st.caption(
            "These flags come from eval-only histories that have no follow-up log, so whether "
            "they were forwarded is unknown. They are not counted as missed."
        )
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Record": i["key"],
                        "Result": RESULT.get(i["result"], i["result"]),
                        "Flagged": i["learned_at"],
                        "Missing elements": ", ".join(
                            x.replace("_", " ") for x in i["elements_missing"]
                        ),
                    }
                    for i in no_log
                ]
            ),
            hide_index=True,
            width="stretch",
        )

# Second look: safety themes the insights run saw in notes that no queue item covers.
run_dir = latest_run(INSIGHTS_RUNS)
if run_dir:
    run = load_insights(run_dir)
    covered = {i["key"] for i in items} | {rid for i in items for rid, _ in i.get("evidence", [])}
    extra = sorted(
        {t["note_id"] for t in run["themes"] if t["theme_type"] == "safety_theme"} - covered
    )
    if extra:
        st.warning(
            "The insights run labeled a safety theme in these notes, but no check flagged them "
            f"(or none was run on them): {', '.join(extra)}. Review them.",
            icon=":material/visibility:",
        )

how_it_works(
    [
        "**Target: 24 hours.** The rep forwards potential safety information within 24 hours "
        "(one business day) of learning it; a deadline on a weekend moves to Monday (A4, "
        "confirmed by the mentor Dec 4; a company convention, the regulatory clock is separate). 'Past target' "
        "means no forward is on record by the demo date.",
        "**What is listed:** every record the main assistant flagged, every note that only the "
        "second, independent check (keyword rules + a small model) sent to review, and every run "
        "that failed validation. A failed or missing check never means 'no concern'.",
        "**Missing elements** are the four minimum case elements (identifiable patient, reporter, "
        "suspect product, adverse event) not documented in the note; intake collects them.",
        "Evidence is verbatim from the record. This page shows no commercial actions and no "
        "prescription data.",
        "How the two checks compare (agreement, which layer fired, held-out recall) is on the "
        "Quality page for AI operations.",
        "Flags on eval-only histories have no follow-up log, so their forwarding is unknown.",
        "**Live notes** (written in the Rep Assistant) appear here as soon as they are saved, "
        "before any data review. On a day with live notes the queue opens at the end of that day "
        "so they are visible; other days show the queue at 9:00.",
        "Second look: the brand insights run also labels safety themes; any note it labels that "
        "no check covers is shown as a warning above.",
    ]
)
footer()
