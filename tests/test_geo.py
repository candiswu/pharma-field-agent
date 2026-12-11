"""Fictional geography for the maps (A42, Proposed; Candis, Dec 11)."""

import csv
import importlib.util
from pathlib import Path

from pfna import geo

ROOT = Path(__file__).resolve().parents[1]


def _script():
    spec = importlib.util.spec_from_file_location(
        "geo_build", ROOT / "scripts/build_site_geography.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_practice_has_a_city_point_in_its_own_territory():
    locs = geo.site_locations()
    hcps = list(csv.DictReader((ROOT / "data/pilot/approved_v5/hcps.csv").open(encoding="utf-8")))
    align = {
        r["site_id"]: r["territory_id"]
        for r in csv.DictReader((ROOT / "data/pilot/context/ctx_v3/alignment.csv").open())
    }
    assert {h["site_id"] for h in hcps} == set(locs)
    for site_id, loc in locs.items():
        assert loc["territory_id"] == align[site_id]
        # New York metro and Hudson Valley (Staten Island to Poughkeepsie, Suffern to Patchogue)
        assert 40.4 < loc["lat"] < 41.9 and -74.4 < loc["lon"] < -72.8
        assert loc["state"] == "NY" and "Census" in loc["coord_source"]


def test_geography_file_is_rebuilt_exactly_by_its_script():
    rows = _script().build()
    on_disk = list(csv.DictReader(geo.DEFAULT_GEO.open(encoding="utf-8")))
    assert [{k: str(v) for k, v in r.items()} for r in rows] == on_disk


def test_no_street_addresses_only_cities():
    for loc in geo.site_locations().values():
        assert not any(ch.isdigit() for ch in loc["city"])
