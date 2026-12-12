"""One sheet with every number we present, computed by the same code the apps use.

Slides, the demo and Q&A should quote this sheet, so a figure on a slide always matches the app.
No model calls: it reads saved runs and data only, and the golden notes only (never live demo-CRM notes). Evaluation numbers come from the eval-gate
scorecard (built from scored runs); runtime code never reads it.

    python scripts/numbers_sheet.py            # writes docs/NUMBERS.md
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Golden set only: point the app code at a fresh demo CRM built from approved_v5, so notes typed live
# in the demo (and their reviews) never change a number labelled with the golden set.
os.environ["PFNA_CRM_DIR"] = tempfile.mkdtemp(prefix="pfna_numbers_crm_")
sys.path.insert(0, str(ROOT / "app/command_center"))
sys.path.insert(0, str(ROOT / "scripts"))

from cc_data import (  # noqa: E402
    BRAND,
    DATA,
    INSIGHTS_RUNS,
    KNOWN_OPEN_STATUSES,
    OPEN_STATUSES,
    access_issues,
    baseline_comparison,
    dollar_defaults,
    goal_gap,
    hcp_names,
    latest_case_runs,
    load_insights,
    notes_meta,
    revenue_at_risk,
    risk_range,
    safety_summary,
    safety_worklist,
    screen_notes,
    segment_summary,
    territory_of,
    territory_rx,
    value_protected,
)
from validate_data import validate  # noqa: E402

from pfna.insights import Threshold, latest_run  # noqa: E402

END = datetime(2026, 6, 30, 23, 59)  # end of the fictional pilot period (same as the Overview)
GATE = (
    ROOT / "runs/eval_gate/baseline_v7.json"
)  # v7: safety screen rescored with rules-v4 (Proposed A46)
OUT = ROOT / "docs/NUMBERS.md"
# The official held-out score: the FIRST run on approved_v4, with every answer frozen beforehand
# (tag eval-freeze-20261210). After it, 4 answer keys were corrected (eval/answers/CHANGELOG.md,
# 2026-12-10), so later held-out scores were measured on keys changed after seeing outputs.
FIRST_HELDOUT = ROOT / "runs/recommendation/batch-20261210-211118-heldout-v13"
# The same official run rescored on the corrected keys (final review, Dec 11): compare v13 and v15 on ONE key set.
FIRST_HELDOUT_RESCORED = (
    ROOT / "runs/recommendation/batch-20261210-211118-heldout-v13-rescore-corrected-keys"
)


def _rx_tiles() -> list[tuple[str, str]]:
    """The Brand insights Rx tiles: last two published months vs the first two, as of the pilot end."""
    rx = territory_rx(BRAND, END)
    f, la = rx[:2], rx[-2:]
    tot = lambda rows, k: sum(r[k] for r in rows)  # noqa: E731
    nb0, nb1 = tot(f, "nbrx") / tot(f, "class_nbrx"), tot(la, "nbrx") / tot(la, "class_nbrx")
    tr0, tr1 = tot(f, "trx") / tot(f, "class_trx"), tot(la, "trx") / tot(la, "class_trx")
    return [
        (
            "Kisqali TRx per month",
            f"{tot(la, 'trx') / 2:,.0f} ({tot(la, 'trx') / tot(f, 'trx') - 1:+.0%})",
        ),
        (
            "Kisqali NBRx per month",
            f"{tot(la, 'nbrx') / 2:,.0f} ({tot(la, 'nbrx') / tot(f, 'nbrx') - 1:+.0%}; CDK4/6 class NBRx {tot(la, 'class_nbrx') / tot(f, 'class_nbrx') - 1:+.0%})",
        ),
        ("Kisqali NBRx share", f"{nb1:.0%} ({round((nb1 - nb0) * 100):+d} pts)"),
        ("Kisqali TRx share", f"{tr1:.0%} ({round((tr1 - tr0) * 100):+d} pts)"),
    ]


def _caught(counts: dict, metrics: dict, split: str) -> int:
    """Flags caught; older scorecards (before baseline_v6) only stored the expected count."""
    if f"{split}_flags_caught" in counts:
        return counts[f"{split}_flags_caught"]
    return round(metrics[f"safety_recall_{split}"] * counts[f"{split}_expected_flags"])


def _passed(score_md: Path) -> tuple[int, int]:
    m = re.search(r"Passed all automatic checks: (\d+)/(\d+)", score_md.read_text())
    if not m:
        raise ValueError(f"no pass count in {score_md}")
    return int(m.group(1)), int(m.group(2))


def _pct(x: float) -> str:
    return f"{x:.1%}".replace(".0%", "%")


def _cost(score_md: Path) -> dict:
    """Per-case cost and median time, as the scorer reported them for the batch."""
    import re

    s = score_md.read_text(encoding="utf-8")
    per = re.search(r"\$([0-9.]+) per case", s)
    med = re.search(r"Model time per case \| median ([0-9.]+)s", s)
    return {"per_case": float(per.group(1)), "median_s": float(med.group(1))}


def build() -> str:
    d = dollar_defaults()
    ltv = d["lifetime_value"]
    value, rate = float(d["value_per_patient_usd"]), float(d["abandon_rate"])
    run_dir = latest_run(INSIGHTS_RUNS)
    ins = load_insights(run_dir)
    issues = access_issues(ins, as_of=END, territories=territory_of(END))
    n_open = sum(1 for i in issues if i.status in OPEN_STATUSES)
    n_res = sum(1 for i in issues if i.status == "resolved_per_office")
    n_known = sum(1 for i in issues if i.status in KNOWN_OPEN_STATUSES)
    low_v = float(d["value_conservative_usd"])

    def _att(when):
        g = [r for r in goal_gap(when) if r["actual"] is not None]
        a, t = sum(r["actual"] for r in g), sum(r["goal"] for r in g)
        return f"{a / t:.0%} ({a:.1f} of {t:.0f} new patients, published months)"

    items = safety_worklist(latest_case_runs(), screen_notes(), END)
    judged = [i for i in items if i.get("rep_forward") in ("on_time", "late", "never")]
    ss = safety_summary(END)
    on_time = sum(1 for i in judged if i["rep_forward"] == "on_time")
    meta = notes_meta()
    gate = json.loads(GATE.read_text())
    m, c = gate["metrics"], gate["counts"]
    rep = validate(DATA, ROOT / "data/pilot/context/ctx_v3", ROOT / "data/pilot/brand/brand_v5",
                   ROOT / "eval/answers")  # fmt: skip
    lv = ltv["inputs"]
    cost = _cost(ROOT / gate["built_from"]["heldout_batch"] / "SCORE.md")
    first = _passed(FIRST_HELDOUT / "SCORE.md")
    first_rescored = _passed(FIRST_HELDOUT_RESCORED / "SCORE.md")

    seg = segment_summary(END, ins, Threshold())
    rows = [
        ("Data", "Doctors (approved_v5)", f"{len(hcp_names())}", "data/pilot/approved_v5/hcps.csv"),
        ("Data", "Call notes (pilot period)", f"{len(meta)}", "data/pilot/approved_v5/notes.csv"),
        ("Data", "Data-check results", f"{sum(rep.checks.values()):,} checks, {len(rep.errors)} errors, {len(rep.warnings)} warnings (explained)", "scripts/validate_data.py"),
        ("Quality", "Dev cases passing all automatic checks", f"{round(m['dev_pass_rate'] * c['dev_cases'])}/{c['dev_cases']} ({_pct(m['dev_pass_rate'])})", gate["built_from"]["dev_batch"]),
        ("Quality", "Held-out cases passing: **official score** (first run, answers frozen beforehand)", f"{first[0]}/{first[1]} ({_pct(first[0] / first[1])})", str(FIRST_HELDOUT.relative_to(ROOT))),
        ("Quality", "Held-out, current prompt v15 (scored on 4 answer keys corrected after the first run: don't quote as the headline)", f"{round(m['heldout_pass_rate'] * c['heldout_cases'])}/{c['heldout_cases']} ({_pct(m['heldout_pass_rate'])})", gate["built_from"]["heldout_batch"]),
        ("Quality", "Held-out, official v13 run rescored on the same corrected keys (v13 vs v15: no measurable difference in pass rate)", f"{first_rescored[0]}/{first_rescored[1]} ({_pct(first_rescored[0] / first_rescored[1])})", str(FIRST_HELDOUT_RESCORED.relative_to(ROOT))),
        ("Quality", "Safety recall, held-out (main agent OR second check)", f"{_pct(m['safety_recall_heldout'])} ({_caught(c, m, 'heldout')} of {c['heldout_expected_flags']})", gate["built_from"]["heldout_screen"]),
        ("Quality", "Safety precision, held-out (system)", _pct(m["safety_precision_heldout"]), gate["built_from"]["heldout_screen"]),
        ("Quality", "Safety recall, dev (system)", f"{_pct(m['safety_recall_dev'])} ({_caught(c, m, 'dev')} of {c['dev_expected_flags']})", gate["built_from"]["dev_screen"]),
        *[("Quality", f"Keyword rules vs AI, {b['split']}: {b['check'].lower()}" + (" (held-out keyword safety rules are post hoc, A24: favours the rules; both on the corrected answer keys)" if b["split"] == "heldout" else ""), b["cases"], f"runs/baseline/{b['baseline batch']}")
          for b in baseline_comparison() if b["check"] in ("Passed all automatic checks", "Open items with right status (pre-call)")],
        ("Cost", "Cost per brief, API-equivalent (held-out run)", f"${cost['per_case']:.3f}; median {cost['median_s']:.1f} s", gate["built_from"]["heldout_batch"]),
        ("Safety", "Safety items in the queue (pilot period)", f"{len(items)}", "Overview, cc_data.safety_worklist"),
        ("Safety", "Forwarded by the rep within one business day", f"{on_time} of {len(judged)}", "Overview (target: one business day, A4)"),
        ("Safety", "Reached drug safety within one business day (rep's forward or the assistant's flag)", f"{ss['reached_on_time']} of {ss['reach_judged']}", "Safety queue, cc_data.safety_summary"),
        ("Dollars", "Price per 28-day cycle (list)", f"${lv['price_per_cycle_usd']:,.0f}", "S094 (Novartis list price (WAC) per 4-week month, 400 mg; cross-check: June 2026 acquisition cost ~$14,570, S093)"),
        ("Dollars", "Expected cycles per starting patient", f"{ltv['expected_cycles']:.1f} = {lv['share_complete_course']:.1%} × {lv['cycles_full_course']} + {lv['share_stop_side_effects']:.1%} × {lv['cycles_before_side_effect_stop']}", "S064, S065"),
        ("Dollars", "Lifetime value per patient (lower bound)", f"${value:,.0f}", "A10 (mentor, Dec 4)"),
        ("Dollars", "Conservative scenario per patient", f"${float(d['value_conservative_usd']):,.0f}", "A10"),
        ("Dollars", "Abandonment applied per open access issue", _pct(rate),
         "S066 (all approved oral cancer Rx, 2014-15); per-issue use is A19"),
        ("Dollars", "At risk per open access issue", f"${rate * value:,.0f}", "18% × LTV"),
        ("Goals", "New patients vs goal (NBRx), year to date, Jun 30 (illustrative: goals are fictional, A#T7)", _att(END), "Overview tile 1, cc_data.goal_gap"),
        ("Goals", "Same, Mar 31 (arrow comparison)", _att(datetime(2026, 3, 31, 23, 59)), "Overview tile 1"),
        ("Dollars", "Access issues raised · known open · unknown · resolved (Jun 30)", f"{len(issues)} · {n_known} · {n_open - n_known} · {n_res}", f"insights run {run_dir.name}; known open = handed off or office says open"),
        ("Dollars", "Revenue at risk (range: known open up to open or unknown; list price)", f"{risk_range(n_known, n_open, rate, value)} (${revenue_at_risk(n_known, rate, value):,.0f} to ${revenue_at_risk(n_open, rate, value):,.0f})", "Overview"),
        ("Dollars", "Access issues resolved (count tile)", f"{n_res} of {len(issues)}", "Overview"),
        ("Dollars", "Value at stake in resolved issues (help text only; not causation)", f"${value_protected(n_res, rate, value):,.0f}", "Overview tile help"),
        ("Dollars", "Same at the $100k conservative value", f"{risk_range(n_known, n_open, rate, low_v)} at risk · ${value_protected(n_res, rate, low_v):,.0f} in resolved issues", "A10"),
        ("Segments", "Segment build in force on Jun 30", f"{seg['build']:%b %d, %Y} from {seg['months'][0]} to {seg['months'][-1]} Rx data", "A38; pfna.segments.BUILD_DATES"),
        ("Segments", "Doctors per segment (with Rx data)", " · ".join(f"{r['segment']} {r['doctors']}" for r in seg["segments"]) + f" ({seg['no_data']} unknown)", "Brand insights, Which doctors"),
        *[("Segments", f"{r['segment']}: share of CDK4/6 Rx · Kisqali share of new patients",
           ("hidden (small segment)" if r["volume_share"] is None
            else f"{r['volume_share']:.0%} · {r['kisqali_new_share']:.0%}"), "Brand insights, Which doctors")
          for r in seg["segments"]],
        ("Segments", "Kisqali share of new CDK4/6 patients, all doctors (Jan-May)", f"{sum(d['nbrx'] for d in seg['doctor_totals']) / sum(d['class_nbrx'] for d in seg['doctor_totals']):.0%}", "Brand insights, NBRx share tile (year to date, in its help)"),
        *[("Brand", f"{lbl}, Apr–May vs Jan–Feb", val, "Brand insights, Rx tiles (same code)")
          for lbl, val in _rx_tiles()],
        ("Segments", "Open access issues across segments (must equal the Dollars row)", f"{seg['open_issues_total']}", "check"),
    ]  # fmt: skip
    lines = [
        "# Numbers sheet (quote these in slides and Q&A)",
        "",
        f"Generated by `python scripts/numbers_sheet.py` on {datetime.now():%Y-%m-%d %H:%M}, "
        "from the same code the Field Insights Hub uses. Golden notes only (approved_v5; notes typed live in the demo are left out). All data is fictional; dollars are labeled "
        "estimates (A10). Re-run after any data or run change.",
        "",
        "| Area | Number | Value | From |",
        "|---|---|---|---|",
        *[f"| {a} | {n} | **{v}** | `{s}` |" for a, n, v, s in rows],
        "",
        "Test notes are enriched with safety cases on purpose; in real field notes about 1% carry "
        "a safety signal (mentor, A35).",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print(OUT.read_text())
