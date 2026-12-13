"""HCP segments (Candis, Dec 11; A38 Proposed): potential x adoption, for leadership, counts only.

The rules are simple and labeled; these tests pin what they promise: volume tiers built the way
deciles are, Kira's adoption groups unchanged, only published data, no doctor ever listed, and no
segment anywhere in the Rep Assistant.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app/command_center"
sys.path.insert(0, str(APP))

import cc_data  # noqa: E402

from pfna import segments as sg  # noqa: E402

END = datetime(2026, 6, 30, 23, 59)


def test_potential_tiers_split_volume_not_head_count():
    # One big prescriber writes half the volume alone: she is the high tier by herself.
    vol = {"A": 50, "B": 10, "C": 10, "D": 10, "E": 5, "F": 5, "G": 5, "H": 5}
    t = sg.potential_tiers(vol)
    assert t["A"] == sg.HIGH
    assert {t[h] for h in "BCD"} == {sg.MEDIUM}  # 50% → 80% of volume
    assert {t[h] for h in "EFGH"} == {sg.LOW}
    assert sg.potential_tiers({"A": 0, "B": 0}) == {"A": sg.LOW, "B": sg.LOW}


def test_segment_grid():
    assert sg.segment_of(sg.HIGH, sg.KISQALI_FIRST) == sg.DEFEND
    for a in (sg.USES_BOTH, sg.MAINLY_ABEMA, sg.NOT_YET):
        assert sg.segment_of(sg.HIGH, a) == sg.GROW
        assert sg.segment_of(sg.MEDIUM, a) == sg.DEVELOP
    assert sg.segment_of(sg.MEDIUM, sg.KISQALI_FIRST) == sg.MAINTAIN
    for a in sg.ADOPTION:
        assert sg.segment_of(sg.LOW, a) == sg.LIGHT
    assert sg.segment_of(sg.HIGH, sg.TOO_FEW) == sg.EARLY  # never guessed from 1-2 patients
    assert set(sg.DESCRIPTION) == set(sg.TYPICAL_SUPPORT) == set(sg.SEGMENTS)


def test_kiras_adoption_groups_are_unchanged():
    assert cc_data.segment_of is sg.adoption_of and cc_data.SEGMENTS == sg.ADOPTION


def test_every_target_with_data_gets_one_segment_and_unknowns_stay_unknown():
    docs, no_data = cc_data.hcp_segments(END)
    names, hcp_terr, _, _ = cc_data._targets(END)
    assert len(docs) + no_data == len(hcp_terr) and no_data > 0
    assert all(d["segment"] in sg.SEGMENTS for d in docs.values())


def test_segments_use_only_published_prescription_data():
    early, _ = cc_data.hcp_segments(datetime(2026, 2, 1))  # January is published mid-February
    assert early == {}
    jun, _ = cc_data.hcp_segments(END)  # the Jun 15 build: only months published by then
    assert jun and cc_data.segment_build(END)["months"][-1] == "2026-05"


def test_summary_counts_add_up_and_barriers_respect_the_privacy_minimum():
    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    s = cc_data.segment_summary(END, run, Threshold())
    assert sum(r["doctors"] for r in s["segments"]) == s["doctors"] == sum(s["grid"].values())
    shown = [r["volume_share"] for r in s["segments"] if r["volume_share"] is not None]
    # SPEC v1.35: shares are of the segments shown, so they always add up to 100%
    assert not shown or abs(sum(shown) - 1) < 1e-9
    for b in s["barriers"]:
        assert b["theme_type"] in cc_data.BARRIER_TYPES  # never safety themes
        assert b["theme_type"] != "access_barrier"  # never access by segment (OIG, A2)
        if not b["suppressed"]:
            assert b["notes"] >= 5 and b["reps"] >= 3 and b["hcps"] >= 3
        else:
            assert b["notes"] is None  # a hidden group never shows how small it was


def test_small_segments_never_show_one_doctors_numbers():
    """Kira's review (Dec 11): a segment of 1-2 doctors would show their own shares. Its rates are
    hidden, and a hidden volume share can't be recovered by subtracting the others from 100%."""
    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    for month_end in (END, datetime(2026, 7, 31, 23, 59)):
        rows = cc_data.segment_summary(month_end, run, Threshold())["segments"]
        for r in rows:
            if r["doctors"] < sg.MIN_SEGMENT_DOCTORS:
                assert r["small"] and r["volume_share"] is None and r["kisqali_new_share"] is None
                assert r["open_access_issues"] is None and r["starts_at_risk_usd"] is None
        # SPEC v1.35: small segments are left out of the denominators, so the shown shares add up to 100%
        # by themselves and a hidden share can't be recovered by subtraction; no other segment is hidden
        shown = [r for r in rows if not r["small"]]
        assert all(r["doctors"] >= sg.MIN_SEGMENT_DOCTORS for r in shown)
        if shown:
            assert abs(sum(r["volume_share"] for r in shown) - 1) < 1e-9
            assert abs(sum(r["call_share"] for r in shown) - 1) < 1e-9


