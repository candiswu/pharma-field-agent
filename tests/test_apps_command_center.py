"""Command Center integration (apps-integration): goal gap from the data spine, Quality (C5) and
Lineage (C6) pages. No model calls; reads only saved files."""

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app/command_center"
sys.path.insert(0, str(APP))

import cc_data  # noqa: E402

END = datetime(2026, 6, 30, 23, 59)


def _page(name, role="admin"):
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "pages" / name), default_timeout=60)
    at.session_state["cc_role"] = role
    at.session_state["cc_user"] = "test"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _overview(role):
    """The landing page runs inside Home.py's navigation (it uses page links)."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "Home.py"), default_timeout=90)
    at.session_state["cc_role"] = role
    at.session_state["cc_user"] = "test"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def _text(at) -> str:
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption]
    parts += [str(e.value) for e in (*at.error, *at.warning, *at.success, *at.info)]
    parts += [c.value for c in at.code]
    return " ".join(parts)


# ---------- field leadership: territory and goal gap from the data spine ----------


def test_territory_comes_from_data_spine_alignment():
    t = cc_data.territory_of(END)
    assert t["H003"] == "Manhattan"  # Kira's old file had H003 in North; realigned by rep
    assert t["S03"] == "Manhattan"  # site-level notes map through their site
    assert cc_data.territory_of(datetime(2025, 12, 1)) == {}  # alignment not published yet


def test_goal_gap_is_as_of_and_lagged():
    rows = cc_data.goal_gap(END)
    june = [r for r in rows if r["month"] == "2026-06"]
    assert june and all(r["actual"] is None for r in june)  # June Rx not published by Jun 30
    may = {r["territory_id"]: r for r in rows if r["month"] == "2026-05"}
    # approved_v5 + brand_v5 incl. plan-only targets, ctx_v3 forecast (projected decimals, S026): May, North
    # goals recalibrated Dec 11 (district ~97% of goal year to date)
    assert may["T01"]["goal"] == 27 and may["T01"]["actual"] == pytest.approx(21.3)
    assert may["T01"]["gap"] == pytest.approx(-5.7)
    early = cc_data.goal_gap(datetime(2026, 2, 1))
    assert {r["cycle"] for r in early} == {"2026-Q1"}  # Q2 goals invisible before Mar 16


def test_goals_sum_to_district_forecast():
    by_month: dict[str, int] = {}
    for r in cc_data.goal_gap(END):
        by_month[r["month"]] = by_month.get(r["month"], 0) + r["goal"]
    # ctx_v3 forecast (district_forecast_by_set; 9 territories; recalibrated Dec 11)
    assert by_month["2026-01"] == 107 and by_month["2026-06"] == 118


def test_access_issue_territory_uses_alignment():
    from pfna.insights import latest_run, load_run

    run_dir = latest_run(cc_data.INSIGHTS_RUNS)
    if run_dir is None:
        pytest.skip("no insights run saved")
    terr = cc_data.territory_of(END)
    issues = cc_data.access_issues(load_run(run_dir), as_of=END, territories=terr)
    for i in issues:
        assert i.territory == (terr.get(i.hcp_id) or terr.get(i.site_id, "unassigned"))


def test_field_leadership_shows_goal_gap_not_rep_ranking():
    if not any(cc_data.INSIGHTS_RUNS.glob("*/manifest.json")):
        pytest.skip("no insights run saved")
    at = _page("2_Field_leadership.py", role="field_leadership")
    text = _text(at)
    # One territory scorecard carries the quarter's gap to goal (Dec 11: merged tables)
    assert any("Gap to goal QTD" in df.value.columns for df in at.dataframe)
    assert "not ranked" in text
    assert "R01" not in text and "R02" not in text  # territories, never rep IDs


# ---------- quality (C5) ----------


def test_eval_gate_status_reproduces_committed_report():
    g = cc_data.eval_gate_status()
    assert g["available"] and g["passed"]
    assert "re-checked" in g["how"]
    report = (ROOT / "runs/eval_gate/REPORT.md").read_text()
    for line in g["lines"]:
        assert line in report


def test_scores_by_version_one_row_per_split_and_version():
    rows = cc_data.scores_by_version()
    keys = [(r["split"], r["prompt_version"]) for r in rows]
    assert len(keys) == len(set(keys))
    assert ("heldout", "v9") in keys and ("dev", "v11") in keys


def _refused(at) -> bool:
    return any("isn't part of your view" in i.value for i in at.info)


def test_three_personas_map_old_accounts_and_refuse_reps():
    """Candis, Dec 11: Leadership and Drug safety are the demo logins; Admin is internal."""
    import cc_common

    assert set(cc_common.ROLES) == {"leadership", "drug_safety", "admin"}
    for old, new in {"brand": "leadership", "field_leadership": "leadership",
                     "ai_ops": "admin", "data_review": "admin", "drug_safety": "drug_safety",
                     "admin": "admin"}.items():  # fmt: skip
        assert cc_common.persona(old) == new
    for blocked in ("rep", "field_rep", "sales_rep", "nobody", None):
        assert cc_common.persona(blocked) is None
    pr = cc_common.PAGE_ROLES
    leadership = {k for k, v in pr.items() if "leadership" in v}
    assert leadership == {"brand_insights", "field_leadership"}  # segments are a Brand insights tab
    assert {k for k, v in pr.items() if "drug_safety" in v} == {"drug_safety"}
    assert all("admin" in v for v in pr.values())


def test_leadership_never_opens_safety_case_details():
    """Candis, Dec 11: commercial/drug-safety firewall. Leaders see counts, never the cases."""
    assert _refused(_page("3_Drug_safety_queue.py", role="field_leadership"))
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    assert "Sign out" in [b.label for b in at.button]


def test_platform_pages_are_gone():
    """Candis, Dec 11: data review, cost, quality, lineage and about are backend or presentation
    material, not pages in the business app."""
    pages = {p.name for p in (APP / "pages").glob("*.py")}
    assert pages == {"1_Brand_insights.py", "2_Field_leadership.py", "3_Drug_safety_queue.py"}


# ---------- lineage (C6) ----------


def test_every_cited_source_exists_in_register():
    sources = cc_data.source_register()
    for _, path in cc_data.LINEAGE_FILES:
        for r in cc_data.rules_lineage(path):
            for sid in r["sources"]:
                assert sid in sources, f"{path.name}:{r['rule']} cites unknown {sid}"


def test_proposed_rules_are_flagged():
    rows = {r["rule"]: r for r in cc_data.rules_lineage(ROOT / "config/territory_rules.yaml")}
    assert rows["market_potential_index"]["basis"] == "PROPOSED (not agreed)"
    assert "PROPOSED-A#T8" in rows["market_potential_index"]["proposed"]
    brand = {r["rule"]: r for r in cc_data.rules_lineage(ROOT / "config/brand_rules.yaml")}
    assert brand["measures.nbrx"]["sources"] == ["S025"]
    assert brand["measures.nbrx"]["basis"] == "sourced"


def test_open_assumption_is_flagged():
    a = cc_data.assumptions()
    open_a = {k for k, v in a.items() if not v["status"].lower().startswith("confirmed")}
    assert "A13" in open_a and "A7" not in open_a
    rows = {r["rule"]: r for r in cc_data.rules_lineage(ROOT / "config/brand_rules.yaml", open_a)}
    assert rows["lag_days"]["basis"] == "open assumption"


def test_research_note_citations_resolve():
    rn = cc_data.research_notes()
    for _, path in cc_data.LINEAGE_FILES:
        for r in cc_data.rules_lineage(path):
            for key in r["research_notes"]:
                assert key in rn, f"{path.name}:{r['rule']} cites {key}, not in research notes"


# ---------- cc-polish: drug-safety queue shows both independent checks ----------

P, U, N = "potential_safety_information", "unclear_review_needed", "none_detected"


def _run(result=None, status="complete"):
    return {
        "mode": "post_interaction",
        "status": status,
        "result": {"safety": {"result": result}} if result else None,
        "_batch": "b",
    }


def _screen(result, status="complete", rules=None, clf=None):
    return {
        "note_id": "X",
        "status": status,
        "result": result,
        "disagreement": rules != clf,
        "rules": {"result": rules or result, "reason": "r", "excerpts": []},
        "classifier": {"status": status, "result": clf or result, "excerpts": []},
        "_split": "dev",
    }


@pytest.mark.parametrize(
    "main, screen, decision, disagree",
    [
        (N, _screen(P, rules=P, clf=P), U, True),  # one flags, one doesn't -> a person decides
        (P, _screen(N), U, True),
        (P, _screen(U, rules=P, clf=N), P, False),  # both flag, different level -> higher
        (N, _screen(N), N, False),
        ("incomplete", _screen(N), "incomplete", False),  # failure is never "no concern"
        (N, _screen(None, status="incomplete", rules=N, clf=None), "incomplete", False),
    ],
)
def test_dual_check_decision(main, screen, decision, disagree):
    runs = {"H003-post-N03": _run(None, "incomplete") if main == "incomplete" else _run(main)}
    row = next(
        r for r in cc_data.dual_check(runs, {"H003-N03": screen}) if r["note_id"] == "H003-N03"
    )
    assert row["decision"] == decision
    assert row["checks_disagree"] is disagree
    assert row["needs_review"] is (decision != N)


def test_dual_check_partial_when_main_not_run():
    row = cc_data.dual_check({}, {"H003-N03": _screen(N)})[0]
    assert row["partial"] and row["main"] == "not run" and row["decision"] == N


def test_dual_check_on_saved_runs_covers_every_note():
    rows = cc_data.dual_check(cc_data.latest_case_runs())
    assert len(rows) == len(cc_data.notes_meta())
    by = {r["note_id"]: r for r in rows}
    assert by["N01"]["main"] != "not run"  # H001 notes carry no HCP prefix
    # held-out: rules over-flag an education question; main agent and small model say none
    assert by["H006-N01"]["decision"] == U and by["H006-N01"]["fired"] == ["keyword rules"]


def test_screen_notes_never_carry_answer_key_fields():
    for d in cc_data.screen_notes().values():
        assert "expected" not in json.dumps(d)


# ---------- S1: the safety queue is a worklist sorted by deadline ----------

MAY5 = datetime(2026, 5, 5, 9, 0)


def test_safety_worklist_puts_open_items_first_then_closed():
    # Without drug safety's intake decisions: the raw queue.
    w = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), MAY5, triage={})
    rank = {"overdue": 0, "due": 1, "asked_rep": 2, "review": 3, "incomplete": 4, "no_log": 5}
    rank |= {"taken_in": 6, "not_a_report": 7}
    states = [rank[i["state"]] for i in w]
    assert states == sorted(states)
    overdue = [i for i in w if i["state"] == "overdue"]
    # possible serious outcomes first (mentor review, Dec 11), then the oldest deadline
    order = [(not i["serious_words"], i["due"]) for i in overdue]
    assert order == sorted(order)
    by_key = {i["key"]: i for i in w}
    assert by_key["H006-N03"]["state"] == "overdue"  # no forward logged by May 5
    # A44: the rep's report doesn't close itself; it waits for drug safety's intake decision.
    assert by_key["H003-N03"]["rep_forward"] == "on_time"
    assert by_key["H003-N03"]["state"] in cc_data.OPEN_SAFETY_STATES
    assert by_key["H006-N01"]["state"] == "review"  # only the second check flagged it


def test_safety_worklist_is_as_of_and_never_calls_missing_logs_missed():
    runs, screens = cc_data.latest_case_runs(), cc_data.screen_notes()
    early = {i["key"] for i in cc_data.safety_worklist(runs, screens, datetime(2026, 3, 1))}
    assert "H006-N03" not in early and "H003-N03" not in early  # not known yet on Mar 1
    for i in cc_data.safety_worklist(runs, screens, MAY5):
        if i["key"] not in cc_data.notes_meta():
            assert i["state"] in ("no_log", "review", "incomplete")  # unknown, never "missed"


def test_safety_worklist_deadline_is_next_business_day():
    w = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), MAY5)
    for i in w:
        if i.get("due") and i.get("learned_at"):
            assert i["due"].date() > i["learned_at"].date()
            assert i["due"].weekday() < 5


def test_safety_demo_day_rep_is_late_but_drug_safety_took_it_in():
    """Candis, Dec 11: the rep's forward is a few days late on the demo day, but the report reached
    drug safety within one business day through the assistant's flag (A41 seed)."""
    if cc_data.crm.live_notes():
        pytest.skip("a live note moves the demo clock")
    day = datetime(2026, 4, 13, 9, 0)  # the old demo day (now Jun 29): the rule still holds there
    w = {
        i["key"]: i
        for i in cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), day)
    }
    for key in ("H006-N03", "H045-N03"):
        assert w[key]["rep_forward"] == "never"
        assert (day.date() - w[key]["due"].date()).days == 4  # due Thu Apr 9, now Mon
        assert w[key]["state"] == "taken_in" and w[key]["reached_at"] <= w[key]["due"]


