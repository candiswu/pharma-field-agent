"""Held-out freeze check shared by the evaluation runners (evaluation harness code, not runtime).

A held-out case may run only if its answer file is byte-identical to the copy in some
`eval-freeze-YYYYMMDD` git tag. Checking only that *a* tag exists is not enough: an older freeze
would then unlock answers written after it (docs/rules/EVAL_ANSWERS.md: freeze before any held-out run).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def freeze_tags() -> list[str]:
    out = subprocess.run(["git", "tag", "--list", "eval-freeze-*"], cwd=ROOT,
                         capture_output=True, text=True)  # fmt: skip
    return out.stdout.split()


def _frozen_copy(tag: str, rel: str) -> bytes | None:
    out = subprocess.run(["git", "show", f"{tag}:{rel}"], cwd=ROOT, capture_output=True)
    return out.stdout if out.returncode == 0 else None


def unfrozen(case_ids: list[str], root: Path | None = None) -> list[str]:
    """Case IDs whose answer file is not identical to its copy in any eval-freeze tag."""
    root = root or ROOT
    tags = freeze_tags()
    bad = []
    for cid in case_ids:
        rel = f"eval/answers/{cid}.json"
        current = (root / rel).read_bytes()
        if not any(_frozen_copy(t, rel) == current for t in tags):
            bad.append(cid)
    return bad


def require_frozen(case_ids: list[str]) -> None:
    bad = unfrozen(case_ids)
    if bad:
        raise SystemExit(
            f"Held-out answers not frozen (or changed since the freeze): {', '.join(bad[:8])}"
            f"{' …' if len(bad) > 8 else ''}. Commit them and tag eval-freeze-YYYYMMDD first."
        )
