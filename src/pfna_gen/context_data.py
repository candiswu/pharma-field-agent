"""Context datasets for the data spine (ROADMAP_V2 A2): CRM calls, territory/plan/goals, payer formulary.

Same pattern as `brand.py`: research-anchored rules (`config/calls_rules.yaml`,
`config/territory_rules.yaml`, `config/formulary_rules.yaml`) -> a seeded, deterministic Python
generator (no language model) -> anchored to the notes so the stories agree -> every row carries
`available_at`, so the runtime (`pfna.context`) can apply the no-future-leakage rule.

The notes are only read, never changed. `validate()` runs every consistency check; `build()` refuses
to write a set that fails them.
"""

from __future__ import annotations

import csv
import hashlib
import io
import random
import re
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from pathlib import Path

import yaml

from .brand import _rng

RULE_FILES = {
    "calls": "config/calls_rules.yaml",
    "territory": "config/territory_rules.yaml",
    "formulary": "config/formulary_rules.yaml",
}

COLUMNS = {
    "territories": ["territory_id", "territory_name", "region", "district_id", "district_name",
                    "rep_id", "published_at", "available_at"],
    "alignment": ["hcp_id", "site_id", "territory_id", "published_at", "available_at"],
    "call_plan": ["cycle", "month_start", "month_end", "rep_id", "territory_id", "hcp_id", "site_id",
                  "planned_calls_per_month", "published_at", "available_at"],
    "forecast": ["cycle", "month", "district_id", "metric", "unit", "forecast", "published_at",
                 "available_at"],
    "goals": ["cycle", "month", "territory_id", "rep_id", "metric", "unit", "goal", "allocation_share",
              "district_forecast", "published_at", "available_at"],
    "calls": ["call_id", "rep_id", "hcp_id", "site_id", "occurred_at", "channel", "duration_min",
              "contact_role", "note_id", "origin", "available_at"],
    "payers": ["payer_id", "payer_name", "channel", "scope"],
    "payer_mix": ["region", "payer_id", "lives_share", "published_at", "available_at"],
    "formulary_policies": ["policy_id", "payer_id", "region", "version", "effective_from",
                           "effective_to", "pa_required", "criteria_themes", "initial_auth_months",
                           "reauth_max_total_months", "specialty_pharmacy_required", "basis",
                           "published_at", "available_at"],
    "anchors": ["anchor_type", "note_id", "hcp_id", "site_id", "rep_id", "note_date", "quote",
                "satisfied_by", "detail"],
}  # fmt: skip

TS = "%Y-%m-%dT%H:%M"


PLAN_ONLY_ID = re.compile(
    r"^T\d+-X\d+$"
)  # plan-only target doctors (ctx_v2): on the plan, no notes


def is_plan_only(hcp_id: str | None) -> bool:
    return bool(hcp_id and PLAN_ONLY_ID.match(hcp_id))


def _ts(d: datetime) -> str:
    return d.strftime(TS)


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s)


def _d(s: str) -> date:
    return date.fromisoformat(s)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("’", "'")).strip().lower()


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


# --- inputs ---------------------------------------------------------------------------------------
@dataclass
class NoteRow:
    note_id: str
    hcp_id: str  # "" = site-level note (A5)
    site_id: str
    rep_id: str
    speaker_role: str
    occurred_at: datetime
    available_at: datetime
    channel: str
    text: str
    note_set: str


@dataclass
class Rules:
    calls: dict
    territory: dict
    formulary: dict
    sha: str


def load_rules(root: Path) -> Rules:
    raw = {k: (root / v).read_text(encoding="utf-8") for k, v in RULE_FILES.items()}
    parsed = {k: yaml.safe_load(v) for k, v in raw.items()}
    return Rules(**parsed, sha=_sha("".join(raw[k] for k in sorted(raw))))


def load_notes(root: Path, note_sets: list[str]) -> list[NoteRow]:
    out: list[NoteRow] = []
    seen: set[str] = set()
    for ns in note_sets:
        with (root / ns / "notes.csv").open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["note_id"] in seen:
                    raise ValueError(f"duplicate note_id {r['note_id']} across note sets")
                seen.add(r["note_id"])
                out.append(
                    NoteRow(r["note_id"], r["hcp_id"] or "", r["site_id"], r["rep_id"],
                            r["speaker_role"], _dt(r["occurred_at"]), _dt(r["available_at"]),
                            r["channel"], r["text"], ns)
                )  # fmt: skip
    return out


