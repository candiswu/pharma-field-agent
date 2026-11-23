"""Brand step 2: synthetic brand data built on top of generated notes (SPEC v1.11; A9, A13).

Inputs: the research-based rules in `config/brand_rules.yaml` and the checked anchors from
`brand_anchors.py`. No language model writes numbers: a seeded script does, so the result is free and
exactly reproducible. For each prescriber it picks a prescribing pattern that the notes allow, simulates
patients on therapy, and writes separate measures (never mixed):

  family B, prescriber:  nbrx (new-to-brand patients), nrx (new prescriptions incl. renewals),
                         trx (new prescriptions + refills)
  family A, account:     account_cartons (cartons shipped to a practice's own pharmacy, by NDC; only
                         practices with in-office dispensing; never split between prescribers)

Every row is available `lag_days` after month end, so `available_at <= decision_at` hides future months.
A prescriber with the `not_reported` pattern has no prescriber rows (unknown, never zero). After
generation, `check_alignment` proves that no stated anchor is contradicted; the build fails otherwise.
The notes are only read, never changed.
"""

from __future__ import annotations

import calendar
import csv
import hashlib
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import yaml

from .brand_anchors import load_anchors

COLUMNS = ["record_id", "family", "measure", "unit", "hcp_id", "site_id", "ndc", "month", "value",
           "available_at", "source_label"]  # fmt: skip
PRESCRIBER_MEASURES = ("nbrx", "nrx", "trx")
PATTERNS = ("occasional", "steady", "new_writer", "rising", "declining", "noisy", "not_reported")
ON_THERAPY = ("has_patients_on_therapy", "patient_on_therapy_event")


def _rng(seed: int, *parts: str) -> random.Random:
    digest = hashlib.sha256(":".join([str(seed), *parts]).encode()).hexdigest()
    return random.Random(int(digest[:16], 16))


def _available_at(month: str, lag_days: int) -> str:
    y, m = map(int, month.split("-"))
    end = date(y, m, calendar.monthrange(y, m)[1])
    when = datetime.combine(end + timedelta(days=lag_days), datetime.min.time()).replace(hour=9)
    return when.isoformat(timespec="minutes")


# --- patterns -------------------------------------------------------------------------------------
def _nbrx(pattern: str, n: int, rng: random.Random) -> list[int]:
    out = []
    for i in range(n):
        t = i / max(1, n - 1)
        if pattern == "occasional":
            v = rng.choice([0, 0, 1])
        elif pattern == "steady":
            v = rng.choice([1, 1, 2])
        elif pattern == "new_writer":
            v = 0 if i < n // 2 else rng.choice([1, 1, 2])
        elif pattern == "rising":
            v = round(t * 3 + rng.choice([-0.4, 0, 0.4]))
        elif pattern == "declining":
            v = round((1 - t) * 3 + rng.choice([-0.4, 0, 0.4]))
        elif pattern == "noisy":
            v = rng.choice([0, 0, 1, 2, 3])
        else:
            raise ValueError(f"unknown pattern {pattern!r}")
        out.append(max(0, v))
    return out


def _starting(pattern: str, rng: random.Random) -> int:
    lo, hi = {"occasional": (0, 1), "steady": (2, 4), "new_writer": (0, 0), "rising": (0, 1),
              "declining": (3, 5), "noisy": (0, 2)}[pattern]  # fmt: skip
    return rng.randint(lo, hi)


def simulate(
    pattern: str, months: list[str], beh: dict, rng: random.Random
) -> dict[str, list[int]]:
    """Monthly nbrx / nrx / trx / reduced-dose fills for one prescriber."""
    nb = _nbrx(pattern, len(months), rng)
    active = _starting(pattern, rng)
    out = {"nbrx": [], "nrx": [], "trx": [], "reduced": []}
    for new in nb:
        renewals = sum(rng.random() < 1 / beh["renewal_every_months"] for _ in range(active))
        trx = (
            new + active
        )  # every patient on therapy fills once a month (one 21-day cycle per 28 days)
        out["nbrx"].append(new)
        out["nrx"].append(new + renewals)
        out["trx"].append(trx)
        out["reduced"].append(sum(rng.random() < beh["dose_reduced_share"] for _ in range(trx)))
        active = sum(rng.random() >= beh["monthly_stop_rate"] for _ in range(active + new))
    return out


# --- alignment ------------------------------------------------------------------------------------
def allowed_patterns(anchors: list[dict]) -> set[str]:
    allowed = set(PATTERNS)
    facts = {a["fact"] for a in anchors if a["certainty"] == "stated"}
    if facts & set(ON_THERAPY):
        allowed.discard("not_reported")
    if "mainly_uses_other_therapy" in facts:
        allowed &= {"occasional", "new_writer", "not_reported"}
    if "not_yet_convinced" in facts:
        allowed &= {"occasional", "new_writer", "rising", "not_reported"}
    return allowed


