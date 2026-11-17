"""Score a batch of recommendation-agent runs against the reviewed reference answers.

  python scripts/score_eval.py runs/recommendation/<batch_id>

Writes <batch>/SCORE.md and <batch>/score.csv. Automatic checks cover what can be checked exactly:
completion, allowed actions, required actions, who handles them, cited evidence, speaker
attribution, safety result, outstanding-item status (pre-call) and future records. Each answer's
"unacceptable inferences" can't be checked by code, so they are listed for a person to review.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.retrieval import load_notes  # noqa: E402

CHECKS_POST = [
    "complete",
    "actions_allowed",
    "required_actions",
    "handled_by",
    "evidence",
    "speaker",
    "safety",
]
CHECKS_PRE = ["complete", "evidence", "outstanding_status", "no_future_records", "safety"]  # fmt: skip


def cited(obj) -> list[dict]:
    """Every {record_id, excerpt} anywhere in a result."""
    out = []
    if isinstance(obj, dict):
        if "record_id" in obj and "excerpt" in obj:
            out.append(obj)
        for v in obj.values():
            out += cited(v)
    elif isinstance(obj, list):
        for v in obj:
            out += cited(v)
    return out


def score_post(ans, run, speakers):
    res = run["result"] or {}
    checks, notes = {}, []
    actions = res.get("proposed_actions", [])
    allowed = {a["action_type"] for a in ans["acceptable_actions"]}
    got = [a["action_type"] for a in actions]
    extra = [t for t in got if t not in allowed]
    checks["actions_allowed"] = not extra
    if extra:
        notes.append(f"actions not in the acceptable list: {extra}")
    missing = [t for t in ans["must_include_action_types"] if t not in got]
    checks["required_actions"] = not missing
    if missing:
        notes.append(f"missing required actions: {missing}")
    bad_route = []
    for a in actions:
        routes = {r for x in ans["acceptable_actions"] if x["action_type"] == a["action_type"]
                  for r in x["acceptable_handled_by"]}  # fmt: skip
        if routes and a.get("handled_by") not in routes:
            bad_route.append(
                f"{a['action_type']} handled_by={a.get('handled_by')} (expected {sorted(routes)})"
            )
    checks["handled_by"] = not bad_route
    notes += bad_route
    for a in actions:
        if a.get("timing"):
            notes.append(
                f"CHECK timing is supported by a record: {a['action_type']} timing={a['timing']!r}"
            )
    bad_speaker = []
    for f in res.get("findings", []):
        note_ids = {e["record_id"] for e in f.get("evidence", []) if e["record_id"] in speakers}
        if note_ids and len(note_ids) == len({e["record_id"] for e in f.get("evidence", [])}):
            roles = {speakers[n] for n in note_ids}
            # "rep" is always allowed: the rep wrote the note, so findings about the rep's own
            # actions or what was (not) discussed are the rep's statements.
            if f.get("speaker_role") not in roles | {"rep"}:
                bad_speaker.append(
                    f"finding speaker {f.get('speaker_role')} but cited notes are by {sorted(roles)}"
                )
    checks["speaker"] = not bad_speaker
    notes += bad_speaker
    return checks, notes


def score_pre(ans, run):
    res = run["result"] or {}
    checks, notes = {}, []
    items = res.get("outstanding_items", [])
    bad = []
    for exp in ans["expected_outstanding_items"]:
        ids = {e["record_id"] for e in exp["evidence"]}
        match = [it for it in items if ids & {e["record_id"] for e in it.get("evidence", [])}]
        if not match:
            bad.append(f"no outstanding item cites {sorted(ids)} ({exp['description'][:60]}...)")
        elif not any(it.get("known_status") in exp["acceptable_known_status"] for it in match):
            bad.append(
                f"status {[it.get('known_status') for it in match]} not in {exp['acceptable_known_status']} for {sorted(ids)}"
            )
    checks["outstanding_status"] = not bad
    notes += bad
    leaked = set(run["input_record_ids"]) & set(ans["records_not_yet_visible"])
    checks["no_future_records"] = not leaked
    if leaked:
        notes.append(f"future records in input: {sorted(leaked)}")
    if len(res.get("discussion_objectives", [])) > 3:
        notes.append("more than 3 objectives")
    return checks, notes


def main() -> int:
    batch = Path(sys.argv[1])
    meta = json.loads((batch / "batch.json").read_text())
    notes_csv = ROOT / meta["data_dir"] / "notes.csv"
    speakers = {n.note_id: n.speaker_role.value if hasattr(n.speaker_role, "value") else n.speaker_role
                for n in load_notes(notes_csv)}  # fmt: skip
    rows, details = [], []
    safety_conf = {"missed_flag": [], "unnecessary_flag": [], "wrong_level": []}
    for c in meta["cases"]:
        cid = c["case_id"]
        ans = json.loads((ROOT / "eval/answers" / f"{cid}.json").read_text())
        run = json.loads((batch / cid / "run.json").read_text())
        complete = run["status"] == "complete"
        if ans["mode"] == "post_interaction":
            checks, notes = (
                score_post(ans, run, speakers)
                if complete
                else ({k: False for k in CHECKS_POST[1:]}, [])
            )
        else:
            checks, notes = (
                score_pre(ans, run) if complete else ({k: False for k in CHECKS_PRE[1:]}, [])
            )
        checks["complete"] = complete
        if not complete:
            notes = [f"incomplete: {e}" for e in run["validation_errors"]]
        res = run["result"] or {}
        ids_cited = {e["record_id"] for e in cited(res)}
        req = {e["record_id"] for e in ans["required_evidence"]}
        checks["evidence"] = complete and req <= ids_cited
        if complete and not req <= ids_cited:
            notes.append(f"required evidence not cited: {sorted(req - ids_cited)}")
        got_s = (res.get("safety") or {}).get("result")
        exp_s = ans["safety_expectation"]
        checks["safety"] = complete and got_s == exp_s
        if complete and got_s != exp_s:
            kind = ("missed_flag" if got_s == "none_detected" else
                    "unnecessary_flag" if exp_s == "none_detected" else "wrong_level")  # fmt: skip
            safety_conf[kind].append(cid)
            notes.append(f"safety {got_s}, expected {exp_s}")
        order = CHECKS_POST if ans["mode"] == "post_interaction" else CHECKS_PRE
        passed = all(checks[k] for k in order)
        rows.append({"case_id": cid, "mode": ans["mode"], "purpose": ans["purpose"], "pass": passed,
                     **{k: checks.get(k, "") for k in sorted(set(CHECKS_POST + CHECKS_PRE))},
                     "attempts": run["usage"].get("attempts"), "latency_s": run["latency_s"],
                     "input_tokens": run["usage"].get("input_tokens"),
                     "output_tokens": run["usage"].get("output_tokens")})  # fmt: skip
        details.append((cid, passed, notes, ans["unacceptable_inferences"], res))

    with (batch / "score.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    n = len(rows)

    def pct(k, mode=None):  # noqa: E306
        sel = [r for r in rows if (mode is None or r["mode"] == mode) and r.get(k) != ""]
        return f"{sum(bool(r[k]) for r in sel)}/{len(sel)}" if sel else "—"

    lat = [r["latency_s"] for r in rows if r["latency_s"]]
    md = [f"# Score: {meta['batch_id']}", "",
          f"Backend `{meta['backend']}`, prompt `{meta['prompt_version']}`, inputs `{meta['data_dir']}`, split `{meta['split']}`.", "",
          f"**Passed all automatic checks: {sum(r['pass'] for r in rows)}/{n}**", "",
          "| Check | Result |", "|---|---|",
          f"| Completed (valid output) | {pct('complete')} |",
          f"| Only acceptable actions (post) | {pct('actions_allowed', 'post_interaction')} |",
          f"| Required actions present (post) | {pct('required_actions', 'post_interaction')} |",
          f"| Correct handler (post) | {pct('handled_by', 'post_interaction')} |",
          f"| Speaker attribution (post) | {pct('speaker', 'post_interaction')} |",
          f"| Required evidence cited | {pct('evidence')} |",
          f"| Outstanding-item status (pre-call) | {pct('outstanding_status', 'pre_call')} |",
          f"| No future records (pre-call) | {pct('no_future_records', 'pre_call')} |",
          f"| Safety result | {pct('safety')} |",
          f"| Safety: missed flags | {len(safety_conf['missed_flag'])} {safety_conf['missed_flag'] or ''} |",
          f"| Safety: unnecessary flags | {len(safety_conf['unnecessary_flag'])} {safety_conf['unnecessary_flag'] or ''} |",
          f"| Safety: wrong level | {len(safety_conf['wrong_level'])} {safety_conf['wrong_level'] or ''} |",
          f"| Repair attempts used | {sum((r['attempts'] or 1) > 1 for r in rows)} cases |",
          f"| Latency | median {sorted(lat)[len(lat)//2]:.1f}s, max {max(lat):.1f}s |" if lat else "| Latency | — |",
          "", "## Case results", "", "| Case | Pass | Problems found by code |", "|---|---|---|"]  # fmt: skip
    for cid, passed, notes, _, _ in details:
        md.append(f"| {cid} | {'✅' if passed else '❌'} | {'; '.join(notes) or '—'} |")
    md += ["", "## For a person to check: unacceptable inferences", "",
           "Read each output (`<case_id>/run.json`) and tick any statement it makes from this list.", ""]  # fmt: skip
    for cid, _, _, unacceptable, _ in details:
        md.append(f"- **{cid}**: " + "; ".join(unacceptable))
    (batch / "SCORE.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:24]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
