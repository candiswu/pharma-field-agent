"""Visit prep (B2): the pre-call brief, ordered for a two-minute read (R4).

Safety first and separate, then up to 3 talking points (with their evidence), then open items (including
anything that arrived after the saved brief, shown inline: R6). Recap, questions and prescriptions
sit below, folded; payer rules only when this doctor has an open access item. Empty sections are
hidden (R5).

Dec 11 (Candis): a doctor with no saved AI prep (only 7 of 46 have one by Apr 13: briefs were made
for the evaluation's dates) gets a prep from the notes themselves: the last visit, a free keyword
safety check of every note, and the open items. No "safety screen not available" dead end.
"""

from __future__ import annotations

from datetime import datetime

import common
import pandas as pd
import pfna_ui as ui
import streamlit as st

from pfna import followups as fu
from pfna.context import context_for_hcp
from pfna.safety_screen import rule_screen
from pfna.schemas import PreCallBrief

ds, plan, runs = common.data()
user = common.current_user()
now = common.decision_at()

ui.header("Visit prep", "What to cover with this doctor, from your own notes.")
hcp_id = common.pick_hcp()
if hcp_id is None:
    st.stop()

try:
    view = fu.brief_view(user["rep_id"], hcp_id, now, ds, plan, runs)
except PermissionError:  # defense in depth: the selector only offers the rep's own HCPs
    st.error("This doctor is not on your call plan.")
    st.stop()

checked = view.checked
brief = checked.result if checked and checked.ok else None
hcp = ds.hcps[hcp_id]
followups = fu.followups_for_hcp(hcp_id, now, ds, runs)

with ui.card("hcp"):
    ui.row(ui.name(hcp["hcp_name"]), ui.meta(f"{hcp['specialty']} · {hcp['site_name']}"))
    if brief is not None:
        st.caption(
            f"Prepared {common.fmt_day(checked.run.decision_at)} from your notes and follow-up log"
        )
    elif checked is None:
        st.caption(
            "Prepared from your notes and follow-up log (no AI visit prep for this doctor yet)"
        )
    # The company's own call plan (mentor review, Dec 11: reps expect their target and frequency from
    # sales operations). A CRM attribute, as published by the decision date: never an AI ranking and
    # never used to order the rep's list (R7).
    hc = context_for_hcp(common.context(), hcp_id=hcp_id, site_id=hcp["site_id"], decision_at=now)
    if hc.plan is not None:
        month = now.strftime("%Y-%m")
        done = sum(
            1 for c in hc.calls if c.hcp_id == hcp_id and c.occurred_at.strftime("%Y-%m") == month
        )
        n = hc.plan.planned_calls_per_month
        st.caption(
            f"Call plan from sales operations ({hc.plan.cycle}): {n} call{'s' if n != 1 else ''} a "
            f"month; {done} logged so far in {now:%B}. The company's plan, not an AI ranking."
        )

notes = sorted(
    (n for n in ds.notes if n.hcp_id == hcp_id and n.available_at <= now),
    key=lambda n: n.occurred_at,
)


def notes_only_prep() -> None:
    """No saved AI prep: the last visit and a free keyword safety check of every note."""
    log = common.safety_decisions()
    hits = [(n, rule_screen(n)) for n in notes]
    hits = [(n, r) for n, r in hits if r.result is not None and r.result.value != "none_detected"]
    open_safety, _ = common.split_safety(
        [i for i in followups.items if i.urgency == fu.Urgency.safety]
    )
    if open_safety:
        st.error(
            f"**Safety:** {len(open_safety)} possible safety report(s) in your notes still need you. "
            "They're listed under Open items below and on Today.",
            icon=":material/health_and_safety:",
        )
    elif hits:
        st.warning(
            f"**Safety:** the keyword check found possible safety words in {len(hits)} of "
            f"{len(notes)} notes. Read them below; if one is about a patient, it goes to drug safety.",
            icon=":material/health_and_safety:",
        )
        for k, (n, r) in enumerate(hits):
            d = log.get(n.note_id)
            status = (
                f"Drug safety took it in on {common.fmt_day(datetime.fromisoformat(d['decided_at']))}."
                if d and d["decision"] == "taken_in"
                else "Drug safety decided it is not a report."
                if d and d["decision"] == "not_a_report"
                else ""
            )
            ui.evidence(
                [{"text": x, "who": common.SPEAKER.get(n.speaker_role.value,
                                                       f"The {n.speaker_role.value.replace('_', ' ')}"),
                  "when": common.fmt_day(n.occurred_at), "full": n.text,
                  "ref": f"record {n.note_id}"} for x in r.excerpts],
                key=f"kw-{k}",
            )  # fmt: skip
            if status:
                st.caption(status)
    else:
        st.info(
            (
                f"**Safety:** the keyword check read all {len(notes)} of your notes about this doctor "
                if notes
                else "**Safety:** there are no notes about this doctor yet, so the keyword check had "
                "nothing to read"
            )
            + " and found no safety words. It's a screening aid, not a clearance: report anything you "
            "hear through your company's drug-safety process.",
            icon=":material/health_and_safety:",
        )
    if notes:
        last = notes[-1]
        st.subheader("Your last visit")
        st.caption(
            f"{common.fmt_day(last.occurred_at)} · {last.channel.replace('_', ' ')} · "
            f"{len(notes)} note(s) on file"
        )
        ui.evidence(
            [{"text": n.text,
              "who": common.SPEAKER.get(n.speaker_role.value,
                                        f"The {n.speaker_role.value.replace('_', ' ')}"),
              "when": common.fmt_day(n.occurred_at)} for n in reversed(notes[-3:])],
            key="last-visit",
        )  # fmt: skip


