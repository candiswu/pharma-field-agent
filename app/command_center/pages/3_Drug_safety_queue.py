"""Safety queue (S1): drug safety's intake worklist. Default: Mon Jun 29, now (same day as the
Rep Assistant).

Open items first, most urgent first: the reported words (verbatim), the one-business-day target
(A4), the minimum case elements still missing, and drug safety's three intake actions (A41, Candis
Dec 11): Taken in, Asked the rep for details, Not a report. A report the rep sends from the Rep
Assistant shows on its card (number, time, what the rep filled in) and stays open until drug safety
decides (A44). Closed items below: taken in (with the rep's report record and, where the rep never
sent one, why it may have been missed) and not a report.
"""

import re
from datetime import datetime, time

import pandas as pd
import streamlit as st
from cc_common import footer, glossary, page_setup, require, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_SAFETY_STATES,
    demo_day,
    hcp_names,
    load_insights,  # noqa: E402
    note_texts,
    notes_meta,
    safety_demo_as_of,
    safety_summary,
)

from pfna.insights import latest_run

page_setup(
    "Safety queue",
    "For drug safety: which field reports need action first, and what each is still missing.",
    section="Drug safety",
)
role = require("drug_safety")

from pfna import crm  # noqa: E402

_today = demo_day()
top = st.columns([1, 3])
day = top[0].date_input(
    "As of",
    value=_today,
    min_value=datetime(2026, 1, 1).date(),
    max_value=_today,  # Candis, Dec 11: never the future (a later date made today's note look late)
    help="Today is the demo day (Mon Jun 29). An earlier date shows the queue as it stood at the end "
    "of that day. The assistant has read every note since the pilot began in January.",
)
# Today: the demo's "now" (real time of day), so a note logged a moment ago shows at once.
as_of = safety_demo_as_of() if day == _today else datetime.combine(day, time(23, 59))
can_act = day == _today  # decisions are made today, never back-dated

summary = safety_summary(as_of)  # the same numbers the Overview and Field leadership show
items = summary["items"]
names = hcp_names()
by_state: dict[str, list[dict]] = {}
for i in items:
    by_state.setdefault(i["state"], []).append(i)

with top[1]:
    m = st.columns(4)
    m[0].metric("Open", summary["open"], help="Waiting for a drug safety decision.")
    m[1].metric("Due soon", summary["in_window"], help="Inside the one-business-day window.")
    m[2].metric(
        "On time to drug safety",
        f"{summary['reached_on_time']} of {summary['reach_judged']}"
        if summary["reach_judged"]
        else "–",
        help="Within one business day of the rep hearing it, by the rep's report or by drug safety "
        "taking it in from the assistant's flag.",
    )
    m[3].metric(
        "Rep forwarded on time",
        f"{summary['on_time']} of {summary['judged']}" if summary["judged"] else "–",
        help="The rep sent their own report within one business day, out of reports whose deadline "
        "has passed or that the rep sent. Leadership sees this count, never the cases.",
    )


meta = notes_meta()
texts = note_texts()
SPEAKER = {"physician": "The doctor", "unknown": "Speaker not identified"}


def quotes(evidence: list, fallback_role: str | None = None) -> list[dict]:
    """Evidence pairs (record id, words) as quote cards with who, when and the full note."""
    out = []
    for rid, ex in evidence or []:
        t = texts.get(rid, {})
        role = t.get("speaker_role") or fallback_role or "unknown"
        when = t.get("occurred_at", "")
        out.append({
            "text": ex,
            "who": SPEAKER.get(role, f"The {role.replace('_', ' ')}"),
            "when": f"{datetime.fromisoformat(when):%b %d, %Y}" if when else "",
            "full": t.get("text"),
            "ref": f"record {rid}",
        })  # fmt: skip
    return out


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
    if s == "asked_rep":
        t = datetime.fromisoformat(i["triage"]["decided_at"])
        # Candis, Dec 11: once the rep answers (a report sent after the request), say so; drug safety decides next.
        back = [datetime.fromisoformat(r["sent_at"]) for r in i.get("reports") or []]
        back = [b for b in back if b > t]
        if back:
            return ui.chip(f"Rep sent more details · {max(back):%-I:%M %p}", "amber")
        return ui.chip(f"Waiting on the rep · asked {t:%b} {t.day}", "amber")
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


