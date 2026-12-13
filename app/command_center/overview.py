"""Overview: the landing page after sign-in, written for the business: field leadership, brand, drug safety.

Executive feedback (Kira, Dec 10): too much text; arrows colour-coded; and remember who uses it. So the
page shows only business numbers: new patients vs goal, revenue at risk, value protected and safety
reports on time, each against the end of the previous quarter, then what to act on and the business
pages. AI cost, quality, lineage and data review are the IT / AI operations team's pages: they sit in a
separate, collapsed "Platform team" section (or lead the page for a role that has only those).
Method, sources and assumption IDs are folded into "How these numbers are calculated".
"""

from datetime import datetime

import streamlit as st
from cc_common import (
    PAGE_ROLES,
    current_role,
    details,
    footer,
    glossary,
    kpi,
    page_setup,
    ui,
)
from cc_data import (
    INSIGHTS_RUNS,
    OPEN_STATUSES,
    access_issues,
    dollar_defaults,
    goal_gap,
    headline_at,
    latest_case_runs,
    load_insights,
    month_ends,
    quarter_start_before,
    revenue_at_risk,
    risk_range,
    safety_demo_as_of,
    safety_worklist,
    screen_notes,
    territory_of,
    value_protected,
)

from pfna import crm
from pfna.insights import latest_run

role = current_role()
page_setup(
    "Overview",
    "The pilot at a glance, Jan–Jun 2026 (as of Jun 30): the headline numbers, what needs action this week, and "
    "the page that owns each. Arrows compare with Mar 31.",
    section="Field Insights Hub",
)

START = datetime(2026, 1, 1)
END = datetime(2026, 6, 30, 23, 59)  # end of the fictional pilot period
PREV = quarter_start_before(END)  # Mar 31: "vs last quarter"
SAFETY_DAY = (
    safety_demo_as_of()
)  # the safety queue's default clock: Jun 29, or a newer live note's day
run_dir = latest_run(INSIGHTS_RUNS)
ins = load_insights(run_dir) if run_dir else None


@st.cache_data(show_spinner=False)
def _series(run_key: str, n_live: int, n_reviewed: int, crm_v: int = 0) -> list[dict]:
    """Headline numbers at each month end. Cached until the saved run or anything in the CRM changes
    (crm_v also covers safety reports and intake decisions; updates only when data is saved, never on
    a timer)."""
    return [headline_at(ins, w) for w in month_ends(START, END)]


def _attainment(when: datetime) -> float | None:
    """Year-to-date NBRx vs goal, published months only (same basis as Field leadership)."""
    rows = [r for r in goal_gap(when) if r["actual"] is not None and r["actual"] == r["actual"]]
    goal = sum(r["goal"] for r in rows)
    return sum(r["actual"] for r in rows) / goal if goal else None


def _attainment_by_month(when: datetime) -> list[float]:
    by: dict[str, list[float]] = {}
    for r in goal_gap(when):
        if r["actual"] is not None and r["actual"] == r["actual"]:
            g, a = by.setdefault(r["month"], [0.0, 0.0])
            by[r["month"]] = [g + r["goal"], a + r["actual"]]
    return [a / g for _, (g, a) in sorted(by.items()) if g]


def _n(k: int, word: str) -> str:
    """'1 safety report' / '5 safety reports'."""
    return f"{k} {word}{'' if k == 1 else 's'}"


def _money(x: float) -> str:
    """Signed dollars, sign first so the arrow points the right way: +$139,680 / -$69,840."""
    return f"{'+' if x >= 0 else '-'}${abs(x):,.0f}"


