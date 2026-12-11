"""Nightly-style brand insights run over approved pilot notes (ROADMAP_V2 C1).

Backends:
  claude-code  real model call through `claude -p` on the Claude subscription (no API credits)
  mock         no model; every note gets an empty theme list (for wiring tests only)

There is deliberately no `api` backend: this run must not spend API credits (docs/BUDGET.md).

Reads ONLY an approved input set (default data/pilot/approved_v3), never eval/ or data/scenarios/.
Writes runs/insights/<run_id>/:
  manifest.json       what ran (data, prompt, model, as-of date, territory mapping)
  extractions.jsonl   one record per note: status, themes, raw model output, errors, usage
  themes.json         one row per validated theme (grouping fields + verbatim evidence)
  aggregates.json     theme counts at the A14 threshold and at the labeled demo threshold
  usage.json          tokens, latency, cost-equivalent (subscription: not billed per call)
  SUMMARY.md          human-readable summary

Example:
  .venv/bin/python scripts/run_insights.py --backend claude-code --workers 4
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.budget import Pricing, usage_cost  # noqa: E402
from pfna.insights import (  # noqa: E402
    DEMO_MIN_HCPS,
    DEMO_MIN_NOTES,
    DEMO_MIN_REPS,
    PROMPT_VERSION,
    ExtractionRecord,
    Threshold,
    aggregate,
    build_insights_prompt,
    load_prompt,
    notes_available,
    suppression_summary,
    theme_rows,
    validate_extraction,
)
from pfna.model_client import ModelResponse  # noqa: E402
from pfna.retrieval import load_notes  # noqa: E402

DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_DATA = ROOT / "data/pilot/approved_v5"
# Region mapping: the data spine's agreed territory alignment (ctx_v1), read as of --as-of, so the
# Brand insights and Field leadership pages put every HCP in the same region. A CSV with
# hcp_id,territory columns (e.g. Kira's older data/dashboard/territories.csv) still works.
DEFAULT_TERRITORIES = ROOT / "data/pilot/context/ctx_v3"
FORBIDDEN = ("eval", "scenarios")


class MockClient:
    settings = {"backend": "mock"}

    def complete(self, system: str, user: str) -> ModelResponse:
        note_id = json.loads(user[user.index("{") :])["note_id"]
        return ModelResponse(
            text=json.dumps({"note_id": note_id, "themes": [], "access_status_update": None}),
            model_id="mock",
            usage={"input_tokens": 0, "output_tokens": 0},
            latency_s=0.0,
            settings=self.settings,
        )


def check_data_dir(path: Path) -> Path:
    path = path.resolve()
    rel = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
    if any(part in FORBIDDEN for part in rel.parts):
        raise SystemExit(f"refusing to read {rel}: insights read approved notes only")
    return path


def ctx_territory_map(set_dir: Path, as_of: datetime) -> dict[str, str]:
    """hcp_id and site_id -> territory name from a data-spine context set (alignment +
    territories), using only rows published by ``as_of`` (no future leakage)."""
    from pfna.context import as_of as visible
    from pfna.context import load_context

    ctx = load_context(set_dir)
    names = {t.territory_id: t.territory_name for t in visible(ctx.territories, as_of)}
    out: dict[str, str] = {}
    for a in visible(ctx.alignment, as_of):
        if a.territory_id in names:
            out[a.hcp_id] = names[a.territory_id]
            out.setdefault(a.site_id, names[a.territory_id])
    return out


def territory_map(
    data_dir: Path, territories: Path, as_of: datetime | None = None
) -> dict[str, str]:
    """hcp_id -> territory, plus site_id -> territory for site-level notes (A5).

    ``territories`` is a context-set folder (ctx_v1 alignment, as of ``as_of``) or a CSV with
    hcp_id,territory columns."""
    if territories.is_dir():
        return ctx_territory_map(territories, as_of or datetime.max)
    out: dict[str, str] = {}
    if territories.exists():
        with territories.open(newline="", encoding="utf-8") as f:
            out.update({r["hcp_id"]: r["territory"] for r in csv.DictReader(f)})
    hcps = data_dir / "hcps.csv"
    if hcps.exists():
        with hcps.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["hcp_id"] in out:
                    out.setdefault(r["site_id"], out[r["hcp_id"]])
    return out


def run_note(client, system, note, max_attempts: int) -> tuple[ExtractionRecord, dict]:
    attempts = []
    rec = None
    for i in range(1, max_attempts + 1):
        _, user = build_insights_prompt(note, system)
        try:
            resp = client.complete(system, user)
        except Exception as e:  # the call itself failed: record, retry, never drop
            attempts.append({"attempt": i, "error": f"{type(e).__name__}: {e}"[:500]})
            rec = ExtractionRecord(note.note_id, "incomplete", None, "", [f"call failed: {e}"])
            continue
        rec = validate_extraction(resp.text, note)
        attempts.append(
            {
                "attempt": i,
                "status": rec.status,
                "model_id": resp.model_id,
                "usage": resp.usage,
                "latency_s": round(resp.latency_s, 3),
                "stop_reason": resp.stop_reason,
                "errors": rec.errors,
            }
        )
        if rec.status == "complete":
            break
    return rec, {"note_id": note.note_id, "attempts": attempts}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--backend", choices=["claude-code", "mock"], default="claude-code")
    ap.add_argument("--data-dir", default=str(DEFAULT_DATA))
    ap.add_argument("--territories", default=str(DEFAULT_TERRITORIES))
    ap.add_argument("--as-of", default="2026-06-30T23:59", help="only notes available by then")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--prompt-version", default=PROMPT_VERSION)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--max-attempts", type=int, default=2)
    ap.add_argument("--limit", type=int, help="first N notes only (smoke test)")
    ap.add_argument("--out", default=str(ROOT / "runs/insights"))
    ap.add_argument("--run-id")
    args = ap.parse_args()

    data_dir = check_data_dir(Path(args.data_dir))
    as_of = datetime.fromisoformat(args.as_of)
    all_notes = load_notes(data_dir / "notes.csv")
    notes = notes_available(all_notes, as_of)
    if args.limit:
        notes = notes[: args.limit]
    system = load_prompt(args.prompt_version)
    terr = territory_map(data_dir, Path(args.territories), as_of)

    if args.backend == "mock":
        client = MockClient()
    else:
        from pfna.claude_code_client import ClaudeCodeClient

        client = ClaudeCodeClient(model=args.model)

    run_id = args.run_id or datetime.now().strftime("%Y%m%d-%H%M%S") + f"-{args.backend}"
    out = Path(args.out) / run_id
    out.mkdir(parents=True, exist_ok=False)

    print(f"{len(notes)} notes (of {len(all_notes)}) available by {as_of}; backend {args.backend}")
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        results = list(pool.map(lambda n: run_note(client, system, n, args.max_attempts), notes))
    wall = time.perf_counter() - started

    pricing = Pricing.load()
    records, lines = [], []
    per_note_usage = []
    for (rec, log), note in zip(results, notes, strict=True):
        records.append(rec)
        calls = [a for a in log["attempts"] if "usage" in a]
        inp = sum(int(a["usage"].get("input_tokens", 0)) for a in calls)
        outp = sum(int(a["usage"].get("output_tokens", 0)) for a in calls)
        reported = sum(float(a["usage"].get("reported_cost_usd") or 0) for a in calls)
        model_id = calls[-1]["model_id"] if calls else None
        list_usd = None
        if model_id in pricing.models:
            # input_tokens from the CLI includes cache reads/writes, so this is an upper bound
            list_usd = usage_cost(
                pricing.price(model_id), {"input_tokens": inp, "output_tokens": outp}
            )
        u = {
            "note_id": note.note_id,
            "model_id": model_id,
            "attempts": len(log["attempts"]),
            "input_tokens": inp,
            "output_tokens": outp,
            "latency_s": round(sum(a["latency_s"] for a in calls), 3),
            "reported_cost_usd": round(reported, 6),
            "list_price_usd_upper_bound": list_usd,
        }
        per_note_usage.append(u)
        lines.append(json.dumps({**rec.to_json(), "attempts": log["attempts"], "usage": u}))

    (out / "extractions.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    rows = theme_rows(records, notes, terr)
    (out / "themes.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

    a14 = Threshold()
    demo = Threshold(DEMO_MIN_NOTES, DEMO_MIN_REPS, DEMO_MIN_HCPS)
    groupings = {
        "type_topic": ["theme_type", "topic"],
        "type_topic_month": ["theme_type", "topic", "month"],
        "type_topic_territory": ["theme_type", "topic", "territory"],
    }
    aggregates = {
        name: {
            "a14": {
                "summary": suppression_summary(rows, by, a14),
                "rows": aggregate(rows, by, a14),
            },
            "demo": {
                "summary": suppression_summary(rows, by, demo),
                "rows": aggregate(rows, by, demo),
            },
        }
        for name, by in groupings.items()
    }
    (out / "aggregates.json").write_text(json.dumps(aggregates, indent=1), encoding="utf-8")

    lat = [u["latency_s"] for u in per_note_usage if u["latency_s"]]
    complete = sum(r.status == "complete" for r in records)
    usage = {
        "notes": len(records),
        "complete": complete,
        "incomplete": len(records) - complete,
        "speaker_warnings": sum(len(r.warnings) for r in records),
        "calls": sum(u["attempts"] for u in per_note_usage),
        "input_tokens": sum(u["input_tokens"] for u in per_note_usage),
        "output_tokens": sum(u["output_tokens"] for u in per_note_usage),
        "reported_cost_usd": round(sum(u["reported_cost_usd"] for u in per_note_usage), 6),
        "list_price_usd_upper_bound": round(
            sum(u["list_price_usd_upper_bound"] or 0 for u in per_note_usage), 6
        ),
        "latency_median_s": round(statistics.median(lat), 3) if lat else None,
        "latency_max_s": round(max(lat), 3) if lat else None,
        "wall_s": round(wall, 1),
        "workers": args.workers,
        "pricing_version": pricing.version,
        "billing_note": "claude-code backend runs on the Claude subscription; costs are "
        "cost-equivalents (CLI-reported and list-price upper bound), not charges",
        "per_note": per_note_usage,
    }
    (out / "usage.json").write_text(json.dumps(usage, indent=1), encoding="utf-8")

    manifest = {
        "run_id": run_id,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "backend": args.backend,
        "model_requested": args.model if args.backend != "mock" else "mock",
        "prompt_version": args.prompt_version,
        "prompt_file": f"prompts/insights_{args.prompt_version}.md",
        "data_dir": str(data_dir.relative_to(ROOT)),
        "as_of": as_of.isoformat(),
        "notes_in_set": len(all_notes),
        "notes_processed": len(notes),
        # fingerprint of the notes file read, so an audit can prove the run saw the current text
        "notes_sha256": hashlib.sha256((data_dir / "notes.csv").read_bytes()).hexdigest(),
        "territories_file": str(Path(args.territories).resolve().relative_to(ROOT)),
        "territories_source": f"{Path(args.territories).name} alignment (as of run date)"
        if Path(args.territories).is_dir()
        else "csv mapping",
        # the data spine's alignment rests on PROPOSED data-spine rules (T1-T9), so still a proposal
        "territories_is_proposal": True,
        "thresholds": {"a14": a14.describe(), "demo": demo.describe()},
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")

    summary = [
        f"# Insights run {run_id}",
        "",
        f"- Backend `{args.backend}`, model `{manifest['model_requested']}`, prompt "
        f"`{manifest['prompt_file']}`",
        f"- Data `{manifest['data_dir']}`, notes available by {as_of:%Y-%m-%d}: {len(notes)}",
        f"- Complete {complete} / incomplete {len(records) - complete}; speaker warnings "
        f"{usage['speaker_warnings']}",
        f"- Themes extracted: {len(rows)}",
        f"- Tokens in/out: {usage['input_tokens']:,} / {usage['output_tokens']:,}; "
        f"CLI-reported cost-equivalent ${usage['reported_cost_usd']:.4f}; list-price upper bound "
        f"${usage['list_price_usd_upper_bound']:.4f} (subscription, not billed per call)",
        f"- Latency per note: median {usage['latency_median_s']}s, max {usage['latency_max_s']}s; "
        f"wall {usage['wall_s']}s with {args.workers} workers",
        "",
        "## Suppression (topic level)",
        "",
        *[
            f"- {aggregates['type_topic'][k]['summary']['threshold']}: "
            f"{aggregates['type_topic'][k]['summary']['groups_shown']} of "
            f"{aggregates['type_topic'][k]['summary']['groups_total']} topics shown"
            for k in ("a14", "demo")
        ],
        "",
        "## Incomplete notes",
        "",
    ]
    summary += [f"- {r.note_id}: {'; '.join(r.errors)[:300]}" for r in records if r.errors] or [
        "- none"
    ]
    (out / "SUMMARY.md").write_text("\n".join(summary) + "\n", encoding="utf-8")
    print("\n".join(summary))
    print(f"\nSaved to {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