def test_no_report_waits_weeks_for_drug_safety():
    """Candis, Dec 11: nothing should sit for 47-74 days. Every seeded intake decision falls within
    one business day of the rep hearing it, and nothing old is open on the demo day."""
    s = cc_data.safety_summary(cc_data.safety_demo_as_of())
    assert s["reached_on_time"] == s["reach_judged"]
    assert not [i for i in s["items"] if i["state"] in ("overdue", "review") and not i.get("live")]


def test_safety_page_is_a_worklist_with_missing_elements():
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    text = _text(at)
    assert "Nothing waiting" in text  # before a live note, drug safety has taken everything in
    assert "reached drug safety only through the assistant's flag" in text
    table = next(df.value for df in at.dataframe if "Why the rep may have missed it" in df.value)
    assert "the speaker wasn't identified" in " ".join(table["Why the rep may have missed it"])
    assert "eval case" not in text and "Pathway:" not in text
    assert "Two independent checks per note" not in [s.value for s in at.subheader]
    assert not any("TRx" in str(df.value.columns.tolist()) for df in at.dataframe)  # no Rx here


def test_field_leadership_has_no_sliders_and_readable_columns():
    if not any(cc_data.INSIGHTS_RUNS.glob("*/manifest.json")):
        pytest.skip("no insights run saved")
    at = _page("2_Field_leadership.py", role="field_leadership")
    assert not at.slider  # L1: fixed A10 values, range stated in text
    assert "The share never picked up ranges" in _text(at)
    cols = " ".join(str(df.value.columns.tolist()) for df in at.dataframe)
    assert "Doctor" in cols and "Days since raised" in cols
    assert "status_source" not in cols and "nbrx_latest" not in cols  # L2


