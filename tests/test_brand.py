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


def test_saved_brand_v2_matches_rules_and_anchors():
    path = ROOT / "data/pilot/brand/brand_v2/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v2 not built")
    from pfna_gen.brand import build_brand_set

    sets = [
        "data/pilot/approved_v2",
        "data/pilot/generated/smoke-1",
        "data/pilot/generated/gen-v5-1",
    ]
    assert build_brand_set(ROOT, sets, path.parent, ROOT / "runs/brand/brand_v2",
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
    with open(ROOT / "data/pilot/brand/brand_v2/brand_metrics.csv", encoding="utf-8") as f:
        assert next(csv.reader(f)) == COLUMNS
