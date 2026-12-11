"""Brand data built on top of notes (SPEC v1.11): anchors are checked, numbers never contradict the notes,
measures stay separate, missing stays unknown, and the runtime never imports the generator."""

import csv
from pathlib import Path

import pytest
import yaml

from pfna_gen.brand import (
    COLUMNS,
    allowed_patterns,
    check_alignment,
    generate,
    hard_violations,
)
from pfna_gen.brand_anchors import Record, extract_with_rules, validate

ROOT = Path(__file__).resolve().parents[1]
RULES = yaml.safe_load((ROOT / "config/brand_rules.yaml").read_text(encoding="utf-8"))
MONTHS = RULES["months"]
RECS = [
    Record(
        "H900-N01",
        "2026-01-10T10:00",
        "physician",
        "She has started a few adjuvant patients on Kisqali.",
    ),
    Record(
        "H900-N02",
        "2026-03-05T10:00",
        "nurse",
        "She thinks the coverage came through for that patient.",
    ),
]


def anchor(rid, fact, month, certainty="stated"):
    return {"record_id": rid, "fact": fact, "month": month, "certainty": certainty, "quote": "x"}


def test_anchor_quotes_must_be_verbatim_and_in_this_history():
    res = validate("H900", RECS, [
        {"record_id": "H900-N01", "quote": "started a few adjuvant patients", "fact": "has_patients_on_therapy", "certainty": "stated"},
        {"record_id": "H900-N01", "quote": "started many patients", "fact": "has_patients_on_therapy", "certainty": "stated"},
        {"record_id": "H901-N01", "quote": "started", "fact": "has_patients_on_therapy", "certainty": "stated"},
        {"record_id": "H900-N01", "quote": "started", "fact": "made_up_fact", "certainty": "stated"},
    ])  # fmt: skip
    assert len(res.anchors) == 1 and res.anchors[0]["month"] == "2026-01"
    assert {r["reason"] for r in res.rejected} == {
        "quote not found word for word", "record not in this HCP's history", "fact not allowed"}  # fmt: skip


def test_rules_fallback_marks_hedged_statements_uncertain():
    facts = {(a["fact"], a["certainty"]) for a in extract_with_rules("H900", RECS).anchors}
    assert ("has_patients_on_therapy", "stated") in facts
    assert ("coverage_obtained", "uncertain") in facts


def test_stated_on_therapy_forbids_not_reported_and_zero_months():
    anc = [anchor("H900-N01", "has_patients_on_therapy", "2026-01")]
    assert "not_reported" not in allowed_patterns(anc)
    zero = {m: [0] * 6 for m in ("nbrx", "nrx", "trx")}
    assert hard_violations(zero, MONTHS, anc)
    assert hard_violations(None, MONTHS, anc)


def test_uncertain_anchors_never_constrain():
    anc = [anchor("H900-N02", "has_patients_on_therapy", "2026-03", "uncertain")]
    assert "not_reported" in allowed_patterns(anc)
    assert not hard_violations(None, MONTHS, anc)


def test_competitor_preference_keeps_volume_low():
    assert allowed_patterns([anchor("H900-N01", "mainly_uses_other_therapy", "2026-01")]) == {
        "occasional", "new_writer", "not_reported"}  # fmt: skip


def test_generated_data_respects_anchors_and_measure_order():
    sites = {"H900": "S900", "H901": "S901"}
    anchors = {"H900": [anchor("H900-N01", "has_patients_on_therapy", "2026-01")], "H901": []}
    rows, decisions = generate(RULES, sites, anchors)
    assert not check_alignment(rows, anchors, MONTHS)
    assert decisions["H900"]["pattern"] != "not_reported"
    assert generate(RULES, sites, anchors)[0] == rows  # seeded: same input, same numbers


def test_missing_anchor_file_is_an_error():
    with pytest.raises(ValueError):
        generate(RULES, {"H900": "S900"}, {})


def test_account_rows_are_not_attributed_to_prescribers():
    rows, _ = generate(
        RULES,
        {f"H9{i:02d}": f"S9{i:02d}" for i in range(20)},
        {f"H9{i:02d}": [] for i in range(20)},
    )
    acct = [r for r in rows if r["family"] == "A"]
    assert acct and all(
        r["hcp_id"] == "" and r["ndc"] and r["measure"] == "account_cartons" for r in acct
    )
    assert all(r["ndc"] == "" for r in rows if r["family"] == "B")


