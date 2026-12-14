"""Today's follow-ups (ROADMAP_V2 B1): ordering, as-of filtering, rep isolation, evidence integrity.

No model calls: uses small in-memory datasets and the saved runs already in runs/recommendation.
"""

from __future__ import annotations

import inspect
import json
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

from pfna import followups as fu
from pfna.context import context_for_rep, load_context
from pfna.schemas import FollowUpEvent, Note

ROOT = Path(__file__).resolve().parents[1]


def dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


def note(nid, hcp, rep, text, when, speaker="coordinator", site=None):
    return Note(
        note_id=nid,
        hcp_id=hcp,
        site_id=site or f"S{hcp[1:]}",
        rep_id=rep,
        speaker_role=speaker,
        occurred_at=when,
        available_at=when,
        channel="in_person",
        text=text,
    )


def event(eid, hcp, origin, desc, when, status=None):
    return FollowUpEvent(
        event_id=eid,
        hcp_id=hcp,
        site_id=f"S{hcp[1:]}",
        originating_record_id=origin,
        description=desc,
        status_level=status,
        occurred_at=when,
        available_at=when,
        information_source="rep_recorded",
    )


def hcp_row(hid):
    return {"hcp_id": hid, "hcp_name": f"Dr. {hid}", "site_id": f"S{hid[1:]}", "site_name": "X"}


@pytest.fixture
def ds():
    notes = [
        # rep A: an access request from the coordinator, submitted, no later status
        note(
            "A1-N1",
            "H101",
            "RA",
            "Coordinator asked me to help connect them with an access contact.",
            "2026-03-01T10:00",
        ),
        # rep A: a physician request for printed PI, never logged, newer
        note(
            "A2-N1",
            "H102",
            "RA",
            "Dr. asked for a printed copy of the prescribing information.",
            "2026-03-20T10:00",
            "physician",
        ),
        # rep A: safety follow-up request from drug safety (newest of all)
        note(
            "A3-N1",
            "H103",
            "RA",
            "Nurse mentioned a patient had an ECG change.",
            "2026-03-25T10:00",
            "nurse",
        ),
        # rep B: an old request; must never show up for rep A
        note(
            "B1-N1",
            "H201",
            "RB",
            "Coordinator asked me to send the support program sheet.",
            "2026-01-05T10:00",
        ),
        # rep A: a request that only becomes available AFTER the decision date
        note(
            "A4-N1",
            "H104",
            "RA",
            "Coordinator asked me to bring the dosing guide.",
            "2026-04-10T10:00",
        ),
    ]
    events = [
        event(
            "A1-E1",
            "H101",
            "A1-N1",
            "Submitted an introduction to the access contact.",
            "2026-03-02T09:00",
            "request_submitted",
        ),
        event(
            "A3-E1",
            "H103",
            "A3-N1",
            "Forwarded the nurse's comments to the designated safety review route.",
            "2026-03-25T17:00",
        ),
        event(
            "A3-E2",
            "H103",
            "A3-N1",
            "Drug safety asked me to ask the office for the best way to reach the nurse.",
            "2026-03-28T09:00",
        ),
    ]
    hcps = {h: hcp_row(h) for h in ["H101", "H102", "H103", "H104", "H201"]}
    return fu.Dataset(notes=notes, events=events, hcps=hcps, data_dir=Path("."))


@pytest.fixture
def plan(ds):
    return fu.CallPlan({"RA": {"H101", "H102", "H103", "H104"}, "RB": {"H201"}}, "test plan")


DECISION = dt("2026-04-01T08:00")
DEMO = dt("2026-05-15T08:00")  # demo clock default


# ---------- ordering ----------


def test_order_is_documented_urgency_then_age(ds, plan):
    rows = fu.todays_followups("RA", DECISION, ds, plan, runs=[])
    assert [r.hcp_id for r in rows] == ["H103", "H101", "H102"]
    assert rows[0].top_urgency == fu.Urgency.safety  # drug-safety request first, though newest
    assert rows[1].oldest_age == 31 and rows[2].oldest_age == 12  # then older before newer


def test_ordering_never_sees_prescribing_value():
    # B1 must not rank HCPs by value (SPEC: HCP ranking out of scope). The ordering functions
    # receive no Rx/value inputs at all.
    for fn in (fu.order_followups, fu.todays_followups, fu.followups_for_hcp):
        params = set(inspect.signature(fn).parameters)
        assert not params & {"rx", "trend", "value", "brand", "nbrx", "trx", "score"}, fn


def test_items_have_reason_age_evidence_and_speaker(ds, plan):
    rows = fu.todays_followups("RA", DECISION, ds, plan, runs=[])
    for r in rows:
        for i in r.items:
            assert i.reason and i.age_days >= 0 and i.evidence
            for e in i.evidence:
                rec = ds.records_by_id[e.record_id]
                assert e.excerpt in (rec.text if isinstance(rec, Note) else rec.description)
    phys = next(r for r in rows if r.hcp_id == "H102").items[0].evidence[0]
    assert phys.speaker == "physician"  # speaker preserved from the note
    asked, log = next(r for r in rows if r.hcp_id == "H101").items[0].evidence
    assert asked.speaker == "coordinator" and asked.record_id == "A1-N1"  # who asked
    assert log.speaker == "rep" and log.record_kind == "follow-up log"  # what the rep logged