# ---------- cc-polish: rule baseline on the Quality page ----------


def test_baseline_comparison_has_both_splits_and_model_adds():
    comp = cc_data.baseline_comparison()
    top = {r["split"]: r for r in comp if r["check"] == "Passed all automatic checks"}
    assert set(top) == {"dev", "heldout"}
    for r in top.values():
        assert r["model"] > r["rule baseline"]
    # approved_v4 held-out, prompt v15 (answers re-frozen eval-freeze-20261210b, run once Dec 10) vs the rule
    # baseline on the same 105 cases and the same answer key
    assert top["heldout"]["model batch"] == "batch-20261210-220618-heldout-v15"
    assert top["heldout"]["cases"] == "61/105 vs 102/105"


# ---------- cc-polish: RN keys resolve to registered sources ----------


def test_every_rn_key_resolves_to_a_registered_source():
    keymap = cc_data.citation_key_map()
    sources = cc_data.source_register()
    for _, path in cc_data.LINEAGE_FILES:
        for r in cc_data.rules_lineage(path, key_map=keymap):
            assert not r["unresolved_notes"], f"{path.name}:{r['rule']}"
            for sid in r["all_sources"]:
                assert sid in sources, f"{path.name}:{r['rule']} -> {sid}"
    assert keymap["RN1-11"]["sources"] == ["S039"] and "unconfirmed" in keymap["RN1-11"]["note"]


