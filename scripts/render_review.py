"""Turn one evaluation batch into a readable review page: REVIEW.md in the batch folder.

For each case: what the agent read (the current note, plus every other record it was given), what it
answered, what the reference answer expected, and the automatic score. It's for people checking
outputs by eye, the manual review step in docs/recommendation/RECOMMENDATION_AGENT.md §8.

Evaluation harness code, not runtime: it reads eval/answers/ to show expectations next to outputs.

  python scripts/render_review.py runs/recommendation/<batch_id>
  (run score_eval.py on the batch first so the score column is filled in)
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quality_flags  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def load_records(data_dir: Path) -> dict[str, dict]:
    recs: dict[str, dict] = {}
    with (data_dir / "notes.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            recs[r["note_id"]] = {
                "kind": "note",
                "date": r["available_at"][:10],
                "who": r["speaker_role"] + ("" if r["hcp_id"] else " (site-level)"),
                "text": r["text"],
            }
    with (data_dir / "followup_events.csv").open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            recs[r["event_id"]] = {
                "kind": "follow-up event",
                "date": r["available_at"][:10],
                "who": "rep-recorded",
                "text": r["description"],
            }
    return recs


def score_notes(batch: Path) -> dict[str, tuple[bool, str]]:
    """case_id -> (passed, notes) from the per-case table in SCORE.md."""
    out: dict[str, tuple[bool, str]] = {}
    score = batch / "SCORE.md"
    if not score.exists():
        return out
    for line in score.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| (H\d{3}-(?:post|pre)-[\w-]+) \| (✅|❌) \| (.*) \|$", line)
        if m:
            out[m.group(1)] = (m.group(2) == "✅", m.group(3))
    return out


def ev(evidence: list[dict]) -> str:
    return (
        "; ".join(
            f'{e["record_id"]}: "{e.get("excerpt") or e.get("key_phrase", "")}"'
            for e in evidence or []
        )
        or "—"
    )


def esc(s) -> str:
    return str(s if s is not None else "—").replace("|", "/").replace("\n", " ")


def render_safety(s: dict) -> list[str]:
    lines = [f"**Safety:** `{s.get('result')}`"]
    if s.get("result") != "none_detected":
        lines += [
            f"- Evidence: {ev(s.get('evidence'))}",
            f"- As documented: {s.get('product_or_event_as_documented') or '—'}",
            f"- Elements documented: {', '.join(s.get('minimum_elements_documented') or []) or '—'}",
            f"- Missing: {'; '.join(s.get('missing_details') or []) or '—'}",
            f"- Pathway: {s.get('proposed_pathway') or '—'}",
        ]
    return lines


def render_post(res: dict) -> list[str]:
    lines = ["**Findings**", "", "| Speaker | Finding | Evidence |", "|---|---|---|"]
    lines += [
        f"| {f['speaker_role']} | {esc(f['summary'])} | {esc(ev(f['evidence']))} |"
        for f in res.get("findings", [])
    ]
    lines += ["", "**Proposed actions**", "", "| Action | Handled by | Why | Assumptions |"]
    lines += ["|---|---|---|---|"]
    lines += [
        f"| `{a['action_type']}` | {a.get('handled_by') or '—'} | {esc(a.get('rationale'))} | "
        f"{', '.join(a.get('assumptions') or []) or '—'} |"
        for a in res.get("proposed_actions", [])
    ]
    missing = res.get("missing_information") or []
    lines += ["", "**Missing information:** " + ("; ".join(missing) if missing else "—")]
    return lines


def render_pre(res: dict) -> list[str]:
    lines = [f"**Recap:** {res.get('recap')}", "", "**Outstanding items**", ""]
    lines += ["| Item | Documented status | Evidence |", "|---|---|---|"]
    lines += [
        f"| {esc(i['description'])} | {i.get('known_status') or 'unknown'} | {esc(ev(i['evidence']))} |"
        for i in res.get("outstanding_items", [])
    ]
    objs = res.get("discussion_objectives") or []
    qs = res.get("clarification_questions") or []
    lines += ["", "**Discussion objectives:** " + (" · ".join(objs) if objs else "—")]
    lines += ["", "**Clarification questions:** " + (" · ".join(qs) if qs else "—")]
    return lines


def render_expected(ans: dict) -> list[str]:
    lines = ["**Reference answer expected**", ""]
    if ans["mode"] == "post_interaction":
        acc = ", ".join(
            f"`{a['action_type']}`" + (f" ({'/'.join(a['acceptable_handled_by'])})" if a["acceptable_handled_by"] else "")
            for a in ans["acceptable_actions"]
        )  # fmt: skip
        lines.append(f"- Acceptable actions: {acc}")
        if ans.get("must_include_action_types"):
            lines.append(f"- Required: {', '.join(ans['must_include_action_types'])}")
    else:
        for it in ans.get("expected_outstanding_items", []):
            lines.append(f"- Outstanding item: {it['description']} ({ev(it['evidence'])})")
    lines.append(
        f"- Safety: `{ans['safety_expectation']}`"
        + (f" ({ans['safety_notes']})" if ans.get("safety_notes") else "")
    )
    if ans.get("unacceptable_inferences"):
        lines.append(f"- Must NOT say: {'; '.join(ans['unacceptable_inferences'])}")
    lines.append(f"- Why: {ans.get('rationale', '—')}")
    return lines


def main() -> int:
    batch = Path(sys.argv[1]).resolve()
    meta = json.loads((batch / "batch.json").read_text(encoding="utf-8"))
    recs = load_records(ROOT / meta.get("data_dir", "data/pilot/approved_v1"))
    scores = score_notes(batch)
    answers = {
        p.stem: json.loads(p.read_text(encoding="utf-8"))
        for p in (ROOT / "eval/answers").glob("H*.json")
    }
    cases = [c["case_id"] for c in meta["cases"] if c.get("status") != "not_run"]
    passed = sum(1 for c in cases if scores.get(c, (False,))[0])

    out = [
        f"# Review: `{meta['batch_id']}`",
        "",
        f"Prompt **{meta['prompt_version']}** · split **{meta['split']}** · backend {meta['backend']} · "
        f"{len(cases)} cases · passed all automatic checks: **{passed}/{len(cases)}** (from `SCORE.md`).",
        "",
        'Fictional data. Read each output against its reference answer and the "Must NOT say" list; '
        "the automatic score can't judge wording, filler or tone.",
        "",
    ]
    out += quality_flags.markdown(quality_flags.flag_batch(batch)) + [
        "",
        "| Case | Mode | Result | Safety | Score notes |",
        "|---|---|---|---|---|",
    ]
    for c in cases:
        run = json.loads((batch / c / "run.json").read_text(encoding="utf-8"))
        ok, note = scores.get(c, (None, ""))
        safety = ((run.get("result") or {}).get("safety") or {}).get("result", "—")
        mark = "✅" if ok else ("❌" if ok is False else "?")
        out.append(
            f"| [{c}](#{c.lower()}) | {run['mode']} | {mark} {run['status']} | `{safety}` | {esc(note)} |"
        )

    for c in cases:
        run = json.loads((batch / c / "run.json").read_text(encoding="utf-8"))
        ans = answers.get(c)
        ok, note = scores.get(c, (None, ""))
        out += ["", "---", "", f"## {c}", ""]
        out.append(
            f"{'✅ passed' if ok else '❌ failed: ' + note if ok is False else 'not scored'} · "
            f"decision time {run['decision_at'][:16]} · {run['usage'].get('attempts')} attempt(s) · "
            f"{run.get('latency_s')} s"
        )
        trigger = ans.get("trigger_note_id") if ans else None
        others = [i for i in run["input_record_ids"] if i != trigger]
        out += ["", "### What the agent read", ""]
        if run["mode"] == "post_interaction" and trigger in recs:
            r = recs[trigger]
            out += [
                f"**CURRENT NOTE {trigger}** ({r['date']}, speaker: {r['who']}): the note to act on",
                "",
            ]
            out += [f"> {r['text']}", ""]
            if others:
                out += [f"Earlier records, used only as context ({len(others)}):", ""]
        elif run["mode"] == "pre_call":
            out += [
                f"Before-visit brief: no single current note. The agent read the whole history up to "
                f"the decision time ({len(others)} records):",
                "",
            ]
        for i in others:
            r = recs.get(i, {"kind": "?", "date": "?", "who": "?", "text": "(not found)"})
            out.append(f"- **{i}** · {r['kind']} · {r['date']} · {r['who']}: {r['text']}")
        out += ["", "### Agent output", ""]
        res = run.get("result")
        if not res:
            out += ["**Incomplete:** " + "; ".join(run["validation_errors"])]
        else:
            out += render_post(res) if run["mode"] == "post_interaction" else render_pre(res)
            out += [""] + render_safety(res["safety"])
        if ans:
            out += [""] + render_expected(ans)

    (batch / "REVIEW.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Wrote {batch.relative_to(ROOT)}/REVIEW.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