def test_later_progress_closes_a_submitted_request(ds, plan):
    ds.events.append(
        event(
            "A1-E2",
            "H101",
            "A1-N1",
            "Access contact reached the office.",
            "2026-03-10T09:00",
            "contact_made",
        )
    )
    rows = fu.todays_followups("RA", DECISION, ds, plan, runs=[])
    assert "H101" not in [r.hcp_id for r in rows]


# ---------- as-of filtering ----------


def test_records_after_decision_date_are_invisible(ds, plan):
    rows = fu.todays_followups("RA", DECISION, ds, plan, runs=[])
    assert "H104" not in [r.hcp_id for r in rows]  # its only note arrives Apr 10
    later = fu.todays_followups("RA", dt("2026-04-11T08:00"), ds, plan, runs=[])
    assert "H104" in [r.hcp_id for r in later]


def test_safety_request_not_visible_before_it_was_logged(ds, plan):
    rows = fu.todays_followups("RA", dt("2026-03-27T08:00"), ds, plan, runs=[])
    assert all(r.top_urgency != fu.Urgency.safety for r in rows)


def test_saved_brief_from_the_future_is_not_used():
    ds = fu.load_dataset()
    runs = fu.load_saved_runs()
    # H001's saved brief is dated May 15 2026; on May 14 it must not be used
    assert fu.latest_brief("H001", dt("2026-05-14T08:00"), runs, ds) is None
    b = fu.latest_brief("H001", dt("2026-05-15T08:00"), runs, ds)
    assert b is not None and b.run.decision_at <= dt("2026-05-15T08:00") and b.ok
    # newest saved batch wins, not an older single run (prompt v0). Since Dec 2 that is the v12
    # dev batch; pre-call v12 renders byte-identical to v11 (tests/test_brand_pack.py).
    newest = max(
        r.batch
        for r in runs
        if r.batch
        and r.hcp_id == "H001"
        and r.mode == "pre_call"
        and r.decision_at <= dt("2026-05-15T08:00")
    )  # Jun 29 demo preps are later
    assert b.run.batch == newest and b.run.prompt_version not in (None, "v0")


def test_rx_trend_respects_publication_lag():
    t = fu.rx_trend("H001", dt("2026-05-15T08:00"))
    assert t.points and t.published_at <= dt("2026-05-15T08:00")
    assert t.as_of_month == "2026-04"  # April data published May 14; May data not yet
    assert fu.rx_trend("H001", dt("2026-01-01T08:00")).points == []


# ---------- rep isolation ----------


def test_rep_a_never_sees_rep_b_hcps(ds, plan):
    a = {r.hcp_id for r in fu.todays_followups("RA", DECISION, ds, plan, runs=[])}
    b = {r.hcp_id for r in fu.todays_followups("RB", DECISION, ds, plan, runs=[])}
    assert "H201" not in a and b == {"H201"}
    assert not a & b


def test_brief_for_other_reps_hcp_is_refused(ds, plan):
    with pytest.raises(PermissionError):
        fu.brief_view("RA", "H201", DECISION, ds, plan, runs=[])


def test_unknown_rep_sees_nothing(ds, plan):
    assert fu.todays_followups("NOBODY", DECISION, ds, plan, runs=[]) == []


def test_real_data_reps_are_disjoint():
    ds = fu.load_dataset()
    plan = fu.call_plan_as_of(ds, DEMO)
    runs = fu.load_saved_runs()
    reps = list(plan.hcps_by_rep)
    assert len(reps) >= 2
    seen = [{r.hcp_id for r in fu.todays_followups(rep, DECISION, ds, plan, runs)} for rep in reps]
    for i, s in enumerate(seen):
        assert s <= plan.hcps_for(reps[i])
        for j in range(i + 1, len(seen)):
            assert not s & seen[j]


# ---------- real call plan, territory and payer access (data spine, as-of) ----------


def test_call_plan_comes_from_the_data_spine_and_is_as_of_filtered():
    ds = fu.load_dataset()
    assert fu.call_plan_as_of(ds, dt("2025-12-01T08:00")).hcps_by_rep == {}  # not published yet
    q1 = fu.call_plan_as_of(ds, dt("2026-02-02T08:00"))
    q2 = fu.call_plan_as_of(ds, DEMO)
    assert "2026-Q1" in q1.source and "2026-Q2" in q2.source
    ctx = load_context()
    for plan, day in ((q1, dt("2026-02-02T08:00")), (q2, DEMO)):
        for rep, hcps in plan.hcps_by_rep.items():
            rc = context_for_rep(ctx, rep_id=rep, decision_at=day)
            assert hcps == {p.hcp_id for p in rc.plan} & set(ds.hcps)  # exactly the real plan
    assert q2.hcps_for("R01") and q2.hcps_for("R02")
    assert not q2.hcps_for("R01") & q2.hcps_for("R02")


def test_plan_hcps_without_records_are_counted_not_shown():
    ds = fu.load_dataset()
    plan = fu.call_plan_as_of(ds, DEMO)
    for rep, missing in plan.without_records.items():
        assert not missing & set(ds.hcps) and not missing & plan.hcps_for(rep)


