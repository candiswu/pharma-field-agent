"""Command Center integration (apps-integration): goal gap from the data spine, Quality (C5) and
Lineage (C6) pages. No model calls; reads only saved files."""

import json
import sys
from datetime import datetime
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


def _text(at) -> str:
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption]
    parts += [str(e.value) for e in (*at.error, *at.warning, *at.success, *at.info)]
    parts += [c.value for c in at.code]
    return " ".join(parts)


# ---------- field leadership: territory and goal gap from the data spine ----------


def test_territory_comes_from_data_spine_alignment():
    t = cc_data.territory_of(END)
    assert t["H003"] == "Central"  # Kira's old file had H003 in North; ctx_v1 realigns by rep
    assert t["S03"] == "Central"  # site-level notes map through their site
    assert cc_data.territory_of(datetime(2025, 12, 1)) == {}  # alignment not published yet


def test_goal_gap_is_as_of_and_lagged():
    rows = cc_data.goal_gap(END)
    june = [r for r in rows if r["month"] == "2026-06"]
    assert june and all(r["actual"] is None for r in june)  # June Rx not published by Jun 30
    may = {r["territory_id"]: r for r in rows if r["month"] == "2026-05"}
    # approved_v5 + brand_v5 incl. plan-only targets, ctx_v3 forecast (projected decimals, S026): May, North
    assert may["T01"]["goal"] == 33 and may["T01"]["actual"] == pytest.approx(21.3)
    assert may["T01"]["gap"] == pytest.approx(-11.7)
    early = cc_data.goal_gap(datetime(2026, 2, 1))
    assert {r["cycle"] for r in early} == {"2026-Q1"}  # Q2 goals invisible before Mar 16


def test_goals_sum_to_district_forecast():
    by_month: dict[str, int] = {}
    for r in cc_data.goal_gap(END):
        by_month[r["month"]] = by_month.get(r["month"], 0) + r["goal"]
    # ctx_v3 forecast (district_forecast_by_set; 9 territories)
    assert by_month["2026-01"] == 130 and by_month["2026-06"] == 144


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
    assert "Goal gap" in " ".join(h.value for h in at.subheader)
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


def test_quality_page_states_heldout_caveat_and_baseline_gap():
    at = _page("5_Quality.py")
    text = _text(at)
    ho = cc_data.safety_screen_scores()["heldout"]
    assert f"{ho['expected_flags']} expected safety flags" in text
    assert "weak evidence" in text
    assert "Gate PASSED" in text


def _refused(at) -> bool:
    return any("isn't part of your view" in i.value for i in at.info)


def test_quality_page_refuses_brand_role():
    at = _page("5_Quality.py", role="brand")
    assert _refused(at)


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
    assert leadership == {"brand_insights", "field_leadership", "drug_safety"}
    assert {k for k, v in pr.items() if "drug_safety" in v} == {"drug_safety"}
    assert all("admin" in v for v in pr.values())


def test_leadership_sees_the_safety_queue_read_only():
    at = _page("3_Drug_safety_queue.py", role="field_leadership")
    assert not _refused(at)
    assert "View only" in _text(at)
    assert [b.label for b in at.button] == ["Sign out"]  # no actions on the queue for anyone
    for page in ("4_AI_operations.py", "8_Field_data_review.py", "7_About.py"):
        assert _refused(_page(page, role="brand")), page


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


def test_lineage_page_is_for_the_platform_owner_only():
    # Mentor, Dec 4: lineage and data quality are not for business users.
    for role in ("brand", "field_leadership", "drug_safety"):
        at = _page("6_Lineage.py", role=role)
        assert _refused(at)
    for role in ("ai_ops", "data_review"):  # both act as the Admin (platform team) persona
        at = _page("6_Lineage.py", role=role)
        assert not at.error and not _refused(at)
    at = _page("6_Lineage.py")
    at.selectbox[0].select("Prescription data (brand_v5)").run()
    text = _text(at)
    title = cc_data.source_register()["S025"]["title"]
    assert title in text  # expanders render their content in AppTest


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


def test_quality_page_shows_both_checks_and_heldout_caveat():
    """Kira S1: the two-check comparison moved from the safety queue to Quality (AI operations)."""
    at = _page("5_Quality.py", role="ai_ops")
    text = _text(at)
    assert "Two independent checks per note" in [s.value for s in at.subheader]
    assert "2 cases with an expected safety flag" in text
    assert any("keyword rules" in str(df.value.columns.tolist()) for df in at.dataframe)


# ---------- S1: the safety queue is a worklist sorted by deadline ----------

MAY5 = datetime(2026, 5, 5, 9, 0)


def test_safety_worklist_puts_overdue_first_then_review_then_forwarded():
    w = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), MAY5)
    rank = {"overdue": 0, "due": 1, "review": 2, "incomplete": 3, "no_log": 4}
    rank |= {"forwarded_late": 5, "forwarded_on_time": 6}
    states = [rank[i["state"]] for i in w]
    assert states == sorted(states)
    overdue = [i for i in w if i["state"] == "overdue"]
    assert [i["due"] for i in overdue] == sorted(i["due"] for i in overdue)  # oldest deadline first
    by_key = {i["key"]: i for i in w}
    assert by_key["H006-N03"]["state"] == "overdue"  # no forward logged by May 5
    assert by_key["H003-N03"]["state"] == "forwarded_on_time"
    assert by_key["H006-N01"]["state"] == "review"  # only the second check flagged it


