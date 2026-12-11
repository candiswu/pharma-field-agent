"""Build fictional practice locations for the maps (A40, Proposed; Candis, Dec 11).

The pilot district is placed in Ohio: North around Cleveland and Toledo, Central around Columbus,
South around Cincinnati and Dayton. Real US territories are aligned by ZIP code (Oracle Siebel and
Veeva Align documentation, source register); we use whole cities instead, which is enough for a demo
map. Each fictional practice gets a real city's Census internal point (TIGERweb Places, INTPTLAT /
INTPTLON) plus a small fixed offset, so practices in one city don't sit on top of each other. Never a
street address, never a real practice: the practice names are invented.

Run: PYTHONPATH=src python scripts/build_site_geography.py
Writes data/pilot/geo/site_locations.csv (deterministic: the same input gives the same file).
"""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HCPS = ROOT / "data/pilot/approved_v4/hcps.csv"
ALIGNMENT = ROOT / "data/pilot/context/ctx_v2/alignment.csv"
OUT = ROOT / "data/pilot/geo/site_locations.csv"
SOURCE = "US Census Bureau TIGERweb Places (internal point), retrieved 2026-12-11"

# (city, lat, lon, weight): the weight is how many practices a city gets per round, so the big
# metros hold most practices, as cancer care concentrates in metro areas.
CITIES = {
    "T01": [  # North
        ("Cleveland", 41.4784623, -81.6794351, 3),
        ("Akron", 41.0804559, -81.5214295, 2),
        ("Toledo", 41.6640710, -83.5818608, 2),
        ("Canton", 40.8076499, -81.3672284, 1),
        ("Youngstown", 41.0990950, -80.6459017, 1),
    ],
    "T02": [  # Central
        ("Columbus", 39.9873674, -82.9851797, 4),
        ("Mansfield", 40.7663082, -82.5316587, 1),
        ("Newark", 40.0715032, -82.4242210, 1),
        ("Zanesville", 39.9570266, -82.0119544, 1),
    ],
    "T03": [  # South
        ("Cincinnati", 39.1401830, -84.5058289, 3),
        ("Dayton", 39.7847429, -84.1996322, 2),
        ("Chillicothe", 39.3405024, -82.9961023, 1),
        ("Portsmouth", 38.7533774, -82.9494591, 1),
        ("Athens", 39.3262858, -82.1001865, 1),
    ],
}


def _offset(site_id: str) -> tuple[float, float]:
    """A fixed offset of up to about 2 km, from the site ID (no randomness between runs)."""
    h = hashlib.sha1(site_id.encode()).digest()
    return (h[0] / 255 - 0.5) * 0.036, (h[1] / 255 - 0.5) * 0.05


def build() -> list[dict]:
    hcps = list(csv.DictReader(HCPS.open(encoding="utf-8")))
    terr = {
        r["site_id"]: r["territory_id"] for r in csv.DictReader(ALIGNMENT.open(encoding="utf-8"))
    }
    sites: dict[str, str] = {}
    for h in hcps:
        sites.setdefault(h["site_id"], h["site_name"])
    rows = []
    for tid, cities in CITIES.items():
        slots = [c for c in cities for _ in range(c[3])]
        mine = sorted(s for s in sites if terr.get(s) == tid)
        for n, site_id in enumerate(mine):
            city, lat, lon, _ = slots[n % len(slots)]
            dlat, dlon = _offset(site_id)
            rows.append({
                "site_id": site_id,
                "site_name": sites[site_id],
                "territory_id": tid,
                "city": city,
                "state": "OH",
                "lat": round(lat + dlat, 5),
                "lon": round(lon + dlon, 5),
                "coord_source": SOURCE,
            })  # fmt: skip
    missing = sorted(set(sites) - {r["site_id"] for r in rows})
    if missing:
        raise SystemExit(f"sites without a territory: {missing}")
    return rows


def main() -> None:
    rows = build()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} practices placed in {len({r['city'] for r in rows})} Ohio cities → {OUT}")


if __name__ == "__main__":
    main()