def test_territory_view_is_own_territory_and_respects_rx_lag():
    v = fu.territory_view("R02", DEMO)
    assert v.territory_id == "T02" and v.metric == "nbrx"
    by_month = {m.month: m for m in v.months}
    assert by_month["2026-04"].actual is not None  # April Rx published May 14
    assert by_month["2026-05"].actual is None  # May Rx not published yet
    assert not hasattr(v, "other_territories")
    # goals for Q2 are invisible before they are published
    early = fu.territory_view("R02", dt("2026-02-02T08:00"))
    assert {m.month for m in early.months} <= {"2026-01", "2026-02", "2026-03"}
    assert fu.territory_view("NOBODY", DEMO).territory_id is None


def test_territory_view_takes_one_rep_only():
    params = set(inspect.signature(fu.territory_view).parameters)
    assert "rep_id" in params and not params & {"rep_ids", "reps", "all_reps"}


def test_payer_access_is_plan_level_and_as_of():
    ds = fu.load_dataset()
    before = dt("2026-03-01T08:00")  # P04's April policy not yet posted to the database
    posted = dt("2026-03-20T08:00")  # posted, not yet in effect
    after = dt("2026-04-02T08:00")
    hcp = next(h for h in sorted(fu.call_plan_as_of(ds, posted).hcps_for("R02")))

    def p04(day):
        v = fu.payer_access("R02", hcp, day, ds, fu.call_plan_as_of(ds, day))
        assert v.region == "Central"
        return [p for p in v.policies if p.payer_name == "Prairie Valley Health"]

    assert [(p.pa_required, p.in_effect) for p in p04(before)] == [(False, True)]
    assert sorted((p.pa_required, p.in_effect) for p in p04(posted)) == [
        (False, True),
        (True, False),
    ]
    assert [(p.pa_required, p.in_effect) for p in p04(after)] == [(True, True)]


def test_payer_access_refuses_other_reps_hcp():
    ds = fu.load_dataset()
    plan = fu.call_plan_as_of(ds, DEMO)
    other = sorted(plan.hcps_for("R01"))[0]
    with pytest.raises(PermissionError):
        fu.payer_access("R02", other, DEMO, ds, plan)


# ---------- saved results are re-checked ----------


def test_tampered_saved_brief_is_not_trusted(tmp_path):
    ds = fu.load_dataset()
    src = next(
        r for r in fu.load_saved_runs() if r.mode == "pre_call" and r.hcp_id == "H001" and r.batch
    )
    data = json.loads((src.path / "run.json").read_text())
    data["status"] = "complete"
    data["result"] = data["result"] or {}
    data["result"]["outstanding_items"] = [
        {
            "description": "invented",
            "evidence": [
                {"record_id": "N01", "excerpt": "Dr. Chen promised to switch all patients"}
            ],
        }
    ]
    run_dir = tmp_path / "batch-29990101-000000-x" / "H001-pre"
    run_dir.mkdir(parents=True)
    (run_dir / "run.json").write_text(json.dumps(data))
    (run_dir / "input.json").write_text("{}")
    runs = fu.load_saved_runs(tmp_path)
    checked = fu.latest_brief("H001", dt("2026-06-30T08:00"), runs, ds)
    assert checked is not None and not checked.ok
    row = fu.followups_for_hcp("H001", dt("2026-06-30T08:00"), ds, runs)
    assert all(i.source == "rule_based" for i in row.items)  # fell back, never "nothing to do"
    assert "failed re-validation" in row.source_note


def test_forwarded_safety_flag_is_not_a_rep_todo_but_unforwarded_is(ds):
    assert fu.already_forwarded(["A3-N1"], ds, DECISION)
    assert not fu.already_forwarded(["A2-N1"], ds, DECISION)
    assert not fu.already_forwarded(["A3-N1"], ds, dt("2026-03-25T12:00"))  # not yet logged


def test_completion_sentence_is_not_a_new_request(ds, plan):
    ds.notes.append(
        note(
            "A2-N2",
            "H102",
            "RA",
            "Dropped off the printed copy the physician asked for. Quick stop.",
            "2026-03-22T10:00",
            "physician",
        )
    )
    row = fu.followups_for_hcp("H102", DECISION, ds, runs=[])
    assert [e.record_id for i in row.items for e in i.evidence] == ["A2-N1"]


def test_app_smoke_login_and_rep_isolation():
    """Headless smoke test of the Streamlit app (no browser, no model calls)."""
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/rep_assistant/Home.py"), default_timeout=60)
    at.secrets["rep_users"] = {
        "rep2": {
            "rep_id": "R02",
            "display_name": "Demo Rep 2",
            "password_sha256": "1ea29bc4aefb57d32d9d4d43943a3f806879f3151405514ae7a3796513485e1d",
        }
    }
    at.run()
    assert not at.exception
    at.text_input[0].input("rep2")
    at.text_input[1].input("wrong")
    at.button[0].click()
    at.run()
    assert "user" not in at.session_state  # wrong password stays out
    at.text_input[1].input("demo-r02")
    at.button[0].click()
    at.run()
    assert not at.exception
    shown = " ".join([m.value for m in at.markdown] + [b.label for b in at.button])
    ds = fu.load_dataset()
    plan = fu.call_plan_as_of(ds, DEMO)
    # By doctor ID, not name: approved_v3 has two different doctors named Dr. Priya Raman (H005, H015).
    on_screen = {
        b.key.removeprefix("name-").split("--")[0]
        for b in at.button
        if (b.key or "").startswith("name-")
    }
    assert on_screen and on_screen <= set(plan.hcps_for("R02"))  # rep 2 never sees rep 1's HCPs
    assert not on_screen & set(plan.hcps_for("R01"))
    assert any(ds.hcps[h]["hcp_name"] in shown for h in plan.hcps_for("R02"))
    for page in ("views/brief.py", "views/after_call.py", "views/territory.py"):
        at.switch_page(page)
        at.run()
        assert not at.exception, page
        if page == "views/territory.py":
            text = " ".join(m.value for m in (*at.title, *at.markdown))
            assert "Manhattan" in text and "Westchester" not in text  # own territory only
            continue
        own = {
            f"{ds.hcps[h]['hcp_name']} · {ds.hcps[h]['site_name']}" for h in plan.hcps_for("R02")
        }
        for label in at.selectbox[0].options:  # R7 may append " · N open" to the label
            assert label.split(" · ")[0] + " · " + label.split(" · ")[1] in own
    assert any("independent of Novartis" in c.value for c in at.caption)


