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
    apr, _ = cc_data.hcp_segments(datetime(2026, 4, 13, 23, 59))
    jun, _ = cc_data.hcp_segments(END)
    assert all(apr[h]["class_trx"] <= jun[h]["class_trx"] for h in apr)


def test_summary_counts_add_up_and_barriers_respect_the_privacy_minimum():
    from pfna.insights import Threshold, latest_run

    run = cc_data.load_insights(latest_run(cc_data.INSIGHTS_RUNS))
    s = cc_data.segment_summary(END, run, Threshold())
    assert sum(r["doctors"] for r in s["segments"]) == s["doctors"] == sum(s["grid"].values())
    assert abs(sum(r["volume_share"] for r in s["segments"]) - 1) < 1e-9
    for b in s["barriers"]:
        assert b["theme_type"] in cc_data.BARRIER_TYPES  # never safety themes
        if not b["suppressed"]:
            assert b["notes"] >= 5 and b["reps"] >= 3 and b["hcps"] >= 3
        else:
            assert b["notes"] is None  # a hidden group never shows how small it was


def test_page_shows_counts_and_never_a_doctor():
    from test_apps_command_center import _page, _text

    at = _page("1_Brand_insights.py", role="field_leadership")  # segments are a tab here
    text = _text(at) + " ".join(str(df.value) for df in at.dataframe)
    assert "Grow" in text and "Where to act" in text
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
