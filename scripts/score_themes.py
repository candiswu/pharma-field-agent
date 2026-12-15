"""Theme-agent accuracy (Brief 9: "precision/recall of the extractor").

Compares the insights run's theme tags with the reference labels in eval/answers/themes/, note by note, for the four
theme types the Brand insights page shows. A note counts once per theme type (several topics of one type = one hit).

Reference labels were written blind (from note text only, before looking at the run's tags for those notes). Notes the
labeler marked uncertain are reported separately and left out of the main score (docs/rules/EVAL_ANSWERS.md: ambiguous cases
are reported, not scored as truth). Runtime code never reads eval/: this script lives in scripts/.

    python scripts/score_themes.py            # latest insights run
    python scripts/score_themes.py --run runs/insights/<id>
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = ROOT / "eval" / "answers" / "themes" / "theme_labels_v1.json"
TYPES = ("access_barrier", "education_need", "competitor_mention", "objection")


def run_tags(run_dir: Path) -> dict[str, set[str]]:
    """note_id -> theme types the run tagged (complete records only; an incomplete record tags nothing)."""
    tags: dict[str, set[str]] = {}
    for line in (run_dir / "extractions.jsonl").read_text().splitlines():
        rec = json.loads(line)
        ext = rec.get("extraction") or {}
        if rec.get("status") == "complete":
            tags[rec["note_id"]] = {t["theme_type"] for t in ext.get("themes", [])} & set(TYPES)
        else:
            tags[rec["note_id"]] = set()
    return tags


def score(labels: list[dict], tags: dict[str, set[str]]) -> dict[str, dict[str, int]]:
    out = {t: {"tp": 0, "fp": 0, "fn": 0} for t in TYPES}
    for lab in labels:
        got, want = tags.get(lab["note_id"], set()), set(lab["themes"])
        for t in TYPES:
            if t in got and t in want:
                out[t]["tp"] += 1
            elif t in got:
                out[t]["fp"] += 1
            elif t in want:
                out[t]["fn"] += 1
    return out


def _pct(a: int, b: int) -> str:
    return f"{a / b:.0%} ({a} of {b})" if b else "n/a (0 cases)"


def report(sc: dict[str, dict[str, int]]) -> list[str]:
    lines = []
    tot = {"tp": 0, "fp": 0, "fn": 0}
    for t in TYPES:
        c = sc[t]
        for k in tot:
            tot[k] += c[k]
        lines.append(
            f"{t:20s} precision {_pct(c['tp'], c['tp'] + c['fp']):22s} recall {_pct(c['tp'], c['tp'] + c['fn'])}"
        )
    lines.append(
        f"{'all four (micro)':20s} precision {_pct(tot['tp'], tot['tp'] + tot['fp']):22s} "
        f"recall {_pct(tot['tp'], tot['tp'] + tot['fn'])}"
    )
    return lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=Path, default=None)
    a = ap.parse_args()
    run_dir = (
        (ROOT / a.run).resolve()
        if a.run
        else max((ROOT / "runs" / "insights").glob("2*"), key=lambda p: p.name)
    )
    doc = json.loads(LABELS.read_text())
    tags = run_tags(run_dir)
    sure = [x for x in doc["notes"] if not x.get("uncertain")]
    unsure = [x for x in doc["notes"] if x.get("uncertain")]
    print(
        f"Run: {run_dir.relative_to(ROOT)} · labels: {LABELS.relative_to(ROOT)} ({doc['review_status']})"
    )
    print(f"Scored notes: {len(sure)} (uncertain, reported only: {len(unsure)})")
    print("\n".join(report(score(sure, tags))))
    if unsure:
        print("Including uncertain notes:")
        print("\n".join(report(score(doc["notes"], tags))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
