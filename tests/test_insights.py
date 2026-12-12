"""Command Center (ROADMAP_V2 C1–C4): insights validation, A14 suppression, page data, app smoke."""

import json
import re
import sys
from datetime import datetime
from pathlib import Path

import pytest

from pfna.insights import (
    Threshold,
    aggregate,
    build_insights_prompt,
    load_prompt,
    notes_available,
    theme_rows,
    validate_extraction,
)
from pfna.retrieval import load_notes
from pfna.schemas import Note

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app/command_center"
sys.path.insert(0, str(APP))

import cc_data  # noqa: E402

NOTE = Note(
    note_id="X-N01",
    hcp_id="H900",
    site_id="S900",
    rep_id="R01",
    speaker_role="coordinator",
    occurred_at="2026-03-01T10:00",
    available_at="2026-03-01T15:00",
    channel="phone",
    text="Coordinator said prior authorization paperwork  for a new patient is taking longer than "
    "expected. Dr. Smith was not on the call.",
)


def out(**theme):
    t = {
        "theme_type": "access_barrier",
        "topic": "prior_authorization",
        "label": "PA paperwork slow",
        "speaker_role": "coordinator",
        "evidence": "prior authorization paperwork for a new patient",
    }
    t.update(theme)
    return json.dumps({"note_id": "X-N01", "themes": [t], "access_status_update": None})


# ---- extraction validation ----


def test_valid_extraction_is_complete_and_whitespace_tolerant():
    rec = validate_extraction(out(), NOTE)
    assert rec.status == "complete", rec.errors
    assert rec.extraction.themes[0].topic == "prior_authorization"


def test_paraphrased_evidence_is_incomplete_not_dropped():
    rec = validate_extraction(out(evidence="PA forms are slow"), NOTE)
    assert rec.status == "incomplete"
    assert rec.extraction is None and rec.raw_output  # raw output kept
    assert any("verbatim" in e for e in rec.errors)


def test_invalid_json_and_unknown_vocab_are_incomplete():
    assert validate_extraction("not json", NOTE).status == "incomplete"
    assert validate_extraction(out(topic="made_up_topic"), NOTE).status == "incomplete"
    assert validate_extraction(out(theme_type="sales_lift"), NOTE).status == "incomplete"


def test_wrong_note_id_is_incomplete():
    raw = out().replace('"X-N01"', '"OTHER"')
    assert validate_extraction(raw, NOTE).status == "incomplete"


def test_status_update_evidence_must_be_verbatim():
    raw = json.loads(out())
    raw["access_status_update"] = {
        "status": "resolved_per_office",
        "speaker_role": "coordinator",
        "evidence": "it was approved",
    }
    assert validate_extraction(json.dumps(raw), NOTE).status == "incomplete"


def test_speaker_shift_to_physician_is_warned():
    rec = validate_extraction(out(speaker_role="physician"), NOTE)
    assert rec.status == "complete" and rec.warnings


def test_prompt_contains_only_the_one_note():
    system, user = build_insights_prompt(NOTE, load_prompt("v1"))
    assert "X-N01" in user and "=== SYSTEM ===" not in system
    assert "Preserve the speaker" in " ".join(system.split())


def test_no_future_notes_selected():
    notes = load_notes(ROOT / "data/pilot/approved_v2/notes.csv")
    cut = datetime(2026, 3, 1)
    assert all(n.available_at <= cut for n in notes_available(notes, cut))
    assert len(notes_available(notes, cut)) < len(notes)


# ---- A14 aggregation ----


def rows(n_notes, n_reps, topic="prior_authorization"):
    return [
        {
            "note_id": f"N{i}",
            "rep_id": f"R{i % n_reps}",
            "hcp_id": f"H{i}",
            "site_id": f"S{i}",
            "theme_type": "access_barrier",
            "topic": topic,
        }
        for i in range(n_notes)
    ]


def test_a14_shows_5_notes_from_3_reps():
    agg = aggregate(rows(5, 3), ["topic"], Threshold())
    assert agg == [
        {"topic": "prior_authorization", "notes": 5, "reps": 3, "hcps": 5, "suppressed": False,
         "secondary": False}
    ]  # fmt: skip


@pytest.mark.parametrize("n_notes,n_reps", [(4, 3), (10, 2)])
def test_a14_suppresses_small_groups_without_counts(n_notes, n_reps):
    (a,) = aggregate(rows(n_notes, n_reps), ["topic"], Threshold())
    assert a["suppressed"] and a["notes"] is None and a["reps"] is None and a["hcps"] is None