def test_safety_queue_skips_test_bench_runs():
    """Stress-set notes are a test bench: scored, never shown as drug-safety queue items."""
    assert not any(
        d.get("_split") in cc_data.TEST_BENCH_SPLITS for d in cc_data.screen_notes().values()
    )
    assert not any(
        n.startswith("H1") and n[1:4].isdigit() and int(n[1:4]) >= 101
        for n in cc_data.screen_notes()
    )


# ---------- brand performance panel (brand insights): territory Rx trend and CDK4/6 class share ----------
def test_brand_performance_panel_renders():
    at = _page("1_Brand_insights.py")
    assert "Brand performance: NBRx and TRx, Jan–May 2026" in [s.value for s in at.subheader]
    # tiles use the last two PUBLISHED months: Apr–May at the run date (June is out on 07-14, A13)
    assert any(m.label == "TRx (total prescriptions / month)" for m in at.metric)


def test_territory_rx_has_class_share_on_brand_v4():
    path = ROOT / "data/pilot/brand/brand_v4/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v4 not built")
    months = cc_data.territory_rx(path)
    assert len(months) == 6 and all(0 < m["trx_share"] < 1 for m in months)
    assert months[-1]["trx"] > months[0]["trx"]  # stock on a 3-year course still building (S034)


def test_segment_rules():
    assert cc_data.segment_of(0, 0) == "No CDK4/6 starts yet"
    assert cc_data.segment_of(0, 10) == "Not yet prescribing Kisqali"
    assert cc_data.segment_of(6, 10) == "Kisqali-first"
    assert cc_data.segment_of(5, 10) == "Uses both"
    assert cc_data.segment_of(2, 10) == "Mainly abemaciclib"
    # fewer than MIN_CLASS_STARTS class starts: no share-based label (A37)
    assert cc_data.segment_of(1.2, 2) == "Too few starts to judge"
    assert cc_data.segment_of(0, 4.9) == "Too few starts to judge"
    assert cc_data.segment_of(3, 5) == "Kisqali-first"


def test_adoption_segments_counts_and_unknowns():
    rows, no_rx = cc_data.adoption_segments(datetime(2026, 6, 30, 23, 59))
    assert rows and {r["segment"] for r in rows} <= set(cc_data.SEGMENTS)
    assert not any("hcp_id" in r for r in rows)  # counts only, no doctor listed
    # not-reported prescribers in brand_v5 (note doctors + plan-only targets, 9 territories) stay unknown, never zero
    assert sum(no_rx.values()) == 10
    early, _ = cc_data.adoption_segments(datetime(2026, 1, 1))
    # lag: nothing published yet in early January
    assert sum(r["doctors"] for r in early) < sum(r["doctors"] for r in rows)


