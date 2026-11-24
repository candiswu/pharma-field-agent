"""Shared pieces for every Command Center page: login, role checks, header line, footer.

Login is a demo role check for internal users, read from the `[command_center.users]` section of
`.streamlit/secrets.toml` (never committed; see `app/command_center/secrets.toml.example`). It is not production authentication: no hashing, no SSO.
Reps have no role here at all (SPEC v1.12): a "rep" account is refused even if someone adds one.
"""

from __future__ import annotations

import hmac
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

FOOTER = (
    "Student prototype. Fictional HCPs, practices and data. Not affiliated with or endorsed by "
    "Novartis."
)

ROLES = {
    "brand": "Brand team / insights & analytics",
    "field_leadership": "Field leadership (district / regional manager)",
    "drug_safety": "Drug safety intake (simulated)",
    "ai_ops": "Commercial ops / AI operations",
    "admin": "Demo admin (all internal pages)",
}
BLOCKED_ROLES = {"rep", "field_rep", "sales_rep"}

# Least privilege: each internal page is open to its own audience plus the demo admin.
PAGE_ROLES = {
    "brand_insights": {"brand", "admin"},
    "field_leadership": {"field_leadership", "admin"},
    "drug_safety": {"drug_safety", "admin"},
    "ai_ops": {"ai_ops", "admin"},
    "quality": {"ai_ops", "admin"},
    # Lineage shows only rules and public sources (no notes, no Rx): open to every internal role.
    "lineage": {"brand", "field_leadership", "drug_safety", "ai_ops", "admin"},
}


def _users() -> dict:
    try:
        return dict(st.secrets.get("command_center", {}).get("users", {}))
    except Exception:  # no secrets file at all
        return {}


def check_login(username: str, password: str) -> str | None:
    """Return the role if the demo credentials match and the role is internal; else None."""
    u = _users().get(username)
    if not u:
        return None
    if not hmac.compare_digest(str(u.get("password", "")), password):
        return None
    role = str(u.get("role", ""))
    if role in BLOCKED_ROLES or role not in ROLES:
        return None
    return role


def current_role() -> str | None:
    return st.session_state.get("cc_role")


def login_form() -> None:
    if not _users():
        st.warning(
            "No demo users configured. Add the sections from "
            "`app/command_center/secrets.toml.example` to `.streamlit/secrets.toml` (not "
            "committed) and restart."
        )
        return
    with st.form("login"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in"):
            role = check_login(username, password)
            if role:
                st.session_state["cc_role"] = role
                st.session_state["cc_user"] = username
                st.rerun()
            else:
                st.error("Sign-in failed. Internal roles only; field reps have no access.")


def sidebar_user() -> None:
    role = current_role()
    with st.sidebar:
        if role:
            st.caption(f"Signed in as **{st.session_state.get('cc_user')}** · {ROLES[role]}")
            if st.button("Sign out"):
                for k in ("cc_role", "cc_user"):
                    st.session_state.pop(k, None)
                st.rerun()
        else:
            st.caption("Not signed in")


def page_setup(title: str, who_and_decision: str) -> None:
    st.set_page_config(page_title=f"{title} · PFNA Command Center", layout="wide")
    sidebar_user()
    st.title(title)
    st.markdown(f"**Who uses this and what decision it changes:** {who_and_decision}")


def require(page_key: str) -> str:
    """Stop the page unless the signed-in role may see it. Returns the role."""
    role = current_role()
    if not role:
        st.info("Please sign in on the Home page.")
        footer()
        st.stop()
    if role not in PAGE_ROLES[page_key]:
        st.error(f"Your role ({ROLES[role]}) does not have access to this page.")
        footer()
        st.stop()
    return role


def footer() -> None:
    st.divider()
    st.caption(FOOTER)
