"""Shared pieces for every Field Insights Hub page: login, role checks, header line, footer.

Login is a demo role check for internal users, read from the `[command_center.users]` section of
`.streamlit/secrets.toml` (never committed; see `app/command_center/secrets.toml.example`). It is not production authentication: no hashing, no SSO.
Reps have no role here at all (SPEC v1.12): a "rep" account is refused even if someone adds one.

Personas (Candis, Dec 11): Leadership and Drug safety are the demo logins; Admin is the internal
platform owner. Older account roles map onto them in code (`ROLE_ALIASES`), so the secrets file
does not change: brand and field_leadership act as Leadership; ai_ops and data_review as Admin.
"""

from __future__ import annotations

import hmac
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "src", ROOT / "app"):  # the engine, and the shared UI layer (pfna_ui)
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import pfna_ui as ui  # noqa: E402

FOOTER = ui.FOOTER  # one demo notice for both apps (pfna_ui)

ROLES = {
    "leadership": "Commercial leadership (sales and brand)",
    "drug_safety": "Drug safety",
    "admin": "Platform team (admin)",
}
# Older account roles keep working: each maps onto one of the three personas above.
ROLE_ALIASES = {
    "brand": "leadership",
    "field_leadership": "leadership",
    "ai_ops": "admin",
    "data_review": "admin",
}
BLOCKED_ROLES = {"rep", "field_rep", "sales_rep"}

# Least privilege: business pages for leadership, the queue for drug safety. Leadership sees safety
# counts only, never case details (commercial/drug-safety firewall, Candis, Dec 11). The technical
# pages (data review, cost, quality, lineage, about) were removed on Dec 11: that work happens in
# the backend and the presentation, not in the business app. Admin is the team's own login.
PAGE_ROLES = {
    "brand_insights": {"leadership", "admin"},  # includes HCP segments (counts only)
    "field_leadership": {"leadership", "admin"},
    "drug_safety": {"drug_safety", "admin"},
}


def persona(role: str | None) -> str | None:
    """The persona an account role acts as (None if unknown or blocked)."""
    if not role or role in BLOCKED_ROLES:
        return None
    role = ROLE_ALIASES.get(role, role)
    return role if role in ROLES else None


def _users() -> dict:
    try:
        return dict(st.secrets.get("command_center", {}).get("users", {}))
    except Exception:  # no secrets file at all
        return {}


def check_login(username: str, password: str) -> str | None:
    """Return the role if the demo credentials match and the role is internal; else None."""
    u = _users().get(username.strip().lower())
    if not u:
        return None
    if not hmac.compare_digest(str(u.get("password", "")), password):
        return None
    return persona(str(u.get("role", "")))


def current_role() -> str | None:
    return persona(st.session_state.get("cc_role"))


def login_form() -> None:
    ui.brand_mark("Field Insights Hub")
    ui.header(
        "Sign in",
        "Back office for commercial leadership and drug safety. Field reps use the separate Rep "
        "Assistant and cannot sign in here.",
    )
    if not _users():
        st.warning(
            "Sign-in is not set up on this computer yet. Ask the platform team to add the user "
            "accounts (see app/command_center/secrets.toml.example), then reload this page."
        )
        return
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary", width="stretch"):
            role = check_login(username, password)
            if role:
                st.session_state["cc_role"] = role
                st.session_state["cc_user"] = username.strip().lower()
                st.rerun()
            else:
                st.error(
                    "That username and password don't match. Check them and try again. Field reps "
                    "sign in to the Rep Assistant instead."
                )


def sidebar_user() -> None:
    role = current_role()
    with st.sidebar:
        if role:
            st.caption(f"Signed in as **{st.session_state.get('cc_user')}**  \n{ROLES[role]}")
            if st.button("Sign out", icon=":material/logout:"):
                for k in ("cc_role", "cc_user"):
                    st.session_state.pop(k, None)
                st.rerun()
            if role == "admin":
                demo_reset()
        else:
            st.caption("Not signed in")


RESET_CONFIRM = "I understand: this erases every live call and safety report"