def test_territory_rx_respects_as_of():
    """No future data on screen: June Rx is published 07-14, so it is invisible on 06-30 (A13)."""
    months = [
        m["month"] for m in cc_data.territory_rx(cc_data.BRAND, datetime(2026, 6, 30, 23, 59))
    ]
    assert months and months[-1] == "2026-05"


def test_safety_summary_counts_never_forwarded_as_late_and_waits_for_the_deadline():
    day = cc_data.safety_demo_as_of()
    s = cc_data.safety_summary(day)
    assert s["judged"] == s["on_time"] + s["late"] + s["never"]
    assert s["never"] >= 4  # the look-back flags count against on time, not left out
    states = {i["state"] for i in s["items"]}
    assert "no_log" not in states or s["judged"] < len(s["items"])  # unknown is never judged


def test_miss_reasons_come_from_the_record():
    by_key = {i["key"]: i for i in cc_data.safety_summary(cc_data.safety_demo_as_of())["items"]}
    assert "the speaker wasn't identified" in by_key["H048-N02"]["miss_reasons"]
    assert (
        "the rep sent a medical information request instead" in by_key["H022-N02"]["miss_reasons"]
    )
    assert by_key["H003-N03"]["miss_reasons"] == []  # forwarded on time: nothing to explain


def test_every_page_shows_the_same_safety_numbers():
    """Overview and Field leadership use one summary on the same day (Candis, Dec 11), live
    reports included."""
    if not any(cc_data.INSIGHTS_RUNS.glob("*/manifest.json")):
        pytest.skip("no insights run saved")
    s = cc_data.safety_summary(datetime(2026, 6, 30, 23, 59))
    rate = f"{s['on_time'] / s['judged']:.0%}"
    ov = {m.label: str(m.value) for m in _overview("leadership").metric}
    fl = {m.label: str(m.value) for m in _page("2_Field_leadership.py", role="leadership").metric}
    assert ov["AE reports forwarded on time"] == rate
    assert fl["AE reports forwarded on time"] == rate


def test_field_execution_prorates_the_current_month():
    mid = {r["territory_id"]: r for r in cc_data.field_execution(datetime(2026, 6, 15, 23, 59))}
    end = {r["territory_id"]: r for r in cc_data.field_execution(datetime(2026, 6, 30, 23, 59))}
    assert mid["T01"]["planned_calls"] < end["T01"]["planned_calls"]


def test_queue_never_shows_a_date_after_today():
    """Candis, Dec 11: a later date made today's live note look 75 days late."""
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    assert at.date_input[0].max == cc_data.demo_day()


def test_rep_report_shows_on_the_drug_safety_card_and_stays_open():
    """A44 (Candis, Dec 11): the rep's report arrives in the queue with its number, time and what
    the rep filled in, and stays open until drug safety takes it in."""
    from pfna import crm

    nid = crm.add_note(rep_id="R01", hcp_id="H006", speaker_role="physician", channel="in_person",
                       text="He said a patient had raised liver enzymes, so he paused the dose.",
                       occurred_at=datetime(2026, 4, 13, 9, 0))  # fmt: skip
    crm.save_ai_result(nid, {
        "status": "complete", "safety_result": "potential_safety_information",
        "recommendation_json": json.dumps({"result": {"safety": {"result": "potential_safety_information"}}}),
        "screen_json": json.dumps({"result": "potential_safety_information"}),
        "tags_json": json.dumps({"note_id": nid}), "tags_status": "complete",
    })  # fmt: skip
    crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 4, 13, 9, 5),
                           details={"event": "raised liver enzymes, dose paused"})  # fmt: skip
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    text = _text(at)
    assert "Report SR-0001 from the rep" in text and "raised liver enzymes, dose paused" in text
    assert any(b.key == f"take-{nid}" for b in at.button)  # still open: drug safety decides


def test_rep_answer_to_drug_safetys_question_shows_on_the_card():
    """Candis, Dec 11 (demo round trip): drug safety asks the rep for details; once the rep sends more,
    the card says so instead of "Waiting on the rep", and drug safety can take it in."""
    from pfna import crm

    nid = crm.add_note(rep_id="R01", hcp_id="H012", speaker_role="physician", channel="in_person",
                       text="He said a patient had a low white blood cell count, so he is holding the dose.",
                       occurred_at=datetime(2026, 6, 29, 0, 1))  # fmt: skip
    crm.save_ai_result(nid, {
        "status": "complete", "safety_result": "potential_safety_information",
        "recommendation_json": json.dumps({"result": {"safety": {"result": "potential_safety_information"}}}),
        "screen_json": json.dumps({"result": "potential_safety_information"}),
        "tags_json": json.dumps({"note_id": nid}), "tags_status": "complete",
    })  # fmt: skip
    crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 29, 0, 2))
    crm.record_triage(
        item_key=nid, decision="asked_rep", at=datetime(2026, 6, 29, 0, 3), by="safety"
    )
    crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 29, 0, 4),
                           details={"patient": "woman, 50s"})  # fmt: skip
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    text = _text(at)
    assert "Rep sent more details" in text and "woman, 50s" in text
    assert any(b.key == f"take-{nid}" for b in at.button)