def speaker(i: dict) -> str:
    r = i.get("speaker_role") or "unknown"
    return "unknown speaker" if r == "unknown" else r.replace("_", " ")


# Minimum case elements in intake words. "Identifiable patient" follows ICH E2D: any patient detail
# (age, sex, initials) or the HCP knowing the specific patient; a name is never required.
ELEMENT = {
    "identifiable_patient": "patient detail (age, sex, initials, or HCP knows the patient)",
    "identifiable_reporter": "who reported it",
    "suspect_product": "our product named",
    "adverse_event": "what happened",
}


def day(d: datetime) -> str:
    return f"{d:%b} {d.day}, {d:%Y}"


def stamp(d) -> str:
    """'Jun 22, 2026 · 2:00 PM' for tables (raw timestamps read as machine output)."""
    if d is None or d == "" or (isinstance(d, float) and d != d):
        return "–"
    d = datetime.fromisoformat(d) if isinstance(d, str) else d
    return f"{d:%b} {d.day}, {d:%Y} · {d:%-I:%M %p}"


def clock_line(i: dict) -> str:
    """Day 0 (company awareness), the Day 15 regulatory date, and the company's own target (A4)."""
    parts = []
    if i.get("day0"):
        parts.append(f"Company aware (Day 0): {day(i['day0'])}")
        parts.append(f"Day 15 if serious and unexpected: {day(i['day15'])} (21 CFR 314.80)")
    if i.get("due"):
        parts.append(
            f"company target, 1 business day: {i['due']:%b} {i['due'].day}, {i['due']:%H:%M}"
        )
    return " · ".join(parts)


def intake_chips(i: dict) -> list[str]:
    """Words in the note, never an AI judgement: serious-outcome words and product complaints."""
    out = []
    if i.get("serious_words"):
        out.append(ui.chip("Possible serious outcome: " + ", ".join(i["serious_words"]), "red"))
    if i.get("complaint_words"):
        out.append(
            ui.chip("Product complaint → quality complaint intake (AE cross-check)", "amber")
        )
    return out


RESULT = {
    "potential_safety_information": "Potential safety information",
    "unclear_review_needed": "Unclear, review needed",
}
NOT_A_REPORT = [
    "General question, no patient event",
    "Not about a patient on our product",
    "Duplicate of an earlier report",
    "Other",
]
REP_FORWARD = {"on_time": "sent on time", "late": "sent late", "never": "never sent",
               "pending": "not yet"}  # fmt: skip
REPORT_FIELDS = {"event": "What happened", "product": "Drug", "patient": "Patient",
                 "reporter": "Who told the rep", "other": "Anything else"}  # fmt: skip


def rep_reports(i: dict) -> None:
    """The rep's own report(s) on this note, as sent from the Rep Assistant (A44)."""
    for rp in i.get("reports") or []:
        at = datetime.fromisoformat(rp["sent_at"])
        ui.row(ui.chip(f"Report {rp['report_id']} from the rep", "green"),
               ui.meta(f"sent {at:%b} {at.day}, {at:%-I:%M %p}"))  # fmt: skip
        st.markdown(
            "  \n".join(
                f"**{label}:** {ui.e(rp[k]) if rp.get(k) else '_left blank_'}"
                for k, label in REPORT_FIELDS.items()
                if rp.get(k) or k != "other"
            )
        )


def decide(i: dict, decision: str, reason: str = "") -> None:
    """Record drug safety's decision at the demo's "now" (never before the rep heard it)."""
    at = datetime.combine(as_of.date(), datetime.now().time().replace(microsecond=0))
    at = max([at, *(t for t in (i.get("learned_at"),) if t)])
    who_ = st.session_state.get("cc_user") or "drug safety"
    crm.record_triage(item_key=i["key"], decision=decision, at=at, by=who_, reason=reason)
    st.rerun()


st.subheader("To do")
todo = [i for i in items if i["state"] in OPEN_SAFETY_STATES]  # already most urgent first
if not todo:
    st.success("Nothing waiting. Every report on file has reached drug safety.")
elif summary["in_window"] or summary["past_target"]:
    st.caption(
        f"Start here: {summary['in_window']} report(s) inside the one-business-day window"
        + (f", {summary['past_target']} past target" if summary["past_target"] else "")
        + "."
    )