def test_safety_worklist_is_as_of_and_never_calls_missing_logs_missed():
    runs, screens = cc_data.latest_case_runs(), cc_data.screen_notes()
    early = {i["key"] for i in cc_data.safety_worklist(runs, screens, datetime(2026, 3, 1))}
    assert "H006-N03" not in early and "H003-N03" not in early  # not known yet on Mar 1
    for i in cc_data.safety_worklist(runs, screens, MAY5):
        if i["key"] not in cc_data.notes_meta():
            assert i["state"] in ("no_log", "review", "incomplete")  # unknown, not "overdue"


def test_safety_worklist_deadline_is_next_business_day():
    w = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), MAY5)
    for i in w:
        if i.get("due") and i.get("learned_at"):
            assert i["due"].date() > i["learned_at"].date()
            assert i["due"].weekday() < 5


def test_safety_demo_day_is_apr_13_with_reports_a_few_days_late():
    """Candis, Dec 11: the demo safety example is only a few days past target."""
    if cc_data.crm.live_notes():
        pytest.skip("a live note moves the demo clock")
    day = cc_data.safety_demo_as_of()
    assert day == datetime(2026, 4, 13, 9, 0)
    w = cc_data.safety_worklist(cc_data.latest_case_runs(), cc_data.screen_notes(), day)
    by_key = {i["key"]: i for i in w}
    for key in ("H006-N03", "H045-N03"):
        assert by_key[key]["state"] == "overdue"
        assert (day.date() - by_key[key]["due"].date()).days == 4  # due Thu Apr 9, now Mon


def test_safety_page_is_a_worklist_with_missing_elements():
    at = _page("3_Drug_safety_queue.py", role="drug_safety")
    text = _text(at)
    assert "Past target by 4 days" in text and "Missing:" in text
    assert "Older reports still without a forward on record" in text  # older items stay listed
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
    assert "Doctor" in cols and "Days open" in cols
    assert "status_source" not in cols and "nbrx_latest" not in cols  # L2


# ---------- cc-polish: rule baseline on the Quality page ----------


def test_baseline_comparison_has_both_splits_and_model_adds():
    comp = cc_data.baseline_comparison()
    top = {r["split"]: r for r in comp if r["check"] == "Passed every check"}
    assert set(top) == {"dev", "heldout"}
    for r in top.values():
        assert r["model"] > r["rule baseline"]
    # approved_v4 held-out, prompt v15 (answers re-frozen eval-freeze-20261210b, run once Dec 10) vs the rule
    # baseline on the same 105 cases and the same answer key
    assert top["heldout"]["model batch"] == "batch-20261210-220618-heldout-v15"
    assert top["heldout"]["cases"] == "61/105 vs 102/105"


def test_quality_page_shows_baseline_gap():
    text = _text(_page("5_Quality.py"))
    assert "How much does the model add" in text or "rule-based baseline" in text
    assert "No rule-based baseline has been scored yet" not in text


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


def test_lineage_page_shows_rn_as_source():
    at = _page("6_Lineage.py")
    at.selectbox[0].select("Payers and PA policies (ctx_v3 formulary)").run()
    text = _text(at)
    assert "S039:" in text and "cited as `RN1-11`" in text
    assert "not yet in the source register" not in text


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
    assert "Brand performance: district prescriptions, Jan–May 2026" in [
        s.value for s in at.subheader
    ]
    # tiles use the last two PUBLISHED months: Apr–May at the run date (June is out on 07-14, A13)
    assert any(m.label == "TRx / month · Apr–May" for m in at.metric)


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


def test_safety_on_time_counts_unforwarded_flags_as_late():
    k = cc_data.safety_kpis([
        {"kind": "flag", "forwarded_at": "x", "forwarded_within_24h": True},
        {"kind": "flag", "forwarded_at": None},
    ])  # fmt: skip
    assert k["on_time_rate"] == 0.5


def test_field_execution_prorates_the_current_month():
    mid = {r["territory_id"]: r for r in cc_data.field_execution(datetime(2026, 6, 15, 23, 59))}
    end = {r["territory_id"]: r for r in cc_data.field_execution(datetime(2026, 6, 30, 23, 59))}
    assert mid["T01"]["planned_calls"] < end["T01"]["planned_calls"]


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
    risk = tiles["Revenue at risk (estimate)"]
    # a rise in revenue at risk is bad news: red, whichever way the arrow points
    assert (risk.direction, risk.color) in ((UP, RED), (DOWN, GREEN), (NO_ARROW, GRAY))
    prot = tiles["Value protected (estimate)"]
    assert (prot.direction, prot.color) in ((UP, GREEN), (DOWN, RED), (NO_ARROW, GRAY))
    nbrx = tiles["New patients vs goal (NBRx)"]
    assert (nbrx.direction, nbrx.color) in ((UP, GREEN), (DOWN, RED), (NO_ARROW, GRAY))
    assert "Call records" not in tiles  # activity, not a business result
    # the gray text says only what the arrow compares with (no "better"/"worse" words, Kira, Dec 10)
    for p in (risk, prot, tiles["Safety reports on time"]):
        assert p.delta_description == "vs Mar 31", p.delta_description


@NO_INSIGHTS
@pytest.mark.parametrize("role,sees_platform", [("field_leadership", False), ("admin", True)])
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
    risk = lambda a: next(m for m in a.metric if m.label == "Revenue at risk (estimate)")  # noqa: E731
    jun = risk(at)
    at.segmented_control[0].set_value("Mar").run()
    assert not at.exception
    mar = risk(at)
    assert jun.value != mar.value
    assert jun.delta and not mar.delta