# ---------- executive view (Kira, Dec 10): arrows coloured by meaning, comparison with last quarter ----------
RED, GREEN, GRAY = 0, 1, 2  # MetricProto.color
NO_INSIGHTS = pytest.mark.skipif(
    not any(cc_data.INSIGHTS_RUNS.glob("*/manifest.json")), reason="no insights run saved"
)
DOWN, UP, NO_ARROW = 0, 1, 2  # MetricProto.direction


def test_quarter_and_month_end_helpers():
    assert cc_data.quarter_start_before(datetime(2026, 6, 30, 23, 59)) == datetime(
        2026, 3, 31, 23, 59
    )
    assert cc_data.quarter_start_before(datetime(2026, 2, 10)) == datetime(2025, 12, 31, 23, 59)
    ends = cc_data.month_ends(datetime(2026, 1, 1), datetime(2026, 6, 30, 23, 59))
    assert (
        len(ends) == 6
        and ends[1] == datetime(2026, 2, 28, 23, 59)
        and ends[-1] == datetime(2026, 6, 30, 23, 59)
    )
    assert cc_data.month_ends(datetime(2026, 1, 1), datetime(2026, 2, 10))[-1] == datetime(
        2026, 2, 10
    )


def test_headline_at_matches_the_overview_rules():
    from pfna.insights import latest_run

    ins = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    end = datetime(2026, 6, 30, 23, 59)
    h = cc_data.headline_at(ins, end)
    issues = cc_data.access_issues(ins, as_of=end, territories=cc_data.territory_of(end))
    assert h["open"] == sum(1 for i in issues if i.status in cc_data.OPEN_STATUSES)
    assert h["safety_on_time"] <= h["safety_judged"] <= h["safety_items"]


@NO_INSIGHTS
def test_overview_arrows_are_coloured_by_meaning_not_sign():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "overview.py"), default_timeout=90)
    at.session_state["cc_role"] = "admin"
    at.session_state["cc_user"] = "test"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    tiles = {m.label: m.proto for m in at.metric}
    risk = tiles["Revenue at risk (est., WAC)"]
    # a rise in revenue at risk is bad news: red, whichever way the arrow points
    assert (risk.direction, risk.color) in ((UP, RED), (DOWN, GREEN), (NO_ARROW, GRAY))
    prot = tiles[
        "Access issues resolved"
    ]  # a count, not "value protected" dollars (final review, Dec 11)
    assert (prot.direction, prot.color) in ((UP, GREEN), (DOWN, RED), (NO_ARROW, GRAY))
    nbrx = tiles["NBRx goal attainment (YTD)"]
    assert (nbrx.direction, nbrx.color) in ((UP, GREEN), (DOWN, RED), (NO_ARROW, GRAY))
    assert "Call records" not in tiles  # activity, not a business result
    # the gray text says only what the arrow compares with (no "better"/"worse" words, Kira, Dec 10)
    for p in (risk, prot, tiles["AE reports forwarded on time"]):
        assert p.delta_description == "vs Mar 31", p.delta_description


