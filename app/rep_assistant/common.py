"""Shared helpers for the Rep Assistant pages: login, demo clock, cached data, rendering.

The app only READS saved results (runs/recommendation) and synthetic data. It makes no model calls,
sends nothing, and never writes messaging to HCPs (BUSINESS_CASE R6).
"""

from __future__ import annotations

import hashlib
import hmac
import re
from datetime import date, datetime, time

import pfna_ui as ui
import streamlit as st

from pfna import compliance, crm
from pfna import followups as fu
from pfna.brand import load_brand
from pfna.context import load_context

FOOTER = ui.FOOTER  # one demo notice for both apps (pfna_ui)
# Demo day (Candis, Dec 11): Monday Jun 29, the same day the Field Insights Hub shows (pilot through
# Jun 30), so a note logged live reaches leadership and drug safety on one clock. Moved from Apr 13.
DEMO_DEFAULT_DAY = date(2026, 6, 29)
DEMO_MIN_DAY, DEMO_MAX_DAY = date(2026, 1, 1), date(2026, 6, 30)
DAY_START = time(8, 0)  # the rep plans the day at 8:00; records logged later that day are not seen

URGENCY_ICON = {
    fu.Urgency.safety: ":material/health_and_safety:",
    fu.Urgency.office_request: ":material/assignment:",
    fu.Urgency.awaiting_other_team: ":material/hourglass_top:",
}
ACTION_LABEL = {
    "clarify_missing_information": "Clarify missing information",
    "plan_follow_up": "Plan a follow-up",
    "provide_requested_resource": "Provide the requested (approved) resource",
    "request_medical_follow_up": "Request medical follow-up",
    "request_access_support": "Request access support",
    "check_existing_assistance": "Check existing assistance",
    "no_additional_action": "No additional action",
}
HANDLER_LABEL = {
    "rep": "you",
    "medical_information": "Medical Information",
    "msl": "MSL (medical)",
    "access_reimbursement": "Access & reimbursement",
    "clinical_educator": "Clinical educator",
}
STATUS_LABEL = {
    "assistance_recommended": "assistance recommended",
    "request_submitted": "request submitted",
    "contact_made": "contact made",
    "request_addressed": "request addressed",
    "ultimate_outcome": "outcome known",
}


# ------------------------------------------------------------------ data (cached, read-only)


# The data now comes from the demo CRM (pfna.crm): the golden data set copied into one database
# that both apps share, plus every note the rep writes. `crm.version()` changes on every write, so
# the cached copies below are rebuilt after a new note, a mark or a review.


def crm_version() -> int:
    crm.ensure()
    return crm.version()


@st.cache_resource(show_spinner=False, max_entries=4)
def _base_v(v: int):
    ds = fu.load_dataset(crm.rep_dir())
    return ds, fu.load_saved_runs(known_records=set(ds.records_by_id)), load_context()


def _base():
    return _base_v(crm_version())


@st.cache_resource(show_spinner=False, max_entries=16)
def _plan_v(day: date, v: int) -> fu.CallPlan:
    ds, _, ctx = _base_v(v)
    return fu.call_plan_as_of(ds, datetime.combine(day, DAY_START), ctx)


def _plan(day: date) -> fu.CallPlan:
    return _plan_v(day, crm_version())


def data():
    """(dataset, call plan in force on the demo day, saved runs). The plan is as-of filtered."""
    ds, runs, _ = _base()
    return ds, _plan(decision_at().date()), runs


def context():
    return _base()[2]


# ------------------------------------------------------------------ login (B4)


def _users() -> dict:
    try:
        return {k: dict(v) for k, v in st.secrets.get("rep_users", {}).items()}
    except (FileNotFoundError, KeyError, AttributeError):
        return {}
    except Exception:  # noqa: BLE001 - a malformed secrets file must not crash the login page
        return {}