def load_hcp_sites(root: Path, note_sets: list[str]) -> dict[str, str]:
    out: dict[str, str] = {}
    for ns in note_sets:
        p = root / ns / "hcps.csv"
        if p.exists():
            with p.open(newline="", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    out[r["hcp_id"]] = r["site_id"]
    return out


# --- territory, plan, goals -------------------------------------------------------------------------
def _largest_remainder(total: int, weights: dict[str, float]) -> dict[str, int]:
    s = sum(weights.values())
    exact = {k: total * w / s for k, w in weights.items()}
    out = {k: int(v) for k, v in exact.items()}
    left = total - sum(out.values())
    for k in sorted(exact, key=lambda k: (-(exact[k] - out[k]), k))[:left]:
        out[k] += 1
    return out


def build_territory(
    rules: Rules, notes: list[NoteRow], hcp_sites: dict[str, str], set_name: str | None = None
) -> dict:
    tr = rules.territory
    seed = tr["seed"]
    dist = tr["district"]
    terr_by_rep = {t["rep_id"]: t for t in tr["territories"]}
    pub = tr["alignment_published_at"]

    territories = [
        {**{k: t[k] for k in ("territory_id", "territory_name", "region", "rep_id")},
         "district_id": dist["district_id"], "district_name": dist["district_name"],
         "published_at": pub, "available_at": pub}
        for t in tr["territories"]
    ]  # fmt: skip

    rep_of: dict[str, set[str]] = {}
    for n in notes:
        if n.hcp_id:
            rep_of.setdefault(n.hcp_id, set()).add(n.rep_id)
            hcp_sites.setdefault(n.hcp_id, n.site_id)
    alignment = []
    for hcp in sorted(rep_of):
        reps = rep_of[hcp]
        if len(reps) != 1:
            raise ValueError(f"{hcp} is seen by several reps {sorted(reps)}; alignment needs one")
        rep = next(iter(reps))
        if rep not in terr_by_rep:
            raise ValueError(f"rep {rep} has no territory in territory_rules.yaml")
        alignment.append({"hcp_id": hcp, "site_id": hcp_sites[hcp],
                          "territory_id": terr_by_rep[rep]["territory_id"],
                          "published_at": pub, "available_at": pub})  # fmt: skip

    po = tr.get("plan_only_targets") or {}
    if set_name in po.get("applies_to_sets", []):
        per_territory = po.get("per_territory_by_set", {}).get(set_name, po["per_territory"])
        for tid, n in sorted(per_territory.items()):
            for i in range(1, n + 1):
                alignment.append({"hcp_id": f"{tid}-X{i:02d}", "site_id": f"{tid}-XS{i:02d}",
                                  "territory_id": tid, "published_at": pub,
                                  "available_at": pub})  # fmt: skip
    pf = tr["plan_frequency"]
    # doctors in the territory but not on the target list (A40, ctx_v3): on the plan with 0 planned calls
    non_target = set(tr.get("non_target_hcps_by_set", {}).get(set_name, []))
    call_plan, forecast, goals = [], [], []
    prev: dict[str, int] = {}
    tid_rep = {t["territory_id"]: t["rep_id"] for t in tr["territories"]}
    for cyc in tr["plan_cycles"]:
        cpub = cyc["published_at"]
        for a in alignment:
            rng = _rng(seed, "plan", cyc["cycle"], a["hcp_id"])
            if is_plan_only(a["hcp_id"]):
                freq = po["planned_calls_per_month"]
            elif a["hcp_id"] in non_target:
                freq = 0
            elif a["hcp_id"] in prev and rng.random() >= pf["q2_change_probability"]:
                freq = prev[a["hcp_id"]]
            elif a["hcp_id"] in prev:
                freq = [v for v in pf["values"] if v != prev[a["hcp_id"]]][0]
            else:
                freq = 2 if rng.random() < pf["share_two_per_month"] else 1
            prev[a["hcp_id"]] = freq
            call_plan.append({"cycle": cyc["cycle"], "month_start": cyc["months"][0],
                              "month_end": cyc["months"][-1], "rep_id": tid_rep[a["territory_id"]],
                              "territory_id": a["territory_id"], "hcp_id": a["hcp_id"],
                              "site_id": a["site_id"], "planned_calls_per_month": freq,
                              "published_at": cpub, "available_at": cpub})  # fmt: skip
        for m in cyc["months"]:
            total = int(tr["district_forecast"][m])
            forecast.append({"cycle": cyc["cycle"], "month": m, "district_id": dist["district_id"],
                             "metric": tr["goal_metric"], "unit": tr["goal_unit"], "forecast": total,
                             "published_at": cpub, "available_at": cpub})  # fmt: skip
            idx = tr["market_potential_index"]
            alloc = _largest_remainder(total, idx)
            s = sum(idx.values())
            for tid in sorted(alloc):
                goals.append({"cycle": cyc["cycle"], "month": m, "territory_id": tid,
                              "rep_id": tid_rep[tid], "metric": tr["goal_metric"],
                              "unit": tr["goal_unit"], "goal": alloc[tid],
                              "allocation_share": round(idx[tid] / s, 4), "district_forecast": total,
                              "published_at": cpub, "available_at": cpub})  # fmt: skip
    return {"territories": territories, "alignment": alignment, "call_plan": call_plan,
            "forecast": forecast, "goals": goals}  # fmt: skip


# --- calls ------------------------------------------------------------------------------------------
@dataclass
class _HcpCalendar:
    days: dict[date, list[str]] = field(default_factory=dict)  # date -> channels

    def add(self, d: date, ch: str) -> None:
        self.days.setdefault(d, []).append(ch)

    def gap_ok(self, d: date, gap: int) -> bool:
        return all(abs((d - x).days) >= gap for x in self.days)


def _month_days(month: str) -> list[date]:
    y, m = map(int, month.split("-"))
    d = date(y, m, 1)
    out = []
    while d.month == m:
        out.append(d)
        d += timedelta(days=1)
    return out


def _slot(rng: random.Random, hours: list[str]) -> time:
    lo, hi = (time.fromisoformat(h) for h in hours)
    slots = []
    t = datetime.combine(date.min, lo)
    while t.time() <= hi:
        slots.append(t.time())
        t += timedelta(minutes=30)
    return rng.choice(slots)


def _duration(rng: random.Random, ch: str, rules: dict) -> str:
    rng_ = rules["duration_minutes"].get(ch)
    return str(rng.randint(*rng_)) if rng_ else ""


def _submit(rng: random.Random, d: date, rules: dict) -> datetime:
    lag = rng.randint(*rules["noteless_submit_lag_days"])
    return datetime.combine(d + timedelta(days=lag), time.fromisoformat(rules["submit_hour"]))


def _business_day(d: date, holidays: set[date]) -> bool:
    return d.weekday() < 5 and d not in holidays


def build_calls(rules: Rules, notes: list[NoteRow], call_plan: list[dict]) -> tuple[list, list]:
    cr = rules.calls
    seed = cr["seed"]
    holidays = {_d(h) for h in cr["holidays"]}
    p_start, p_end = _d(cr["period"]["start"]), _d(cr["period"]["end"])
    by_id = {n.note_id: n for n in notes}
    calls: list[dict] = []
    cal: dict[str, _HcpCalendar] = {}

    def key(hcp: str, site: str) -> str:
        return hcp or f"site:{site}"

    for n in sorted(notes, key=lambda n: (n.occurred_at, n.note_id)):
        ch = cr["note_channel_map"][n.channel]
        rng = _rng(seed, "linked", n.note_id)
        calls.append({"call_id": f"C-{n.note_id}", "rep_id": n.rep_id, "hcp_id": n.hcp_id,
                      "site_id": n.site_id, "occurred_at": _ts(n.occurred_at), "channel": ch,
                      "duration_min": _duration(rng, ch, cr), "contact_role": n.speaker_role,
                      "note_id": n.note_id, "origin": "noted", "available_at": _ts(n.available_at)})  # fmt: skip
        cal.setdefault(key(n.hcp_id, n.site_id), _HcpCalendar()).add(n.occurred_at.date(), ch)

    def add_noteless(n_rep, hcp, site, d, ch, rng, origin):
        occ = datetime.combine(d, _slot(rng, cr["business_hours"]))
        sub = max(_submit(rng, d, cr), occ)
        cid = f"C-{hcp or site}-{d:%Y%m%d}-{len(cal[key(hcp, site)].days.get(d, []))}"
        calls.append({"call_id": cid, "rep_id": n_rep, "hcp_id": hcp, "site_id": site,
                      "occurred_at": _ts(occ), "channel": ch, "duration_min": _duration(rng, ch, cr),
                      "contact_role": "unknown", "note_id": "", "origin": origin,
                      "available_at": _ts(sub)})  # fmt: skip
        cal[key(hcp, site)].add(d, ch)
        return cid

    # Blackouts (original visit slots that were moved away) and anchors first.
    no_visit: dict[str, list[tuple[date, date]]] = {}
    anchors_out = []
    loaded_hcps = {n.hcp_id for n in notes}
    for a in cr["anchors"]:
        n = by_id.get(a["note_id"])
        if n is None and a["note_id"].split("-")[0] not in loaded_hcps:
            continue  # a note from a later note set (e.g. pilot_v7 rules while rebuilding ctx_v1)
        if n is None:
            raise ValueError(f"call anchor {a['note_id']} not found in note sets")
        if _norm(a["quote"]) not in _norm(n.text):
            raise ValueError(f"call anchor {a['note_id']}: quote not found word for word")
        nd = n.occurred_at.date()
        if "no_visit_days" in a:
            lo, hi = a["no_visit_days"]
            no_visit.setdefault(n.hcp_id, []).append((nd + timedelta(lo), nd + timedelta(hi)))
        if "no_visit_until" in a:
            no_visit.setdefault(n.hcp_id, []).append((nd + timedelta(1), _d(a["no_visit_until"])))

    def visit_blocked(hcp: str, d: date) -> bool:
        return any(lo <= d <= hi for lo, hi in no_visit.get(hcp, []))

    for a in cr["anchors"]:
        if a["note_id"] not in by_id:
            continue  # later note set (skipped above)
        n = by_id[a["note_id"]]
        nd = n.occurred_at.date()
        k = key(n.hcp_id, n.site_id)
        rng = _rng(seed, "anchor", n.note_id)
        satisfied, detail = "", ""
        if a["type"] == "returned_call":
            lo, hi = a["days_before"]
            cands = [nd - timedelta(i) for i in range(lo, hi + 1)
                     if _business_day(nd - timedelta(i), holidays) and nd - timedelta(i) >= p_start
                     and nd - timedelta(i) not in cal[k].days]  # fmt: skip
            if not cands:
                raise ValueError(f"no free day for returned_call anchor {n.note_id}")
            d = rng.choice(cands)
            satisfied = add_noteless(n.rep_id, n.hcp_id, n.site_id, d, "phone", rng, "anchor")
            detail = f"outbound phone call {(nd - d).days} days before the note"
        elif a["type"] == "visit":
            if "window" in a:
                wlo, whi = (_d(x) for x in a["window"])
            else:
                wlo, whi = (nd + timedelta(x) for x in a["window_days"])
            whi = min(whi, p_end)
            existing = [c for c in calls if key(c["hcp_id"], c["site_id"]) == k
                        and c["channel"] == "in_person"
                        and wlo <= _dt(c["occurred_at"]).date() <= whi]  # fmt: skip
            if existing:
                satisfied = existing[0]["call_id"]
                detail = "existing in-person call in window"
            else:
                cands = [d for d in (wlo + timedelta(i) for i in range((whi - wlo).days + 1))
                         if _business_day(d, holidays) and d not in cal[k].days
                         and not visit_blocked(n.hcp_id, d)]  # fmt: skip
                if not cands:
                    raise ValueError(f"no free day for visit anchor {n.note_id}")
                d = rng.choice(cands)
                satisfied = add_noteless(
                    n.rep_id, n.hcp_id, n.site_id, d, "in_person", rng, "anchor"
                )
                detail = f"in-person visit placed in window {wlo}..{whi}"
        else:
            raise ValueError(f"unknown anchor type {a['type']!r}")
        anchors_out.append({"anchor_type": f"call_{a['type']}", "note_id": n.note_id,
                            "hcp_id": n.hcp_id, "site_id": n.site_id, "rep_id": n.rep_id,
                            "note_date": nd.isoformat(), "quote": a["quote"],
                            "satisfied_by": satisfied, "detail": detail})  # fmt: skip

    # Plan-based fill.
    first_note: dict[str, date] = {}
    for n in notes:
        if n.hcp_id:
            d = n.occurred_at.date()
            first_note[n.hcp_id] = min(first_note.get(n.hcp_id, d), d)
    mix = cr["noteless_channel_mix"]
    att_lo, att_hi = cr["attainment"]
    for p in sorted(call_plan, key=lambda p: (p["cycle"], p["hcp_id"])):
        hcp, site, rep = p["hcp_id"], p["site_id"], p["rep_id"]
        k = key(hcp, site)
        cal.setdefault(k, _HcpCalendar())
        if hcp not in first_note:  # plan-only target (ctx_v2): an occasional call with no note
            y0, m0 = map(int, p["month_start"].split("-"))
            for mi in range(m0, int(p["month_end"].split("-")[1]) + 1):
                month = f"{y0}-{mi:02d}"
                rng = _rng(seed, "plan_only", hcp, month)
                if rng.random() >= cr.get("plan_only_call_probability_per_month", 0):
                    continue
                ch = rng.choices(list(mix), weights=list(mix.values()))[0]
                cands = [
                    d
                    for d in _month_days(month)
                    if p_start <= d <= p_end and _business_day(d, holidays)
                ]
                if cands:
                    add_noteless(rep, hcp, site, rng.choice(cands), ch, rng, "plan")
            continue
        y0, m0 = map(int, p["month_start"].split("-"))
        y1, m1 = map(int, p["month_end"].split("-"))
        for mi in range(m0, m1 + 1):
            month = f"{y0}-{mi:02d}"
            att = _rng(seed, "attainment", rep, month).uniform(att_lo, att_hi)
            target = round(p["planned_calls_per_month"] * att)
            have = sum(1 for c in calls if key(c["hcp_id"], c["site_id"]) == k
                       and c["occurred_at"].startswith(month))  # fmt: skip
            rng = _rng(seed, "fill", hcp, month)
            for _ in range(max(0, target - have)):
                ch = rng.choices(list(mix), weights=list(mix.values()))[0]
                cands = [d for d in _month_days(month)
                         if p_start <= d <= p_end and _business_day(d, holidays)
                         and hcp in first_note and d > first_note[hcp]
                         and cal[k].gap_ok(d, cr["min_gap_days"])
                         and not (ch in ("in_person", "virtual") and visit_blocked(hcp, d))]  # fmt: skip
                if not cands:
                    break
                add_noteless(rep, hcp, site, rng.choice(cands), ch, rng, "plan")
    calls.sort(key=lambda c: (c["occurred_at"], c["call_id"]))
    return calls, anchors_out


# --- formulary --------------------------------------------------------------------------------------
def build_formulary(rules: Rules, notes: list[NoteRow], alignment: list[dict],
                    territories: list[dict]) -> dict:  # fmt: skip
    fr = rules.formulary
    seed = fr["seed"]
    regions = sorted(fr["payer_mix"])
    payers = [{"payer_id": pid, **{k: p[k] for k in ("payer_name", "channel", "scope")}}
              for pid, p in sorted(fr["payers"].items())]  # fmt: skip
    mpub = fr["payer_mix_published_at"]
    payer_mix = [{"region": r, "payer_id": pid, "lives_share": share, "published_at": mpub,
                  "available_at": mpub}
                 for r in regions for pid, share in sorted(fr["payer_mix"][r].items())]  # fmt: skip
    themes = "|".join(fr["criteria_themes"])
    policies = []
    for pid, versions in sorted(fr["policies"].items()):
        payer = fr["payers"][pid]
        p_regions = regions if payer["scope"] == "national" else [payer["scope"]]
        for v in versions:
            pub = datetime.combine(_d(v["published_at"]), time(9))
            lag = _rng(seed, "policy", pid, str(v["version"])).randint(*fr["database_lag_days"])
            avail = pub + timedelta(days=lag)
            pa = bool(v["pa_required"])
            sp = "true" if payer["channel"] == "commercial" else ""
            for r in p_regions:
                policies.append(
                    {
                        "policy_id": f"{pid}-{r}-v{v['version']}",
                        "payer_id": pid,
                        "region": r,
                        "version": v["version"],
                        "effective_from": v["effective_from"],
                        "effective_to": v["effective_to"],
                        "pa_required": str(pa).lower(),
                        "criteria_themes": themes if pa else "",
                        "initial_auth_months": fr["initial_auth_months"] if pa else "",
                        "reauth_max_total_months": fr["reauth_max_total_months"] if pa else "",
                        "specialty_pharmacy_required": sp,
                        "basis": "modeled_on_RN1-11_unconfirmed" if pa else "proposed_no_pa",
                        "published_at": _ts(pub),
                        "available_at": _ts(avail),
                    }
                )
    # access anchors (checked again in validate())
    by_id = {n.note_id: n for n in notes}
    region_of_hcp = _region_of_hcp(alignment, territories)
    anchors = []
    loaded_hcps = {n.hcp_id for n in notes}
    for a in fr["access_anchors"]:
        n = by_id.get(a["note_id"])
        if n is None and a["note_id"].split("-")[0] not in loaded_hcps:
            continue  # a note from a later note set (e.g. pilot_v6 rules while rebuilding ctx_v1)
        if n is None:
            raise ValueError(f"access anchor {a['note_id']} not found in note sets")
        if _norm(a["quote"]) not in _norm(n.text):
            raise ValueError(f"access anchor {a['note_id']}: quote not found word for word")
        region = region_of_hcp.get(n.hcp_id) or _region_of_site(n.site_id, alignment, territories)
        share = pa_share(payer_mix, policies, region, n.occurred_at.date())
        anchors.append({"anchor_type": "access_pa_issue", "note_id": n.note_id, "hcp_id": n.hcp_id,
                        "site_id": n.site_id, "rep_id": n.rep_id,
                        "note_date": n.occurred_at.date().isoformat(), "quote": a["quote"],
                        "satisfied_by": region,
                        "detail": f"PA lives share {share:.2f} in {region} on note date"})  # fmt: skip
    return {"payers": payers, "payer_mix": payer_mix, "formulary_policies": policies,
            "access_anchors": anchors}  # fmt: skip


def _region_of_hcp(alignment: list[dict], territories: list[dict]) -> dict[str, str]:
    reg = {t["territory_id"]: t["region"] for t in territories}
    return {a["hcp_id"]: reg[a["territory_id"]] for a in alignment}


def _region_of_site(site: str, alignment: list[dict], territories: list[dict]) -> str:
    reg = {t["territory_id"]: t["region"] for t in territories}
    found = {reg[a["territory_id"]] for a in alignment if a["site_id"] == site}
    if len(found) != 1:
        raise ValueError(f"site {site} maps to regions {sorted(found)}")
    return found.pop()


def pa_share(payer_mix: list[dict], policies: list[dict], region: str, on: date) -> float:
    """Lives-weighted share of a region under a PA-required policy in effect on `on`."""
    total = 0.0
    for m in payer_mix:
        if m["region"] != region:
            continue
        for p in policies:
            if (p["payer_id"] == m["payer_id"] and p["region"] == region
                    and _d(p["effective_from"]) <= on <= _d(p["effective_to"])
                    and p["pa_required"] == "true"):  # fmt: skip
                total += float(m["lives_share"])
    return round(total, 6)


# --- validation ---------------------------------------------------------------------------------------
def validate(rules: Rules, notes: list[NoteRow], data: dict[str, list[dict]]) -> list[str]:
    """Every consistency check. Returns a list of problems (empty = valid)."""
    errs: list[str] = []
    cr, tr, fr = rules.calls, rules.territory, rules.formulary
    p_start, p_end = _d(cr["period"]["start"]), _d(cr["period"]["end"])

    # schema: columns present and ids non-empty
    for name, cols in COLUMNS.items():
        for i, row in enumerate(data.get(name, [])):
            if set(row) != set(cols) or any(
                row[c] is None for c in cols if c.endswith("_id") and c not in ("hcp_id", "note_id")
            ):
                errs.append(f"{name}[{i}]: columns {sorted(row)} != {sorted(cols)} or empty id")
                break
    # no row available before its event
    for name, rows in data.items():
        for r in rows:
            av = r.get("available_at")
            if not av:
                continue
            ev = r.get("occurred_at") or r.get("published_at")
            if ev and _dt(av) < _dt(ev):
                errs.append(f"{name}: available_at {av} before event {ev} ({r})")

    # calls
    calls = data["calls"]
    note_ids = [c["note_id"] for c in calls if c["note_id"]]
    by_note = {n.note_id: n for n in notes}
    if sorted(note_ids) != sorted(by_note):
        missing = set(by_note) - set(note_ids)
        dup = {x for x in note_ids if note_ids.count(x) > 1}
        extra = set(note_ids) - set(by_note)
        errs.append(f"calls: note coverage wrong (missing {sorted(missing)}, duplicate "
                    f"{sorted(dup)}, unknown {sorted(extra)})")  # fmt: skip
    ids = [c["call_id"] for c in calls]
    if len(ids) != len(set(ids)):
        errs.append("calls: duplicate call_id")
    terr_rep = {t["territory_id"]: t["rep_id"] for t in data["territories"]}
    owner = {a["hcp_id"]: terr_rep[a["territory_id"]] for a in data["alignment"]}
    site_owner = {a["site_id"]: terr_rep[a["territory_id"]] for a in data["alignment"]}
    holidays = {_d(h) for h in cr["holidays"]}
    for c in calls:
        occ = _dt(c["occurred_at"])
        if c["channel"] not in cr["channels"]:
            errs.append(f"{c['call_id']}: channel {c['channel']}")
        if not (p_start <= occ.date() <= p_end):
            errs.append(f"{c['call_id']}: outside period")
        rng_ = cr["duration_minutes"].get(c["channel"])
        if rng_ and not (rng_[0] <= int(c["duration_min"]) <= rng_[1]):
            errs.append(f"{c['call_id']}: duration out of range")
        if not rng_ and c["duration_min"]:
            errs.append(f"{c['call_id']}: {c['channel']} call has a duration")
        exp = owner.get(c["hcp_id"]) if c["hcp_id"] else site_owner.get(c["site_id"])
        if exp != c["rep_id"]:
            errs.append(
                f"{c['call_id']}: rep {c['rep_id']} does not own {c['hcp_id'] or c['site_id']}"
            )
        if c["note_id"]:
            n = by_note.get(c["note_id"])
            if n and (n.rep_id, n.hcp_id, n.site_id, _ts(n.occurred_at), _ts(n.available_at),
                      n.speaker_role) != (c["rep_id"], c["hcp_id"], c["site_id"], c["occurred_at"],
                                          c["available_at"], c["contact_role"]):  # fmt: skip
                errs.append(f"{c['call_id']}: does not match its note")
        else:
            if c["contact_role"] != "unknown":
                errs.append(f"{c['call_id']}: note-less call must have contact_role unknown")
            if occ.weekday() >= 5 or occ.date() in holidays:
                errs.append(f"{c['call_id']}: note-less call on weekend/holiday")
    # no note-less call on a noted day or before the HCP's first note (A#C3)
    first: dict[str, date] = {}
    noted_days: set[tuple[str, date]] = set()
    for n in notes:
        if n.hcp_id:
            first[n.hcp_id] = min(first.get(n.hcp_id, n.occurred_at.date()), n.occurred_at.date())
            noted_days.add((n.hcp_id, n.occurred_at.date()))
    for c in calls:
        if c["note_id"] or not c["hcp_id"]:
            continue
        d = _dt(c["occurred_at"]).date()
        if (c["hcp_id"], d) in noted_days:
            errs.append(f"{c['call_id']}: note-less call on a noted day")
        if (
            c["origin"] == "plan"
            and not is_plan_only(c["hcp_id"])
            and d <= first.get(c["hcp_id"], date.max)
        ):
            errs.append(f"{c['call_id']}: note-less call before the HCP's first note")

    # territory
    if len({t["rep_id"] for t in data["territories"]}) != len(data["territories"]):
        errs.append("territories: a rep has more than one territory")
    al = [a["hcp_id"] for a in data["alignment"]]
    if len(al) != len(set(al)):
        errs.append("alignment: an HCP is in more than one territory")
    hcps = {n.hcp_id for n in notes if n.hcp_id}
    plan_only = {
        a["hcp_id"] for a in data["alignment"] if is_plan_only(a["hcp_id"])
    }  # ctx_v2 targets, no notes
    if set(al) - plan_only != hcps:
        errs.append(f"alignment: HCPs differ from notes ({sorted(hcps ^ (set(al) - plan_only))})")
    for cyc in tr["plan_cycles"]:
        on = {p["hcp_id"] for p in data["call_plan"] if p["cycle"] == cyc["cycle"]}
        if on - plan_only != hcps:
            errs.append(f"call_plan {cyc['cycle']}: not every noted HCP is on plan (A#T5)")
        first_month = datetime.combine(_d(cyc["months"][0] + "-01"), time())
        if _dt(cyc["published_at"]) > first_month:
            errs.append(f"{cyc['cycle']}: published after the cycle starts")
    non_target = {h for hs in tr.get("non_target_hcps_by_set", {}).values() for h in hs}
    for p in data["call_plan"]:
        if p["planned_calls_per_month"] == 0 and p["hcp_id"] in non_target:
            continue  # A40: in the territory, not a target
        if p["planned_calls_per_month"] not in tr["plan_frequency"]["values"]:
            errs.append(f"call_plan: frequency {p['planned_calls_per_month']}")
    # goals sum to forecast
    fc = {(f["cycle"], f["month"]): f["forecast"] for f in data["forecast"]}
    for (cyc, m), total in fc.items():
        s = sum(g["goal"] for g in data["goals"] if g["cycle"] == cyc and g["month"] == m)
        if s != total:
            errs.append(f"goals {cyc} {m}: sum {s} != forecast {total}")
        if total != tr["district_forecast"][m]:
            errs.append(f"forecast {m} differs from rules")
    if any(g["goal"] < 0 for g in data["goals"]):
        errs.append("goals: negative goal")

    # formulary
    mix = data["payer_mix"]
    pols = data["formulary_policies"]
    for r in sorted({m["region"] for m in mix}):
        s = sum(float(m["lives_share"]) for m in mix if m["region"] == r)
        if abs(s - 1) > 1e-9:
            errs.append(f"payer_mix {r}: shares sum to {s}")
        for pid in {m["payer_id"] for m in mix if m["region"] == r}:
            vs = sorted((p for p in pols if p["payer_id"] == pid and p["region"] == r),
                        key=lambda p: p["effective_from"])  # fmt: skip
            if (
                not vs
                or _d(vs[0]["effective_from"]) != p_start
                or _d(vs[-1]["effective_to"]) != p_end
            ):
                errs.append(f"policies {pid}/{r}: do not cover the period")
            for a, b in zip(vs, vs[1:], strict=False):
                if _d(b["effective_from"]) != _d(a["effective_to"]) + timedelta(days=1):
                    errs.append(f"policies {pid}/{r}: gap or overlap between versions")
        lo, hi = fr["pa_lives_share_band"]
        for m in range(1, 7):
            share = pa_share(mix, pols, r, date(2026, m, 15))
            if not (lo <= share <= hi):
                errs.append(f"PA lives share {r} 2026-{m:02d} = {share} outside band {lo}-{hi}")
    for p in pols:
        if p["pa_required"] == "true" and (int(p["initial_auth_months"]) != 12
                                           or int(p["reauth_max_total_months"]) != 36):  # fmt: skip
            errs.append(f"{p['policy_id']}: auth lengths differ from RN1-11 model")
    # access anchors: PA common in that region at note time, and a PA policy already visible
    for a in data["anchors"]:
        if a["anchor_type"] != "access_pa_issue":
            continue
        n = by_note[a["note_id"]]
        share = pa_share(mix, pols, a["satisfied_by"], n.occurred_at.date())
        if share < fr["min_pa_share_at_access_note"]:
            errs.append(f"access anchor {a['note_id']}: PA share {share} too low")
        if not any(p["region"] == a["satisfied_by"] and p["pa_required"] == "true"
                   and _dt(p["available_at"]) <= n.occurred_at for p in pols):  # fmt: skip
            errs.append(f"access anchor {a['note_id']}: no PA policy visible at note time")
    # every keyword hit is classified by a human
    rx = re.compile(fr["access_scan_regex"])
    classified = {a["note_id"] for a in fr["access_anchors"]} | set(fr["not_access_anchors"])
    for n in notes:
        if rx.search(n.text) and n.note_id not in classified:
            errs.append(
                f"note {n.note_id} mentions access but is not classified in formulary_rules"
            )
    loaded_hcps = {n.hcp_id for n in notes}
    for nid in classified:
        # a classified note from a history this set does not load belongs to a later note set
        if nid not in by_note and nid.split("-")[0] in loaded_hcps:
            errs.append(f"formulary_rules classifies unknown note {nid}")
    # call anchors satisfied
    call_ids = set(ids)
    for a in data["anchors"]:
        if a["anchor_type"].startswith("call_") and a["satisfied_by"] not in call_ids:
            errs.append(f"call anchor {a['note_id']}: not satisfied")
    return errs


# --- build --------------------------------------------------------------------------------------------
def generate(
    root: Path,
    seed_override: int | None = None,
    note_sets: list[str] | None = None,
    set_name: str | None = None,
) -> tuple[Rules, list[NoteRow], dict]:
    """`note_sets` overrides the rules' list (e.g. ctx_v2 from approved_v4; ctx_v1 keeps the rules' list)."""
    rules = load_rules(root)
    if note_sets:
        rules.calls["note_sets"] = list(note_sets)
    if seed_override is not None:
        for part in (rules.calls, rules.territory, rules.formulary):
            part["seed"] = seed_override
    by_set = rules.territory.get("district_forecast_by_set", {})
    # a set built on a larger brand panel gets its own forecast (ctx_v2; A#T7)
    if set_name in by_set:
        rules.territory["district_forecast"] = by_set[set_name]
    # a set with more territories (ctx_v3, A39) replaces the territory list and the allocation driver
    for key in ("territories", "market_potential_index"):
        override = rules.territory.get(f"{key}_by_set", {}).get(set_name)
        if override is not None:
            rules.territory[key] = override
    note_sets = rules.calls["note_sets"]
    notes = load_notes(root, note_sets)
    hcp_sites = load_hcp_sites(root, note_sets)
    terr = build_territory(rules, notes, hcp_sites, set_name)
    calls, call_anchors = build_calls(rules, notes, terr["call_plan"])
    form = build_formulary(rules, notes, terr["alignment"], terr["territories"])
    anchors = call_anchors + form.pop("access_anchors")
    data = {**terr, "calls": calls, **form, "anchors": anchors}
    return rules, notes, data


def to_csv(rows: list[dict], cols: list[str]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    for r in rows:
        w.writerow(r)
    return buf.getvalue()


def render(rules: Rules, notes: list[NoteRow], data: dict, set_name: str,
           root: Path | None = None) -> dict[str, str]:  # fmt: skip
    files = {f"{name}.csv": to_csv(data[name], cols) for name, cols in COLUMNS.items()}
    files["MANIFEST.md"] = manifest(rules, notes, data, set_name, root)
    return files


def build(
    root: Path, out_dir: Path, set_name: str, note_sets: list[str] | None = None
) -> list[str]:
    rules, notes, data = generate(root, note_sets=note_sets, set_name=set_name)
    errs = validate(rules, notes, data)
    if errs:
        return errs
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname, text in render(rules, notes, data, set_name, root).items():
        (out_dir / fname).write_text(text, encoding="utf-8")
    return []


# the brand set each context set is used with (default brand_v3)
BRAND_FOR_SET = {"ctx_v2": "brand_v4", "ctx_v3": "brand_v5"}


def _brand_attainment(root: Path | None, data: dict, brand: str = "brand_v3") -> list[str]:
    """Goal vs the synthetic brand set's NBRx by territory and month (information only)."""
    if root is None:
        return []
    p = root / f"data/pilot/brand/{brand}/brand_metrics.csv"
    if not p.exists():
        return [f"- {brand} not found; attainment not computed."]
    terr = {a["hcp_id"]: a["territory_id"] for a in data["alignment"]}
    actual: dict[tuple[str, str], int] = {}
    with p.open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["measure"] == "nbrx" and r["hcp_id"] in terr:
                k = (terr[r["hcp_id"]], r["month"])
                actual[k] = actual.get(k, 0) + (
                    int(v) if (v := float(r["value"])).is_integer() else v
                )
    lines = ["| Territory | " + " | ".join(sorted({g["month"] for g in data["goals"]})) + " |",
             "|---|" + "---|" * len({g["month"] for g in data["goals"]})]  # fmt: skip
    for tid in sorted({g["territory_id"] for g in data["goals"]}):
        cells = []
        for g in sorted(
            (g for g in data["goals"] if g["territory_id"] == tid), key=lambda g: g["month"]
        ):
            a = actual.get((tid, g["month"]), 0)
            # ints print as before (ctx_v1 unchanged)
            a = round(a, 1) if isinstance(a, float) else a
            cells.append(f"{a} / {g['goal']}")
        lines.append(f"| {tid} | " + " | ".join(cells) + " |")
    return lines


def manifest(rules: Rules, notes: list[NoteRow], data: dict, set_name: str,
             root: Path | None) -> str:  # fmt: skip
    calls = data["calls"]
    by_origin: dict[str, int] = {}
    by_channel: dict[str, int] = {}
    for c in calls:
        by_origin[c["origin"]] = by_origin.get(c["origin"], 0) + 1
        by_channel[c["channel"]] = by_channel.get(c["channel"], 0) + 1
    sets = sorted({n.note_set for n in notes})
    lines = [
        f"# Synthetic context data `{set_name}`",
        "",
        "Fictional. Built by `scripts/generate_context_data.py` (no model calls) on top of the notes below"
        " (notes unchanged). Rules: `config/calls_rules.yaml`, `config/territory_rules.yaml`,"
        " `config/formulary_rules.yaml`. Unsourced rules are tagged `PROPOSED-A#...` there and in"
        " `docs/worklog/data-spine.md`. Runtime access only through `pfna.context` (as-of filter).",
        "",
        f"- Rules sha {rules.sha}, seed {rules.calls['seed']}; period"
        f" {rules.calls['period']['start']} to {rules.calls['period']['end']}",
        f"- Note sets: {', '.join(sets)} ({len(notes)} notes)",
        f"- Calls: {len(calls)} ({', '.join(f'{k} {v}' for k, v in sorted(by_origin.items()))});"
        f" channels: {', '.join(f'{k} {v}' for k, v in sorted(by_channel.items()))}",
        f"- Territories: {len(data['territories'])}; aligned HCPs: {len(data['alignment'])};"
        f" call-plan rows: {len(data['call_plan'])}; goal rows: {len(data['goals'])}",
        f"- Payers: {len(data['payers'])}; policy rows: {len(data['formulary_policies'])}",
        f"- Anchors: {len(data['anchors'])} (all satisfied; details in `anchors.csv`)",
        "- Checks: every note has exactly one call; no row available before its event; goals sum to"
        " the forecast; payer shares sum to 1; PA share in band; all access notes in PA-heavy regions.",
        "",
        f"## Goal vs synthetic {BRAND_FOR_SET.get(set_name, 'brand_v3')} NBRx (actual / goal), information only",
        "",
        *_brand_attainment(root, data, BRAND_FOR_SET.get(set_name, "brand_v3")),
        "",
    ]
    return "\n".join(lines)