def test_two_themes_in_one_note_count_once():
    r = rows(5, 3) + rows(5, 3)  # same note IDs repeated
    (a,) = aggregate(r, ["topic"], Threshold())
    assert a["notes"] == 5


def test_demo_threshold_is_labeled():
    assert Threshold().is_a14 and "A14" in Threshold().describe()
    assert "DEMO" in Threshold(2, 1).describe()


def test_a14_needs_three_different_hcps():
    """A14 revised 2026-12-07: five notes from three reps about only two doctors stay hidden."""
    r = rows(5, 3)
    for i, x in enumerate(r):
        x["hcp_id"] = f"H{i % 2}"
    (a,) = aggregate(r, ["topic"], Threshold())
    assert a["suppressed"] and a["hcps"] is None


def test_demo_view_never_shows_one_reps_theme():
    """A17 revised 2026-12-07: the demo view needs at least two reps and two HCPs."""
    from pfna.insights import DEMO_MIN_HCPS, DEMO_MIN_NOTES, DEMO_MIN_REPS

    demo = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS)
    assert DEMO_MIN_REPS >= 2 and DEMO_MIN_HCPS >= 2 and not demo.is_a14
    (a,) = aggregate(rows(4, 1), ["topic"], demo)
    assert a["suppressed"]


def _cells(month_counts):
    """One theme type, one month per entry; every note from a different rep and HCP."""
    out, i = [], 0
    for month, n in month_counts.items():
        for _ in range(n):
            out.append({"note_id": f"N{i}", "rep_id": f"R{i}", "hcp_id": f"H{i}", "site_id": "S",
                        "theme_type": "access_barrier", "month": month})  # fmt: skip
            i += 1
    return out


def test_one_hidden_cell_gets_a_complementary_cell():
    """A18 revised 2026-12-07: never exactly one hidden cell per theme type (no back-calculation)."""
    agg = aggregate(_cells({"2026-01": 9, "2026-02": 6, "2026-03": 2}), ["theme_type", "month"],
                    Threshold())  # fmt: skip
    by = {a["month"]: a for a in agg}
    assert by["2026-03"]["suppressed"] and not by["2026-03"]["secondary"]
    assert (
        by["2026-02"]["suppressed"]
        and by["2026-02"]["secondary"]
        and by["2026-02"]["notes"] is None
    )
    assert not by["2026-01"]["suppressed"] and by["2026-01"]["notes"] == 9


def test_no_complementary_cell_needed_when_two_are_hidden_or_none():
    for counts in ({"2026-01": 9, "2026-02": 6}, {"2026-01": 9, "2026-02": 2, "2026-03": 1}):
        agg = aggregate(_cells(counts), ["theme_type", "month"], Threshold())
        assert not any(a["secondary"] for a in agg)


def test_theme_rows_skip_incomplete_and_map_site_level_territory():
    site_note = NOTE.model_copy(update={"hcp_id": None})
    ok = validate_extraction(out(), site_note)
    bad = validate_extraction("oops", NOTE.model_copy(update={"note_id": "X-N02"}))
    notes = [site_note, NOTE.model_copy(update={"note_id": "X-N02"})]
    r = theme_rows([ok, bad], notes, {"S900": "North"})
    assert len(r) == 1 and r[0]["territory"] == "North" and r[0]["month"] == "2026-03"


# ---- page data ----


def test_revenue_at_risk_formula():
    assert cc_data.revenue_at_risk(6, 0.18, 100_000) == pytest.approx(108_000)


def test_annual_cost_formula():
    r = cc_data.annual_cost(10, 5, 40, 2, 0.05, 0.01, 0.5)
    assert r["calls_per_year"] == 2000
    assert r["total_usd"] == pytest.approx(2000 * (2 * 0.05 + 0.01 * 0.5))


def test_rx_respects_available_at():
    _, month_jan = cc_data.rx_as_of(datetime(2026, 2, 13))
    _, month_feb = cc_data.rx_as_of(datetime(2026, 2, 15))
    assert month_jan is None and month_feb == "2026-01"


def test_incomplete_recommendation_run_is_queued_for_review():
    runs = {
        "H900-post-N01": {
            "status": "incomplete",
            "result": None,
            "hcp_id": "H900",
            "mode": "post_interaction",
            "_batch": "batch-x",
            "validation_errors": ["schema"],
        }
    }
    (item,) = cc_data.safety_queue(runs)
    assert item["kind"] == "incomplete" and "manual review" in item["result"]