def test_no_dollar_share_patient_or_claims_columns():
    bad = ("usd", "dollar", "share", "patient", "price", "claim", "decile")
    assert not [c for c in COLUMNS if any(w in c for w in bad)]


def test_saved_brand_v3_matches_rules_and_anchors():
    path = ROOT / "data/pilot/brand/brand_v3/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v3 not built")
    from pfna_gen.brand import build_brand_set

    sets = [
        "data/pilot/approved_v2",
        "data/pilot/generated/smoke-1",
        "data/pilot/generated/gen-v5-1",
    ]
    assert build_brand_set(ROOT, sets, path.parent, ROOT / "runs/brand/brand_v3",
                           ROOT / "config/brand_rules.yaml", check=True)  # fmt: skip


def test_brand_rows_become_available_after_month_end():
    rows, _ = generate(RULES, {"H900": "S900"}, {"H900": []})
    for r in rows:
        assert r["available_at"][:7] > r["month"]


def test_runtime_never_imports_the_generator():
    for p in (ROOT / "src/pfna").rglob("*.py"):
        assert "pfna_gen" not in p.read_text(encoding="utf-8"), p


def test_notes_are_not_written_by_the_brand_step():
    src = (ROOT / "src/pfna_gen/brand.py").read_text() + (
        ROOT / "src/pfna_gen/brand_anchors.py"
    ).read_text()
    assert 'notes.csv").open("w"' not in src and 'notes.csv").write' not in src
    with open(ROOT / "data/pilot/brand/brand_v3/brand_metrics.csv", encoding="utf-8") as f:
        assert next(csv.reader(f)) == COLUMNS


# --- brand_v3 (2026-12-02): mentor's review, S059 --------------------------------------------------
def test_stop_rate_is_front_loaded():
    from pfna_gen.brand import stop_rate

    beh = RULES["behaviour"]
    assert stop_rate(0, beh) > stop_rate(4, beh) > stop_rate(12, beh) > 0
    survive_year = 1.0
    for m in range(12):
        survive_year *= 1 - stop_rate(m, beh)
    assert 0.6 < survive_year < 0.9  # not the ~60% first-year stopping of a flat 8%/month


def test_stated_stop_or_pause_removes_a_patient():
    anc = [
        anchor("H900-N01", "has_patients_on_therapy", "2026-01"),
        {**anchor("H900-N02", "patient_on_therapy_event", "2026-02"),
         "quote": "the team has paused treatment while they look into it"},
    ]  # fmt: skip
    rows, _ = generate(RULES, {"H900": "S900"}, {"H900": anc})
    s = {m: [0] * 6 for m in ("nbrx", "trx")}
    for r in rows:
        if r["family"] == "B" and r["measure"] in s:
            s[r["measure"]][MONTHS.index(r["month"])] = float(r["value"])
    assert s["trx"][2] - s["nbrx"][2] <= s["trx"][1] - 1
    assert not check_alignment(rows, {"H900": anc}, MONTHS, RULES)


def test_dose_reduction_is_not_a_stop():
    from pfna_gen.brand import stop_anchors

    anc = [{**anchor("H900-N02", "patient_on_therapy_event", "2026-02"),
            "quote": "had QT prolongation on a recent ECG, and her dose was reduced"}]  # fmt: skip
    assert stop_anchors(anc, RULES) == []


def test_dispensing_practices_match_the_rule_exactly():
    n = 40
    _, decisions = generate(RULES, {f"H9{i:02d}": f"S9{i:02d}" for i in range(n)},
                            {f"H9{i:02d}": [] for i in range(n)})  # fmt: skip
    share = RULES["behaviour"]["in_office_dispensing_share"]
    assert len(decisions["_sites"]) == round(share * n)


def test_saved_brand_v3_shares_are_close_to_the_rules():
    path = ROOT / "data/pilot/brand/brand_v3/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v3 not built")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    cart = [r for r in rows if r["family"] == "A"]
    low = sum(float(r["value"]) for r in cart if r["ndc"] == RULES["ndc_by_dose"]["200mg"]["ndc"])
    share = low / sum(float(r["value"]) for r in cart)
    assert abs(share - RULES["behaviour"]["dose_reduced_share"]) < 0.04
    assert {r["ndc"] for r in cart} <= {d["ndc"] for d in RULES["ndc_by_dose"].values()}


