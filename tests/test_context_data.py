"""Context datasets (ROADMAP_V2 A2) and the as-of loader (A1). No model calls."""

import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from pfna.context import as_of, context_for_hcp, context_for_rep, load_context
from pfna_gen.context_data import (
    _largest_remainder,
    generate,
    render,
    validate,
)

ROOT = Path(__file__).resolve().parents[1]
SET_DIR = ROOT / "data/pilot/context/ctx_v1"


@pytest.fixture(scope="module")
def built():
    return generate(ROOT)


@pytest.fixture(scope="module")
def ctx():
    if not SET_DIR.exists():
        pytest.skip("ctx_v1 not built")
    return load_context(SET_DIR)


# ---------- generator ----------
def test_generated_data_passes_all_checks(built):
    rules, notes, data = built
    assert validate(rules, notes, data) == []


def test_every_approved_note_has_exactly_one_call(built):
    _, _, data = built
    with open(ROOT / "data/pilot/approved_v2/notes.csv", encoding="utf-8") as f:
        approved = {r["note_id"] for r in csv.DictReader(f)}
    linked = [c["note_id"] for c in data["calls"] if c["note_id"]]
    for nid in approved:
        assert linked.count(nid) == 1, nid
    assert any(not c["note_id"] for c in data["calls"]), "expected note-less calls too"


def test_no_row_available_before_its_event(built):
    _, _, data = built
    for name, rows in data.items():
        for r in rows:
            ev = r.get("occurred_at") or r.get("published_at")
            if ev and r.get("available_at"):
                assert r["available_at"] >= ev, (name, r)


def test_goals_sum_to_forecast(built):
    _, _, data = built
    for f in data["forecast"]:
        goals = [
            g["goal"] for g in data["goals"] if (g["cycle"], g["month"]) == (f["cycle"], f["month"])
        ]
        assert sum(goals) == f["forecast"]


def test_largest_remainder_is_exact():
    rng = random.Random(1)
    for _ in range(200):
        w = {f"T{i}": rng.randint(1, 50) for i in range(rng.randint(1, 6))}
        total = rng.randint(0, 500)
        out = _largest_remainder(total, w)
        assert sum(out.values()) == total and min(out.values()) >= 0


def test_deterministic_with_fixed_seed(built):
    rules, notes, data = built
    again = generate(ROOT)
    assert render(*again, "ctx_v1") == render(rules, notes, data, "ctx_v1")
    other = generate(ROOT, seed_override=7)
    assert other[2]["calls"] != data["calls"]  # the seed actually drives the note-less calls
    assert validate(*other) == []  # and any seed still yields valid data


def test_validation_catches_broken_data(built):
    rules, notes, data = built
    bad = {k: [dict(r) for r in v] for k, v in data.items()}
    linked = next(c for c in bad["calls"] if c["note_id"])
    bad["calls"].remove(linked)  # a note without its call
    bad["goals"][0]["goal"] += 1  # goals no longer sum to forecast
    noteless = next(c for c in bad["calls"] if not c["note_id"])
    noteless["available_at"] = "2025-01-01T00:00"  # visible before it happened
    errs = "\n".join(validate(rules, notes, bad))
    assert "note coverage wrong" in errs
    assert "!= forecast" in errs
    assert "before event" in errs


def test_saved_set_matches_rules(built):
    if not SET_DIR.exists():
        pytest.skip("ctx_v1 not built")
    for fname, text in render(*built, "ctx_v1", ROOT).items():
        assert (SET_DIR / fname).read_text(encoding="utf-8") == text, fname


def test_access_notes_sit_where_pa_is_common(built):
    _, _, data = built
    access = [a for a in data["anchors"] if a["anchor_type"] == "access_pa_issue"]
    assert len(access) >= 10
    assert all(float(a["detail"].split()[3]) >= 0.5 for a in access)


# ---------- as-of loader ----------
def test_loader_never_returns_future_rows(ctx):
    rng = random.Random(42)
    hcps = sorted({(a.hcp_id, a.site_id) for a in ctx.alignment})
    start = datetime(2025, 12, 1)
    for _ in range(300):
        d = start + timedelta(hours=rng.randint(0, 24 * 240))
        hcp, site = rng.choice(hcps)
        h = context_for_hcp(ctx, hcp_id=hcp, site_id=site, decision_at=d)
        for row in [*h.calls, *h.policies, *h.payer_mix, *([h.plan] if h.plan else [])]:
            assert row.available_at <= d
        r = context_for_rep(ctx, rep_id=rng.choice(["R01", "R02", "R03"]), decision_at=d)
        for row in [*r.calls, *r.plan, *r.goals]:
            assert row.available_at <= d