def test_education_trend_by_quarter_adds_up_and_keeps_the_privacy_minimum():
    """Brief 9 'how is it trending' (Kira, Dec 13): quarter cells add up to the segment's whole-period
    numbers, hidden cells give no rate, and small segments get no trend."""
    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    s = cc_data.segment_summary(END, run, Threshold())
    small = {r["segment"] for r in s["segments"] if r["small"]}
    by_seg = {r["segment"]: r for r in s["segments"]}
    for seg in {t["segment"] for t in s["edu_trend"]}:
        assert seg not in small
        cells = [t for t in s["edu_trend"] if t["segment"] == seg]
        assert sum(t["notes"] for t in cells) <= by_seg[seg]["notes"]
        whole = [
            b for b in s["barriers"] if b["segment"] == seg and b["theme_type"] == "education_need"
        ]
        if whole and not whole[0]["suppressed"] and all(t["edu_notes"] is not None for t in cells):
            assert sum(t["edu_notes"] for t in cells) == whole[0]["notes"]
    for t in s["edu_trend"]:
        assert t["edu_notes"] is None or t["edu_notes"] <= t["notes"]


def test_exit_triggers_match_the_segment_rule():
    """Week 4 exit triggers come from segment_of()'s cut points, not new data or policy."""
    move = {
        sg.GROW: sg.DEFEND,
        sg.DEFEND: sg.GROW,
        sg.DEVELOP: sg.MAINTAIN,
        sg.MAINTAIN: sg.DEVELOP,
    }
    for seg, to in move.items():
        assert sg.EXIT_TRIGGER[seg].endswith(f"→ {to}") and "60%" in sg.EXIT_TRIGGER[seg]
    tier = {sg.GROW: sg.HIGH, sg.DEFEND: sg.HIGH, sg.DEVELOP: sg.MEDIUM, sg.MAINTAIN: sg.MEDIUM}
    for seg, to in move.items():  # crossing 60% Kisqali-first flips exactly these segments
        ad = sg.KISQALI_FIRST if to in (sg.DEFEND, sg.MAINTAIN) else sg.USES_BOTH
        assert sg.segment_of(tier[seg], ad) == to
    assert (
        sg.segment_of(sg.LOW, sg.KISQALI_FIRST) == sg.LIGHT and "20%" in sg.EXIT_TRIGGER[sg.LIGHT]
    )
    assert set(sg.EXIT_TRIGGER) == set(sg.TYPICAL_SUPPORT)


def test_call_allocation_counts_only_calls_up_to_as_of():
    """Call shares (Kira, Dec 13) use CRM calls from Jan 1 to the as-of date, never later ones."""
    early = cc_data.calls_by_hcp(datetime(2026, 3, 31, 23, 59), datetime(2026, 1, 1))
    late = cc_data.calls_by_hcp(END, datetime(2026, 1, 1))
    assert sum(early.values()) < sum(late.values())
    assert all(late.get(h, 0) >= n for h, n in early.items())


