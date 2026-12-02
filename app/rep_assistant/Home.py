"""PFNA Rep Assistant (front office). Run: `streamlit run app/rep_assistant/Home.py`.

Private to one rep: sign in, see only your call plan. Reads saved results; no model calls.
The back-office Command Center is a separate app and is intentionally not linked from here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))  # so pages can `import common`
_SRC = Path(__file__).resolve().parents[2] / "src"  # the engine, without needing `pip install -e .`
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import common  # noqa: E402

st.set_page_config(page_title="Rep Assistant", page_icon=":material/assignment:", layout="centered")

if "user" not in st.session_state:
    common.login_form()
    common.footer()
    st.stop()

HERE = Path(__file__).resolve().parent / "views"
pages = [
    st.Page(
        HERE / "followups.py", title="Today's follow-ups", icon=":material/today:", default=True
    ),
    st.Page(HERE / "brief.py", title="Pre-call brief", icon=":material/description:"),
    st.Page(HERE / "after_call.py", title="After-call results", icon=":material/task_alt:"),
    st.Page(HERE / "territory.py", title="My territory", icon=":material/map:"),
]
nav = st.navigation(pages)
common.sidebar()
nav.run()
common.footer()
