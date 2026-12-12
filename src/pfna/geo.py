"""Fictional practice locations for the maps (A42, Proposed; built by
scripts/build_site_geography.py). City-level points only: no street address, no real practice."""

from __future__ import annotations

import csv
from pathlib import Path

DEFAULT_GEO = Path(__file__).resolve().parents[2] / "data/pilot/geo/site_locations.csv"
# Dec 11: the footer states the data is synthetic once; the map caption only says how precise a dot is.
CAPTION = (
    "Dots are placed at town or borough level (US Census place points, slightly offset so practices "
    "don't overlap), not at street addresses."
)


def site_locations(path: Path = DEFAULT_GEO) -> dict[str, dict]:
    """site_id -> {site_name, territory_id, city, state, lat, lon}. Empty if the file is missing."""
    path = Path(path)
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as f:
        return {
            r["site_id"]: {**r, "lat": float(r["lat"]), "lon": float(r["lon"])}
            for r in csv.DictReader(f)
        }