def test_call_hidden_until_synced(ctx):
    late = next(c for c in ctx.calls if c.available_at.date() > c.occurred_at.date())
    between = late.available_at - timedelta(minutes=1)
    h = context_for_hcp(ctx, hcp_id=late.hcp_id or "", site_id=late.site_id, decision_at=between)
    assert late.call_id not in {c.call_id for c in h.calls}
    h = context_for_hcp(
        ctx, hcp_id=late.hcp_id or "", site_id=late.site_id, decision_at=late.available_at
    )
    assert late.call_id in {c.call_id for c in h.calls}


def test_q2_goals_and_policy_change_respect_dates(ctx):
    before = context_for_rep(ctx, rep_id="R02", decision_at=datetime(2026, 3, 15, 12))
    assert {g.cycle for g in before.goals} == {"2026-Q1"}
    after = context_for_rep(ctx, rep_id="R02", decision_at=datetime(2026, 3, 16, 9))
    assert {g.cycle for g in after.goals} == {"2026-Q1", "2026-Q2"}

    hcp = next(a for a in ctx.alignment if a.territory_id == "T02")
    feb = context_for_hcp(
        ctx, hcp_id=hcp.hcp_id, site_id=hcp.site_id, decision_at=datetime(2026, 2, 20)
    )
    assert all(p.version == 1 for p in feb.policies if p.payer_id == "P04")
    mar = context_for_hcp(
        ctx, hcp_id=hcp.hcp_id, site_id=hcp.site_id, decision_at=datetime(2026, 3, 20)
    )
    p04 = {p.version: p for p in mar.policies if p.payer_id == "P04"}
    assert 2 in p04 and not p04[2].in_effect(mar.decision_at.date())  # announced, not yet in effect
    apr = context_for_hcp(
        ctx, hcp_id=hcp.hcp_id, site_id=hcp.site_id, decision_at=datetime(2026, 4, 2)
    )
    assert apr.pa_lives_share() > mar.pa_lives_share()


def test_rep_sees_only_own_territory(ctx):
    r = context_for_rep(ctx, rep_id="R01", decision_at=datetime(2026, 6, 30, 23))
    assert {p.territory_id for p in r.plan} == {r.territory.territory_id}
    assert {g.territory_id for g in r.goals} == {r.territory.territory_id}
    assert {c.rep_id for c in r.calls} == {"R01"}


def test_as_of_matches_retrieval_rule(ctx):
    d = datetime(2026, 4, 1)
    assert as_of(ctx.calls, d) == [c for c in ctx.calls if c.available_at <= d]


def test_context_never_imports_eval_or_generator():
    import ast

    tree = ast.parse((ROOT / "src/pfna/context.py").read_text(encoding="utf-8"))
    mods = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
    mods += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
    assert not [m for m in mods if m.startswith(("eval", "pfna_gen"))]


# ---------- ctx_v3: 9 territories (A39) and doctors not on the target list (A40) ----------
def _one_note(hcp, rep, site):
    from pfna_gen.context_data import NoteRow

    t = datetime(2026, 2, 10, 10, 0)
    return NoteRow(f"{hcp}-N01", hcp, site, rep, "physician", t, t, "in_person", "Visit.", "test")


def _v3_territory():
    import copy

    from pfna_gen.context_data import build_territory, load_rules

    rules = load_rules(ROOT)
    for key in ("territories", "market_potential_index"):
        rules.territory[key] = copy.deepcopy(rules.territory[f"{key}_by_set"]["ctx_v3"])
    notes = [_one_note(f"H0{50 + i}", f"R0{i}", f"S0{50 + i}") for i in range(1, 10)]
    notes.append(_one_note("H075", "R09", "S074"))
    return build_territory(rules, notes, {}, "ctx_v3")


def test_ctx_v3_has_nine_territories_one_rep_each_ctx_v1_keeps_three(built):
    terr = _v3_territory()["territories"]
    assert len(terr) == 9 and len({t["rep_id"] for t in terr}) == 9
    assert {t["region"] for t in terr} == {"North", "Central", "South"}  # payer regions reused
    assert len(built[2]["territories"]) == 3


def test_non_target_doctor_is_on_the_plan_with_zero_calls_and_goals_still_sum():
    data = _v3_territory()
    plan = [p for p in data["call_plan"] if p["hcp_id"] == "H075"]
    assert plan and all(
        p["planned_calls_per_month"] == 0 for p in plan
    )  # visible to the rep, not a target
    others = [p for p in data["call_plan"] if p["hcp_id"] != "H075"]
    assert all(p["planned_calls_per_month"] > 0 for p in others)
    for cyc, m in {(g["cycle"], g["month"]) for g in data["goals"]}:
        rows = [g for g in data["goals"] if g["cycle"] == cyc and g["month"] == m]
        assert len(rows) == 9 and sum(g["goal"] for g in rows) == rows[0]["district_forecast"]
