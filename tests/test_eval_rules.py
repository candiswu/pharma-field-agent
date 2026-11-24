"""F15: every rule the evaluation expects must be stated in the current prompt (prompts/EVAL_RULES.md)."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = (ROOT / "prompts/EVAL_RULES.md").read_text(encoding="utf-8")


def _phrases(section: str) -> list[str]:
    body = RULES.split(section, 1)[1].split("\n## ", 1)[0]
    out = []
    for line in body.splitlines():
        if line.startswith("| ") and not line.startswith(("| Rule", "|---")):
            cell = line.rstrip(" |").rsplit(" | ", 1)[1].strip()
            out.append(re.sub(r"^`+ ?| ?`+$", "", cell))  # strip the code-span backticks
    return out


def test_every_rule_phrase_is_in_the_checked_prompt():
    version = re.search(r"\*\*Checked against:\*\* `(v\d+)`", RULES).group(1)
    for section, mode in (
        ("## After a visit", "post_interaction"),
        ("## Before a visit", "pre_call"),
    ):
        prompt = (ROOT / f"prompts/{mode}_{version}.md").read_text(encoding="utf-8")
        phrases = _phrases(section)
        assert len(phrases) >= 10, section
        missing = [p for p in phrases if p not in prompt]
        assert not missing, f"{mode}_{version} does not state: {missing}"