def _kpis() -> None:
    d = dollar_defaults()
    value, rate = float(d["value_per_patient_usd"]), float(d["abandon_rate"])
    per = rate * value
    rs = crm.review_summary()
    s = _series(
        str(run_dir), len(crm.live_notes()), sum(rs.get("decisions", {}).values()), crm.version()
    )
    now = s[-1]
    prev = next(h for h in s if h["as_of"] == PREV)
    since = "vs Mar 31"

    # Firewall (QA review, Dec 11): drug safety sees the safety tile only, no dollars or sales.
    biz = role != "drug_safety"
    with ui.card("ov-kpis"):
        k = st.columns(4)
        att_now, att_prev, att_months = (
            _attainment(END),
            _attainment(PREV),
            _attainment_by_month(END),
        )
        if biz and att_now is not None:
            # No earlier value -> no arrow (a missing value is unknown, not 0: "+80 pts" would be invented).
            pts = None if att_prev is None else round(100 * (att_now - att_prev))
            kpi(k[0], "NBRx goal attainment (YTD)", f"{att_now:.0%}", pts,
                None if pts is None else f"{pts:+d} pts", better="up",
                since=since, trend=[100 * a for a in att_months],
                help="New-to-brand patients vs goal, year to date; 100% = on goal. The number incentive pay is "
                     "tied to. Small chart: each month's attainment.")  # fmt: skip
        risk_now, risk_prev = (
            revenue_at_risk(now["open"], rate, value),
            revenue_at_risk(prev["open"], rate, value),
        )
        if biz:
            # A range, not one number (final review, Dec 11): known open issues only, up to all open or
            # unknown. The arrow follows the upper end (same rule as the Mar 31 value).
            rng = risk_range(now["open_known"], now["open"], rate, value)
            kpi(k[1], "Revenue at risk (est., WAC)", rng, risk_now - risk_prev,
                f"{now['open'] - prev['open']:+d} open issues",
                better="down", since=since, trend=[h["open"] * per for h in s],
                help=f"{now['open_known']} known open access issues (handed to the access contact, or the office "
                     f"says still open), up to {now['open']} including {now['open'] - now['open_known']} with no "
                     f"update or an unclear one; × ${per:,.0f} each at list price, before rebates. Lower is "
                     "better.")  # fmt: skip
            # A count, not "value protected" dollars: the office, the access team and the payer did the work.
            kpi(k[2], "Access issues resolved", f"{now['resolved']} of {now['raised']}",
                now["resolved"] - prev["resolved"], f"{now['resolved'] - prev['resolved']:+d}",
                better="up", since=since, trend=[h["resolved"] for h in s],
                help=f"Issues the office reports resolved, of all raised. Value at stake in them: "
                     f"${value_protected(now['resolved'], rate, value):,.0f} at list price; not proof that PFNA "
                     "caused the start.")  # fmt: skip
        if now["on_time_rate"] is not None:
            pts = (
                None
                if prev["on_time_rate"] is None
                else round(100 * (now["on_time_rate"] - prev["on_time_rate"]))
            )
            kpi(k[3 if biz else 0], "AE reports forwarded on time", f"{now['on_time_rate']:.0%}", pts,
                None if pts is None else f"{pts:+d} pts",
                better="up", since=since, trend=[100 * (h["on_time_rate"] or 0) for h in s],
                help=f"{now['safety_on_time']} of {now['safety_judged']} forwarded by the rep within one "
                     "business day (company convention, A4). Target: all of them. The rest still reached drug "
                     "safety through the assistant's flag (Safety queue, Field leadership).")  # fmt: skip

    details(
        "How these numbers are calculated",
        [
            "Pilot period Jan–Jun 2026, as of Jun 30; arrows compare with Mar 31 (end of Q1). Small "
            "charts show each month end.",
            "**New patients vs goal** = new-to-brand patients (NBRx) as a share of goal, year to date, "
            "published months only (about two weeks' lag). Goals = the brand forecast split by territory.",
            f"**Revenue at risk** = access issues × {rate:.0%} × ${value:,.0f}, shown as a range: known open "
            "issues (handed to the access contact, or the office says still open) up to all open or unknown "
            f"(nothing logged since, or an unclear office update). {rate:.0%} of new oral cancer prescriptions "
            f"are never filled within 90 days (S066, applied per open issue, A19); ${value:,.0f} = lifetime value "
            "of one patient at list price, before rebates (A10). A sized opportunity for a pilot to test, not a "
            "forecast.",
            "**Access issues resolved** = issues the office reports resolved, of all raised. An office note "
            'saying "it\'s handled" while issues on different topics are open there resolves none of them '
            '("topic unclear", A19).',
            "**Safety reports on time** = flags the rep forwarded to drug safety within one business "
            "day (company convention, A4) out of all flags due; a flag never forwarded counts as late.",
            "Back office only: reps cannot sign in, and no page shows note text.",
            "Test notes carry more safety cases than real ones on purpose; in real field notes about "
            "1% carry a safety signal (mentor, A35).",
        ]
        if biz
        else [
            "Pilot period Jan–Jun 2026, as of Jun 30; the arrow compares with Mar 31 (end of Q1).",
            "**Safety reports on time** = flags the rep forwarded to drug safety within one business "
            "day (company convention, A4) out of all flags due; a flag never forwarded counts as late.",
            "Sales and dollar figures are not shown to drug safety (commercial/safety firewall).",
        ],
    )


