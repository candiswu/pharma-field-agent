"""PFNA Command Center: back-office app (ROADMAP_V2 tier C). Reps have no access.

Run from the repo root:  streamlit run app/command_center/Home.py
"""

import streamlit as st
from cc_common import ROLES, current_role, footer, login_form, page_setup

page_setup(
    "PFNA Command Center",
    "Internal teams (brand, field leadership, drug safety, AI operations) turn aggregated field "
    "conversations into decisions on access support, education, safety intake and AI spend.",
)

st.caption(
    "Back office only. Field reps use the separate Rep Assistant and cannot sign in here. "
    "Managers and brand teams never see note text."
)

role = current_role()
if not role:
    st.subheader("Sign in")
    login_form()
else:
    st.success(f"Signed in: {ROLES[role]}")
    st.markdown(
        """
| Page | Who | Decision it changes |
|---|---|---|
| **Brand insights** | Brand team, insights & analytics | Where to fix access, what education to build, how the competitive story shifts |
| **Field leadership** | District / regional managers | Where to send access support (FRMs) first; which issues are stuck |
| **Drug-safety queue** | Drug safety intake (simulated) | Whether a field-sourced report is complete and on time |
| **AI operations** | Commercial ops, IT, data science | Whether to scale it, to how many reps, at what cost |
| **About** | Everyone | Who may see what, and why |

Pages your role can't open show an access message. Use the sidebar to navigate.
"""
    )
footer()
