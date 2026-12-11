"""Build data/pilot/demo/safety_intake_seed.csv: drug safety's intake decisions on the pilot's
safety queue, made by one stated rule (A41, Proposed Dec 11; synthetic, not observed data):

    Drug safety takes in every open queue item at 10:00 on the next business day after it appeared
    in the queue: when the assistant flagged the note, or when the note was saved (second-check
    items). That includes reports the rep forwarded: a rep's report arrives for intake and stays
    open until drug safety decides (A44, Dec 11).

The rep's own forwarding record is not touched: a report the rep never forwarded still counts as
"never forwarded" for the rep, even after drug safety took it in from the flag.

Free (no model calls). Re-run after a new approved data set or new saved runs, then reset the demo
CRM so the seed loads:
    PYTHONPATH=src python scripts/build_safety_intake_seed.py
"""

from __future__ import annotations

import csv
import sys
from datetime import datetime, time, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "app/command_center")]

import cc_data as d  # noqa: E402

from pfna.crm import TRIAGE_SEED  # noqa: E402

END = datetime(2026, 6, 30, 23, 59)  # end of the fictional pilot period
BY = "Drug safety intake (synthetic seed, A41)"
REASON = "Seeded by rule: taken in the next business morning after it appeared in the queue."


def next_business_morning(t: datetime) -> datetime:
    day = t.date() + timedelta(days=1)
    while day.weekday() >= 5:
        day += timedelta(days=1)
    return datetime.combine(day, time(10, 0))


def main() -> None:
    meta = d.notes_meta(d.GOLDEN)
    items = d.safety_worklist(
        d.latest_case_runs(data_dir=d.GOLDEN), d.screen_notes(data_dir=d.GOLDEN), END,
        data_dir=d.GOLDEN, triage={},
    )  # fmt: skip
    rows = []
    for i in items:
        if i["key"].startswith("LIVE-") or i["state"] not in ("due", "overdue", "review"):
            continue
        saved = d._dt(meta.get(i["key"], {}).get("available_at"))
        appeared = i.get("flagged_at") or saved
        if appeared is None:
            continue
        rows.append({
            "item_key": i["key"],
            "decision": "taken_in",
            "decided_at": next_business_morning(appeared).isoformat(timespec="seconds"),
            "decided_by": BY,
            "reason": REASON,
        })  # fmt: skip
    rows.sort(key=lambda r: (r["decided_at"], r["item_key"]))
    TRIAGE_SEED.parent.mkdir(parents=True, exist_ok=True)
    with TRIAGE_SEED.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["item_key"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} intake decisions -> {TRIAGE_SEED.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