if brief is None:
    if checked is not None:
        st.warning(
            "This visit prep **didn't pass its checks**, so it isn't shown. That doesn't mean "
            "there's nothing to do: the open items below come straight from your notes."
        )
    notes_only_prep()
else:
    assert isinstance(brief, PreCallBrief)
    # Safety first and separate: a commercial item never replaces it.
    common.show_safety_or_handled(brief.safety, ds, where="records up to the brief date")

    # Mentor, Dec 4: three talking points, and the rep can open the evidence behind them.
    n_points = len(brief.discussion_objectives[:3])
    st.subheader(
        f"{n_points} talking point{'s' if n_points != 1 else ''}" if n_points else "Talking points"
    )
    if brief.discussion_objectives:
        st.markdown(
            "\n".join(
                f"{i}. {common.esc(o)}" for i, o in enumerate(brief.discussion_objectives[:3], 1)
            )
        )
        ev = [e for oi in brief.outstanding_items for e in oi.evidence] + list(brief.recap_evidence)
        if ev:
            st.caption("Where these points come from, word for word:")
            common.show_evidence(common.evidence_views(ev, ds), key="points", show=2)
        st.caption(
            "Use only MLR-approved materials and on-label messages. These points are what to "
            "follow up on, not words to say to the doctor."
        )
    else:
        st.caption("None proposed.")

# Open items: the brief's own, plus anything newer (R6) checked with the same rules as Today.
st.subheader("Open items")
shown_any = False
if brief is not None:
    for n_oi, oi in enumerate(brief.outstanding_items):
        shown_any = True
        status = (
            common.STATUS_LABEL.get(oi.known_status.value, oi.known_status.value)
            if oi.known_status
            else "status unknown"
        )
        with ui.card(f"oi-{n_oi}"):
            ui.row(ui.chip(status, "gray"))
            st.markdown(common.esc(oi.description))
            common.show_evidence(common.evidence_views(oi.evidence, ds), key=f"oi-{n_oi}")
            if oi.uncertainty:
                st.caption(f"Unknown: {oi.uncertainty}")
newer = [i for i in followups.items if i.source == "rule_based"]
_kept, _handled = common.split_safety([i for i in newer if i.urgency == fu.Urgency.safety])
newer = [i for i in newer if i.urgency != fu.Urgency.safety or i in _kept]
since = "New since the brief" if brief is not None else "From your notes"
for n_new, item in enumerate(newer):
    shown_any = True
    if item.urgency == fu.Urgency.safety:  # D2: safety is a banner, never an item row
        st.error(
            f"**Safety** · {since.lower()} · {item.age_days} days  \n{common.esc(item.reason)}  \n"
            "Follow your company's drug-safety process. This is not a sales to-do.",
            icon=":material/health_and_safety:",
        )
        common.show_evidence(item.evidence, key=f"new-safety-{n_new}", show=2)
        continue
    with ui.card(f"new-{n_new}"):
        ui.row(
            ui.chip(since, "amber"),
            # same label as Today (QA review, Dec 11): a patient waiting on access is "Patient access"
            ui.chip("Patient access", "amber")
            if item.urgency != fu.Urgency.awaiting_other_team and common.is_access(item)
            else ui.chip(fu.URGENCY_LABEL[item.urgency], "gray"),
            ui.meta(f"{item.age_days} days"),
        )
        st.markdown(common.esc(item.reason))
        common.show_evidence(item.evidence, key=f"new-{n_new}")
        if item.uncertainty:
            st.caption(f"Unknown: {item.uncertainty}")
if not shown_any:
    st.caption("None documented.")
