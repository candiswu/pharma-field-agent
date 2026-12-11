"""Fictional practice locations for the maps (A42, Proposed; built by
scripts/build_site_geography.py). City-level points only: no street address, no real practice."""

from __future__ import annotations

import csv
from pathlib import Path

DEFAULT_GEO = Path(__file__).resolve().parents[2] / "data/pilot/geo/site_locations.csv"
CAPTION = (
    "Fictional practices placed at real New York places (US Census place points, a small offset so "
    "practices don't overlap). No real practice or address. Real territories are built from ZIP "
    "codes; this demo uses whole towns and boroughs."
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