@NO_INSIGHTS
@pytest.mark.parametrize("role,sees_platform", [("field_leadership", False), ("admin", False)])
def test_overview_keeps_it_pages_out_of_the_business_view(role, sees_platform):
    """Cost per brief, quality and lineage are for the IT / AI operations team (Kira, Dec 10)."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "overview.py"), default_timeout=90)
    at.session_state["cc_role"] = role
    at.session_state["cc_user"] = "test"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    platform = [e for e in at.expander if e.label.startswith("Platform team")]
    assert bool(platform) == sees_platform
    everywhere = sum("Cost and scale" in m.value for m in at.main.markdown)
    in_platform = sum("Cost and scale" in m.value for e in platform for m in e.markdown)
    assert everywhere == in_platform  # never among the business cards


@NO_INSIGHTS
def test_field_leadership_month_selector_changes_the_numbers():
    """The as-of control must move the data (Kira, Dec 10): Jun and Mar differ, and Q1 shows no arrow
    because its comparison point (Dec 31) is before the pilot."""
    at = _page("2_Field_leadership.py", "field_leadership")
    risk = lambda a: next(m for m in a.metric if m.label == "Revenue at risk (est., WAC)")  # noqa: E731
    jun = risk(at)
    at.segmented_control[0].set_value("Mar").run()
    assert not at.exception
    mar = risk(at)
    assert jun.value != mar.value
    assert jun.delta and not mar.delta


def test_live_access_issue_reaches_field_leadership_tagged():
    """Candis, Dec 11: a note the rep logs and confirms live shows up in leadership's open access
    issues (Kira's dates, as of Jun 30), tagged so it can be found in the oldest-first list."""
    from pfna import crm
    from pfna.insights import latest_run

    run = latest_run(cc_data.INSIGHTS_RUNS)
    if run is None:
        pytest.skip("no insights run saved")
    ins = cc_data.load_insights(run)
    taken = {i.hcp_id for i in cc_data.access_issues(ins, as_of=datetime(2026, 6, 30, 23, 59))}
    meta = next(m for m in cc_data.notes_meta().values()
                if m["hcp_id"] and m["hcp_id"] not in taken and m["speaker_role"] == "physician")  # fmt: skip
    theme = next(th for r in ins["records"] for th in (r.get("extraction") or {}).get("themes", [])
                 if th.get("theme_type") == "access_barrier")  # fmt: skip
    nid = crm.add_note(rep_id=meta["rep_id"], hcp_id=meta["hcp_id"], speaker_role="physician",
                       channel="in_person", text="The office says the prior authorization is stuck again.",
                       occurred_at=datetime(2026, 6, 29, 10, 0))  # fmt: skip
    ext = {"note_id": nid, "access_status_update": None,
           "themes": [{**theme, "speaker_role": "physician", "mentions_earlier_request": False}]}  # fmt: skip
    crm.save_ai_result(nid, {
        "status": "complete", "safety_result": "none_detected",
        "recommendation_json": json.dumps({"result": {"safety": {"result": "none_detected"}}}),
        "screen_json": json.dumps({"result": "none_detected"}),
        "tags_json": json.dumps(ext), "tags_status": "complete",
    })  # fmt: skip
    crm.confirm_note(nid, at=datetime(2026, 6, 29, 10, 5))
    at = _page("2_Field_leadership.py", role="leadership")
    text = _text(at)
    assert "from live calls in the Rep Assistant" in text
    # The live call's place is drawn last on the map, so a busier place next to it can't hide it.
    rows = json.loads(at.get("deck_gl_json_chart")[0].proto.json)["layers"][0]["data"]
    assert "new from a live call" in rows[-1]["new"]


def test_field_leadership_maps_open_access_issues_by_place_in_new_york():
    """Candis, Dec 11 (A42): a map of open access issues by place, under 'Open access issues', so a
    district manager can send access support by area. Counts only: no doctor names in the tooltip."""
    at = _page("2_Field_leadership.py")
    decks = at.get("deck_gl_json_chart")
    assert len(decks) == 1
    spec = json.loads(decks[0].proto.json)
    view = spec["initialViewState"]
    assert 40.4 < view["latitude"] < 41.9 and -74.4 < view["longitude"] < -72.8  # New York
    rows = spec["layers"][0]["data"]
    assert rows and all("open access issue" in r["count"] for r in rows)
    assert not any("Dr." in str(v) for r in rows for v in r.values())  # counts, never doctor names


def test_live_safety_card_shows_a_repeated_quote_once():
    """Dec 11 rehearsal: the main safety check and the second check quoted the same sentence, so the
    live card showed it twice. Same record + one quote inside the other = one quote."""
    ev = [("LIVE-0001", "one of his patients had a low white blood cell count"),
          ("LIVE-0001", "He said one of his patients had a low white blood cell count."),
          ("LIVE-0001", "holding the dose"),
          ("H012-N01", "one of his patients had a low white blood cell count")]  # fmt: skip
    assert cc_data.distinct_quotes(ev) == [ev[0], ev[2], ev[3]]


def test_drug_safety_sees_no_dollars_or_sales_on_the_overview():
    """QA review, Dec 11 (commercial/safety firewall): drug safety's Overview shows the safety tile only."""
    labels = [m.label for m in _overview("drug_safety").metric]
    assert labels == ["AE reports forwarded on time"]
    lead = [m.label for m in _overview("leadership").metric]
    assert "Revenue at risk (est., WAC)" in lead and "AE reports forwarded on time" in lead


def test_revenue_at_risk_is_a_range_from_known_open_to_open_or_unknown():
    """Final review, Dec 11 (mentor + data scientist): unknown issues widen the range, they are not counted as
    known losses; resolved issues are a count with the dollars only in the help text."""
    from pfna.insights import latest_run

    ins = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    h = cc_data.headline_at(ins, END)
    d = cc_data.dollar_defaults()
    rate, value = float(d["abandon_rate"]), float(d["value_per_patient_usd"])
    assert 0 < h["open_known"] <= h["open"] <= h["raised"]
    rng = cc_data.risk_range(h["open_known"], h["open"], rate, value)
    tiles = {m.label: m for m in _overview("leadership").metric}
    assert tiles["Revenue at risk (est., WAC)"].value == rng
    assert tiles["Access issues resolved"].value == f"{h['resolved']} of {h['raised']}"
    assert "Value protected (estimate)" not in tiles


# ---------- mentor review, Dec 11: the queue reads like PV intake ----------


def test_queue_items_carry_day_0_and_day_15():
    """Day 0 = company awareness (the rep heard it); Day 15 = the 21 CFR 314.80 date (S013)."""
    dated = [i for i in cc_data.safety_summary(END)["items"] if i.get("learned_at")]
    assert dated
    for i in dated:
        assert i["day0"] == i["learned_at"]
        assert i["day15"] - i["day0"] == timedelta(days=15)


def test_possible_serious_outcomes_sort_first_within_a_state():
    """Words only (the screen's hospital_death rule): the AI never judges seriousness."""
    items = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), END)
    for a, b in zip(items, items[1:], strict=False):
        if a["state"] == b["state"]:
            assert not (b["serious_words"] and not a["serious_words"]), (a["key"], b["key"])
    assert cc_data._rule_words("She was admitted to the hospital.", "hospital_death") == [
        "admitted"
    ]
    assert cc_data._rule_words("A carton arrived damaged.", "product_complaint") == ["damaged"]
    assert cc_data._rule_words("Routine visit.", "hospital_death") == []