def _no_intake(crm) -> None:
    """Drop drug safety's intake decisions (A41 seed), so a report still waits on the rep."""
    with crm.connect() as con:
        con.execute("DELETE FROM safety_triage")


def test_report_drug_safety_already_has_leaves_the_reps_list(tmp_crm):
    """Candis, Dec 11: no 75-day-old safety banner. Drug safety took Kowalski's Apr 8 report in on
    Apr 9 through the assistant's flag, so on Apr 13 the rep sees a short note, not a to-do."""
    at = _signed_in_rep1()
    at.session_state["demo_day"] = date(2026, 4, 13)  # the old demo day (now Jun 29)
    at.run()
    assert not at.exception
    assert not any("Potential safety information" in e.value for e in at.error)
    note = next(i.value for i in at.info if "Drug safety has it" in i.value)
    assert "Dr. Martin Kowalski" in note and "hadn't sent a report" in note
    assert not any(b.label == FORWARD for b in at.button)


def test_safety_item_is_a_banner_not_a_todo(tmp_crm):
    """D2 (SPEC v1.13): unforwarded safety information shows as a red banner, never a to-do row."""
    from streamlit.testing.v1 import AppTest

    _no_intake(tmp_crm)

    at = AppTest.from_file(str(ROOT / "app/rep_assistant/Home.py"), default_timeout=60)
    at.secrets["rep_users"] = {
        "rep1": {
            "rep_id": "R01",
            "display_name": "Demo Rep 1",
            "password_sha256": "15dac41b23868b3bda60f6960047d2c0884aff7d0e5c2e8bf19313930c42f247",
        }
    }
    at.run()
    at.text_input[0].input("rep1")
    at.text_input[1].input("demo-r01")
    at.button[0].click()
    at.run()  # default demo day Apr 13: H006 has potential safety information, not forwarded
    assert not at.exception
    banners = [e.value for e in at.error]
    assert any("Potential safety information" in b for b in banners)
    assert all("not a sales to-do" in b for b in banners)
    rows = [m.value for m in at.markdown]
    assert not any("Potential safety information" in m for m in rows)  # never a task row


# ---------- redesign: R2 marks (session only) and R7 picker order (never Rx) ----------