for n, i in enumerate(todo):
    with ui.card(f"sq-{n}"):
        if i["state"] == "incomplete" and not i.get("learned_at"):
            ui.row(state_chip(i), ui.name(f"Case {i['key']}"))
            st.caption("The AI check could not finish on this note. That never means 'no concern'.")
            st.caption(ui.clean("; ".join(i.get("errors") or [])) or "No error details saved.")
        else:
            name, site = who(i)
            ui.row(state_chip(i), *intake_chips(i), ui.name(name), ui.meta(site))
            st.caption(
                f"{RESULT.get(i.get('result'), i.get('result') or '')} · record {i['key']} · "
                f"reported by the {speaker(i)}"
            )
            st.caption(clock_line(i))
            rep_reports(i)
            if (
                i.get("kind") == "flag"
                and not i.get("reports")
                and i.get("rep_forward") == "pending"
            ):
                st.caption("Flagged by the assistant. No report from the rep yet.")
            if i.get("rep_forward") == "never":
                st.caption(
                    "Flagged by the assistant. The rep never sent a report."
                    + (
                        " Why it may have been missed: " + "; ".join(i["miss_reasons"]) + "."
                        if i.get("miss_reasons")
                        else ""
                    )
                )
            if i.get("elements_missing"):
                ui.row(
                    ui.meta("Missing:"),
                    *[
                        ui.chip(ELEMENT.get(x, x.replace("_", " ")), "gray")
                        for x in i["elements_missing"]
                    ],  # fmt: skip
                )
            # Dec 11 research: the words drug safety acts on sit on the card (NN/g: don't hide
            # crucial content); the full note is one tap away with the words highlighted.
            ui.evidence(quotes(i.get("evidence"), i.get("speaker_role")), key=f"sq-{i['key']}",
                        show=2)  # fmt: skip
            facts = []
            if i.get("product_or_event"):
                facts.append(f"**As documented:** {ui.e(i['product_or_event'])}")
            if i.get("why"):
                facts.append(f"**Why flagged:** {ui.e(plain_why(i['why']))}")
            if facts:
                st.markdown("  \n".join(facts))
            if i.get("missing_details"):
                with st.expander(f"All missing details ({len(i['missing_details'])})",
                                 key=f"md-{i['key']}"):  # fmt: skip
                    st.markdown("\n".join(f"- {ui.e(ui.clean(m))}" for m in i["missing_details"]))
        if can_act:
            b = st.columns([1, 1.6, 1.2, 1.2])
            if b[0].button("Taken in", key=f"take-{i['key']}", type="primary",
                           icon=":material/move_to_inbox:"):  # fmt: skip
                decide(i, "taken_in")
            if i["state"] != "asked_rep" and b[1].button(
                "Asked the rep for details", key=f"ask-{i['key']}", icon=":material/help:"
            ):
                decide(i, "asked_rep")
            with b[2].popover("Not a report", icon=":material/block:"):
                why = st.selectbox("Why not a report?", NOT_A_REPORT, key=f"why-{i['key']}")
                if st.button("Confirm", key=f"nar-{i['key']}"):
                    decide(i, "not_a_report", why)

taken = by_state.get("taken_in", [])
if taken:
    caught = [i for i in taken if i.get("rep_forward") == "never"]
    n_flag = sum(1 for i in taken if i.get("kind") == "flag")
    st.markdown(
        f"**Taken in by drug safety ({len(taken)})**: {n_flag} possible adverse events and "
        f"{len(taken) - n_flag} unclear notes sent for review",
        help="Reps report anything that might be safety information; drug safety decides whether it is a case. "
        "Unclear notes are ones the checks could not call either way, so a person read them.",
    )
    if caught:
        st.markdown(
            f"{len(caught)} of the {n_flag} possible adverse events reached drug safety only through the "
            "assistant's flag: the rep never sent a report. The last column says why it may have been missed."
        )
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "Doctor or practice": who(i)[0],
                    "Record": i["key"],
                    "Type": "Possible AE" if i.get("kind") == "flag" else "Unclear, reviewed",
                    "Company aware (Day 0)": stamp(i["learned_at"]),
                    "Reached drug safety": stamp(i["reached_at"]),
                    "Within one business day": "yes"
                    if i.get("reached_at") and i.get("due") and i["reached_at"] <= i["due"]
                    else "no",
                    "Rep's report": REP_FORWARD.get(i.get("rep_forward"), "–")
                    if i.get("kind") == "flag"
                    else "n/a (unclear note)",
                    "Report no.": ", ".join(
                        dict.fromkeys(r["report_id"] for r in i.get("reports") or [])
                    ),
                    "Why the rep may have missed it": "; ".join(i.get("miss_reasons") or []),
                }
                for i in sorted(taken, key=lambda i: i["learned_at"], reverse=True)
            ]
        ),
        hide_index=True,
        width="stretch",
    )

