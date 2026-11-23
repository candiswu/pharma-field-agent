"""Synthetic brand data (SPEC v1.10, A9): deterministic, lagged, separate measures, no dollars."""

import csv
from datetime import datetime
from pathlib import Path

import pytest

from pfna_gen.brand import COLUMNS, MEASURES, generate, load_brand_plan

ROOT = Path(__file__).resolve().parents[1]
PLAN = load_brand_plan(ROOT / "data/scenarios/brand_v1.yaml")
SITES = {h: f"S{h[1:]}" for h in PLAN["pattern_of"]}


def test_same_seed_same_numbers():
    assert generate(PLAN, SITES) == generate(PLAN, SITES)


def test_no_data_prescribers_have_no_rows():
    rows = generate(PLAN, SITES)
    for h, p in PLAN["pattern_of"].items():
        has = any(r["hcp_id"] == h or r["site_id"] == SITES[h] for r in rows)
        assert has == (p != "no_data"), h


def test_measures_are_separate_and_consistent():
    rows = generate(PLAN, SITES)
    by = {(r["site_id"], r["month"], r["measure"]): r["value"] for r in rows}
    assert {r["measure"] for r in rows} == set(MEASURES)
    for (site, month, m), v in by.items():
        assert isinstance(v, int) and v >= 0
        if m == "nrx":
            assert by[(site, month, "trx")] >= v  # total includes new
            assert (
                by[(site, month, "account_trx")] >= by[(site, month, "trx")]
            )  # site includes prescriber


def test_rows_become_available_after_month_end_plus_lag():
    for r in generate(PLAN, SITES):
        y, m = map(int, r["month"].split("-"))
        month_end = datetime(y + (m == 12), m % 12 + 1, 1)
        assert (datetime.fromisoformat(r["available_at"]) - month_end).days == PLAN["lag_days"] - 1


def test_no_dollar_share_or_patient_columns():
    assert not {
        c for c in COLUMNS if any(w in c for w in ("usd", "dollar", "share", "patient", "price"))
    }


def test_account_rows_are_site_level():
    for r in generate(PLAN, SITES):
        assert (r["hcp_id"] == "") == (r["measure"] == "account_trx")


def test_unknown_hcp_is_refused():
    with pytest.raises(ValueError):
        generate(PLAN, {"H999": "S999"})


def test_saved_csv_matches_generator():
    path = ROOT / "data/pilot/brand/brand_v1/brand_metrics.csv"
    if not path.exists():
        pytest.skip("brand_v1 not generated yet")
    saved = list(csv.DictReader(path.open(encoding="utf-8")))
    sites = {r["hcp_id"]: r["site_id"] for r in saved if r["hcp_id"]}
    regen = [
        r
        for r in generate(PLAN, {**SITES, **sites})
        if r["hcp_id"] in sites or r["site_id"] in sites.values()
    ]
    assert [{k: str(r[k]) for k in COLUMNS} for r in regen] == saved


def test_runtime_never_imports_brand_generator():
    for p in (ROOT / "src/pfna").rglob("*.py"):
        assert "pfna_gen" not in p.read_text(encoding="utf-8"), p