def test_hub_and_live_path_use_the_current_screen_rules():
    """rules-v4 (Proposed A46): the queue reads rescored runs for every note, and a live note is
    screened with the same rules (pfna.live -> screen_note -> rule_screen)."""
    from pfna.safety_screen import RULES_VERSION, ScreenResult

    assert RULES_VERSION == "rules-v4"
    assert {d.get("rules_version") for d in cc_data.screen_notes().values()} == {RULES_VERSION}
    assert ScreenResult.model_fields["rules_version"].default == RULES_VERSION


def test_missed_patient_detail_never_implies_a_name_is_needed():
    """ICH E2D: any patient detail, or the HCP knowing the patient, identifies the patient."""
    r = cc_data.miss_reasons({"key": "X-N01", "speaker_role": "physician",
                              "elements_missing": ["identifiable_patient"]})  # fmt: skip
    assert r and "named" not in " ".join(r) and "age, sex, initials" in r[0]


def test_queue_card_shows_day_0_day_15_and_intake_chips():
    from pfna import crm

    nid = crm.add_note(rep_id="R01", hcp_id="H006", speaker_role="nurse", channel="in_person",
                       text="The nurse said a patient was hospitalized after starting, and one carton "
                       "arrived damaged.", occurred_at=datetime(2026, 4, 13, 9, 0))  # fmt: skip
    crm.save_ai_result(nid, {
        "status": "complete", "safety_result": "potential_safety_information",
        "recommendation_json": json.dumps({"result": {"safety": {"result": "potential_safety_information"}}}),
        "screen_json": json.dumps({"result": "potential_safety_information"}),
        "tags_json": json.dumps({"note_id": nid}), "tags_status": "complete",
    })  # fmt: skip
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    text = _text(at)
    assert "Company aware (Day 0): Apr 13, 2026" in text
    assert "Day 15 if serious and unexpected: Apr 28, 2026" in text
    assert "21 CFR 314.80" in text and "company target, 1 business day" in text
    assert "Possible serious outcome: hospitalized" in text
    assert "Product complaint → quality complaint intake" in text


# ---------- reset demo data: platform team (admin) only (Candis, Dec 14) ----------


def _reset_go(at):
    return [b for b in at.sidebar.button if b.label == "Reset now"]


@pytest.mark.parametrize("role", ["leadership", "drug_safety"])
def test_demo_logins_never_see_the_reset(role):
    """leader_demo and safety_demo are the logins on stage: no reset to click by mistake."""
    at = _overview(role)
    assert not _reset_go(at)
    assert "Reset demo data" not in [e.label for e in at.sidebar.expander]


def test_admin_reset_needs_the_tick_box_and_erases_live_calls():
    from cc_common import RESET_CONFIRM

    from pfna import crm

    note = crm.add_note(
        rep_id="R01", hcp_id="H012", speaker_role="physician", channel="in_person",
        text="Practice call to be erased by the reset.", occurred_at=datetime(2026, 6, 29, 10, 0),
    )  # fmt: skip
    assert crm.get_note(note) is not None
    at = _overview("admin")
    (go,) = _reset_go(at)
    assert go.disabled  # a stray click does nothing until the box is ticked
    next(c for c in at.sidebar.checkbox if c.label == RESET_CONFIRM).check().run()
    (go,) = _reset_go(at)
    assert not go.disabled
    go.click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert crm.get_note(note) is None and crm.live_notes() == []
    assert "Demo data reset" in _text(at)
    assert at.session_state["cc_role"] == "admin"  # the admin stays signed in
