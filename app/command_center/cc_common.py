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
        else:
            st.caption("Not signed in")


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


# Pharma commercial vocabulary, worded after Kira's course glossary ("Applied Data Science and AI in Pharma
# Commercial", Columbia, Fall 2026, Week 1 handout; S106), with how each term shows up in this app. General
# industry usage, not company policy: our own rules carry their A# in the code and docs.
TERMS = {
    "NBRx": "New-to-brand prescriptions: patients with no claim for the brand in a look-back window (typically "
    "12 months), so switches and restarts count. The cleanest adoption metric. NRx (non-refill) is not the same.",
    "TRx": "Total prescriptions: NRx + refills. The standard volume measure. It keeps rising while patients stay "
    "on a long course (up to 3 years here), so it lags.",
    "Share": "Brand ÷ market. Here the market is CDK4/6 inhibitors in adjuvant early breast cancer (Kisqali + "
    "abemaciclib in this data). NBRx share shows who wins new patients; TRx share follows later.",
    "Rx panel / syndicated data": "Prescription data from pharmacies, projected to 100% and licensed from vendors "
    "(IQVIA, Symphony and others); the source of HCP-level NRx/TRx. Published about two weeks after month end, "
    "with no diagnosis on it.",
    "Brand team": "Cross-functional team (marketing, medical, access, analytics, finance) accountable for the "
    "brand's P&L. The main user of Brand insights.",
    "Targeting / segmentation": "Choosing which HCPs to promote to (targeting) and grouping them by behaviour, "
    "potential and attitudes (segmentation). Ours: potential × Kisqali's NBRx share, rebuilt twice a year (A38).",
    "Decile": "HCPs ranked by prescribing volume and split into ten groups; decile 10 = highest. The traditional "
    "basis for targeting. We use three volume tiers on the same idea.",
    "Writer": "An HCP who wrote at least one prescription in the market in a period. 'Target doctors with "
    "prescription data' are writers.",
    "Field force / SFE": "Reps organised territories → districts → regions. Sales-force effectiveness (SFE) is the "
    "analytics on alignment, targeting, call planning and incentive compensation.",
    "Reach and frequency": "Reach: % of target HCPs contacted at least once in a period. Frequency: contacts per "
    "reached HCP. The two dials of field-force deployment.",
    "Call / detail": "A rep's visit to an HCP (call) and the product discussion within it (detail). Logged in the "
    "CRM (e.g. Veeva), the source of promotional activity data.",
    "Goal attainment / IC": "Actual NBRx vs goal. Goals split the brand forecast by territory and drive the field's "
    "incentive compensation (IC).",
    "Leading vs lagging indicators": "Field activity (reach, calls vs plan, follow-through) moves first; "
    "prescriptions follow weeks or months later.",
    "Market access": "The function that secures formulary coverage and reimbursement with payers and PBMs.",
    "Hub / patient services": "Manufacturer-funded help with benefits verification, prior-authorization support, "
    "copay assistance. Offered to every eligible patient, never by how much a doctor prescribes (A2).",
    "Utilization management (PA, step edit)": "Payer tools that restrict use: prior authorization (the physician "
    "must justify), step therapy (try a cheaper drug first), quantity limits. The most common access barrier reps hear.",
    "Formulary / tier": "The payer or PBM list of covered drugs, in tiers that set the patient's cost share; "
    "specialty tiers often carry coinsurance.",
    "Specialty pharmacy": "Dispenses high-cost therapies such as oral oncology and supports adherence; often "
    "PBM-owned.",
    "Abandonment": "A prescription adjudicated but never picked up, strongly driven by out-of-pocket cost. We "
    "assume 18% of open access issues end this way (A10).",
    "WAC / gross-to-net": "WAC is the published list price to wholesalers. Gross-to-net (rebates, chargebacks, copay "
    "support...) takes it down to net price. Our dollars are at WAC, so real net revenue would be lower (A10, A19).",
    "Lifetime value": "List price per cycle × expected cycles on therapy: what one patient who never starts is worth "
    "at WAC. A mentor-agreed lower bound, not a forecast.",
    "MLR review": "Medical-legal-regulatory review of every promotional asset for label consistency and fair "
    "balance. Reps use only MLR-approved materials.",
    "Medical affairs / MSL": "The non-promotional scientific function: MSLs, medical information, publications. "
    "Unsolicited questions beyond approved materials go to Medical Information, not the rep (A3).",
    "Compliance / anti-kickback": "Makes sure promotion, payments to HCPs and data use follow FDA, OIG, "
    "anti-kickback and privacy rules. Here: no access help tied to volume, no rep or HCP ranking.",
    "Pharmacovigilance (PV)": "Monitoring and reporting adverse events (AEs). Any AE mentioned to a rep must be "
    "reported; our target is drug safety within one business day (A4).",
    "Human in the loop": "A person reviews AI output before it drives a decision; the norm in regulated commercial "
    "functions. The AI never closes a safety case or sends anything.",
    "Agentic AI": "AI that performs dedicated tasks with tools and data, with human review kept in the loop. Our "
    "assistant reads notes, checks evidence and suggests next steps for the rep to approve.",
    "NLP topic extraction": "Reading free-text field notes to tag themes and topics (access barriers, education "
    "needs...); each tag is checked against the note's exact words.",
}


def glossary(keys: list[str]) -> None:
    """The industry terms a page uses, defined once, folded away."""
    with st.expander("Industry terms on this page", icon=":material/menu_book:"):
        st.markdown("\n".join(f"- **{k}**: {ui.plain(TERMS[k])}" for k in keys))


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