def demo_reset() -> None:
    """Reset demo data, for the platform team (admin) only (Candis, Dec 14: reset between rehearsals
    without the terminal). Same as `scripts/reset_demo.py`: rebuilds the demo CRM from the golden data
    set, erasing every call logged in the Rep Assistant, every mark, drug safety report and decision,
    and bringing back the rep's welcome tour. Never shown to the demo logins (rep1, safety_demo,
    leader_demo), so it can't be clicked on stage; a tick box guards a stray click."""
    from pfna import crm

    if st.session_state.pop("cc_reset_done", False):
        st.success(
            "Demo data reset. Reload the other tabs and sign in again.", icon=":material/check:"
        )
    with st.expander("Reset demo data", icon=":material/restart_alt:"):
        st.caption(
            "Erases every call logged in the Rep Assistant, every drug safety report and decision, "
            "and brings back the rep's welcome tour. The pilot data itself is not touched."
        )
        sure = st.checkbox(RESET_CONFIRM, key="cc_reset_sure")
        if st.button("Reset now", type="primary", disabled=not sure, key="cc_reset_go"):
            crm.reset()
            st.session_state.pop("cc_reset_sure", None)
            st.session_state["cc_reset_done"] = True
            st.rerun()


def page_setup(title: str, who_and_decision: str, section: str | None = None) -> None:
    """Header for every page: small section label, title, and one line on who it is for."""
    st.set_page_config(page_title=f"{title} · Field Insights Hub", layout="wide")
    ui.style()
    sidebar_user()
    ui.header(title, who_and_decision, eyebrow=section)


def note(text: str) -> None:
    """One short muted line under a section (R3: detail goes into 'How this works')."""
    st.caption(ui.plain(text))


def how_it_works(lines: list[str]) -> None:
    with st.expander("How this works", icon=":material/info:"):
        st.markdown("\n".join(f"- {ui.plain(line)}" for line in lines))


def kpi(
    col,
    label: str,
    value: str,
    change: float | None = None,
    change_text: str | None = None,
    *,
    better: str | None = None,
    since: str = "",
    help: str | None = None,
    trend: list[float] | None = None,
) -> None:
    """A headline tile whose arrow is colour-coded by MEANING, not by sign (executive feedback, Dec 10).

    better="up": a rise is good (green ▲, a fall red ▼). better="down": a rise is bad (red ▲), e.g.
    revenue at risk. better=None: an activity count with no good/bad reading: gray, no arrow.
    The colour legend (`legend_line`) explains green/red once per page; the gray text beside the arrow
    only says what it compares with (Kira, Dec 10: no "better"/"worse" words). `trend` draws a small
    sparkline in the same colour.
    """
    help = ui.plain(help) if help else help  # tile help is for executives: no internal codes
    if change is None:
        col.metric(label, value, help=help, chart_data=trend, chart_type="area")
        return
    if better is None:
        col.metric(label, value, change_text, delta_color="off", delta_arrow="off",
                   delta_description=since or None, help=help, chart_data=trend, chart_type="bar")  # fmt: skip
        return
    if change == 0:  # flat: gray, no arrow (an up-arrow in green would read as good news)
        col.metric(label, value, "no change", delta_color="off", delta_arrow="off",
                   delta_description=since or None, help=help, chart_data=trend, chart_type="area")  # fmt: skip
        return
    col.metric(label, value, change_text, delta_color="normal" if better == "up" else "inverse",
               delta_description=since or None, help=help,
               chart_data=trend, chart_type="area")  # fmt: skip


def legend_line(note: str = "") -> None:
    """One line under a row of tiles that explains the colours, once per page."""
    st.markdown(
        f'<p class="pf-meta">{ui.chip("▲▼ green = better", "green")} {ui.chip("▲▼ red = worse", "red")} '
        f"{ui.chip('gray = activity, no judgement', 'gray')} {ui.e(ui.plain(note))}</p>",
        unsafe_allow_html=True,
    )


def details(title: str, lines: list[str]) -> None:
    """Fine print (sources, assumption IDs, method) folded away, so the page reads at a glance."""
    with st.expander(title, icon=":material/info:"):
        st.markdown("\n".join(f"- {ui.plain(line)}" for line in lines))


def require(page_key: str) -> str:
    """Stop the page unless the signed-in role may see it. Returns the role."""
    role = current_role()
    if not role:
        st.info("Please sign in on the Home page.")
        footer()
        st.stop()
    if role not in PAGE_ROLES[page_key]:
        st.info(
            f"This page isn't part of your view ({ROLES[role]}). Use the menu on the left to open "
            "your pages, or ask the platform team if you need access.",
            icon=":material/lock:",
        )
        footer()
        st.stop()
    return role


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
