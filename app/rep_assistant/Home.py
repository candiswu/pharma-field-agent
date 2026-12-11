"""PFNA Rep Assistant (front office). Run: `streamlit run app/rep_assistant/Home.py`.

Private to one rep: sign in, see only your call plan. Reads saved results; no model calls.
The back-office Field Insights Hub is a separate app and is intentionally not linked from here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

_HERE = Path(__file__).resolve().parent
for _p in (_HERE, _HERE.parent, _HERE.parents[1] / "src"):  # pages, shared UI, the engine
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import common  # noqa: E402
import pfna_ui as ui  # noqa: E402

st.set_page_config(page_title="Rep Assistant", page_icon=":material/assignment:", layout="centered")
ui.style()

if "user" not in st.session_state:
    common.login_form()
    common.footer()
    st.stop()

VIEWS = _HERE / "views"
pages = [
    st.Page(VIEWS / "followups.py", title="Today", icon=":material/today:", default=True),
    st.Page(VIEWS / "brief.py", title="Visit prep", icon=":material/description:"),
    st.Page(VIEWS / "after_call.py", title="Log a call", icon=":material/edit_note:"),
    st.Page(VIEWS / "territory.py", title="My territory", icon=":material/map:"),
]
# Top navigation: one tap between pages on a phone; the sidebar only holds account and demo clock.
nav = st.navigation(pages, position="top")
common.sidebar()
import onboarding  # noqa: E402

onboarding.maybe_show()
nav.run()
common.footer()
