"""Build fictional practice locations for the maps (A42, Proposed; Candis, Dec 11).

The pilot district is placed in the New York metro area (Candis, Dec 11: "a map that's local to NY"),
following Kira's nine territories inside the three payer regions (A39):

    North    T01 North (Westchester), T04 North Ridge (Rockland, Ramapo ridge),
             T05 North Valley (Hudson Valley)
    Central  T02 Central (Manhattan, Bronx, Queens), T06 Central Plains (Hempstead Plains, Nassau),
             T07 Central Lakes (Lake Grove / Lake Ronkonkoma, Suffolk)
    South    T03 South (Brooklyn, Staten Island), T08 South Coast (Long Island South Shore),
             T09 South Bay (Great South Bay)

Real US territories are aligned by ZIP code (Oracle Siebel and Veeva Align documentation, source
register); we use whole places instead, which is enough for a demo map. Each fictional practice gets a
real place's Census internal point (TIGERweb: Incorporated Places, Census Designated Places, or
County Subdivisions for the five NYC boroughs; INTPTLAT / INTPTLON) plus a small fixed offset, so
practices in one place don't sit on top of each other. Never a street address, never a real practice:
the practice names are invented, and the points are place centers, not the many real cancer centers
in this area.

Run: PYTHONPATH=src python scripts/build_site_geography.py
Writes data/pilot/geo/site_locations.csv (deterministic: the same input gives the same file).
"""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HCPS = ROOT / "data/pilot/approved_v5/hcps.csv"
ALIGNMENT = ROOT / "data/pilot/context/ctx_v3/alignment.csv"
OUT = ROOT / "data/pilot/geo/site_locations.csv"
SOURCE = "US Census Bureau TIGERweb (internal point), retrieved 2026-12-11"

# (place, lat, lon, weight): the weight is how many practices a place gets per round, so the dense
# places hold most practices, as cancer care concentrates there. Internal points from TIGERweb,
# Places_CouSub_ConCity_SubMCD current layers (4 Incorporated Places, 5 Census Designated Places,
# 1 County Subdivisions), state 36, retrieved 2026-12-11. Source register S107, S124, S125.
CITIES = {
    "T01": [  # North: Westchester
        ("White Plains", 41.0238004, -73.7510485, 3),
        ("Yonkers", 40.9458622, -73.8674464, 3),
        ("New Rochelle", 40.9232433, -73.7793439, 2),
        ("Mount Vernon", 40.9131051, -73.8293172, 1),
    ],
    "T02": [  # Central: NYC boroughs north of the harbor
        ("Manhattan", 40.7765730, -73.9702623, 4),
        ("Bronx", 40.8487111, -73.8529390, 2),
        ("Queens", 40.6546581, -73.8412089, 2),
    ],
    "T03": [  # South: NYC boroughs south of the harbor
        ("Brooklyn", 40.6350451, -73.9506398, 3),
        ("Staten Island", 40.5612628, -74.1398995, 1),
    ],
    "T04": [  # North Ridge: Rockland County
        ("Spring Valley", 41.1145669, -74.0487124, 2),
        ("Nyack", 41.0929498, -73.9152358, 1),
        ("Suffern", 41.1119828, -74.1413819, 1),
        ("Haverstraw", 41.1782452, -73.9433313, 1),
    ],
    "T05": [  # North Valley: Hudson Valley
        ("Poughkeepsie", 41.6945945, -73.9198692, 2),
        ("Newburgh", 41.5032494, -74.0196402, 1),
        ("Beacon", 41.5032396, -73.9647353, 1),
        ("Peekskill", 41.2873963, -73.9235971, 1),
    ],
    "T06": [  # Central Plains: Hempstead Plains, Nassau County
        ("Hempstead", 40.7043737, -73.6194451, 2),
        ("Garden City", 40.7254015, -73.6458824, 1),
        ("Mineola", 40.7470263, -73.6393630, 1),
        ("Westbury", 40.7598798, -73.5891846, 1),
    ],
    "T07": [  # Central Lakes: central Suffolk County
        ("Lake Grove", 40.8578166, -73.1168438, 1),
        ("Lake Ronkonkoma", 40.8303179, -73.1132984, 1),
        ("Smithtown", 40.8574820, -73.2166698, 1),
    ],
    "T08": [  # South Coast: Long Island South Shore
        ("Long Beach", 40.5858353, -73.6654031, 1),
        ("Rockville Centre", 40.6640241, -73.6380479, 1),
        ("Freeport", 40.6508506, -73.5845750, 1),
        ("Babylon", 40.6936792, -73.3260004, 1),
    ],
    "T09": [  # South Bay: Great South Bay
        ("Bay Shore", 40.7293769, -73.2501414, 2),
        ("Islip", 40.7303187, -73.2161128, 1),
        ("Sayville", 40.7475875, -73.0852315, 1),
        ("Patchogue", 40.7637098, -73.0197730, 1),
    ],
}


def _offset(site_id: str) -> tuple[float, float]:
    """A fixed offset of up to about 1 km, from the site ID (no randomness between runs). Smaller
    than in a spread-out state because the places here sit close together."""
    h = hashlib.sha1(site_id.encode()).digest()
    return (h[0] / 255 - 0.5) * 0.018, (h[1] / 255 - 0.5) * 0.024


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
                "state": "NY",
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
    print(
        f"{len(rows)} practices placed in {len({r['city'] for r in rows})} New York places → {OUT}"
    )


if __name__ == "__main__":
    main()