def check_login(username: str, password: str) -> dict | None:
    u = _users().get(username.strip().lower())
    if not u or not u.get("password_sha256") or not u.get("rep_id"):
        return None
    digest = hashlib.sha256(password.encode()).hexdigest()
    if not hmac.compare_digest(digest, str(u["password_sha256"]).lower()):
        return None
    return {
        "username": username.strip().lower(),
        "rep_id": u["rep_id"],
        "display_name": u.get("display_name", u["rep_id"]),
    }


def login_form() -> None:
    ui.brand_mark("Rep Assistant")
    ui.header(
        "Sign in",
        "Your follow-ups and visit prep, from your own notes. Only you see your call plan.",
    )
    if not _users():
        st.warning(
            "No demo users are configured. Copy `.streamlit/secrets.toml.example` to "
            "`.streamlit/secrets.toml` (never commit that file) and restart the app."
        )
    with st.form("login", border=True):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary", width="stretch"):
            user = check_login(username, password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("Unknown username or wrong password.")


def current_user() -> dict:
    return st.session_state["user"]


def my_hcps() -> list[str]:
    _, plan, _ = data()
    return sorted(plan.hcps_for(current_user()["rep_id"]))


# ------------------------------------------------------------------ demo clock


def decision_at() -> datetime:
    day = st.session_state.get("demo_day", DEMO_DEFAULT_DAY)
    return datetime.combine(day, DAY_START)


def app_now() -> datetime:
    """The demo day at the real time of day: what drug safety has decided by now."""
    return datetime.combine(decision_at().date(), datetime.now().time().replace(microsecond=0))


def safety_decisions() -> dict[str, dict]:
    """note id -> drug safety's latest intake decision by now (shared CRM; A41)."""
    return crm.triage_log(app_now())


ACCESS = re.compile(
    r"prior auth|authori[sz]ation|coverage|benefit|appeal|out-of-pocket|\bcost\b|co-?pay|"
    r"insurance|payer|reimburs|access",
    re.I,
)


def is_access(i: fu.OpenItem) -> bool:
    """A patient waiting on coverage or cost help (documented words only, never Rx)."""
    return bool(ACCESS.search(" ".join([i.reason, *(e.excerpt for e in i.evidence)])))


def my_reports(days: int | None = None) -> list[dict]:
    """The signed-in rep's safety reports sent by now (one per report number), newest first."""
    now, rep = app_now(), current_user()["rep_id"]
    out: dict[str, dict] = {}
    for r in crm.safety_reports():
        at = datetime.fromisoformat(r["sent_at"])
        if r["rep_id"] == rep and at <= now and (days is None or (now - at).days < days):
            out.setdefault(r["report_id"], {**r, "notes": []})["notes"].append(r["note_id"])
    return sorted(out.values(), key=lambda r: r["sent_at"], reverse=True)


def split_safety(items: list[fu.OpenItem]) -> tuple[list[fu.OpenItem], list[tuple]]:
    """(safety items still on the rep, (item, decision) pairs drug safety already handled).

    Candis, Dec 11: once drug safety has a report, it is not the rep's open item any more, so a
    75-day-old banner can't happen. A report the rep sent leaves the list too (Today shows the
    receipt instead). A request from drug safety for details stays on the rep until they reply."""
    log = safety_decisions()
    sent: dict[str, str] = {}  # note id -> latest send time by now
    for r in my_reports():
        for n in r["notes"]:
            sent[n] = max(sent.get(n, ""), r["sent_at"])
    keep, handled = [], []
    for i in items:
        if not fu.needs_forwarding(i):
            keep.append(i)
            continue
        d = next((log[e.record_id] for e in i.evidence if e.record_id in log), None)
        last_sent = max((sent.get(e.record_id, "") for e in i.evidence), default="")
        if d and d["decision"] == "asked_rep" and last_sent <= d["decided_at"]:
            i.reason = (
                "Drug safety asked you for details about this report. Reply through your "
                "company's drug-safety process."
            )
            keep.append(i)
        elif last_sent:
            continue  # the rep reported it: Today shows the receipt
        elif d is None:
            keep.append(i)
        else:
            handled.append((i, d))
    return keep, handled


# ---- the rep's safety report (A44, Candis Dec 11): the report itself, not "I did it elsewhere" --

_TITLE_NAME = re.compile(r"\b(?:Mr|Mrs|Ms|Miss|Mx)\.?\s+[A-Z]")
_DOB = re.compile(r"\b(?:\d{1,2}/\d{1,2}/\d{2,4}|DOB|date of birth|born on)\b", re.I)
ELEMENT_LABEL = {True: "in your note", False: "not in your note"}


def report_button(item_notes: list[str], hcp_id: str, ev: list[fu.EvidenceView],
                  case: dict | None, key: str, label: str = "Send to drug safety") -> None:  # fmt: skip
    """One button that opens the report form. `item_notes`: the CRM notes the report cites."""
    if st.button(label, key=f"rpt-{key}", type="primary", icon=":material/send:"):
        report_form(item_notes, hcp_id, ev, case, key)


def awaiting_details(note_id: str) -> bool:
    """Drug safety asked the rep for details about this note and the rep hasn't sent a report since."""
    d = safety_decisions().get(note_id)
    if not d or d["decision"] != "asked_rep":
        return False
    last = max((r["sent_at"] for r in my_reports() if note_id in r["notes"]), default="")
    return last <= d["decided_at"]


def report_evidence(note_id: str) -> tuple[list[fu.EvidenceView], dict | None]:
    """The words and case facts a report on one CRM note starts from: the safety check's quotes and
    what it found documented, else the note itself (a live note logged after 8:00 isn't on Today)."""
    from pfna.schemas import RunRecord

    note = crm.get_note(note_id) or {}
    r = crm.ai_result(note_id) or {}
    rec = (
        RunRecord.model_validate(r["recommendation_json"]) if r.get("recommendation_json") else None
    )
    safety = rec.result.safety if rec and rec.result else None
    ev = evidence_views(safety.evidence, data()[0]) if safety and safety.evidence else []
    if not ev and note:
        ev = [fu.EvidenceView(note_id, note["text"][:300], "note", note["speaker_role"],
                              datetime.fromisoformat(note["occurred_at"]))]  # fmt: skip
    return ev, (fu.safety_case(safety) if safety else None)


@st.dialog("Send to drug safety", width="large")
def report_form(item_notes: list[str], hcp_id: str, ev: list[fu.EvidenceView], case: dict | None,
                key: str) -> None:  # fmt: skip
    ds, _, _ = data()
    h = ds.hcps.get(hcp_id, {})
    doc, site = h.get("hcp_name", "the doctor"), h.get("site_name", "")
    st.caption(
        f"**{doc}** · {site}. Drug safety gets this report together with your note. Fill in what "
        "you know and leave the rest blank: drug safety follows up. Never a patient's name or date "
        "of birth."
    )
    show_evidence(ev, key=f"dlg-{key}", show=2)
    has = set((case or {}).get("documented") or [])
    first = next((e for e in ev if e.record_kind == "note"), None)
    if first is None or first.speaker == "physician":
        reporter = f"{doc}, {site}"
    else:
        reporter = f"{who_said(first)} at {doc}'s practice, {site}"
    event = st.text_area(
        f"What happened to the patient · {ELEMENT_LABEL['adverse_event' in has]}",
        value=" / ".join(dict.fromkeys(e.excerpt for e in ev if e.excerpt)),
        key=f"rp-event-{key}",
    )
    drug = st.text_input(
        f"Drug · {ELEMENT_LABEL['suspect_product' in has]}",
        value=product() if "suspect_product" in has else "",
        placeholder=f"e.g. {product()}, only if the speaker named it",
        key=f"rp-drug-{key}",
    )
    patient = st.text_input(
        f"Patient, no name or date of birth · {ELEMENT_LABEL['identifiable_patient' in has]}",
        placeholder="e.g. a woman in her 50s, started treatment in March",
        key=f"rp-patient-{key}",
    )
    who = st.text_input(
        f"Who told you · {ELEMENT_LABEL['identifiable_reporter' in has]}",
        value=reporter,
        key=f"rp-who-{key}",
    )
    other = st.text_area("Anything else drug safety should know (optional)", height=68,
                         key=f"rp-other-{key}")  # fmt: skip
    blocked = bool(_TITLE_NAME.search(patient or "") or _DOB.search(patient or ""))
    if blocked:
        st.error("Leave out the patient's name and date of birth: age range and sex are enough.")
    if st.button("Send to drug safety", type="primary", icon=":material/send:", disabled=blocked,
                 key=f"rp-send-{key}", width="stretch"):  # fmt: skip
        heard = [
            datetime.fromisoformat(n["occurred_at"]) for n in map(crm.get_note, item_notes) if n
        ]
        rid = crm.send_safety_report(
            note_ids=item_notes,
            rep_id=current_user()["rep_id"],
            at=max([app_now(), *heard]),
            details={
                "event": event,
                "product": drug,
                "patient": patient,
                "reporter": who,
                "other": other,
            },  # fmt: skip
        )
        st.session_state["report_sent"] = {"id": rid, "doctor": doc}
        st.rerun()


def report_status(r: dict) -> str:
    """Where the rep's report stands, from drug safety's own intake log."""
    d = next((safety_decisions()[n] for n in r["notes"] if n in safety_decisions()), None)
    if d is None or d["decided_at"] < r["sent_at"] and d["decision"] == "asked_rep":
        return "waiting for drug safety's intake"
    at = datetime.fromisoformat(d["decided_at"])
    when = f"{at:%-I:%M %p}" + ("" if at.date() == app_now().date() else f" {fmt_day(at)}")
    return {
        "taken_in": f"drug safety took it in at {when}",
        "not_a_report": f"drug safety decided at {when} it is not a report",
        "asked_rep": f"drug safety asked you for more details at {when}",
    }[d["decision"]]


def sidebar() -> None:
    user = current_user()
    _, plan, _ = data()
    with st.sidebar:
        ui.brand_mark("Rep Assistant")
        st.markdown(f"**{esc(user['display_name'])}**  \nRep ID {user['rep_id']}")
        st.date_input(
            "Demo date",
            value=DEMO_DEFAULT_DAY,
            min_value=DEMO_MIN_DAY,
            max_value=DEMO_MAX_DAY,
            key="demo_day",
            help="Pick any day from January to June 2026. You see only what you'd have known "
            "by 8:00 that morning.",
        )
        n = len(plan.hcps_for(user["rep_id"]))
        cycle = plan.source.removeprefix("call plan ").split(" (")[0]
        st.caption(
            f"{n} doctors on your {cycle} call plan: the list sales operations gives you each "
            "quarter. You only ever see these doctors."
            if n
            else "No call plan is published for this date yet."
        )
        if st.button("App tour", icon=":material/explore:", type="tertiary"):
            st.session_state["show_tour"] = True
            st.rerun()
        if st.button("Sign out", icon=":material/logout:"):
            st.session_state.clear()
            st.rerun()


def first_name() -> str:
    """The rep's first name, or "" for a placeholder login name ("Demo Rep 1"): "Good morning, Demo" read as a
    test screen (Kira, Dec 13)."""
    first = current_user()["display_name"].split(" ")[0]
    return "" if first.lower() in ("demo", "test", "rep") else first


def greet(text: str) -> str:
    """'Good morning' -> 'Good morning, Maria' (or unchanged when there is no real first name)."""
    return f"{text}, {first_name()}" if first_name() else text


# ------------------------------------------------------------------ rendering helpers


def esc(text: str | None) -> str:
    """Escape characters Streamlit markdown would interpret ($ → LaTeX, * _ → emphasis)."""
    text = ui.clean(text)  # internal assumption codes never reach the rep's screen
    if not text:
        return ""
    for ch in ("\\", "$", "*", "_", "`", "#", "[", "]", "<", ">"):
        text = text.replace(ch, "\\" + ch)
    return text


def cap(text: str | None) -> str:
    return (text[:1].upper() + text[1:]) if text else ""


def fmt_day(d: datetime | None) -> str:
    return f"{d:%b} {d.day}, {d:%Y}" if d else "date unknown"


SPEAKER = {"physician": "The doctor", "unknown": "Speaker not identified"}


# The rep's own words in their note ("Told her I'd connect...", "Offered to walk through it"): these
# are not the coordinator's or the doctor's (preserve the speaker; QA review, Dec 11).
REP_VOICE = re.compile(
    r"^(I\b|I'|Told\b|Offered\b|Dropped off\b|Left\b|Gave\b|Pointed\b|Sent\b|Promised\b|"
    r"Explained\b|Shared\b|Walked\b|Will\b|Let (him|her|them)\b|Said I\b|Reminded\b)"
)


def who_said(e: fu.EvidenceView, voice: bool = False) -> str:
    """Plain 'who said it' for one quote; a staff member's words stay theirs (preserve speaker).

    voice=True: a quote in the rep's own voice is labelled as the rep's, with who they spoke to.
    A note the rep logged in the app (LIVE-…) is the rep's own words throughout: "His coordinator
    said a prior authorization was denied" must never read as the doctor's (Dec 12 stage run)."""
    if e.record_kind != "note":
        return "Your follow-up log"
    who = SPEAKER.get(e.speaker, f"The {e.speaker.replace('_', ' ')}")
    own = e.record_id.startswith("LIVE-") or REP_VOICE.match(e.excerpt.strip())
    if voice and e.speaker != "unknown" and own:
        who = f"You, in your note (talking with {who[:1].lower() + who[1:]})"
    return who + (" (practice-level note)" if e.site_level else "")


def show_evidence(ev: list[fu.EvidenceView], key: str, show: int = 1) -> None:
    """The quote on the card, who said it and when under it, the full note one tap away (Dec 11:
    no more bare "Why" dropdowns). `key` must be unique on the page."""
    ds, _, _ = data()
    quotes = []
    for e in ev:
        rec = ds.records_by_id.get(e.record_id)
        quotes.append({
            "text": e.excerpt,
            "who": who_said(e, voice=True),
            "when": fmt_day(e.record_date),
            "full": getattr(rec, "text", None) or getattr(rec, "description", None),
            "ref": f"record {e.record_id}",
        })  # fmt: skip
    ui.evidence(quotes, key=key, show=show)


def evidence_views(evidence, ds) -> list[fu.EvidenceView]:
    return [fu.evidence_view(e.record_id, e.excerpt, ds) for e in evidence]


def show_safety(safety, ds, *, where: str) -> None:
    """The separate safety result, always shown, never merged with commercial actions."""
    r = safety.result.value
    if r == "potential_safety_information":
        st.error(
            f"**Safety: potential safety information** ({where}).  \n{esc(cap(safety.proposed_pathway))}",
            icon=":material/health_and_safety:",
        )
    elif r == "unclear_review_needed":
        st.warning(
            f"**Safety: unclear, review needed** ({where}).  \n{esc(cap(safety.proposed_pathway))}",
            icon=":material/health_and_safety:",
        )
    else:
        st.info(
            f"**Safety: no potential safety information detected** ({where}). This is a screening "
            "aid, not a clearance: report anything you hear by your company's safety procedure.",
            icon=":material/health_and_safety:",
        )
        return
    if safety.product_or_event_as_documented:
        st.markdown(f"**As documented:** {esc(safety.product_or_event_as_documented)}")
    if safety.minimum_elements_documented:
        st.markdown(
            "**Case elements documented:** "
            + ", ".join(m.value.replace("_", " ") for m in safety.minimum_elements_documented)
        )
    if safety.missing_details:
        st.markdown("**Missing details:** " + "; ".join(esc(m) for m in safety.missing_details))
    show_evidence(evidence_views(safety.evidence, ds), key=f"safety-{where}", show=2)


def safety_with_drug_safety(safety, ds) -> str | None:
    """How a brief's flag already reached drug safety, or None if it may still be on the rep.

    QA review, Dec 11: Visit prep showed a red "forward within 1 business day" box for reports drug
    safety already had (Today said "Drug safety has it"). Every cited note must be covered, by a
    forward in the follow-up log, a report the rep sent, or an intake decision other than a request
    for details; anything less keeps the red box (conservative)."""
    notes = [
        e.record_id
        for e in safety.evidence
        if isinstance(ds.records_by_id.get(e.record_id), fu.Note)
    ]
    if not notes:
        return None
    log = safety_decisions()
    sent = {n for r in my_reports() for n in r["notes"]}
    how = []
    for n in notes:
        d = log.get(n)
        if d and d["decision"] == "asked_rep":
            return None  # drug safety is waiting on the rep
        if n in sent:
            how.append("you sent a report")
        elif fu.already_forwarded([n], ds, app_now()):
            how.append("it was forwarded")
        elif d:
            how.append(
                f"drug safety took it in on {fmt_day(datetime.fromisoformat(d['decided_at']))}"
            )
        else:
            return None
    return "; ".join(dict.fromkeys(how))


def show_safety_or_handled(safety, ds, *, where: str) -> None:
    """Visit prep: the separate safety result, folded when drug safety already has the report."""
    how = safety_with_drug_safety(safety, ds) if safety.result.value != "none_detected" else None
    if how is None:
        show_safety(safety, ds, where=where)
        return
    st.info(
        f"**Safety: drug safety has it** ({where}): {how}. Drug safety owns the case, so there is "
        "nothing to forward unless they ask you for details.",
        icon=":material/verified_user:",
    )
    with st.expander("What the safety check found", key=f"safety-done-{where}"):
        show_safety(safety, ds, where=where)


def show_compliance(text: str) -> None:
    """Coaching prompts on the rep's own wording (pfna.compliance, Proposed A45). Separate from the
    safety result, never blocks saving, nothing is sent: a keyword aid, not a compliance review."""
    found = compliance.check(text)
    if not found:
        st.caption("Compliance check (keyword aid, not a review): nothing to flag in your wording.")
        return
    lines = "  \n".join(f"**{p.label}** (“{esc(p.matched)}”): {esc(p.suggestion)}" for p in found)
    st.warning(
        f"**Compliance check** (keyword aid, not a review). Next time, word it like this:  \n{lines}",
        icon=":material/policy:",
    )


def safety_unavailable(where: str) -> None:
    st.warning(
        f"**Safety screen not available** ({where}). This does not mean there is no concern: "
        "read the notes yourself and follow your company's safety procedure.",
        icon=":material/health_and_safety:",
    )


@st.cache_data(show_spinner=False, max_entries=32)
def _open_counts(rep_id: str, day: date, v: int = 0) -> dict[str, int]:
    """Documented open items per HCP on the rep's plan (same rules as Today). No Rx, no value."""
    ds, runs, _ = _base_v(v)
    plan = _plan_v(day, v)
    now = datetime.combine(day, DAY_START)
    return {r.hcp_id: len(r.items) for r in fu.todays_followups(rep_id, now, ds, plan, runs)}


def open_counts() -> dict[str, int]:
    return _open_counts(current_user()["rep_id"], decision_at().date(), crm_version())


def hcp_order(hcp_ids: list[str], counts: dict[str, int], names: dict[str, str]) -> list[str]:
    """R7: doctors with documented open items first, in Today's order (safety, then office
    requests, then oldest), then everyone else by name.

    Takes only the open-item counts (ordered as Today lists them) and names: prescribing data
    can't change the order.
    """
    rank = {h: i for i, h in enumerate(counts)}
    return sorted(hcp_ids, key=lambda h: (counts.get(h, 0) == 0, rank.get(h, 0), names.get(h, h)))


def hcp_label(hcp_id: str, counts: dict[str, int]) -> str:
    ds, _, _ = data()
    h = ds.hcps[hcp_id]
    n = counts.get(hcp_id, 0)
    return f"{h['hcp_name']} · {h['site_name']}" + (f" · {n} open" if n else "")


def pick_hcp(label: str = "Doctor") -> str | None:
    """Doctor selector limited to the signed-in rep's call plan; open items first (R7)."""
    ds, _, _ = data()
    counts = open_counts()
    names = {h: ds.hcps[h]["hcp_name"] for h in my_hcps() if h in ds.hcps}
    options = hcp_order(list(names), counts, names)
    if not options:
        st.info("No doctors with notes are on your call plan.")
        return None
    # A keyed widget (QA review, Dec 11): with a changing `index` and no key, Streamlit rebuilt the
    # selectbox each run and every second pick snapped back. "hcp_id" is the doctor chosen anywhere
    # (Today's Prep button sets it); the widget follows it, and a pick updates it via on_change.
    current = st.session_state.get("hcp_id")
    if current not in options:
        current = options[0]
    if st.session_state.get("hcp_pick") != current:
        st.session_state["hcp_pick"] = current

    def _picked() -> None:
        st.session_state["hcp_id"] = st.session_state["hcp_pick"]

    hcp_id = st.selectbox(
        label,
        options,
        key="hcp_pick",
        on_change=_picked,
        format_func=lambda h: hcp_label(h, counts),
    )
    st.session_state["hcp_id"] = hcp_id
    return hcp_id


# ------------------------------------------------------------------ marks (saved in the demo CRM)

# Dec 11 (Candis: "is that realistic?"): CRM suggestions are marked complete or dismissed with a
# reason (Veeva Vault CRM help). Done and Handed off write the rep's follow-up record; Not needed
# closes the item on the rep's word without recording an outcome (missing history stays unknown).
# "Waiting" (older marks) still loads but is no longer offered.
TODO_STATES = ["Done", "Handed off", "Not needed"]
TODO_TONE = {"Done": "green", "Handed off": "gray", "Not needed": "gray", "Waiting": "amber"}
CLOSED_MARKS = {"Done", "Handed off", "Not needed"}


def todo_key(item: fu.OpenItem) -> str:
    """Stable key for one open item: doctor, when it opened, and what it says."""
    digest = hashlib.sha1(f"{item.hcp_id}|{item.opened_at:%Y%m%d%H%M}|{item.reason}".encode())
    return digest.hexdigest()[:12]


def todo_marks() -> dict[str, str]:
    """R2: the rep's marks, saved in the demo CRM. Done and Handed off also write a follow-up
    record (as a real CRM call log would), which closes the item and feeds follow-through time."""
    return crm.marks(current_user()["rep_id"])


def save_mark(key: str, item: fu.OpenItem, state: str | None) -> None:
    origin = item.evidence[0].record_id if item.evidence else None
    crm.set_mark(
        rep_id=current_user()["rep_id"],
        item_key=key,
        state=state,
        reason=item.reason,
        origin_record_id=origin,
        hcp_id=item.hcp_id,
        at=decision_at(),
    )


def feedback(key: str, what: str) -> None:
    """X2: a thumbs control on a result. Session-only demo store (would feed the Quality page)."""
    store = st.session_state.setdefault("feedback", {})
    c1, c2 = st.columns([1, 3], vertical_alignment="center")
    with c1:
        val = st.feedback("thumbs", key=f"fb-{key}")
    if val is not None:
        store[key] = {"what": what, "useful": bool(val)}
        c2.caption(
            "Thanks for the feedback." if val else "Thanks. This helps us improve the assistant."
        )
    else:
        c2.caption(f"Was this {what} useful?")


def product() -> str:
    return load_brand().product


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
