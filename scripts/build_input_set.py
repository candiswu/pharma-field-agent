"""Gather human-approved synthetic records into one input set the recommendation agent can read.

Copies rows only; the approved run folders stay unchanged. A record is included when its
review_log.csv row says human_decision = accept or edit (the CSV already holds the edited text).
The worked example (H001, data/pilot/*.csv) is included as well.

Output: data/pilot/approved_<set>/{notes,followup_events,hcps}.csv + MANIFEST.md
Sets: v1 = H001-H009 (frozen; every run up to Nov 18 used it). v2 = v1 + H011-H012 (A11 test
histories, approved by Kira 2026-11-18; run copied from kira/pilot-notes-nov15).
Held-out histories are included so later held-out runs use the same inputs; the batch runner
(scripts/run_eval_cases.py) refuses held-out cases until their answers are frozen.

  python scripts/build_input_set.py            # rebuilds v1 (same rows)
  python scripts/build_input_set.py --set v2
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Approved run per history (data/pilot/generated/APPROVED.md).
APPROVED_RUNS = {
    "H002": "20261115-162605",
    "H003": "20261115-162747",
    "H004": "20261115-165631",
    "H005": "20261115-170751",
    "H006": "20261115-170751",
    "H007": "20261115-170751",
    "H008": "20261115-170751",
    "H009": "20261115-170751",
}
SETS = {
    "v1": APPROVED_RUNS,
    "v2": {**APPROVED_RUNS, "H011": "20261118-091800", "H012": "20261118-091800"},
}
# v3 = v2 + pilot_v5 (H015-H039), batch gen-v5-1 approved by Kira 2026-12-03.
SETS["v3"] = {**SETS["v2"], **{f"H0{n}": "gen-v5-1" for n in range(15, 40)}}
# v4 = the same histories after the mentor's 2026-12-02 review was applied to all of them (Kira 2026-12-10,
# SPEC v1.18; edits logged in each run's review_log.csv). pilot_v6 histories are added here once approved.
# approved_v3 stays on disk unchanged as the record behind the Dec 4 scores.
SETS["v4"] = {
    **SETS["v3"],
    **{f"H0{n}": "gen-v6-1" for n in range(40, 50)},
}  # + pilot_v6, approved by Kira 2026-12-10
# v5 = v4 + pilot_v7 (H050-H077, six more reps; A39/A40 proposed). Built only after Kira's sign-off (one batch
# approval of every record after the data-reviewer passes; docs/worklog/gen-v7-signoff.md); approved_v4 stays on disk as the record behind the frozen Dec 10 scores.
SETS["v5"] = {
    **SETS["v4"],
    **{f"H0{n}": "gen-v7-1" for n in range(50, 63)},
    **{f"H0{n}": "gen-v7-2" for n in range(63, 74)},
    **{f"H0{n}": "gen-v7-3" for n in range(74, 78)},
}
FILES = {"notes.csv": "note_id", "followup_events.csv": "event_id"}


def read(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        return list(r.fieldnames or []), list(r)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--set", default="v1", choices=sorted(SETS))
    args = ap.parse_args()
    runs = SETS[args.set]
    OUT = ROOT / f"data/pilot/approved_{args.set}"
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = [f"# Approved input set {args.set}", "", "Built by `scripts/build_input_set.py`. Do not edit by hand.", "",
                "| History | Source | Records included | Excluded (not accepted/edited) |", "|---|---|---|---|"]  # fmt: skip
    out_rows: dict[str, list[dict]] = {name: [] for name in [*FILES, "hcps.csv"]}
    headers: dict[str, list[str]] = {}

    # H001 worked example
    for name in [*FILES, "hcps.csv"]:
        headers[name], rows = read(ROOT / "data/pilot" / name)
        out_rows[name].extend(rows)
    manifest.append("| H001 | data/pilot (SPEC §9 worked example) | all | — |")

    for hist, run in runs.items():
        d = ROOT / "data/pilot/generated" / run
        _, log = read(d / "review_log.csv")
        decisions = {r["record_id"]: r["human_decision"].strip().lower() for r in log}
        included, excluded = [], []
        for name, idcol in FILES.items():
            hdr, rows = read(d / name)
            if hdr != headers[name]:
                raise SystemExit(f"{d / name}: columns {hdr} differ from {headers[name]}")
            for row in rows:
                rid = row[idcol]
                if not rid.startswith(hist + "-"):
                    continue
                if decisions.get(rid) in ("accept", "edit"):
                    out_rows[name].append(row)
                    included.append(rid)
                else:
                    excluded.append(f"{rid} ({decisions.get(rid) or 'no decision'})")
        _, hcps = read(d / "hcps.csv")
        out_rows["hcps.csv"].extend(h for h in hcps if h["hcp_id"] == hist)
        manifest.append(
            f"| {hist} | data/pilot/generated/{run} | {len(included)} | {', '.join(excluded) or '—'} |"
        )

    for name, rows in out_rows.items():
        key = (
            "note_id"
            if name == "notes.csv"
            else "event_id"
            if name == "followup_events.csv"
            else "hcp_id"
        )
        ids = [r[key] for r in rows]
        if len(ids) != len(set(ids)):
            raise SystemExit(f"duplicate IDs in {name}")
        with (OUT / name).open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=headers[name])
            w.writeheader()
            w.writerows(rows)
    (OUT / "MANIFEST.md").write_text("\n".join(manifest) + "\n", encoding="utf-8")
    print("\n".join(manifest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
