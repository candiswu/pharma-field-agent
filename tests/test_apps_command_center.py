"""Command Center integration (apps-integration): goal gap from the data spine, Quality (C5) and
Lineage (C6) pages. No model calls; reads only saved files."""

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
    assert may["T01"]["goal"] == 21 and may["T01"]["actual"] == 18 and may["T01"]["gap"] == -3
    early = cc_data.goal_gap(datetime(2026, 2, 1))
    assert {r["cycle"] for r in early} == {"2026-Q1"}  # Q2 goals invisible before Mar 16


def test_goals_sum_to_district_forecast():
    by_month: dict[str, int] = {}
    for r in cc_data.goal_gap(END):
        by_month[r["month"]] = by_month.get(r["month"], 0) + r["goal"]
    assert by_month["2026-01"] == 48 and by_month["2026-06"] == 52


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
    if not cc_data.rule_baseline():
        assert "No rule-based baseline has been scored yet" in text
    assert "Gate PASSED" in text


def test_quality_page_refuses_brand_role():
    at = _page("5_Quality.py", role="brand")
    assert any("does not have access" in e.value for e in at.error)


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


def test_lineage_page_shows_source_rows_for_every_role():
    for role in ("brand", "field_leadership", "drug_safety", "ai_ops"):
        at = _page("6_Lineage.py", role=role)
        assert not at.error
    at = _page("6_Lineage.py")
    at.selectbox[0].select("Prescription data (brand_v2)").run()
    text = _text(at)
    title = cc_data.source_register()["S025"]["title"]
    assert title in text  # expanders render their content in AppTest
