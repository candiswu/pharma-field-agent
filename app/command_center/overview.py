"""Overview: the landing page after sign-in, written for business stakeholders (mentor, Dec 4).

Top: four plain numbers (call records, safety items and the 24-hour target, revenue at risk, value
protected). Then "What to act on": at most a few concrete items. Then one card per page the role
may open. Data quality and lineage are the platform owner's job (AI operations), not shown here."""

from datetime import datetime, time

import streamlit as st
from cc_common import PAGE_ROLES, ROLES, current_role, footer, page_setup, ui
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    access_issues,
    dollar_defaults,
    load_insights,  # noqa: E402
    notes_meta,
    revenue_at_risk,
    safety_demo_as_of,
    safety_summary,
    territory_of,
    value_protected,
)

from pfna.insights import latest_run

role = current_role()
page_setup(
    "Overview",
    f"Signed in as {ROLES[role]}. Start with what needs action, then open your pages.",
    section="PFNA Field Insights Hub",
)

# One "today" for every page, the same day as the Rep Assistant (Candis, Dec 11): Mon Apr 13, or the
# day of the newest live note. Safety numbers use the queue's clock; other data is as of that evening.
SAFETY_DAY = safety_demo_as_of()
END = datetime.combine(SAFETY_DAY.date(), time(23, 59))
SAFE = safety_summary(SAFETY_DAY)  # the same numbers the Safety queue and Field leadership show
DAY_LABEL = f"{SAFETY_DAY:%a %b} {SAFETY_DAY.day}"
run_dir = latest_run(INSIGHTS_RUNS)
ins = load_insights(run_dir) if run_dir else None


def _kpis() -> None:
    """Mentor, Dec 4: what a business stakeholder wants first: records, safety, dollars.
    Drug safety sees safety numbers only: commercial figures are not their business."""
    from pfna import crm

    sf = SAFE
    on_time = f"{sf['on_time']} of {sf['judged']}" if sf["judged"] else "–"
    if role == "drug_safety":
        with ui.card("ov-kpis"):
            k = st.columns(4)
            k[0].metric("Open items", sf["open"], help="Waiting for a drug safety decision.")
            k[1].metric("Due soon", sf["in_window"], help="Inside the one-business-day window.")
            k[2].metric("Reached drug safety on time",
                        f"{sf['reached_on_time']} of {sf['reach_judged']}" if sf["reach_judged"] else "–",
                        help="Within one business day of the rep hearing it, by the rep's forward or by "
                             "drug safety taking it in from the assistant's flag.")  # fmt: skip
            k[3].metric("Caught only by the assistant", sf["caught"],
                        help="Reports the rep never forwarded that reached drug safety through the "
                             "assistant's flag.")  # fmt: skip
            st.caption(f"As of {DAY_LABEL}. Open the Safety queue to work the items.")
        return
    n_hist = sum(1 for n in notes_meta().values() if (n.get("available_at") or n.get(
        "occurred_at") or "") <= END.isoformat())  # fmt: skip
    n_live = len(crm.live_notes())
    d = dollar_defaults()
    value, rate = float(d["value_per_patient_usd"]), float(d["abandon_rate"])
    n_open = n_resolved = 0
    if ins:
        issues = access_issues(ins, as_of=END, territories=territory_of(END))
        n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
        n_resolved = sum(1 for i in issues if i.status == "resolved_per_office")
    with ui.card("ov-kpis"):
        k = st.columns(4)
        k[0].metric(
            "Call records",
            f"{n_hist + n_live}",
            help="Pilot notes known by today, plus live notes.",
        )
        k[1].metric(
            "Safety reports forwarded on time",
            on_time,
            f"{sf['never']} never forwarded by the rep, {sf['caught']} of them caught by the "
            f"assistant · {sf['in_window']} due today",
            delta_color="off",
            help="Reps forward potential safety information within one business day. Counted once a "
            "deadline has passed. A report the rep never forwarded still reaches drug safety through "
            "the assistant's flag. Counts only: case details stay with drug safety.",
        )
        k[2].metric("Revenue at risk", f"${revenue_at_risk(n_open, rate, value):,.0f}",
                    f"{n_open} open access issues", delta_color="off")  # fmt: skip
        k[3].metric("Value protected", f"${value_protected(n_resolved, rate, value):,.0f}",
                    f"{n_resolved} resolved per office", delta_color="off")  # fmt: skip
        st.caption(
            f"As of {DAY_LABEL}, the same day as the Rep Assistant. Dollar figures are estimates: open "
            f"access issues × {rate:.0%} chance a patient never starts × ${value / 1000:,.0f}k lifetime "
            "value per patient (list price). The pilot notes include more safety cases than real field "
            "notes (about 1 in 100) so the safety workflow can be shown."
        )