def _rep_common():
    for p in (ROOT / "app", ROOT / "app/rep_assistant"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import common

    return common


def test_picker_order_takes_only_open_counts_and_names():
    """R7: doctors with open items first (in Today's order), then by name. No Rx input exists."""
    import inspect

    common = _rep_common()
    assert list(inspect.signature(common.hcp_order).parameters) == ["hcp_ids", "counts", "names"]
    names = {"H1": "Dr. A", "H2": "Dr. B", "H3": "Dr. C", "H4": "Dr. D"}
    counts = {"H3": 1, "H1": 4}  # Today's order: H3 (e.g. safety) before H1
    assert common.hcp_order(list(names), counts, names) == ["H3", "H1", "H2", "H4"]


def _signed_in_rep1():
    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/rep_assistant/Home.py"), default_timeout=60)
    at.secrets["rep_users"] = {
        "rep1": {
            "rep_id": "R01",
            "display_name": "Demo Rep 1",
            "password_sha256": "15dac41b23868b3bda60f6960047d2c0884aff7d0e5c2e8bf19313930c42f247",
        }
    }
    at.run()
    at.text_input[0].input("rep1")
    at.text_input[1].input("demo-r01")
    at.button[0].click()
    at.run()
    assert not at.exception
    return at


def test_marks_are_saved_in_the_demo_crm_and_never_touch_golden_data():
    """R2 (Proposed SPEC v1.15): a mark is saved in the demo CRM; Done/Handed off also write the
    rep's follow-up record there. Nothing under data/ or runs/recommendation changes."""
    import hashlib

    from pfna import crm

    def digest():
        h = hashlib.sha256()
        for d in ("data/pilot/approved_v2", "data/pilot/approved_v4", "runs/recommendation"):
            for p in sorted((ROOT / d).rglob("*")):
                if p.is_file():
                    h.update(p.read_bytes())
        return h.hexdigest()

    before = digest()
    crm.reset()
    common = _rep_common()
    ds, runs = fu.load_dataset(), fu.load_saved_runs()
    app_day = datetime.combine(common.DEMO_DEFAULT_DAY, common.DAY_START)  # the app's demo day
    plan = fu.call_plan_as_of(ds, app_day)
    rows = fu.todays_followups("R01", app_day, ds, plan, runs)
    todo = next(i for r in rows for i in r.items if i.urgency != fu.Urgency.safety)
    crm.set_mark(rep_id="R01", item_key=common.todo_key(todo), state="Not needed",
                 reason=todo.reason, origin_record_id=todo.evidence[0].record_id,
                 hcp_id=todo.hcp_id, at=app_day)  # fmt: skip
    at = _signed_in_rep1()
    assert not at.exception
    assert any("1 closed" in m.value for m in at.markdown)
    # Done writes the rep's follow-up record into the CRM's views, not into the golden data.
    crm.set_mark(rep_id="R01", item_key=common.todo_key(todo), state="Done",
                 reason=todo.reason, origin_record_id=todo.evidence[0].record_id,
                 hcp_id=todo.hcp_id, at=DEMO)  # fmt: skip
    assert "LIVE-E" in (crm.rep_dir() / "followup_events.csv").read_text(encoding="utf-8")
    assert "LIVE-E" in (crm.validated_dir() / "followup_events.csv").read_text(encoding="utf-8")
    assert digest() == before
    # Safety banners have no mark control and stay banners.
    assert all("not a sales to-do" in e.value for e in at.error)
    crm.reset()


def test_log_a_call_shows_saved_result_only_after_asking():
    """R1: Log a call shows the saved result for one of the rep's own notes; no model call."""
    at = _signed_in_rep1()
    at.switch_page("views/after_call.py")
    at.run()
    at.segmented_control[0].set_value("Saved calls")
    at.run()
    assert not at.exception
    assert not any("Next steps" == s.value for s in at.subheader)
    next(b for b in at.button if b.label == "Show next steps").click()
    at.run()
    assert not at.exception
    assert any("Next steps" == s.value for s in at.subheader)


def test_runs_from_another_data_set_are_not_mixed_in(tmp_path):
    """A run made on a newer approved set (records this app's data lacks) is skipped."""
    for name, ids in [("old", ["N01"]), ("new", ["N01", "H015-N01"])]:
        d = tmp_path / f"batch-20261203-000000-dev-{name}" / "H001-post-N01"
        d.mkdir(parents=True)
        (d / "run.json").write_text(json.dumps({
            "run_id": name, "mode": "post_interaction", "hcp_id": "H001",
            "decision_at": "2026-05-04T16:00:00", "status": "complete", "result": {},
            "validation_errors": [], "input_record_ids": ids, "prompt_version": "v"}))  # fmt: skip
    assert len(fu.load_saved_runs(tmp_path)) == 2
    assert [r.run_id for r in fu.load_saved_runs(tmp_path, known_records={"N01"})] == ["old"]


def test_command_center_uses_only_runs_on_its_data_set():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app" / "command_center"))
    import cc_data

    known = set(cc_data.notes_meta()) | {e["event_id"] for e in cc_data.events()}
    for run in cc_data.latest_case_runs().values():
        assert set(run["input_record_ids"]) <= known
    assert set(cc_data.screen_notes()) <= set(cc_data.notes_meta())


def test_written_note_is_saved_and_a_failed_ai_run_is_incomplete_never_no_action(monkeypatch):
    """Proposed SPEC v1.15: a written note is saved in the CRM; when the AI fails, the rep sees
    'incomplete' and the note is queued for drug safety, never 'no action / no concern'."""
    from pfna import crm

    crm.reset()
    monkeypatch.setenv("PFNA_LIVE_BACKEND", "mock")
    at = _signed_in_rep1()
    at.switch_page("views/after_call.py")
    at.run()
    at.text_area[0].input("Nurse said one patient on therapy mentioned feeling dizzy last week.")
    next(b for b in at.button if b.label == "Add record").click()
    at.run()
    assert not at.exception
    notes = crm.live_notes("R01")
    assert len(notes) == 1 and notes[0]["review_status"] == "awaiting_rep"
    # Safety does not wait for the rep's confirmation (mentor, Dec 4).
    assert any("already flagged this note for drug safety" in e.value for e in at.error)
    assert crm.live_safety_flags()[0]["note_id"] == notes[0]["note_id"]
    # The rep validates the record; only then the next steps (here: incomplete) appear.
    next(b for b in at.button if b.label == "Confirm and submit").click()
    at.run()
    assert not at.exception
    notes = crm.live_notes("R01")
    assert notes[0]["review_status"] == "pending"  # failed run → a person checks it (A36)
    assert any("couldn't finish this note" in w.value for w in at.warning)  # never "no action"
    # Only reviewed notes reach the Command Center's validated layer.
    assert notes[0]["note_id"] not in (crm.validated_dir() / "notes.csv").read_text()
    crm.reset()


# ---------- fixes kept from the Dec 7 class check-in ----------


@pytest.fixture
def tmp_crm(tmp_path, monkeypatch):
    """A fresh demo CRM for this test alone (no test touches the real one: see conftest.py)."""
    from pfna import crm

    monkeypatch.setattr(crm, "CRM_DIR", tmp_path / "crm")
    crm.reset()
    return crm


FORWARD = "Send to drug safety"


def _open_report_form(tmp_crm):
    _no_intake(tmp_crm)  # drug safety hasn't taken it in yet
    at = _signed_in_rep1()  # Apr 13: H006 has potential safety information, not yet reported
    assert any("Potential safety information" in e.value for e in at.error)
    assert tmp_crm.safety_forwarded("H006-N03") is None
    _rpt(at).click()
    at.run()
    assert not at.exception
    return at


def _rpt(at):
    return next(b for b in at.button if (b.key or "").startswith("rpt-H006"))


def _field(at, prefix: str, kind: str = "text_input"):
    return next(t for t in getattr(at, kind) if (t.key or "").startswith(prefix))


def test_rep_sends_the_safety_report_from_today(tmp_crm):
    """Candis, Dec 11 (A44): the rep sends the report itself, filled in from the note, instead of
    clicking "I forwarded it". Drug safety gets it with the send time; Today shows the receipt."""
    at = _open_report_form(tmp_crm)
    assert "nurse" in _field(at, "rp-who-").value.lower()  # the nurse said it (preserve speaker)
    assert "racing" in _field(at, "rp-event-", "text_area").value  # the note's own words
    # The test runner closes a pop-up on every rerun (the browser doesn't), so fill the form,
    # then reopen it and send in one run.
    _field(at, "rp-patient-").input("a man in his 60s")
    next(b for b in at.button if (b.key or "").startswith("rp-send-")).click()
    _rpt(at).click()
    at.run()
    assert not at.exception
    reports = tmp_crm.safety_reports()
    assert [(r["report_id"], r["note_id"], r["rep_id"]) for r in reports] == [
        ("SR-0001", "H006-N03", "R01")
    ]
    assert reports[0]["patient"] == "a man in his 60s"
    assert tmp_crm.safety_forwarded("H006-N03") is not None  # counts as the rep's forward
    assert not any("Potential safety information" in e.value for e in at.error)
    assert any("Report SR-0001 sent" in x.value for x in at.success)


def test_report_form_refuses_a_patient_name(tmp_crm):
    at = _open_report_form(tmp_crm)
    _field(at, "rp-patient-").input("Mrs. Lopez, 64")
    _rpt(at).click()
    at.run()
    assert any("Leave out the patient's name" in e.value for e in at.error)
    assert next(b for b in at.button if (b.key or "").startswith("rp-send-")).disabled
    assert tmp_crm.safety_reports() == []


def test_report_content_stays_out_of_the_follow_up_log(tmp_crm):
    """Firewall: the follow-up log (commercial) gets one line with the report number, never what
    the patient had. The details live only where drug safety reads them."""
    tmp_crm.send_safety_report(
        note_ids=["H006-N03"], rep_id="R01", at=dt("2026-04-13T14:05"),
        details={"event": "heart racing", "patient": "a man in his 60s"},
    )  # fmt: skip
    with tmp_crm.connect() as con:
        ev = [
            dict(r)
            for r in con.execute(
                "SELECT * FROM events WHERE origin = 'live' AND originating_record_id = 'H006-N03'"
            )
        ]
    assert len(ev) == 1 and "SR-0001" in ev[0]["description"]
    assert "racing" not in ev[0]["description"] and "60s" not in ev[0]["description"]


def test_no_forward_button_when_drug_safety_asked_the_rep_something(tmp_crm):
    """A banner that is a request FROM drug safety (the case is already with them) needs a reply,
    not a forward: recording 'forwarded' there would be an untrue follow-up record."""
    import hashlib
    from datetime import date

    from streamlit.testing.v1 import AppTest

    at = AppTest.from_file(str(ROOT / "app/rep_assistant/Home.py"), default_timeout=60)
    at.secrets["rep_users"] = {
        "rep2": {
            "rep_id": "R02",
            "display_name": "Demo Rep 2",
            "password_sha256": hashlib.sha256(b"test-only").hexdigest(),
        }
    }
    at.run()
    at.text_input[0].input("rep2")
    at.text_input[1].input("test-only")
    at.button[0].click()
    at.run()
    for day in (date(2026, 3, 18), date(2026, 3, 20)):  # rule-based, then from the saved brief
        at.date_input(key="demo_day").set_value(day)
        at.run()
        assert not at.exception
        assert any("Drug safety asked" in e.value for e in at.error)
        # Dr. Lindqvist (H011): drug safety asked the rep something, so no forward button there.
        # (Another doctor's unforwarded flag on the same day still gets its own button.)
        assert not any(b.key and b.key.startswith("rpt-H011-") for b in at.button)


def test_two_identical_items_on_one_card_do_not_stop_the_page(tmp_crm, monkeypatch):
    """Two items can be identical (same doctor, day and text), e.g. after two hand-offs on one
    conversation. Each control still needs its own key, or the page stops with an error (the
    Handed off crash in the Dec 7 class demo)."""
    import copy

    real = fu.todays_followups

    def doubled(*args, **kwargs):
        rows = real(*args, **kwargs)
        for r in rows:
            r.items.extend([copy.copy(i) for i in r.items])  # every item twice, safety included
        return rows

    monkeypatch.setattr(fu, "todays_followups", doubled)
    _no_intake(tmp_crm)
    at = _signed_in_rep1()  # fails if the page stopped with an error
    assert sum(b.label == FORWARD for b in at.button) == 2


# ---------- Today: a safety flag shows from the morning after the note (Dec 11) ----------


def _safety_on(rep: str, day: str, crm=None):
    ds = fu.load_dataset(crm.rep_dir()) if crm else fu.load_dataset()
    runs = fu.load_saved_runs(known_records=set(ds.records_by_id))
    at = dt(day)
    plan = fu.call_plan_as_of(ds, at)
    rows = fu.todays_followups(rep, at, ds, plan, runs)
    return at, [i for r in rows for i in r.items if i.urgency == fu.Urgency.safety]


def test_forwarding_is_due_the_next_business_day():
    assert fu.safety_due(dt("2026-04-08T15:00")).isoformat() == "2026-04-09"  # Wed → Thu
    assert fu.safety_due(dt("2026-04-10T15:00")).isoformat() == "2026-04-13"  # Fri → Mon
    assert fu.safety_due(dt("2026-04-11T15:00")).isoformat() == "2026-04-13"  # Sat → Mon


def test_after_call_flag_shows_the_next_morning_with_how_late_it_is():
    """H006-N03 (Apr 8): nurse relays a patient's racing heart. Never forwarded in the data."""
    for day, status in (
        ("2026-04-09T08:00", "due today"),
        ("2026-04-13T08:00", "overdue by 4 days"),
    ):
        at, items = _safety_on("R01", day)
        h006 = [i for i in items if i.hcp_id == "H006"]
        assert len(h006) == 1 and fu.needs_forwarding(h006[0])
        assert {e.record_id for e in h006[0].evidence} == {"H006-N03"}
        assert fu.safety_status(h006[0], at) == status


def test_no_flag_before_the_note_could_be_seen():
    _, items = _safety_on("R01", "2026-04-08T08:00")  # the note is logged later that day
    assert not any(e.record_id == "H006-N03" for i in items for e in i.evidence)


def test_one_banner_per_note_when_the_brief_also_flags_it():
    _, items = _safety_on("R01", "2026-05-15T08:00")  # the saved brief cites H006-N03 too
    cited = [e.record_id for i in items for e in i.evidence if e.record_id == "H006-N03"]
    assert len(cited) == 1


def test_forwarded_flag_leaves_today(tmp_crm):
    tmp_crm.send_safety_report(note_ids=["H006-N03"], rep_id="R01", at=dt("2026-04-13T09:00"))
    _, before = _safety_on("R01", "2026-04-13T08:00", tmp_crm)  # sent at 9:00, after this
    assert any(i.hcp_id == "H006" for i in before)
    _, after = _safety_on("R01", "2026-04-14T08:00", tmp_crm)
    assert not any(i.hcp_id == "H006" for i in after)


# ---------- Dec 11: Today reorganized, Visit prep without a saved brief ----------


def test_today_keeps_old_items_folded_and_offers_not_needed():
    at = _signed_in_rep1()
    labels = [e.label for e in at.expander]
    assert any("older items to check" in lab for lab in labels)  # Apr 13: many items > 30 days
    assert "Not needed" in at.segmented_control[0].options
    assert "Waiting" not in at.segmented_control[0].options


def test_visit_prep_without_a_saved_brief_checks_the_notes_itself():
    """Candis, Dec 11: Dr. Walsh (H036) has no AI prep before May 1. The page reads his notes with
    the free keyword check instead of saying the safety screen is not available."""
    at = _signed_in_rep1()
    at.session_state["demo_day"] = date(
        2026, 4, 13
    )  # before his May 1 prep (demo day is now Jun 29)
    at.session_state["hcp_id"] = "H036"
    at.switch_page("views/brief.py")
    at.run()
    assert not at.exception
    shown = " ".join(x.value for x in (*at.info, *at.warning, *at.error, *at.caption))
    assert "not available" not in shown
    assert "keyword check" in shown
    assert any(h.value == "Your last visit" for h in at.subheader)


def test_rep_answers_drug_safetys_request_about_a_call_logged_today(tmp_crm):
    """Candis, Dec 11 (the demo's round trip): drug safety asks for details about a note the rep
    logged live today. That note is newer than Today's 8:00 list, so its receipt offers the reply."""
    from datetime import datetime

    at0 = datetime(2026, 6, 29, 0, 1)  # just after midnight: always before the real time of day
    nid = tmp_crm.add_note(rep_id="R01", hcp_id="H012", speaker_role="physician", channel="in_person",
                           text="He said a patient had a low white blood cell count, so he is holding "
                           "the dose.", occurred_at=at0)  # fmt: skip
    tmp_crm.save_ai_result(
        nid, {"status": "complete", "safety_result": "potential_safety_information"}
    )
    tmp_crm.confirm_note(nid, at=at0)
    tmp_crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 29, 0, 2))
    tmp_crm.record_triage(item_key=nid, decision="asked_rep", at=datetime(2026, 6, 29, 0, 3),
                          by="safety_demo")  # fmt: skip
    at = _signed_in_rep1()
    assert any("asked you for more details" in s.value for s in at.success)
    assert any(b.label == "Send more details" for b in at.button)
    # Once the rep sends more, the request is answered and the button goes away.
    tmp_crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 29, 0, 4),
                               details={"patient": "woman in her 50s"})  # fmt: skip
    at.run()
    assert not at.exception
    assert not any(b.label == "Send more details" for b in at.button)


