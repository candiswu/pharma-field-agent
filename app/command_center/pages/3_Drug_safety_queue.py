"""Safety queue (S1): drug-safety intake's worklist, most urgent first. Default day: Mon Apr 13.

Each row: what was reported (verbatim evidence), when the 1-business-day forwarding target (A4)
falls, and which minimum case elements are still missing. The comparison of the two independent
checks (main assistant vs second screen) lives on the Quality page; anything either check sends to
review is still listed here.
"""

import re
from datetime import datetime, time, timedelta

import pandas as pd
import streamlit as st
from cc_common import footer, glossary, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    hcp_names,
    latest_case_runs,
    load_insights,  # noqa: E402
    notes_meta,
    safety_demo_as_of,
    safety_worklist,
    screen_notes,
)

from pfna.insights import latest_run

page_setup(
    "Safety queue",
    "Drug-safety intake: which field reports need action first, and what each is still missing.",
    section="Drug safety",
)
role = require("drug_safety")

from pfna import crm  # noqa: E402

# Default demo clock: Monday Apr 13 (two reports from Apr 8 are a few days past target), or the day
# of the newest note a rep wrote live, so a note logged in the demo shows here at once.
_live = [datetime.fromisoformat(n["occurred_at"]).date() for n in crm.live_notes()]
_default = safety_demo_as_of().date()
top = st.columns([1, 3])
day = top[0].date_input(
    "As of",
    value=_default,
    min_value=datetime(2026, 1, 1).date(),
    max_value=datetime(2026, 7, 31).date(),
    help="The fictional pilot runs Jan–Jun 2026. Only reports known by this morning are listed.",
)
if role != "drug_safety" and role != "admin":
    st.caption("View only. Drug safety works these cases; this page shows their status.")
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


meta = notes_meta()


def who(i: dict) -> tuple[str, str]:
    hcp = i.get("hcp_id") or meta.get(i["key"], {}).get("hcp_id") or ""
    h = names.get(hcp)
    if h:
        return h["hcp_name"], h["site_name"]
    site = meta.get(i["key"], {}).get("site_id", "")
    practice = next((v["site_name"] for v in names.values() if v.get("site_id") == site), "")
    if practice:
        return practice, "note about the practice, no single doctor"
    return "Doctor not on file", f"record {i['key']}"


def state_chip(i: dict) -> str:
    s = i["state"]
    if s == "overdue":
        days = max(1, (as_of.date() - i["due"].date()).days)  # calendar days: due Thu, Mon = 4
        return ui.chip(f"Past target by {days} day{'s' if days != 1 else ''}", "red")
    if s == "due":
        hours = max(0, int((i["due"] - as_of).total_seconds() // 3600))
        return ui.chip(f"Due in {hours} h", "amber")
    if s == "review":
        if i.get("main_flagged"):
            return ui.chip("Flagged · needs triage", "amber")
        return ui.chip("Second check only · a person decides", "amber")
    if s == "incomplete":
        return ui.chip("Check could not finish · review by hand", "amber")
    return ui.chip(s.replace("_", " "), "gray")


def plain_why(text: str) -> str:
    """The checks' reason in plain words: the quoted words, never internal rule names."""
    quotes = re.findall(r"'([^']+)'", text or "")
    if quotes:
        return "mentions " + ", ".join(f"“{q}”" for q in dict.fromkeys(quotes))
    if not text or "no rule matched" in text:
        return "the AI second check judged it a possible report"
    return ui.clean(text).replace("_", " ")


RESULT = {
    "potential_safety_information": "Potential safety information",
    "unclear_review_needed": "Unclear, review needed",
}

st.subheader("To do")
# Lead with what needs action now: due today, then past target this week (newest first), then
# flags to triage, failed checks, and older reports still without a forward. Notes only the second
# check flagged follow in a compact list. Nothing open is left out.
RECENT = timedelta(days=7)
_due = by_state.get("due", [])
_late = sorted(by_state.get("overdue", []), key=lambda i: i["due"], reverse=True)
_late_now = [i for i in _late if as_of - i["due"] <= RECENT]
_late_old = [i for i in _late if as_of - i["due"] > RECENT]
_triage = [i for i in by_state.get("review", []) if i.get("main_flagged")]
todo = _due + _late_now + _triage + by_state.get("incomplete", []) + _late_old
second_only = [i for i in by_state.get("review", []) if not i.get("main_flagged")]
if not todo and not second_only:
    st.success("Nothing waiting as of this morning.")
elif _late_now:
    st.caption(
        f"Start here: {len(_late_now)} report(s) from the past week are past the one-business-day "
        "target with no forward on record."
    )
for n, i in enumerate(todo):
    if _late_old and i is _late_old[0]:
        st.markdown(f"**Older reports still without a forward on record ({len(_late_old)})**")
        st.caption(
            "Their target passed weeks ago. Forward them, or record the forward if it was sent "
            "outside this system."
        )
    with ui.card(f"sq-{n}"):
        if i["state"] == "incomplete":
            ui.row(state_chip(i), ui.name(f"Case {i['key']}"))
            st.caption("The AI check could not finish on this note. That never means 'no concern'.")
            st.caption(ui.clean("; ".join(i.get("errors") or [])) or "No error details saved.")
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
                st.markdown(
                    "**Other missing details:** " + ui.clean("; ".join(i["missing_details"]))
                )
            if i.get("why"):
                st.markdown(f"**Why it was flagged:** {ui.e(plain_why(i['why']))}")
            if i.get("pathway"):
                st.caption(f"Suggested route: {ui.clean(i['pathway'])}")

if second_only:
    st.markdown(f"**Needs a decision: flagged only by the second check ({len(second_only)})**")
    st.caption(
        "The second, independent safety check flagged these notes and the main check did not. A person "
        "decides whether each is a report. Open a row's details below."
    )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Doctor or practice": who(i)[0],
                    "Reported": i["learned_at"].strftime("%b %d"),
                    "Why it was flagged": plain_why(i.get("why") or ""),
                    "Record": i["key"],
                }
                for i in second_only
            ]
        ),
        hide_index=True,
        width="stretch",
    )
    with st.expander("Evidence for these notes"):
        for i in second_only:
            st.markdown(f"**{who(i)[0]}** · {i['key']}")
            for _rid, ex in i["evidence"]:
                st.markdown(f"> “{ui.e(ex)}”")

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
    with st.expander(f"Forwarding unknown: no follow-up record ({len(no_log)})"):
        st.caption(
            "No follow-up record exists for these flags, so whether they were forwarded is unknown. "
            "They are not counted as missed."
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
            "A possible safety topic was spotted in these notes, but no safety check flagged them: "
            f"{', '.join(extra)}. Please review them.",
            icon=":material/visibility:",
        )

st.caption(
    "Target: forwarded within one business day of the rep learning it; a weekend deadline moves to "
    "Monday. 'Past target' means no forward is on record yet. 'Missing' lists the minimum case details "
    "(patient, reporter, product, event) the note does not document; intake collects them. Quotes are "
    "word for word from the note. No commercial actions or prescription data appear here."
)
glossary(["Pharmacovigilance (PV)", "Medical affairs / MSL", "Human in the loop"])
footer()