def _actions() -> list[tuple[str, str, str]]:
    """'What to act on': (page key, text, page path). Only items the role may open."""

    out = []
    # Same numbers as the Safety queue on the same day.
    parts = []
    if SAFE["in_window"]:
        parts.append(f"{SAFE['in_window']} report(s) due within one business day")
    if SAFE["past_target"]:
        parts.append(f"{SAFE['past_target']} past target")
    if SAFE["waiting_on_rep"]:
        parts.append(f"{SAFE['waiting_on_rep']} waiting on the rep's details")
    if SAFE["decide"]:
        parts.append(f"{SAFE['decide']} for a person to decide")
    if parts:
        out.append((
            "drug_safety",
            f"**Drug safety, {DAY_LABEL}:** " + "; ".join(parts) + ".",
            "pages/3_Drug_safety_queue.py",
        ))  # fmt: skip
    if ins:
        d = dollar_defaults()
        per = float(d["abandon_rate"]) * float(d["value_per_patient_usd"])
        issues = access_issues(ins, as_of=END, territories=territory_of(END))
        by_t: dict[str, int] = {}
        for i in issues:
            if i.status in OPEN_STATUSES:
                by_t[i.territory] = by_t.get(i.territory, 0) + 1
        for t, n in sorted(by_t.items(), key=lambda x: -x[1])[:2]:
            out.append((
                "field_leadership",
                f"**Access support:** {t} has {n} open or unknown access issue(s), about "
                f"${n * per:,.0f} at risk. Send the access & reimbursement contact there first.",
                "pages/2_Field_leadership.py",
            ))  # fmt: skip
    from pfna.insights import Threshold

    g = _grow(Threshold())
    if g and g["kisqali_new_share"] is not None:
        out.append((
            "brand_insights",
            f"**Grow segment:** {g['doctors']} doctors write {g['volume_share']:.0%} of CDK4/6 "
            f"prescriptions; Kisqali has {g['kisqali_new_share']:.0%} of their new patients. "
            "See what reps hear from them and where support should go (Brand insights → HCP "
            "segments).",
            "pages/1_Brand_insights.py",
        ))  # fmt: skip
    return [a for a in out if role in PAGE_ROLES[a[0]]]


def _safety() -> str:
    return f"{SAFE['open']} open · {SAFE['in_window']} due today ({DAY_LABEL})"


def _access() -> str:
    if not ins:
        return "Field insights not ready yet"
    issues = access_issues(ins, as_of=END, territories=territory_of(END))
    n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
    return f"{n_open} open or unknown access issues ({DAY_LABEL})"


def _brand() -> str:
    if not ins:
        return "Field insights not ready yet"
    known = [t for t in ins["themes"] if (t.get("available_at") or "") <= END.isoformat()]
    return f"{len(known)} topic mentions in notes known by {DAY_LABEL}"


def _grow(threshold) -> dict | None:
    if not ins:
        return None
    from cc_data import segment_summary

    rows = segment_summary(END, ins, threshold)["segments"]
    return next((r for r in rows if r["segment"] == "Grow"), None)


CARDS = [
    ("drug_safety", "pages/3_Drug_safety_queue.py", "Safety queue",
     "Is each field-sourced report complete and forwarded on time?", _safety),
    ("field_leadership", "pages/2_Field_leadership.py", "Field leadership",
     "Where should access support go first, next to each territory's goal gap?", _access),
    ("brand_insights", "pages/1_Brand_insights.py", "Brand insights",
     "What do doctors keep raising, and which groups of doctors hold the opportunity (HCP "
     "segments)?", _brand),
]  # fmt: skip

try:
    _kpis()
except Exception:  # noqa: BLE001 - a missing file must not break the landing page
    st.info("Headline numbers are not available right now. The pages below still work.")

st.subheader("What to act on")
try:
    acts = _actions()
except Exception:  # noqa: BLE001
    acts = []
if acts:
    for _key, text, path in acts:
        c1, c2 = st.columns([5, 1], vertical_alignment="center")
        c1.markdown(text)
        c2.page_link(path, label="Open", icon=":material/arrow_forward:")
else:
    st.success("Nothing needs action for your role right now.")

st.subheader("Your pages")
mine = [c for c in CARDS if role in PAGE_ROLES[c[0]]]
for start in range(0, len(mine), 3):
    cols = st.columns(3)
    for col, (key, path, title, question, headline) in zip(
        cols, mine[start : start + 3], strict=False
    ):
        with col, ui.card(f"ov-{key}"):
            st.markdown(f"**{title}**")
            st.caption(question)
            if headline:
                try:
                    st.markdown(ui.chip(headline(), "gray"), unsafe_allow_html=True)
                except Exception:  # noqa: BLE001 - a missing file must not break the landing page
                    st.caption("Number unavailable.")
            st.page_link(path, label="Open", icon=":material/arrow_forward:")

st.caption(
    "Back office only. Field reps use the separate Rep Assistant and cannot sign in here. "
    "Managers and brand teams never see note text."
)
footer()