def test_access_support_is_never_assigned_by_segment():
    """Reimbursement help offered by prescribing level is the OIG inducement pattern (A2, S075): access gets its
    own line across all segments, and no segment's typical support mentions access."""
    from test_apps_command_center import _page, _text

    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    s = cc_data.segment_summary(END, run, Threshold())
    at = _page("1_Brand_insights.py", role="field_leadership")
    text = _text(at)
    # Kira, Dec 13: access sits with the payer-region view as two tiles, never in the segment section; the
    # reasoning is in the helps (the app stays clean for a room)
    helps = " ".join(md.proto.help for md in at.markdown) + " ".join(
        x.proto.help for x in (*at.metric, *at.subheader)
    )
    labels = [x.label for x in at.metric]
    assert ("Unresolved insurance problems" in labels) == bool(s["open_issues_total"])
    assert "never by doctor segment" in helps and "OIG" in helps
    seg_part = text.split("HCP segmentation")[-1]
    assert (
        "insurance problems" not in seg_part and "at risk" not in seg_part
    )  # nothing access-related under segments
    # QA review, Dec 11: no access counts or dollars per segment in any segment table. (Access by payer region
    # is allowed and shown: the OIG rule is about prescriber value, not geography; Kira, Dec 13.)
    seg_tables = [df.value for df in at.dataframe if "Segment" in df.value.columns]
    assert seg_tables
    cols = {c for df in seg_tables for c in df.columns}
    assert not any("access" in c.lower() or "at risk" in c.lower() for c in cols)
    assert "not a forecast" in helps
    assert not any("access" in v.lower() for v in sg.TYPICAL_SUPPORT.values())
    grow = next(m for m in at.markdown if "**Grow doctors" in m.value)
    assert "access" not in (grow.value.split(":**")[1] + grow.proto.help).lower()


def test_no_safety_themes_on_the_commercial_page():
    """Pharmacovigilance owns safety signals (A4): the commercial page never trends safety themes."""
    from test_apps_command_center import _page, _text

    at = _page("1_Brand_insights.py", role="field_leadership")
    text = _text(at) + " ".join(str(df.value) for df in at.dataframe)
    assert "Safety theme" not in text and "Liver tests" not in text and "liver_tests" not in text


def test_page_shows_counts_and_never_a_doctor():
    from test_apps_command_center import _page, _text

    at = _page("1_Brand_insights.py", role="field_leadership")
    text = _text(at) + " ".join(str(df.value) for df in at.dataframe)
    assert "Grow" in text and "focus here" in text
    names = {v["hcp_name"] for v in cc_data.hcp_names().values() if v.get("hcp_name")}
    assert not any(n in text for n in names)
    assert "H0" not in text  # no doctor ids either


def test_drug_safety_and_reps_cannot_open_segments():
    import cc_common
    from test_apps_command_center import _page

    assert "drug_safety" not in cc_common.PAGE_ROLES["brand_insights"]
    at = _page("1_Brand_insights.py", role="drug_safety")
    assert any("isn't part of your view" in i.value for i in at.info)
    for f in (ROOT / "app/rep_assistant").rglob("*.py"):
        assert "segment" not in f.read_text().replace("segmented_control", "")


def test_segments_are_held_between_builds():
    """Built on fixed dates (A38) and held in between, like real target lists: no reshuffle each month."""
    jun15, _ = cc_data.hcp_segments(datetime(2026, 6, 15, 9, 0))
    jun30, _ = cc_data.hcp_segments(END)
    jul31, _ = cc_data.hcp_segments(datetime(2026, 7, 31, 23, 59))  # June data published Jul 14
    assert jun15 and {h: d["segment"] for h, d in jun15.items()} == {
        h: d["segment"] for h, d in jul31.items()
    }
    assert {h: d["class_trx"] for h, d in jun30.items()} == {
        h: d["class_trx"] for h, d in jul31.items()
    }
    # before the first build with data: nothing is guessed, every target doctor counts as unknown
    docs, unknown = cc_data.hcp_segments(datetime(2026, 5, 31, 23, 59))
    assert docs == {} and unknown > 0
    b = cc_data.segment_build(END)
    assert b["build"] == datetime(2026, 6, 15, 9, 0)
    assert b["months"] == ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05"]