def hard_violations(sim: dict | None, months: list[str], anchors: list[dict]) -> list[str]:
    out = []
    for a in anchors:
        if a["certainty"] != "stated" or a["fact"] not in ON_THERAPY:
            continue
        if sim is None:
            out.append(f"{a['record_id']}: {a['fact']} but prescriber not reported")
        elif a["month"] in months and sim["trx"][months.index(a["month"])] < 1:
            out.append(
                f"{a['record_id']}: {a['fact']} but total prescriptions are 0 in {a['month']}"
            )
    return out


def soft_misses(sim: dict | None, months: list[str], anchors: list[dict]) -> list[str]:
    out = []
    for a in anchors:
        if a["certainty"] != "stated" or sim is None or a["month"] not in months:
            continue
        i = months.index(a["month"])
        window = {"patient_about_to_start": 3, "coverage_obtained": 2}.get(a["fact"])
        if window and sum(sim["nbrx"][i : i + window]) < 1:
            out.append(f"{a['record_id']}: {a['fact']} without a new-to-brand patient soon after")
        if a["fact"] == "uses_both_options" and sum(sim["trx"]) < 1:
            out.append(f"{a['record_id']}: uses both options but no activity")
    return out


def choose(hcp_id: str, anchors: list[dict], rules: dict) -> tuple[str, dict | None, dict]:
    """Pick a pattern + simulation that breaks no stated anchor and meets as many soft ones as possible."""
    months, beh, seed = rules["months"], rules["behaviour"], rules["seed"]
    allowed = sorted(allowed_patterns(anchors))
    order_rng = _rng(seed, hcp_id, "pattern")
    # not_reported is rare (weight 1 vs 6): most prescribers appear in the data
    order = sorted(allowed, key=lambda p: order_rng.random() * (6 if p == "not_reported" else 1))
    best = None
    for pattern in order:
        for salt in range(40):
            sim = None if pattern == "not_reported" else simulate(pattern, months, beh, _rng(seed, hcp_id, pattern, str(salt)))  # fmt: skip
            if hard_violations(sim, months, anchors):
                continue
            misses = soft_misses(sim, months, anchors)
            cand = (len(misses), pattern, sim, salt, misses)
            if best is None or cand[0] < best[0]:
                best = cand
            if not misses:
                break
        if best and best[0] == 0 and best[1] == pattern:
            break
    if best is None:
        raise ValueError(f"{hcp_id}: no pattern satisfies its stated anchors")
    _, pattern, sim, salt, misses = best
    return pattern, sim, {"allowed": allowed, "salt": salt, "soft_misses": misses}


# --- build ----------------------------------------------------------------------------------------
def generate(
    rules: dict, sites: dict[str, str], anchors: dict[str, list[dict]]
) -> tuple[list[dict], dict]:
    months, beh, seed, lag = rules["months"], rules["behaviour"], rules["seed"], rules["lag_days"]
    label, meas = rules["source_label"], rules["measures"]
    rows, decisions = [], {}
    site_trx: dict[str, list[int]] = {}
    site_reduced: dict[str, list[int]] = {}
    for hcp_id in sorted(sites):
        if hcp_id not in anchors:
            raise ValueError(f"{hcp_id}: no anchor file (run the anchors step first)")
        pattern, sim, info = choose(hcp_id, anchors[hcp_id], rules)
        decisions[hcp_id] = {"pattern": pattern, **info,
                             "stated_anchors": [a for a in anchors[hcp_id] if a["certainty"] == "stated"]}  # fmt: skip
        if sim is None:
            continue
        site = sites[hcp_id]
        site_trx.setdefault(site, [0] * len(months))
        site_reduced.setdefault(site, [0] * len(months))
        for i, month in enumerate(months):
            site_trx[site][i] += sim["trx"][i]
            site_reduced[site][i] += sim["reduced"][i]
            for m in PRESCRIBER_MEASURES:
                rows.append({"record_id": f"B-{hcp_id}-{month}-{m}", "family": "B", "measure": m,
                             "unit": meas[m]["unit"], "hcp_id": hcp_id, "site_id": site, "ndc": "",
                             "month": month, "value": sim[m][i], "available_at": _available_at(month, lag),
                             "source_label": label})  # fmt: skip
    # Family A: practices with their own pharmacy (decided per site, independent of the notes).
    lo, hi = beh["in_house_fill_share"]
    o_lo, o_hi = beh["other_prescriber_fills"]
    for site in sorted(set(sites.values())):
        r = _rng(seed, site, "dispensing")
        if r.random() >= beh["in_office_dispensing_share"]:
            continue
        decisions.setdefault("_sites", {})[site] = "in_office_dispensing"
        share = r.uniform(lo, hi)
        trx = site_trx.get(site, [0] * len(months))
        red = site_reduced.get(site, [0] * len(months))
        for i, month in enumerate(months):
            in_house = round(trx[i] * share) + r.randint(o_lo, o_hi)
            reduced = min(in_house, round(red[i] * share))
            for dose, n in (("400mg", in_house - reduced), ("200mg", reduced)):
                ndc = rules["ndc_by_dose"][dose]["ndc"]
                rows.append({"record_id": f"A-{site}-{month}-{ndc}", "family": "A", "measure": "account_cartons",
                             "unit": meas["account_cartons"]["unit"], "hcp_id": "", "site_id": site, "ndc": ndc,
                             "month": month, "value": n, "available_at": _available_at(month, lag),
                             "source_label": label})  # fmt: skip
    return rows, decisions


