"""Shared helpers for the Rep Assistant pages: login, demo clock, cached data, rendering.

The app only READS saved results (runs/recommendation) and synthetic data. It makes no model calls,
sends nothing, and never writes messaging to HCPs (BUSINESS_CASE R6).
"""

from __future__ import annotations

import hashlib
import hmac
from datetime import date, datetime, time

import streamlit as st

from pfna import followups as fu
from pfna.context import load_context

FOOTER = (
    "Student prototype. Fictional HCPs, practices and data. "
    "Not affiliated with or endorsed by Novartis."
)
DEMO_DEFAULT_DAY = date(2026, 5, 15)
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
    "clinical_educator": "Clinical educator (hypothetical pathway, A12)",
}
STATUS_LABEL = {
    "assistance_recommended": "assistance recommended",
    "request_submitted": "request submitted",
    "contact_made": "contact made",
    "request_addressed": "request addressed",
    "ultimate_outcome": "outcome known",
}


# ------------------------------------------------------------------ data (cached, read-only)


@st.cache_resource(show_spinner=False)
def _base():
    return fu.load_dataset(), fu.load_saved_runs(), load_context()


@st.cache_resource(show_spinner=False)
def _plan(day: date) -> fu.CallPlan:
    ds, _, ctx = _base()
    return fu.call_plan_as_of(ds, datetime.combine(day, DAY_START), ctx)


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
    st.title("Rep Assistant")
    st.write("Your follow-ups and visit prep, from your own notes. Only you see your call plan.")
    if not _users():
        st.warning(
            "No demo users are configured. Copy `.streamlit/secrets.toml.example` to "
            "`.streamlit/secrets.toml` (never commit that file) and restart the app."
        )
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary"):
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
        st.markdown(f"**{user['display_name']}**  \nRep ID {user['rep_id']}")
        st.date_input(
            "Today (demo clock)",
            value=DEMO_DEFAULT_DAY,
            min_value=DEMO_MIN_DAY,
            max_value=DEMO_MAX_DAY,
            key="demo_day",
            help="The fictional data runs Jan–Jun 2026. The app shows only what you could have "
            "known by 8:00 that morning.",
        )
        st.caption(f"Your {plan.source}.")
        if st.button("Sign out"):
            st.session_state.clear()
            st.rerun()


# ------------------------------------------------------------------ rendering helpers


def esc(text: str | None) -> str:
    """Escape characters Streamlit markdown would interpret ($ → LaTeX, * _ → emphasis)."""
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


def pick_hcp(label: str = "HCP") -> str | None:
    """HCP selector limited to the signed-in rep's call plan."""
    ds, _, _ = data()
    options = my_hcps()
    if not options:
        st.info("No HCPs are on your call plan.")
        return None
    current = st.session_state.get("hcp_id")
    idx = options.index(current) if current in options else 0
    hcp_id = st.selectbox(
        label,
        options,
        index=idx,
        format_func=lambda h: f"{ds.hcps[h]['hcp_name']} · {ds.hcps[h]['site_name']}",
    )
    st.session_state["hcp_id"] = hcp_id
    return hcp_id


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