def test_access_status_comes_only_from_records():
    insights = {
        "themes": [
            {
                "note_id": "H005-N02",
                "theme_type": "access_barrier",
                "topic": "patient_out_of_pocket_cost",
                "mentions_earlier_request": False,
                "territory": "Central",
            }
        ],
        "records": [],
    }
    (issue,) = cc_data.access_issues(insights)
    assert issue.status == "no_followup_logged"  # unknown, not "dropped" or "resolved"


def _theme(note_id: str, topic: str) -> dict:
    return {"note_id": note_id, "theme_type": "access_barrier", "topic": topic,
            "mentions_earlier_request": False, "territory": "South"}  # fmt: skip


def test_same_open_access_issue_is_counted_once():
    # approved_v3 H019: one prior authorization; N03 and N04 talk about it again while it is open.
    ins = {
        "themes": [_theme(f"H019-N0{i}", "prior_authorization") for i in (1, 3, 4)],
        "records": [],
    }
    (issue,) = cc_data.access_issues(ins)
    assert issue.note_id == "H019-N01" and issue.also_raised_in == ["H019-N03", "H019-N04"]


def test_different_access_topics_at_one_office_stay_separate():
    # H005: out-of-pocket cost (N02) and support paperwork (N03); never assume the same patient.
    ins = {"themes": [_theme("H005-N02", "patient_out_of_pocket_cost"),
                      _theme("H005-N03", "support_program_paperwork")], "records": []}  # fmt: skip
    assert [i.note_id for i in cc_data.access_issues(ins)] == ["H005-N02", "H005-N03"]


def test_same_topic_after_resolution_is_a_new_issue():
    # H035-N03 (physician) reports the coverage resolved; a later same-topic request is new.
    rec = {"note_id": "H035-N03", "status": "complete",
           "extraction": {"access_status_update": {"status": "resolved_per_office",
                                                   "speaker_role": "physician"}}}  # fmt: skip
    ins = {"themes": [_theme("H035-N01", "coverage_process"), _theme("H035-N04", "coverage_process")],
           "records": [rec]}  # fmt: skip
    assert [i.note_id for i in cc_data.access_issues(ins)] == ["H035-N01", "H035-N04"]


def _resolved_by(note_id: str, speaker: str = "physician") -> dict:
    return {"note_id": note_id, "status": "complete",
            "extraction": {"access_status_update": {"status": "resolved_per_office",
                                                    "speaker_role": speaker}}}  # fmt: skip


def test_one_resolved_note_never_closes_issues_with_different_topics():
    """Cautious rule (Dec 11): H039-N03 "the pharmacy issue got handled, she thinks" carries no topic, and two
    issues with different topics are open there, so neither counts as resolved: both stay open as unclear."""
    ins = {"themes": [_theme("H039-N01", "specialty_pharmacy"), _theme("H039-N02", "other_access")],
           "records": [_resolved_by("H039-N03")]}  # fmt: skip
    issues = cc_data.access_issues(ins)
    assert [i.status for i in issues] == ["office_update_topic_unclear"] * 2
    assert all(i.status in cc_data.OPEN_STATUSES for i in issues)
    assert issues[0].status_source == "H039-N03 (physician)"


def test_one_resolved_note_still_closes_a_single_open_issue():
    ins = {
        "themes": [_theme("H035-N01", "coverage_process")],
        "records": [_resolved_by("H035-N03")],
    }
    (issue,) = cc_data.access_issues(ins)
    assert issue.status == "resolved_per_office"


# ---- isolation and app smoke ----


def test_command_center_never_reads_eval_or_scenarios():
    pattern = re.compile(r"""["'/]\s*(eval|scenarios)(/|["'])""")
    files = [*APP.rglob("*.py"), ROOT / "src/pfna/insights.py"]
    for path in files:
        assert not pattern.search(path.read_text()), f"{path} references eval/ or scenarios/"


def test_every_page_has_footer_and_who_line():
    # Home.py is now only the role-based router (and sign-in, which has its own footer); the
    # landing content moved to overview.py.
    assert "footer()" in (APP / "Home.py").read_text()
    for page in [APP / "overview.py", *sorted((APP / "pages").glob("*.py"))]:
        src = page.read_text()
        assert "footer()" in src and "page_setup(" in src, page.name


