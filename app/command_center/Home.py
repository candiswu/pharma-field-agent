"""PFNA Field Insights Hub: back-office app (ROADMAP_V2 tier C). Reps have no access.

Run from the repo root:  streamlit run app/command_center/Home.py

Navigation is built per role: each person sees only the pages their role may open (least
privilege, `cc_common.PAGE_ROLES`), grouped by team. Every page still checks the role itself.
"""

from pathlib import Path

import streamlit as st
from cc_common import PAGE_ROLES, current_role, footer, login_form, ui

st.set_page_config(
    page_title="PFNA Field Insights Hub", page_icon=":material/insights:", layout="wide"
)
ui.style()

role = current_role()
if not role:

    def _sign_in() -> None:
        _, mid, _ = st.columns([1, 2, 1])
        with mid:
            login_form()
        footer()

    # A hidden one-page navigation, so no page list shows before sign-in.
    st.navigation([st.Page(_sign_in, title="Sign in")], position="hidden").run()
    st.stop()

HERE = Path(__file__).resolve().parent
P = HERE / "pages"
# (section, page key or None for everyone, file, title, icon)
PAGES = [
    ("", None, HERE / "overview.py", "Overview", ":material/space_dashboard:"),
    ("Commercial", "brand_insights", P / "1_Brand_insights.py", "Brand insights", ":material/insights:"),
    ("Commercial", "field_leadership", P / "2_Field_leadership.py", "Field leadership", ":material/groups:"),
    ("Commercial", "segments", P / "9_HCP_segments.py", "HCP segments", ":material/donut_small:"),
    ("Drug safety", "drug_safety", P / "3_Drug_safety_queue.py", "Safety queue", ":material/health_and_safety:"),
    ("Platform team", "data_review", P / "8_Field_data_review.py", "Field data review", ":material/fact_check:"),
    ("Platform team", "ai_ops", P / "4_AI_operations.py", "Cost and scale", ":material/payments:"),
    ("Platform team", "quality", P / "5_Quality.py", "Quality", ":material/verified:"),
    ("Platform team", "lineage", P / "6_Lineage.py", "Data lineage", ":material/account_tree:"),
    ("Platform team", "about", P / "7_About.py", "About and access", ":material/info:"),
]  # fmt: skip

nav: dict[str, list] = {}
for section, key, path, title, icon in PAGES:
    if key is None or role in PAGE_ROLES[key]:
        nav.setdefault(section, []).append(
            st.Page(path, title=title, icon=icon, default=path.name == "overview.py")
        )
with st.sidebar:
    ui.brand_mark("Field Insights Hub")
st.navigation(nav).run()
