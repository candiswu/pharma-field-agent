"""Budget ledger commands for paid Claude API calls (docs/BUDGET.md). None of these call the API.

python scripts/budget.py estimate generation --plan data/scenarios/pilot_v3.yaml --history H011
python scripts/budget.py estimate recommendation --split dev
python scripts/budget.py status
python scripts/budget.py report --run smoke-1 [--next-histories 6]
python scripts/budget.py reconcile --reservation r-abc123 --not-billed --note "Console shows no request" --by Candis
python scripts/budget.py reconcile --reservation r-abc123 --actual-usd 0.031 --note "..." --by Candis
python scripts/budget.py provider-total --run smoke-1 --gross-usd 0.41 --credits-usd 0.41 --cash-usd 0 --by Candis
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.budget import (  # noqa: E402
    BudgetConfig,
    Ledger,
    Pricing,
    estimate_input_tokens,
    reconcile,
    reservation_cost,
)

# Medians measured on the approved generation runs (Nov 15; runs/generation/2026111*): per call
# about 3,600 input and 1,000 output tokens. Used only for the "likely" line, never for limits.
LIKELY_IN, LIKELY_OUT = 3600, 1300


def _money(x: float | None) -> str:
    return "—" if x is None else f"${x:,.4f}"


def _remaining(cfg: BudgetConfig, ledger: Ledger, phase: str) -> tuple[float | None, float | None]:
    st = ledger.state()
    p = cfg.phases.get(phase) or {}
    phase_left = None
    if p.get("limit_usd") is not None:
        phase_left = p["limit_usd"] - st.spent(phase=phase) - st.held(phase=phase)
    total_left = None
    if cfg.allocation_usd is not None:
        total_left = cfg.allocation_usd - st.spent() - st.held()
    return phase_left, total_left


# ---------- estimate ----------


def estimate_generation(args, cfg: BudgetConfig, pricing: Pricing) -> list[dict]:
    from pfna_gen.pipeline import GEN_PROMPT, REVIEW_PROMPT
    from pfna_gen.plan import generator_view, load_plan

    plan = load_plan(Path(args.plan))
    gen_c, rev_c = cfg.call("generation"), cfg.call("generation_review")
    gen_p, rev_p = pricing.price(gen_c["model"]), pricing.price(rev_c["model"])
    gen_sys = GEN_PROMPT.read_text(encoding="utf-8")
    rev_sys = REVIEW_PROMPT.read_text(encoding="utf-8")
    rows = []
    for h in plan["histories"]:
        if args.history and h["history_id"] not in args.history:
            continue
        view = json.dumps(generator_view(plan, h), indent=1, ensure_ascii=False)
        # A retry/revision prompt = the same view plus a list of problems; allow 8 KB for that list.
        gen_in = estimate_input_tokens(gen_sys, view, "x" * 8000)
        # The reviewer sees the view plus the generated JSON, which cannot exceed the generator's
        # max_tokens of output.
        rev_in = estimate_input_tokens(rev_sys, view) + int(gen_c["max_tokens"])
        gen_calls = args.max_attempts * args.review_rounds
        rev_calls = args.review_rounds
        gen_r = reservation_cost(gen_p, gen_in, gen_c["max_tokens"])
        rev_r = reservation_cost(rev_p, rev_in, rev_c["max_tokens"])
        likely = (LIKELY_IN * gen_p.input + LIKELY_OUT * gen_p.output) / 1e6 + (
            LIKELY_IN * rev_p.input + LIKELY_OUT * rev_p.output
        ) / 1e6
        rows.append({
            "item": h["history_id"], "notes": len(h.get("notes", [])),
            "calls_max": gen_calls + rev_calls, "gen_calls_max": gen_calls, "review_calls_max": rev_calls,
            "gen_input_ub": gen_in, "gen_max_output": gen_c["max_tokens"],
            "review_input_ub": rev_in, "review_max_output": rev_c["max_tokens"],
            "worst_case_usd": round(gen_calls * gen_r + rev_calls * rev_r, 4),
            "likely_usd": round(likely, 4),
        })  # fmt: skip
    return rows


def estimate_recommendation(args, cfg: BudgetConfig, pricing: Pricing) -> list[dict]:
    from pfna.prompting import build_prompt
    from pfna.retrieval import load_events, load_notes, select_records

    c = cfg.call("recommendation")
    price = pricing.price(c["model"])
    data = Path(args.data_dir)
    notes, events = load_notes(data / "notes.csv"), load_events(data / "followup_events.csv")
    rows = []
    for p in sorted((ROOT / "eval/answers").glob("*.json")):  # harness only: case metadata
        a = json.loads(p.read_text(encoding="utf-8"))
        if a.get("split") != args.split or (args.case and a["case_id"] not in args.case):
            continue
        sel = select_records(
            hcp_id=a["hcp_id"], site_id=a["site_id"],
            decision_at=datetime.fromisoformat(a["decision_at"]), notes=notes, events=events,
            trigger_note_id=a.get("trigger_note_id"),
        )  # fmt: skip
        system, user = build_prompt(a["mode"], sel, args.prompt_version)
        # The repair attempt resends the prompt plus the previous answer (<= max_tokens).
        in1 = estimate_input_tokens(system, user)
        in2 = in1 + int(c["max_tokens"]) + 500
        worst = reservation_cost(price, in1, c["max_tokens"]) + reservation_cost(
            price, in2, c["max_tokens"]
        )
        likely = (in1 * 0.6 * price.input + 1500 * price.output) / 1e6
        rows.append({
            "item": a["case_id"], "calls_max": 2, "input_ub": in1, "max_output": c["max_tokens"],
            "worst_case_usd": round(worst, 4), "likely_usd": round(likely, 4),
        })  # fmt: skip
    return rows


def cmd_estimate(args) -> int:
    cfg, pricing, ledger = BudgetConfig.load(), Pricing.load(), Ledger()
    rows = (estimate_generation if args.what == "generation" else estimate_recommendation)(
        args, cfg, pricing
    )
    if not rows:
        raise SystemExit("nothing matched")
    phase = args.phase or (
        "generation_smoke" if args.what == "generation" else "recommendation_eval"
    )
    print(f"Dry-run estimate ({args.what}), pricing {pricing.version}, no API calls made")
    print(
        f"Paid tools: none (max_tool_uses={cfg.limits.get('max_tool_uses', 0)}); sequential calls only"
    )
    keys = [k for k in rows[0] if k not in ("worst_case_usd", "likely_usd")]
    print("  ".join(keys + ["worst_case_usd", "likely_usd"]))
    for r in rows:
        print(
            "  ".join(str(r[k]) for k in keys)
            + f"  {_money(r['worst_case_usd'])}  {_money(r['likely_usd'])}"
        )
    worst = sum(r["worst_case_usd"] for r in rows)
    likely = sum(r["likely_usd"] for r in rows)
    calls = sum(r["calls_max"] for r in rows)
    print(
        f"\nTotal: up to {calls} calls; worst-case reservations {_money(worst)}; likely about {_money(likely)}"
    )
    phase_left, total_left = _remaining(cfg, ledger, phase)
    print(
        f"Phase {phase!r}: remaining {_money(phase_left)}; allocation remaining {_money(total_left)}"
    )
    if cfg.allocation_usd is None or phase_left is None:
        print("Paid calls are OFF: allocation/phase limit not set in config/budget.yaml.")
    elif worst > phase_left:
        print(
            "Worst case exceeds the phase limit: calls would be refused once the limit is reached."
        )
    print("Worst case assumes every call uses its full output cap and every retry/review round runs. "
          "'Likely' uses medians from past runs and is not a limit.")  # fmt: skip
    return 0


# ---------- status / report ----------


def cmd_status(_args) -> int:
    cfg, ledger = BudgetConfig.load(), Ledger()
    st = ledger.state()
    print(f"Ledger: {ledger.path.relative_to(ROOT)} ({len(st.reservations)} reservations)")
    print(
        f"Allocation: {_money(cfg.allocation_usd)}; spent {_money(st.spent())}; held {_money(st.held())}"
    )
    for name, p in cfg.phases.items():
        left, _ = _remaining(cfg, ledger, name)
        print(f"  {name}: limit {_money(p.get('limit_usd'))} spent {_money(st.spent(phase=name))} "
              f"held {_money(st.held(phase=name))} remaining {_money(left)}"
              + (f" protected reserve {_money(p['protected_reserve_usd'])}" if p.get("protected_reserve_usd") else ""))  # fmt: skip
    for r in st.uncertain():
        print(
            f"  UNRESOLVED {r['reservation_id']} run={r['run_id']} case={r['case']} held {_money(r['reserved_usd'])}"
        )
    return 0


def _stage_group(r: dict) -> str:
    """generation / validation (model review) / repair (any retry or revision) / research."""
    case = str(r.get("case") or "")
    if r["stage"] == "generation_review":
        return "validation"
    if r["stage"] == "research":
        return "research"
    if r["stage"] == "generation":
        # pipeline labels: H013:gen1, H013:gen2 ... ; anything after the first attempt is a repair
        n = case.rsplit(":gen", 1)[-1] if ":gen" in case else "1"
        return "generation" if n == "1" and not r.get("attempt") else "repair"
    if r["stage"] == "recommendation":
        return "recommendation" if case.endswith("attempt1") and not r.get("attempt") else "repair"
    return r["stage"]


def cmd_report(args) -> int:
    cfg, ledger = BudgetConfig.load(), Ledger()
    st = ledger.state()
    rows = [r for r in st.reservations.values() if r["run_id"] == args.run]
    if not rows:
        raise SystemExit(f"no ledger entries for run {args.run}")
    by = defaultdict(float)
    for r in rows:
        by[_stage_group(r)] += r["actual_usd"] if r["status"] in ("settled", "reconciled") else 0.0
    gross = sum(by.values())
    phase = rows[0]["phase"]
    lines = [f"# Cost report: {args.run}", "",
             f"Phase `{phase}`, pricing {rows[0]['pricing_version']}. Ledger: estimated **gross list-price** cost of "
             "calls made through this app.", ""]  # fmt: skip

    manifest_p = ROOT / "runs/generation" / args.run / "manifest.json"
    completed = accepted = notes_attempted = None
    if manifest_p.exists():
        m = json.loads(manifest_p.read_text(encoding="utf-8"))
        hs = m["histories"]
        completed = [
            k
            for k, v in hs.items()
            if v["status"] in ("passed", "needs_human_review", "failed_checks")
        ]
        passing = [k for k, v in hs.items() if v["status"] in ("passed", "needs_human_review")]
        log = ROOT / "data/pilot/generated" / args.run / "review_log.csv"
        decisions = []
        if log.exists():
            with log.open(newline="", encoding="utf-8") as f:
                decisions = [r.get("human_decision", "").strip().lower() for r in csv.DictReader(f)]
        notes_attempted = len(decisions)
        accepted = sum(d in ("accept", "edit") for d in decisions)
        pending = sum(d == "" for d in decisions)
        lines += ["## Work", "",
                  f"- Histories attempted: {len(hs)}; completed: {len(completed)}; passing checks: {len(passing)}",
                  f"- Records exported for review: {notes_attempted}; accepted/edited by a person: {accepted}; "
                  f"awaiting human review: {pending}",
                  "- Statuses: " + ", ".join(f"{k} {v['status']}" for k, v in hs.items()), ""]  # fmt: skip

    lines += ["## Spend (gross, list price)", "", "| Stage | USD |", "|---|---|"]
    for k in ("generation", "research", "validation", "repair", "recommendation"):
        if k in by or k in ("generation", "research", "validation", "repair"):
            lines.append(f"| {k} | {_money(by.get(k, 0.0))} |")
    lines.append(f"| **total** | **{_money(gross)}** |")
    held = sum(r["reserved_usd"] for r in rows if r["status"] in ("held", "uncertain"))
    lines += ["", f"- Calls settled: {sum(r['status'] == 'settled' for r in rows)}; released (not processed): "
              f"{sum(r['status'] == 'released' for r in rows)}; uncertain: {sum(r['status'] == 'uncertain' for r in rows)}; "
              f"still held: {_money(held)}"]  # fmt: skip
    if completed:
        lines.append(f"- Cost per completed history: {_money(gross / len(completed))}")
    if accepted:
        lines.append(f"- Cost per accepted note/record: {_money(gross / accepted)}")
    elif accepted == 0:
        lines.append("- Cost per accepted note: not yet available (no human decisions recorded)")
    phase_left, total_left = _remaining(cfg, ledger, phase)
    lines += [
        f"- Remaining in phase `{phase}`: {_money(phase_left)}; allocation remaining: {_money(total_left)}",
        "",
    ]

    over = [
        r for r in rows if r["status"] == "settled" and r["actual_usd"] > r["reserved_usd"] + 1e-9
    ]
    provider = [
        e
        for e in ledger.entries()
        if e["event"] == "provider_total" and e.get("run_id") == args.run
    ]
    lines += ["## Billing reconciliation", ""]
    if provider:
        p = provider[-1]
        diff = p["gross_usd"] - gross
        lines += [f"- Provider (Console) gross: {_money(p['gross_usd'])}; ledger gross: {_money(gross)}; "
                  f"difference {_money(diff)}",
                  f"- Promotional credits consumed: {_money(p.get('credits_usd'))}; cash charged: {_money(p.get('cash_usd'))}",
                  f"- Recorded by {p.get('by')} on {p.get('at')}: {p.get('note', '')}"]  # fmt: skip
    else:
        lines.append("- **Not reconciled yet.** Compare with the Console Usage/Cost page (a few hours' delay), "
                     "then `python scripts/budget.py provider-total --run ...`.")  # fmt: skip
    for r in st.uncertain():
        lines.append(
            f"- UNRESOLVED uncertain reservation {r['reservation_id']} ({r['case']}), held {_money(r['reserved_usd'])}"
        )
    for r in over:
        lines.append(
            f"- Over reservation: {r['reservation_id']} actual {_money(r['actual_usd'])} > reserved {_money(r['reserved_usd'])}"
        )
    if args.next_histories and completed:
        per = gross / len(completed)
        lines += ["", "## Next batch estimate", "",
                  f"- {args.next_histories} histories at the observed {_money(per)} per completed history: "
                  f"about {_money(per * args.next_histories)}. Run `budget.py estimate generation` for the "
                  "worst-case reservation, which is what the limits are checked against."]  # fmt: skip
    out = "\n".join(lines) + "\n"
    run_dir = ROOT / "runs/generation" / args.run
    if run_dir.exists():
        (run_dir / "COST_REPORT.md").write_text(out, encoding="utf-8")
    print(out)
    return 0


def cmd_reconcile(args) -> int:
    if args.not_billed == (args.actual_usd is not None):
        raise SystemExit("give exactly one of --not-billed or --actual-usd")
    reconcile(Ledger(), args.reservation, actual_usd=None if args.not_billed else args.actual_usd,
              note=args.note, by=args.by)  # fmt: skip
    print(f"Reconciled {args.reservation}.")
    return 0


def cmd_provider_total(args) -> int:
    ledger = Ledger()
    with ledger.locked():
        ledger.append({
            "event": "provider_total", "reservation_id": f"provider-{args.run}", "run_id": args.run,
            "gross_usd": args.gross_usd, "credits_usd": args.credits_usd, "cash_usd": args.cash_usd,
            "note": args.note, "by": args.by, "at": datetime.now(UTC).isoformat(timespec="seconds"),
        })  # fmt: skip
    print("Recorded.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("estimate")
    e.add_argument("what", choices=["generation", "recommendation"])
    e.add_argument("--plan", default=str(ROOT / "data/scenarios/pilot_v3.yaml"))
    e.add_argument("--history", action="append")
    e.add_argument("--max-attempts", type=int, default=2)
    e.add_argument("--review-rounds", type=int, default=2)
    e.add_argument("--split", default="dev")
    e.add_argument("--case", action="append")
    e.add_argument("--data-dir", default=str(ROOT / "data/pilot/approved_v2"))
    e.add_argument("--prompt-version", default="v11")
    e.add_argument("--phase")
    e.set_defaults(fn=cmd_estimate)
    sub.add_parser("status").set_defaults(fn=cmd_status)
    r = sub.add_parser("report")
    r.add_argument("--run", required=True)
    r.add_argument("--next-histories", type=int)
    r.set_defaults(fn=cmd_report)
    c = sub.add_parser("reconcile")
    c.add_argument("--reservation", required=True)
    c.add_argument("--actual-usd", type=float)
    c.add_argument("--not-billed", action="store_true")
    c.add_argument("--note", required=True)
    c.add_argument("--by", required=True)
    c.set_defaults(fn=cmd_reconcile)
    p = sub.add_parser("provider-total")
    p.add_argument("--run", required=True)
    p.add_argument("--gross-usd", type=float, required=True)
    p.add_argument("--credits-usd", type=float)
    p.add_argument("--cash-usd", type=float)
    p.add_argument("--note", default="")
    p.add_argument("--by", required=True)
    p.set_defaults(fn=cmd_provider_total)
    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