def test_visit_prep_folds_a_safety_flag_drug_safety_already_has():
    """QA review, Dec 11: Dr. Feld's Jan 15 liver report was forwarded the same day, so his Jun 29
    visit prep says drug safety has it instead of a red 'forward within 1 business day' box."""
    at = _signed_in_rep1()
    at.session_state["demo_day"] = date(2026, 6, 29)
    at.session_state["hcp_id"] = "H012"
    at.switch_page("views/brief.py")
    at.run()
    assert not at.exception
    assert any("drug safety has it" in i.value for i in at.info)
    # the separate safety result is still there, folded under the expander, not a red box on top
    folded = [
        e.value for x in at.expander if x.label == "What the safety check found" for e in x.error
    ]
    top = [e.value for e in at.error if "Safety: potential" in e.value]
    assert top and len(top) == len(folded)


def test_doctor_picker_keeps_every_pick():
    """QA review, Dec 11: the unkeyed selectbox snapped back on every second pick."""
    at = _signed_in_rep1()
    at.switch_page("views/brief.py")
    at.run()
    box = next(s for s in at.selectbox if s.label == "Doctor")
    opts = list(box.options)
    assert len(opts) >= 4
    for i in (1, 2, 3):
        box = next(s for s in at.selectbox if s.label == "Doctor")
        box.select_index(i).run()
        assert not at.exception
        box = next(s for s in at.selectbox if s.label == "Doctor")
        assert box.index == i, f"pick {i} snapped back to {box.index}"