def test_theme_rate_denominator_counts_every_note_read():
    from pfna.insights import latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    per_q = cc_data.analysed_notes_by_quarter(run)
    assert sum(per_q.values()) == sum(1 for r in run["records"] if r["status"] == "complete")


def test_field_leadership_access_list_is_oldest_first_without_rx():
    """Access support never follows prescribing volume (A2, OIG inducement concern): the open-issue worklist
    on Field leadership is ordered oldest first and shows no prescription columns."""
    from test_apps_command_center import _page

    at = _page("2_Field_leadership.py", role="field_leadership")
    tables = [df.value for df in at.dataframe if "Days since raised" in df.value.columns]
    assert tables
    t = tables[0]
    assert not any("TRx" in c or "NBRx" in c or "share" in c.lower() for c in t.columns)
    assert list(t["Days since raised"]) == sorted(t["Days since raised"], reverse=True)


def test_pages_tell_one_story_without_duplicates():
    """Kira, Dec 11: one question per page. Market share and TRx vs the competitor live only on Brand
    insights; the revenue-at-risk figure is the same number, under the same name, on every page."""
    from test_apps_command_center import _page

    fl = _page("2_Field_leadership.py", "field_leadership")
    bi = _page("1_Brand_insights.py", "leadership")
    assert not fl.exception and not bi.exception
    fl_labels = [m.label for m in fl.metric]
    assert not any("share" in x.lower() or x.startswith("TRx") for x in fl_labels)
    risk = {m.value for a in (fl, bi) for m in a.metric if m.label == "Revenue at risk (est., WAC)"}
    bi_text = " ".join(md.value for md in bi.markdown)
    # The exact figure sits in the line's help on Brand insights (Candis, Dec 11)
    bi_help = " ".join(md.proto.help for md in bi.markdown) + " ".join(
        m.proto.help for m in bi.metric
    )
    assert len(risk) == 1 and next(iter(risk)) in bi_help  # same $ on both pages
    assert "Value at stake" not in bi_text and "lifetime value at list" not in bi_text
    subs = [s.value for s in bi.subheader]
    assert subs[0].startswith("Brand performance") and subs[-1].startswith("HCP segmentation")


def test_access_is_never_reported_by_segment():
    """OIG inducement concern (A2, SPEC v1.32): no access counts or dollars per prescriber segment."""
    from pathlib import Path

    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    s = cc_data.segment_summary(END, run, Threshold(2, 2, 2))
    assert all(b["theme_type"] != "access_barrier" for b in s["barriers"])
    page = (Path(cc_data.__file__).parent / "pages" / "1_Brand_insights.py").read_text()
    assert "open_access_issues" not in page  # no per-segment access count on the page


def test_region_themes_keep_the_privacy_minimum_and_never_show_a_territory():
    """Brief 9 'by region' (Kira, Dec 13): payer regions (three reps each, A39) can pass A14; a territory (one
    rep) never can. Hidden cells have no rate, and never exactly one is hidden per theme (A18)."""
    from pfna.insights import Threshold, aggregate, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    rr = cc_data.region_theme_rates(run, END, Threshold())
    assert {r["region"] for r in rr} <= {"North", "Central", "South"}
    assert any(r["rate"] is not None for r in rr)
    for r in rr:
        assert r["theme_type"] in cc_data.REGION_THEMES
        assert r["rate"] is None or 0 < r["rate"] <= 1
    for tt in {r["theme_type"] for r in rr}:
        assert sum(r["rate"] is None for r in rr if r["theme_type"] == tt) != 1
    terr = [t for t in run["themes"] if t["theme_type"] in cc_data.REGION_THEMES]
    assert all(c["suppressed"] for c in aggregate(terr, ["territory", "theme_type"], Threshold()))