not_report = by_state.get("not_a_report", [])
if not_report:
    with st.expander(f"Not a report ({len(not_report)})"):
        st.dataframe(
            pd.DataFrame(
                [
                    {
                        "Doctor or practice": who(i)[0],
                        "Record": i["key"],
                        "Decided": stamp(i["triage"]["decided_at"]),
                        "Why": i["triage"].get("reason") or "",
                    }
                    for i in not_report
                ]
            ),
            hide_index=True,
            width="stretch",
        )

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
                        "Flagged": stamp(i["learned_at"]),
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

# Second look: a safety topic the insights tagger saw in a note that no safety check flagged and
# no queue item covers. Rare by design (none in the pilot through the demo day); when it happens,
# drug safety decides it like any other item instead of reading a warning.
run_dir = latest_run(INSIGHTS_RUNS)
if run_dir:
    run = load_insights(run_dir)
    covered = {i["key"] for i in items} | {rid for i in items for rid, _ in i.get("evidence", [])}
    log = crm.triage_log(as_of)
    extra: dict[str, list] = {}
    for t in run["themes"]:
        if (t["theme_type"] == "safety_theme" and (t.get("available_at") or "") <= as_of.isoformat()
                and t["note_id"] not in covered and t["note_id"] not in log):  # fmt: skip
            extra.setdefault(t["note_id"], []).append((t["note_id"], t["evidence"]))
    if extra:
        st.subheader("Second look")
        st.caption(
            "The topic tagger read a possible safety mention in these notes, but neither safety "
            "check flagged them. Read the words and decide."
        )
    for nid, ev in sorted(extra.items()):
        item = {"key": nid, "learned_at": None}
        with ui.card(f"sl-{nid}"):
            ui.row(ui.chip("Second look", "amber"), ui.meta(f"record {nid}"))
            ui.evidence(quotes(ev), key=f"sl-{nid}")
            if can_act:
                b = st.columns([1, 1.2, 2])
                if b[0].button("Taken in", key=f"sl-take-{nid}", type="primary",
                               icon=":material/move_to_inbox:"):  # fmt: skip
                    decide(item, "taken_in")
                with b[1].popover("Not a report", icon=":material/block:", key=f"sl-pop-{nid}"):
                    why = st.selectbox("Why not a report?", NOT_A_REPORT, key=f"sl-why-{nid}")
                    if st.button("Confirm", key=f"sl-nar-{nid}"):
                        decide(item, "not_a_report", why)

with st.expander("How this works", icon=":material/info:"):
    st.markdown(
        ui.plain(
            "Target: the report reaches drug safety within one business day of the rep hearing it (a company "
            "convention, A4); a weekend deadline moves to Monday. Day 0 is the day the rep heard it (company "
            "awareness); Day 15 is the regulatory date for a serious and unexpected case (21 CFR 314.80). "
            "Seriousness is drug safety's judgement: the 'possible serious outcome' chip only shows words such "
            "as 'hospitalized' in the note, and those cards are listed first. Product complaints also go to "
            "the separate quality complaint intake (A34). 'Missing' lists the minimum case details (patient, "
            "reporter, product, event; a patient is identifiable from any detail, no name needed) the note "
            "does not document; intake collects them. Quotes are word for word from the note. "
            "Earlier intake decisions in the pilot follow one stated rule. No commercial "
            "actions or prescription data appear here."
        )
    )
glossary(["Pharmacovigilance (PV)", "Medical affairs / MSL", "Human in the loop"])
footer()
