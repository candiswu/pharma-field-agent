"""Shared helpers for the Rep Assistant pages: login, demo clock, cached data, rendering.

The app only READS saved results (runs/recommendation) and synthetic data. It makes no model calls,
sends nothing, and never writes messaging to HCPs (BUSINESS_CASE R6).
"""

from __future__ import annotations

import hashlib
import hmac
from datetime import date, datetime, time

import pfna_ui as ui
import streamlit as st

from pfna import crm
from pfna import followups as fu
from pfna.brand import load_brand
from pfna.context import load_context

FOOTER = (
    "Student prototype. Fictional HCPs, practices and data. "
    "Not affiliated with or endorsed by Novartis."
)
# Demo day (Candis, Dec 11): Monday Apr 13. Rep 1's one safety flag (Dr. Kowalski, Apr 8 note)
# is then 4 days past its 1-business-day target, and the to-do list is full.
DEMO_DEFAULT_DAY = date(2026, 4, 13)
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
        st.caption(f"Your {plan.source}.")
        if st.button("Sign out", icon=":material/logout:"):
            st.session_state.clear()
            st.rerun()


def first_name() -> str:
    return current_user()["display_name"].split(" ")[0]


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


def show_evidence(ev: list[fu.EvidenceView]) -> None:
    for e in ev:
        st.markdown(f"> “{esc(e.excerpt)}”")
        st.caption(f"{e.record_id} · {e.speaker_label} · {fmt_day(e.record_date)}")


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
    with st.expander("Safety evidence"):
        show_evidence(evidence_views(safety.evidence, ds))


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
    current = st.session_state.get("hcp_id")
    idx = options.index(current) if current in options else 0
    hcp_id = st.selectbox(label, options, index=idx, format_func=lambda h: hcp_label(h, counts))
    st.session_state["hcp_id"] = hcp_id
    return hcp_id


# ------------------------------------------------------------------ marks (saved in the demo CRM)

TODO_STATES = ["Done", "Handed off", "Waiting"]
TODO_TONE = {"Done": "green", "Handed off": "gray", "Waiting": "amber"}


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


def how_it_works(lines: list[str]) -> None:
    """R3: the one place per page for the fine print."""
    with st.expander("How this works", icon=":material/info:"):
        st.markdown("\n".join(f"- {line}" for line in lines))


def product() -> str:
    return load_brand().product


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
