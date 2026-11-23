"""Synthetic brand data (SPEC v1.10, assumption A9): monthly prescription counts per prescriber and site.

No language model: a seeded script turns each HCP's hidden *pattern* (data/scenarios/brand_v1.yaml) into
counts, so the output is free and exactly reproducible. Three measures are kept separate and never mixed:

  nrx          new prescriptions the prescriber wrote that month
  trx          total prescriptions that month (new + refills for patients already on therapy)
  account_trx  total prescriptions for the whole site (this prescriber + other prescribers there)

Each row becomes available `lag_days` after month end, so the runtime's `available_at <= decision_at`
filter hides future months exactly as it hides future notes. A prescriber with pattern `no_data` has no
rows: missing data stays unknown, never zero. There are no dollar, market-share or patient-level columns.
"""

from __future__ import annotations

import calendar
import csv
import hashlib
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml

MEASURES = ("nrx", "trx", "account_trx")
COLUMNS = [
    "record_id",
    "hcp_id",
    "site_id",
    "month",
    "measure",
    "value",
    "available_at",
    "source_label",
]
PATTERNS = ("no_data", "flat_low", "flat_steady", "new_writer", "rising", "declining", "noisy")

# Share of patients on therapy who stop each month (simple, labeled assumption for refills).
MONTHLY_STOP = 0.1


def load_brand_plan(path: Path) -> dict:
    plan = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    seen: dict[str, str] = {}
    for group in plan["patterns"]:
        if group["pattern"] not in PATTERNS:
            raise ValueError(f"unknown brand pattern {group['pattern']!r}")
        for h in group["hcps"]:
            if h in seen:
                raise ValueError(f"{h} has two patterns ({seen[h]}, {group['pattern']})")
            seen[h] = group["pattern"]
    plan["pattern_of"] = seen
    return plan


def _rng(seed: int, *parts: str) -> random.Random:
    digest = hashlib.sha256(":".join([str(seed), *parts]).encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def _new_rx(pattern: str, n_months: int, rng: random.Random) -> list[int]:
    """New prescriptions per month for one prescriber."""
    out = []
    for i in range(n_months):
        t = i / max(1, n_months - 1)  # 0 → 1 across the period
        if pattern == "flat_low":
            v = rng.choice([0, 0, 1])
        elif pattern == "flat_steady":
            v = rng.choice([1, 1, 2])
        elif pattern == "new_writer":
            v = 0 if i < n_months // 2 else rng.choice([1, 1, 2])
        elif pattern == "rising":
            v = round(t * 2.5 + rng.choice([-0.4, 0, 0.4]))
        elif pattern == "declining":
            v = round((1 - t) * 2.5 + rng.choice([-0.4, 0, 0.4]))
        elif pattern == "noisy":
            v = rng.choice([0, 0, 1, 2, 3])
        else:
            raise ValueError(pattern)
        out.append(max(0, v))
    return out


def _starting_patients(pattern: str, rng: random.Random) -> int:
    """Patients already on therapy (refilling) at the start of the period."""
    return {"flat_steady": rng.randint(2, 4), "declining": rng.randint(3, 5), "noisy": rng.randint(0, 2),
            "flat_low": rng.randint(0, 1)}.get(pattern, 0)  # fmt: skip


def _available_at(month: str, lag_days: int) -> str:
    y, m = map(int, month.split("-"))
    end = date(y, m, calendar.monthrange(y, m)[1])
    return (
        datetime.combine(end + timedelta(days=lag_days), datetime.min.time())
        .replace(hour=9)
        .isoformat(timespec="minutes")
    )


def generate(plan: dict, sites: dict[str, str]) -> list[dict]:
    """Rows for every HCP in `sites` (hcp_id -> site_id) that has a pattern other than no_data."""
    months, seed, lag = plan["months"], plan["seed"], plan["lag_days"]
    rows: list[dict] = []
    for hcp_id in sorted(sites):
        pattern = plan["pattern_of"].get(hcp_id)
        if pattern is None:
            raise ValueError(f"{hcp_id} has no brand pattern")
        if pattern == "no_data":
            continue
        site_id = sites[hcp_id]
        rng = _rng(seed, hcp_id)
        new = _new_rx(pattern, len(months), rng)
        active = _starting_patients(pattern, rng)
        other_rng = _rng(seed, site_id, "other_prescribers")
        for month, nrx in zip(months, new, strict=True):
            refills = active
            trx = nrx + refills
            active = max(0, round((active + nrx) * (1 - MONTHLY_STOP)))
            other = other_rng.choice([0, 1, 2, 3, 4])  # prescribers at the site we don't follow
            avail = _available_at(month, lag)
            for measure, value, hcp in (("nrx", nrx, hcp_id), ("trx", trx, hcp_id),
                                        ("account_trx", trx + other, "")):  # fmt: skip
                rows.append({
                    "record_id": f"B-{hcp_id}-{month}-{measure}",
                    "hcp_id": hcp, "site_id": site_id, "month": month, "measure": measure,
                    "value": value, "available_at": avail, "source_label": plan["source_label"],
                })  # fmt: skip
    return rows


def write_csv(rows: list[dict], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