def check_alignment(
    rows: list[dict], anchors: dict[str, list[dict]], months: list[str]
) -> list[str]:
    """Independent re-check on the final rows: no stated anchor may be contradicted."""
    sims: dict[str, dict] = {}
    for r in rows:
        if r["family"] == "B":
            sims.setdefault(r["hcp_id"], {m: [0] * len(months) for m in PRESCRIBER_MEASURES})
            sims[r["hcp_id"]][r["measure"]][months.index(r["month"])] = int(r["value"])
    out = []
    for hcp_id, anc in anchors.items():
        out += [f"{hcp_id} {v}" for v in hard_violations(sims.get(hcp_id), months, anc)]
    for s in sims.values():
        for i in range(len(months)):
            if not s["nbrx"][i] <= s["nrx"][i] <= s["trx"][i]:
                out.append("measure order broken (nbrx <= nrx <= trx)")
    return out


def hcp_sites(root: Path, note_sets: list[str]) -> dict[str, str]:
    sites: dict[str, str] = {}
    for d in note_sets:
        for r in csv.DictReader((root / d / "notes.csv").open(encoding="utf-8")):
            if r["hcp_id"]:
                sites.setdefault(r["hcp_id"], r["site_id"])
    return sites


def build_brand_set(root: Path, note_sets: list[str], set_dir: Path, raw_dir: Path, rules_path: Path,
                    check: bool = False) -> bool:  # fmt: skip
    rules = yaml.safe_load(rules_path.read_text(encoding="utf-8"))
    sites = hcp_sites(root, note_sets)
    anchors = load_anchors(set_dir / "anchors")
    rows, decisions = generate(rules, sites, anchors)
    problems = check_alignment(rows, {h: anchors[h] for h in sites}, rules["months"])
    out = set_dir / "brand_metrics.csv"
    if check:
        saved = list(csv.DictReader(out.open(encoding="utf-8")))
        same = [{k: str(r[k]) for k in COLUMNS} for r in rows] == saved
        print(
            "brand data matches the saved CSV" if same else "brand data DIFFERS from the saved CSV"
        )
        return same and not problems
    if problems:
        print("Alignment FAILED; nothing written:\n- " + "\n- ".join(problems))
        return False
    set_dir.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    raw_dir.mkdir(parents=True, exist_ok=True)
    (raw_dir / "patterns.json").write_text(
        json.dumps(decisions, indent=1, ensure_ascii=False), encoding="utf-8"
    )
    pats = {h: d["pattern"] for h, d in decisions.items() if not h.startswith("_")}
    soft = {
        h: d["soft_misses"]
        for h, d in decisions.items()
        if not h.startswith("_") and d["soft_misses"]
    }
    sha = hashlib.sha256(rules_path.read_bytes()).hexdigest()[:16]
    n_rep = sum(p != "not_reported" for p in pats.values())
    disp = sorted(decisions.get("_sites", {}))
    (set_dir / "MANIFEST.md").write_text(
        f"# Synthetic brand data `{set_dir.name}`\n\n"
        "Fictional. Built by `scripts/generate_brand.py` on top of the notes listed below (notes unchanged).\n"
        "Rules: `config/brand_rules.yaml`; research: `research/brand_data/BRAND_DATA_RESEARCH.md`; "
        "assumptions A9, A13 (open, mentor to confirm).\n\n"
        f"- Rules sha {sha}, seed {rules['seed']}; months {rules['months'][0]} to {rules['months'][-1]}; "
        f"available {rules['lag_days']} days after month end\n"
        f"- Note sets: {', '.join(note_sets)}\n"
        f"- Prescribers: {len(pats)} ({n_rep} reported; not reported: "
        f"{', '.join(h for h, p in sorted(pats.items()) if p == 'not_reported') or 'none'})\n"
        f"- Practices with in-office dispensing (account cartons): {', '.join(disp) or 'none'}\n"
        f"- Rows: {len(rows)}; measures nbrx, nrx, trx (prescriber) and account_cartons (practice, by NDC)\n"
        f"- Alignment: 0 stated anchors contradicted; soft preferences not met: {len(soft)} "
        f"({'; '.join(f'{h}: {m[0]}' for h, m in soft.items()) or 'none'})\n"
        "- Patterns per prescriber are hidden in `runs/brand/<set>/patterns.json` (never runtime input).\n",
        encoding="utf-8",
    )
    print(f"{out}: {len(rows)} rows; {n_rep}/{len(pats)} prescribers reported; alignment OK")
    return True