def test_quotes_never_split_after_a_title_and_rep_words_stay_the_reps():
    from pfna.followups import _SENTENCE

    assert _SENTENCE.split("Saw Dr. Feld today. She asked for a card.") == [
        "Saw Dr. Feld today.",
        "She asked for a card.",
    ]
    common = _rep_common()
    from pfna.followups import EvidenceView

    def ev(text):
        return EvidenceView(record_id="H1-N01", excerpt=text, speaker="coordinator",
                            record_kind="note", record_date=None, site_level=False)  # fmt: skip

    assert common.who_said(ev("Told her I'd connect her office."), voice=True).startswith("You")
    assert common.who_said(ev("She asked for the access contact."), voice=True) == "The coordinator"
    # the safety report's reporter keeps the person the rep spoke to
    assert common.who_said(ev("Told her I'd connect her office.")) == "The coordinator"

    # A note logged live is the rep's write-up: the coordinator's words quoted from a call with the
    # doctor must not be labelled "The doctor" (Dec 12 stage run of the Dr. Feld call).
    live = EvidenceView(record_id="LIVE-0001", speaker="physician", record_kind="note",
                        excerpt="a prior authorization for a new patient was denied",
                        record_date=None, site_level=False)  # fmt: skip
    assert common.who_said(live, voice=True) == "You, in your note (talking with the doctor)"
    assert common.who_said(live) == "The doctor"  # report form: who told the rep