def _actions() -> list[tuple[str, str, str, str, str]]:
    """'What to act on': (page key, urgency, chip tone, text, page path). Only pages the role may open."""
    out = []
    # Same day as the safety queue opens on, so the numbers match after "Open".
    items = safety_worklist(latest_case_runs(), screen_notes(), SAFETY_DAY)
    late = [i for i in items if i["state"] == "overdue"]
    recent = [i for i in late if (SAFETY_DAY - i["due"]).days <= 7]
    review = [i for i in items if i["state"] in ("review", "incomplete")]
    if late:
        lead = (
            f"{_n(len(recent), 'safety report')} from the past week past the 24-hour target"
            + (f" ({len(late) - len(recent)} older also open)" if len(late) > len(recent) else "")
            if recent
            else f"{_n(len(late), 'safety report')} past the 24-hour target"
        )
        out.append(("drug_safety", "Urgent", "red", f"{lead} ({SAFETY_DAY:%b} {SAFETY_DAY.day})",
                    "pages/3_Drug_safety_queue.py"))  # fmt: skip
    if review:
        out.append(("drug_safety", "Review", "amber",
                    f"{_n(len(review), 'possible safety item')} need a person's decision", "pages/3_Drug_safety_queue.py"))  # fmt: skip
    if ins:
        d = dollar_defaults()
        per = float(d["abandon_rate"]) * float(d["value_per_patient_usd"])
        by_t: dict[str, int] = {}
        for i in access_issues(ins, as_of=END, territories=territory_of(END)):
            if i.status in OPEN_STATUSES:
                by_t[i.territory] = by_t.get(i.territory, 0) + 1
        for t, n in sorted(by_t.items(), key=lambda x: -x[1])[:2]:
            out.append(("field_leadership", "This week", "amber",
                        f"{t}: {n} open access issues, up to ${n * per:,.0f} at risk (est.). Send access support",
                        "pages/2_Field_leadership.py"))  # fmt: skip
        # Grow segment (A38, on Brand insights): where the prescription opportunity is, with its open
        # access issues. Same as-of date as the access lines above.
        from cc_data import segment_summary

        from pfna.insights import Threshold

        g = next(
            (
                r
                for r in segment_summary(END, ins, Threshold())["segments"]
                if r["segment"] == "Grow"
            ),
            None,
        )
        if g and g["volume_share"] is not None and g["kisqali_new_share"] is not None:
            out.append(("brand_insights", "Plan", "gray",
                        f"Grow segment: {g['doctors']} doctors write {g['volume_share']:.0%} of CDK4/6 prescriptions; "
                        f"Kisqali has {g['kisqali_new_share']:.0%} of their new patients",
                        "pages/1_Brand_insights.py"))  # fmt: skip
    return [a for a in out if role in PAGE_ROLES[a[0]]]


def _safety() -> str:
    w = safety_worklist(latest_case_runs(), screen_notes(), SAFETY_DAY)
    late = sum(1 for i in w if i["state"] == "overdue")
    due = sum(1 for i in w if i["state"] == "due")
    return f"{late} past target · {due} due today ({SAFETY_DAY:%b} {SAFETY_DAY.day})"


def _access() -> str:
    if not ins:
        return "Field insights not ready yet"
    issues = access_issues(ins, as_of=END, territories=territory_of(END))
    return f"{sum(1 for i in issues if i.status in OPEN_STATUSES)} open access issues"


def _brand() -> str:
    return f"{ins['usage']['notes']} notes analysed" if ins else "Field insights not ready yet"


BUSINESS = [
    ("field_leadership", "pages/2_Field_leadership.py", "Field leadership",
     "District sales leaders: are territories on goal, and where are patient starts at risk?", _access),
    ("brand_insights", "pages/1_Brand_insights.py", "Brand insights",
     "Brand team: are we winning new patients, what is the field hearing, and where to focus?", _brand),
    ("drug_safety", "pages/3_Drug_safety_queue.py", "Safety queue",
     "Drug safety: which field reports need action first, and what is each still missing?", _safety),
]  # fmt: skip
# For the IT / AI operations team (platform owner), not for business users.
PLATFORM: list = []  # platform pages removed for the demo (Candis, SPEC v1.26)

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
    with ui.card("ov-actions"):
        for _key, urgency, tone, text, path in acts:
            c1, c2 = st.columns([6, 1], vertical_alignment="center")
            c1.markdown(f"{ui.chip(urgency, tone)}&nbsp; {ui.e(text)}", unsafe_allow_html=True)
            c2.page_link(path, label="Open", icon=":material/arrow_forward:")
else:
    st.success("Nothing needs action for your role right now.")


def _cards(cards: list, n_cols: int) -> None:
    for start in range(0, len(cards), n_cols):
        cols = st.columns(n_cols)
        for col, (key, path, title, question, headline) in zip(
            cols, cards[start : start + n_cols], strict=False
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


biz = [c for c in BUSINESS if role in PAGE_ROLES[c[0]]]
plat = [c for c in PLATFORM if role in PAGE_ROLES[c[0]]]
if biz:
    st.subheader("Your pages")
    _cards(biz, 3)
    if plat:
        with st.expander(
            "Platform team (IT / AI operations): cost, quality, data review", icon=":material/dns:"
        ):
            _cards(plat, 4)
elif plat:
    st.subheader("Your pages")
    _cards(plat, 4)

glossary(["NBRx", "Goal attainment / IC", "Hub / patient services", "Abandonment",
          "WAC / gross-to-net", "Lifetime value", "Pharmacovigilance (PV)", "Human in the loop"])  # fmt: skip
footer()