if brief is not None and view.newer_records and not newer:
    st.caption(
        f"{len(view.newer_records)} record(s) arrived after this brief; none of them opens a new "
        "item by the rules."
    )

if brief is not None:
    common.feedback(f"brief-{checked.run.run_id}", "brief")

# Dec 11 (Candis: "is the background section necessary?"): recap and questions help before a
# visit; payer rules only matter when this doctor has an open access item; the fine print moved to
# the app tour.
has_more = brief is not None or fu.rx_trend(hcp_id, now).points
if has_more:
    st.subheader("Before you go")
if brief is not None:
    with st.expander("Recap of past visits", expanded=False):
        st.markdown(common.esc(brief.recap))
        if brief.recap_evidence:
            st.caption("Evidence")
            common.show_evidence(
                common.evidence_views(brief.recap_evidence, ds), key="recap", show=3
            )
    if brief.clarification_questions:
        with st.expander(f"Questions to clarify ({len(brief.clarification_questions)})"):
            st.markdown("\n".join(f"- {common.esc(q)}" for q in brief.clarification_questions))

access = fu.payer_access(user["rep_id"], hcp_id, now, ds, plan, common.context())
open_access = any(common.is_access(i) for i in followups.items if i.urgency != fu.Urgency.safety)
if access.policies and open_access:
    pa = [p for p in access.policies if p.pa_required and p.in_effect]
    _caps = {"hr": "HR", "her2": "HER2", "ecog": "ECOG", "pa": "PA", "ki67": "Ki-67"}
    themes = sorted(
        {
            " ".join(_caps.get(w, w) for w in c.replace("_", " ").split())
            for p in pa
            for c in p.criteria
        }
    )
    share = f"{access.pa_lives_share:.0%}" if access.pa_lives_share is not None else "some"
    title = f"Payer access · {share} of lives need prior authorization"
    with st.expander(title):
        st.markdown(
            f"In the **{access.region}** payer region, about **{share}** of covered lives are in plans "
            f"that require prior authorization (PA) for {common.product()} today."
            + (f" Common criteria: {', '.join(themes)}." if themes else "")
        )
        rows = []
        for p in access.policies:
            when = "" if p.in_effect else f" from {common.fmt_day(p.effective_from)}"
            rows.append(
                {
                    "Payer": p.payer_name,
                    "Type": p.channel.replace("_", " "),
                    "Share of lives": p.lives_share,
                    "PA": ("PA required" if p.pa_required else "No PA") + when,
                    "Criteria": ", ".join(c.replace("_", " ") for c in p.criteria) or "—",
                    "Approval (months)": p.initial_auth_months,
                    "Specialty pharmacy": {True: "required", False: "no"}.get(
                        p.specialty_pharmacy_required, "—"
                    ),
                }
            )
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            column_config={"Share of lives": st.column_config.NumberColumn(format="percent")},
        )
        st.caption(
            "Plan-level rules only, never a patient's coverage. If the office raises a prior "
            "authorization problem, offer to connect them with the access & reimbursement contact."
        )

trend = fu.rx_trend(hcp_id, now)
# CDK4/6 class total and the competing product by itself (brand_v4 on; A9, mentor S059)
klass = fu.rx_trend(hcp_id, now, measure="class_trx")
abema = fu.rx_trend(hcp_id, now, measure="abemaciclib_trx")
if trend.points:
    with st.expander(f"Prescriptions, for your planning (published data to {trend.as_of_month})"):
        df = pd.DataFrame(trend.points, columns=["month", "Kisqali TRx"]).set_index("month")
        if klass.points:
            c3 = pd.Series(dict(klass.points)).iloc[-3:].sum()
            k3 = df["Kisqali TRx"].iloc[-3:].sum()
            st.metric("Kisqali share of this doctor's CDK4/6 prescriptions, last 3 months",
                      f"{k3 / c3:.0%}" if c3 else "–")  # fmt: skip
            if abema.points:
                df["Abemaciclib TRx"] = pd.Series(dict(abema.points))
            st.line_chart(df, height=180, color=["#5B6B7A", "#9A5B4F"][: len(df.columns)])
        else:
            st.bar_chart(df, height=160, color="#5B6B7A")
        st.caption(
            f"Total prescriptions, {trend.source_label}, published "
            f"{common.fmt_day(trend.published_at)}. Context only: never used to order your work. "
            "For your planning only: don't quote these numbers to the doctor, and a change doesn't "
            "tell you anything about a patient."
            + (
                " The adjuvant CDK4/6 class is Kisqali plus abemaciclib. Use competitor numbers for "
                "planning, never to make comparisons with the doctor."
                if klass.points
                else ""
            )
        )