def test_done_moves_a_rule_based_card_to_closed_with_undo(tmp_crm):
    """Candis, Dec 14: Done on Dr. Castellano's card (H040, no saved brief, so rebuilt from the
    follow-up log) made it vanish: the rep's own follow-up record closed the item before Today could
    show it under Closed. Now it moves to Closed like every other mark, the record still exists for
    the Hub, and tapping Done again brings the card back."""
    from pfna import crm

    def cards(at, where):
        return [w for w in at.button_group if (w.key or "").startswith(f"mark-H040-{where}")]

    at = _signed_in_rep1()
    at.session_state["demo_day"] = date(2026, 4, 13)
    at.run()
    assert cards(at, "todo") and not cards(at, "closed")
    cards(at, "todo")[0].set_value("Done")
    at.run()
    assert not at.exception
    assert cards(at, "closed") and not cards(at, "todo")
    assert any("1 closed" in m.value for m in at.markdown)
    # The follow-up record the Hub counts is still written.
    assert len(crm.mark_event_ids("R01")) == 1

    cards(at, "closed")[0].set_value(None)  # undo
    at.run()
    assert not at.exception
    assert cards(at, "todo") and not cards(at, "closed")
    assert crm.mark_event_ids("R01") == set()


def test_drug_safetys_request_reaches_the_rep_without_a_report(tmp_crm):
    """Candis, Dec 14: drug safety asked for details about a call the assistant flagged, but the
    rep had sent no report, so Today showed nothing (no receipt to hang the request on). A follow-up
    question from drug safety must always reach the rep: it gets its own card until they reply."""
    from datetime import datetime

    at0 = datetime(2026, 6, 29, 0, 1)  # just after midnight: always before the real time of day
    nid = tmp_crm.add_note(rep_id="R01", hcp_id="H012", speaker_role="physician", channel="in_person",
                           text="He said a patient had a low white blood cell count, so he is holding "
                           "the dose.", occurred_at=at0)  # fmt: skip
    tmp_crm.save_ai_result(
        nid, {"status": "complete", "safety_result": "potential_safety_information"}
    )
    tmp_crm.confirm_note(nid, at=at0)
    tmp_crm.record_triage(item_key=nid, decision="asked_rep", at=datetime(2026, 6, 29, 0, 3),
                          by="safety_demo")  # fmt: skip
    at = _signed_in_rep1()
    card = [e.value for e in at.error if "drug safety asked you for details" in e.value]
    assert card and "Dr. Marcus Feld" in card[0] and "haven't sent a report" in card[0]
    assert any(b.label == "Send more details" for b in at.button)
    # Once the rep sends a report, the card goes and the receipt shows instead.
    tmp_crm.send_safety_report(note_ids=[nid], rep_id="R01", at=datetime(2026, 6, 29, 0, 4),
                               details={"patient": "woman in her 50s"})  # fmt: skip
    at.run()
    assert not at.exception
    assert not any("drug safety asked you for details" in e.value for e in at.error)
    assert not any(b.label == "Send more details" for b in at.button)
    assert any("sent" in s.value for s in at.success)