def test_rep_role_is_refused(monkeypatch):
    import cc_common

    users = {"r": {"password": "x", "role": "rep"}, "b": {"password": "y", "role": "brand"}}
    monkeypatch.setattr(cc_common, "_users", lambda: users)
    assert cc_common.check_login("r", "x") is None
    assert cc_common.check_login("b", "wrong") is None
    assert cc_common.check_login("b", "y") == "leadership"  # old brand accounts act as Leadership


NO_RUN = pytest.mark.skipif(
    not any((ROOT / "runs/insights").glob("*/manifest.json")), reason="no insights run saved"
)


@NO_RUN
@pytest.mark.parametrize(
    "page",
    ["Home.py", "overview.py", *[p.name for p in sorted((APP / "pages").glob("*.py"))]],
)
def test_pages_render_without_errors(page):
    from streamlit.testing.v1 import AppTest

    path = APP / page if page in ("Home.py", "overview.py") else APP / "pages" / page
    at = AppTest.from_file(str(path), default_timeout=60)
    at.session_state["cc_role"] = "admin"
    at.session_state["cc_user"] = "test"
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("independent of Novartis" in c.value for c in at.caption)


@NO_RUN
def test_brand_page_shows_no_note_text():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "pages/1_Brand_insights.py"), default_timeout=60)
    at.session_state["cc_role"] = "brand"
    at.session_state["cc_user"] = "test"
    at.run()
    rendered = " ".join(str(df.value.to_dict()) for df in at.dataframe) + " ".join(
        m.value for m in at.markdown
    )
    notes = load_notes(ROOT / "data/pilot/approved_v2/notes.csv")
    for n in notes:
        # any 6-word span of a note must not appear on the page
        words = n.text.split()
        for i in range(0, max(1, len(words) - 6), 3):
            assert " ".join(words[i : i + 6]) not in rendered
    assert "R01" not in rendered and "H00" not in rendered


@pytest.mark.parametrize("user,pw,ok", [("b", "y", True), ("r", "x", False), ("b", "bad", False)])
def test_login_flow_reads_namespaced_secrets(user, pw, ok):
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(APP / "Home.py"), default_timeout=60)
    at.secrets["command_center"] = {
        "users": {"b": {"password": "y", "role": "brand"}, "r": {"password": "x", "role": "rep"}}
    }
    at.run()
    at.text_input[0].input(user)
    at.text_input[1].input(pw)
    at.button[0].click().run()
    assert (
        (at.session_state["cc_role"] == "leadership") if ok else ("cc_role" not in at.session_state)
    )


# ---------- cc-polish: insights regions = the data spine's alignment ----------


def _run_insights_module():
    import importlib.util

    spec = importlib.util.spec_from_file_location("run_insights", ROOT / "scripts/run_insights.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_insights_territory_map_uses_ctx_v1_as_of():
    mod = _run_insights_module()
    data = ROOT / "data/pilot/approved_v2"
    ctx = mod.territory_map(data, mod.DEFAULT_TERRITORIES, datetime(2026, 6, 30, 23, 59))
    assert ctx == cc_data.territory_of(datetime(2026, 6, 30, 23, 59))
    assert ctx["H003"] == "Manhattan–Bronx–Queens"  # Kira's older file put H003 in North
    assert mod.territory_map(data, mod.DEFAULT_TERRITORIES, datetime(2025, 12, 1)) == {}


def test_default_insights_run_agrees_with_field_leadership_regions():
    from pfna.insights import latest_run, load_run

    run = load_run(latest_run(cc_data.INSIGHTS_RUNS))
    m = run["manifest"]
    assert m["territories_source"].startswith(cc_data.CONTEXT_SET.name)
    terr = cc_data.territory_of(datetime.fromisoformat(m["as_of"]))
    # Territories were renamed after the run (Dec 11: "North" was both a payer region and a territory), and the
    # run stores the name as text, so pages look names up again. What must hold is the alignment: each saved name
    # maps to exactly one current territory, and no two saved names to the same one.
    seen: dict[str, set] = {}
    for t in run["themes"]:
        now = terr.get(t["hcp_id"] or "", terr.get(t["site_id"]))
        assert now, t["note_id"]
        seen.setdefault(t["territory"], set()).add(now)
    assert all(len(v) == 1 for v in seen.values()), seen
    assert len({next(iter(v)) for v in seen.values()}) == len(seen)
    # the previous run (older mapping) is kept for comparison, not deleted
    assert (cc_data.INSIGHTS_RUNS / "20261124-051344-claude-code/manifest.json").exists()