def test_stale_anchor_quotes_fail_the_build():
    from pfna_gen.brand import stale_anchors

    anchors = {"H017": [{**anchor("H017-N02", "patient_on_therapy_event", "2026-02"),
                         "quote": "Call from one of Dr. Okafor's nurses at Silverline."}]}  # fmt: skip
    assert stale_anchors(ROOT, ["data/pilot/generated/gen-v5-1"], anchors)


# --- CDK4/6 class total (mentor, S059; brand_v4 on, 2026-12-10) ----------------------------------------
def _class_totals(rows, hcp):
    k = sum(float(r["value"]) for r in rows if r["hcp_id"] == hcp and r["measure"] == "trx")
    c = sum(float(r["value"]) for r in rows if r["hcp_id"] == hcp and r["measure"] == "class_trx")
    return k, c


def test_class_total_is_off_unless_asked():
    rows, _ = generate(RULES, {"H900": "S900"}, {"H900": []})
    assert not [r for r in rows if r["measure"].startswith("class_")]
    assert "brand_v3" not in RULES["class_view"]["applies_to_sets"]


def test_class_total_covers_kisqali_and_follows_the_notes():
    sites = {f"H9{i:02d}": f"S9{i:02d}" for i in range(12)}
    anchors = {h: [anchor(f"{h}-N01", "mainly_uses_other_therapy", "2026-01")] for h in sites}
    rows, decisions = generate(RULES, sites, anchors, class_view=True)
    assert not check_alignment(rows, anchors, MONTHS, RULES)
    for h, d in decisions.items():
        if h.startswith("_") or d["pattern"] == "not_reported":
            continue
        k, c = _class_totals(rows, h)
        assert c > 0 and 2 * k < c, (
            h
        )  # "mostly uses abemaciclib" -> Kisqali under half of the class
    # abemaciclib is shown by itself (A9; Kira 2026-12-10) and adds up to the class total
    assert {"abemaciclib_nbrx", "abemaciclib_trx"} <= {r["measure"] for r in rows}
    for h in {r["hcp_id"] for r in rows if r["measure"] == "class_trx"}:
        for m in MONTHS:
            v = {r["measure"]: r["value"] for r in rows if r["hcp_id"] == h and r["month"] == m}
            assert v["trx"] + v["abemaciclib_trx"] == v["class_trx"]
            assert v["nbrx"] + v["abemaciclib_nbrx"] == v["class_nbrx"]


def test_class_check_catches_a_class_total_below_kisqali():
    rows, _ = generate(RULES, {"H900": "S900"}, {"H900": [anchor("H900-N01", "has_patients_on_therapy", "2026-01")]},
                       class_view=True)  # fmt: skip
    broken = [dict(r, value=0) if r["measure"] == "class_trx" else r for r in rows]
    assert any(
        "class total below Kisqali" in p for p in check_alignment(broken, {"H900": []}, MONTHS)
    )


def test_saved_brand_v4_has_the_class_total():
    path = ROOT / "data/pilot/brand/brand_v4/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v4 not built")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    hcps = {r["hcp_id"] for r in rows if r["measure"] == "trx"}
    assert hcps and hcps == {r["hcp_id"] for r in rows if r["measure"] == "class_trx"}
    for h in hcps:
        k, c = _class_totals(rows, h)
        assert 0 < c and k <= c, h


# --- market trend model (brand_v4 on, 2026-12-10; S001, S034, S083, S084) ------------------------------
def test_trend_model_is_off_for_brand_v3_and_on_for_brand_v4():
    sets = RULES["trend_model"]["applies_to_sets"]
    assert (
        "brand_v3" not in sets and "brand_v4" in sets and "brand_v5" in sets
    )  # v5: pilot_v7, 9 reps


def test_launch_stock_starts_january_with_patients_from_since_approval():
    from random import Random

    from pfna_gen.brand import launch_stock

    tm, beh = RULES["trend_model"], RULES["behaviour"]
    steady = launch_stock("steady", "2026-01", tm, beh, Random(1))
    assert (
        len(steady) >= 5 and max(steady) <= 16
    )  # approved Sept 2024 -> at most 16 months on therapy
    assert launch_stock("new_writer", "2026-01", tm, beh, Random(1)) == []


def test_saved_brand_v4_follows_the_sourced_direction():
    path = ROOT / "data/pilot/brand/brand_v4/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v4 not built")
    from pfna_gen.brand import trend_problems

    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    assert trend_problems(rows, RULES) == []
