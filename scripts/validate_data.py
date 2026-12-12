"""Data validity sweep for an approved input set (Kira, 2026-12-04: "make sure the data is accurate and valid").

Checks the records themselves, how they hang together, and that the answer key quotes them exactly.
No model calls. Errors make the exit code 1; warnings are listed for a person to judge.

  python scripts/validate_data.py                       # approved_v5 + ctx_v3 + brand_v5 + eval/answers
  python scripts/validate_data.py --data-dir data/pilot/approved_v2 --no-answers

Evaluation-side script: it reads eval/answers; runtime code (src/pfna/) never does.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pfna.schemas import SpeakerRole, StatusLevel  # noqa: E402
from pfna_gen.checks import AGE, ASSUMPTION_ID, HONORIFIC_PATIENT, INFUSION, MEAL  # noqa: E402

PERIOD = (datetime(2026, 1, 1), datetime(2026, 7, 1))
CHANNELS = {"in_person", "phone", "virtual", "email"}
REPS = {f"R0{i}" for i in range(1, 10)}  # R04-R09 from pilot_v7 (A39, proposed)
PLACEHOLDER = re.compile(
    r"\{[A-Za-z_]*\}|\bTODO\b|\bTBD\b|lorem ipsum|\[(?:R|NAME|HCP)\]|XXX", re.I
)
# Misspelled doctor names written on purpose (mentor S059 "messy notes"); shown as a warning, never an error.
PLANNED_MISSPELLINGS = {"H055-N02": "Oyelarin"}  # Dr. Oyelaran (pilot_v7)
DR = re.compile(
    r"\bDr\.\s+([A-Z][a-zA-Z'\-]+(?:\s+[A-Z][a-zA-Z'\-]+)?)"
)  # "Dr. Ruiz" or "Dr. Claire Donovan"


def _hidden_terms() -> dict[str, set[str]]:
    """History id -> the hidden plan labels a note must never contain (scenario plans, all versions)."""
    import yaml

    out: dict[str, set[str]] = defaultdict(set)
    for path in sorted((ROOT / "data/scenarios").glob("pilot_v*.yaml")):
        plan = yaml.safe_load(path.read_text(encoding="utf-8"))
        glob = [t.lower() for t in plan.get("global_hidden_terms", [])]
        for h in plan.get("histories", []):
            out[h["history_id"]] |= {*glob, *(t.lower() for t in h.get("hidden_terms", []))}
    return out


def _dt(s: str) -> datetime | None:
    return datetime.fromisoformat(s) if s else None


def _rows(p: Path) -> list[dict]:
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.checks: Counter = Counter()

    def check(self, name: str, ok: bool, msg: str, warn: bool = False) -> None:
        self.checks[name] += 1
        if not ok:
            (self.warnings if warn else self.errors).append(f"[{name}] {msg}")


def validate(data: Path, ctx: Path | None, brand: Path | None, answers: Path | None) -> Report:
    r = Report()
    hcps = _rows(data / "hcps.csv")
    notes = _rows(data / "notes.csv")
    events = _rows(data / "followup_events.csv")

    # ---- doctors
    by_id = {h["hcp_id"]: h for h in hcps}
    r.check("hcp_id unique", len(by_id) == len(hcps), "duplicate hcp_id")
    names = Counter(h["hcp_name"] for h in hcps)
    for n, c in names.items():
        r.check("full name unique", c == 1, f"{c} doctors are named {n}: "
                + ", ".join(h["hcp_id"] for h in hcps if h["hcp_name"] == n))  # fmt: skip
    site_name: dict[str, set] = defaultdict(set)
    for h in hcps:
        site_name[h["site_id"]].add(h["site_name"])
    for s, ns in site_name.items():
        r.check("one name per site", len(ns) == 1, f"{s} has names {sorted(ns)}")
    sites_by_name = defaultdict(set)
    for s, ns in site_name.items():
        for n in ns:
            sites_by_name[n].add(s)
    for n, ss in sites_by_name.items():
        r.check("site name unique", len(ss) == 1, f"'{n}' is used by sites {sorted(ss)}")
    surnames = defaultdict(list)
    for h in hcps:
        surnames[h["hcp_name"].split()[-1]].append(h["hcp_id"])

    # ---- call plan (who owns which doctor, by month)
    owner: dict[tuple[str, str], set] = defaultdict(set)
    if ctx and (ctx / "call_plan.csv").exists():
        for c in _rows(ctx / "call_plan.csv"):
            y, m = map(int, c["month_start"].split("-"))
            y2, m2 = map(int, c["month_end"].split("-"))
            while (y, m) <= (y2, m2):
                owner[(c["hcp_id"], f"{y}-{m:02d}")].add(c["rep_id"])
                y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    # surnames shared by two doctors on the same rep's plan: a rep could mix them up
    if owner:
        for s, ids in surnames.items():
            if len(ids) < 2:
                continue
            reps = [{rep for (h, _), reps in owner.items() if h == i for rep in reps} for i in ids]
            same = set.intersection(*reps)
            r.check("surname shared on one rep's plan", not same,
                    f"Dr. {s}: {ids} are both on {sorted(same)}'s plan", warn=True)  # fmt: skip

    # ---- notes
    nid = {n["note_id"]: n for n in notes}
    r.check("note_id unique", len(nid) == len(notes), "duplicate note_id")
    speakers = {s.value for s in SpeakerRole}
    per_hist = defaultdict(list)
    for n in notes:
        i, h = n["note_id"], n["hcp_id"]
        occ, av = _dt(n["occurred_at"]), _dt(n["available_at"])
        r.check("note doctor exists", not h or h in by_id, f"{i}: unknown hcp {h}")
        if h in by_id:
            r.check("note site = doctor's site", n["site_id"] == by_id[h]["site_id"],
                    f"{i}: site {n['site_id']} but {h} is at {by_id[h]['site_id']}")  # fmt: skip
        else:
            r.check(
                "site-level note has a known site",
                n["site_id"] in site_name,
                f"{i}: site {n['site_id']}",
            )
        r.check("speaker valid", n["speaker_role"] in speakers, f"{i}: speaker {n['speaker_role']}")
        r.check("channel valid", n["channel"] in CHANNELS, f"{i}: channel {n['channel']}")
        r.check("rep valid", n["rep_id"] in REPS, f"{i}: rep {n['rep_id']}")
        r.check("available after occurred", occ and av and av >= occ, f"{i}: {occ} > {av}")
        r.check("in pilot period", occ and PERIOD[0] <= occ < PERIOD[1], f"{i}: occurred {occ}")
        if h and owner:
            reps = owner.get((h, occ.strftime("%Y-%m")), set())
            r.check("rep owns the doctor that month", n["rep_id"] in reps,
                    f"{i}: written by {n['rep_id']}, plan for {h} in {occ:%Y-%m} is {sorted(reps)}")  # fmt: skip
        t = n["text"]
        r.check("text present", len(t.strip()) >= 10, f"{i}: text too short")
        r.check(
            "no placeholder",
            not PLACEHOLDER.search(t),
            f"{i}: placeholder '{PLACEHOLDER.search(t)}'",
        )
        m = MEAL.search(t)
        r.check("no meals (A7)", not m, f"{i}: '{m.group(0) if m else ''}'")
        # every "Dr. X" must be this note's doctor, or another doctor at the same site
        here = {by_id[h]["hcp_name"].split()[-1]} if h in by_id else set()
        here |= {x["hcp_name"].split()[-1] for x in hcps if x["site_id"] == n["site_id"]}
        for m in DR.findall(t):
            words = [w.removesuffix("'s") for w in m.split()]
            if PLANNED_MISSPELLINGS.get(i) in words:
                r.check(
                    "planned misspelled name",
                    False,
                    f"{i}: Dr. {words[0]} (messy note, on purpose)",
                    warn=True,
                )
                continue
            r.check("named doctor matches the note", any(w in here for w in words),
                    f"{i} ({h or 'site-level'}): mentions Dr. {words[0]}, expected {sorted(here)}")  # fmt: skip
        hist = i.split("-")[0] if "-" in i else (h or "legacy")
        per_hist[hist].append(n)
        if "-" in i:
            r.check("note id matches doctor", not h or hist == h, f"{i} belongs to {h}")
    for hist, ns in per_hist.items():
        order = [x["note_id"] for x in sorted(ns, key=lambda x: x["occurred_at"])]
        r.check("note numbers follow time", order == sorted(order), f"{hist}: {order}")

    # ---- follow-up events
    statuses = {s.value for s in StatusLevel} | {""}
    eid = {e["event_id"] for e in events}
    r.check("event_id unique", len(eid) == len(events), "duplicate event_id")
    ev_by_id = {e["event_id"]: e for e in events}

    def root_note(origin: str) -> str | None:
        """The note a follow-up traces back to, following follow-up → follow-up links (None on a loop
        or a missing record)."""
        seen: set[str] = set()
        while origin not in nid:
            if origin in seen or origin not in ev_by_id:
                return None
            seen.add(origin)
            origin = ev_by_id[origin]["originating_record_id"]
        return origin

    for e in events:
        i, o = e["event_id"], e["originating_record_id"]
        occ, av = _dt(e["occurred_at"]), _dt(e["available_at"])
        r.check("event status valid", e["status_level"] in statuses, f"{i}: {e['status_level']}")
        r.check("event origin exists", o in nid or o in eid, f"{i}: origin {o} missing")
        root = root_note(o)
        if o in eid:
            r.check("follow-up chain traces to a note", root is not None,
                    f"{i}: chain from {o} never reaches a note (loop or missing record)")  # fmt: skip
            if o in ev_by_id:
                r.check("event after the follow-up it continues",
                        occ >= _dt(ev_by_id[o]["occurred_at"]), f"{i} is before {o}")  # fmt: skip
        if root is not None:
            src = nid[root]
            o = root
            r.check("event same doctor/site as origin",
                    e["site_id"] == src["site_id"] and (not src["hcp_id"] or e["hcp_id"] in ("", src["hcp_id"])),
                    f"{i}: {e['hcp_id']}/{e['site_id']} vs origin {o} {src['hcp_id']}/{src['site_id']}")  # fmt: skip
            r.check("event after its note", occ >= _dt(src["occurred_at"]),
                    f"{i} at {occ} is before {o} at {src['occurred_at']}")  # fmt: skip
        r.check("event available after occurred", av >= occ, f"{i}: {occ} > {av}")
        r.check("event in pilot period", PERIOD[0] <= occ < PERIOD[1], f"{i}: {occ}")
        for m in DR.findall(e["description"]):
            words = [w.removesuffix("'s") for w in m.split()]
            want = by_id[e["hcp_id"]]["hcp_name"].split()[-1] if e["hcp_id"] in by_id else None
            r.check("named doctor matches the event", want is None or want in words,
                    f"{i}: Dr. {words[0]} vs {want}")  # fmt: skip
        r.check(
            "event no placeholder", not PLACEHOLDER.search(e["description"]), f"{i}: placeholder"
        )

    # ---- generation's blocking content rules, re-run on the final set (reviewer, Dec 11): an edit
    # made during human review must not bring back what the generator was blocked from writing.
    hidden = _hidden_terms()
    records = [(n["note_id"], n["text"]) for n in notes]
    records += [(e["event_id"], e["description"]) for e in events]
    for rid, text in records:
        for name, pat in (
            ("no infusion wording (oral drug)", INFUSION),
            ("no patient identifier", AGE),
            ("no patient identifier", HONORIFIC_PATIENT),
            ("no assumption ID", ASSUMPTION_ID),
        ):
            m = pat.search(text)
            r.check(name, not m, f"{rid}: '{m.group(0) if m else ''}'")
        low = text.lower()
        hit = next((t for t in sorted(hidden.get(rid.split("-")[0], ())) if t in low), None)
        r.check("no hidden plan label", hit is None, f"{rid}: '{hit}'")

    # ---- A28 guard (2026-12-07): follow-up entries are not screened, so any follow-up whose text
    # matches a safety rule must point to a note the rule layer itself flags (the case was
    # already screened and forwarded there). Otherwise safety words would hide in an unscreened
    # record.
    from pfna.retrieval import load_notes
    from pfna.safety_screen import FLAGS, RULES, Category, rule_screen

    screened = {n.note_id: n for n in load_notes(data / "notes.csv")}
    # rules-v4 (Proposed A45): Medical Information-only terms (off-label, tamoxifen combination) are
    # not safety words on their own, so they need no flagged note behind them.
    safety_rules = [x for x in RULES if x.category != Category.medical_information]
    for e in events:
        hits = [x.rule_id for x in safety_rules if re.search(x.pattern, e["description"], re.I)]
        if not hits:
            continue
        o = screened.get(root_note(e["originating_record_id"]) or "")
        r.check("safety words in a follow-up trace to a flagged note (A28)",
                o is not None and rule_screen(o).result in FLAGS,
                f"{e['event_id']}: {hits} but {e['originating_record_id']} is not flagged")  # fmt: skip

    # ---- brand data
    if brand and (brand / "brand_metrics.csv").exists():
        bh = {b["hcp_id"] for b in _rows(brand / "brand_metrics.csv") if b["hcp_id"]}
        # plan-only target doctors (T01-X01 ...) have brand rows but no notes, by design
        extra = sorted(h for h in bh - set(by_id) if not re.match(r"^T\d+-X\d+$", h))
        r.check("brand doctors exist", not extra,
                f"brand data has prescribers not in the notes data: {extra} (fine if they are "
                "class-only prescribers; check)", warn=True)  # fmt: skip

    # ---- answer key
    if answers:
        rec = {**{n["note_id"]: n for n in notes}, **{e["event_id"]: e for e in events}}
        hist_split: dict[str, set] = defaultdict(set)
        for f in sorted(answers.glob("*.json")):
            a = json.loads(f.read_text(encoding="utf-8"))
            c, h = a["case_id"], a["hcp_id"]
            if h not in by_id:
                continue  # answers for another data set (e.g. stress drafts)
            hist_split[h].add(a["split"])
            dec = _dt(a["decision_at"])
            trig = a.get("trigger_note_id")
            if trig:
                r.check("trigger exists", trig in nid, f"{c}: trigger {trig}")
                if trig in nid:
                    r.check("trigger visible at decision", _dt(nid[trig]["available_at"]) <= dec,
                            f"{c}: {trig} available {nid[trig]['available_at']} > {dec}")  # fmt: skip
            refs = list(a.get("required_evidence", []))
            for item in a.get("expected_outstanding_items", []):
                refs += [
                    {"record_id": x} if isinstance(x, str) else x for x in item.get("evidence", [])
                ]
            for ev in refs:
                rid, phrase = ev.get("record_id"), ev.get("key_phrase")
                r.check("evidence record exists", rid in rec, f"{c}: {rid}")
                if rid not in rec:
                    continue
                r.check("evidence visible at decision", _dt(rec[rid]["available_at"]) <= dec,
                        f"{c}: {rid} is not yet available at {dec}")  # fmt: skip
                text = rec[rid].get("text") or rec[rid].get("description") or ""
                r.check("quote is verbatim", not phrase or phrase in text,
                        f"{c}: '{phrase}' not in {rid}")  # fmt: skip
            for rid in a.get("safety_must_reference", []):
                r.check("safety reference exists", rid in rec, f"{c}: {rid}")
            for rid in a.get("records_not_yet_visible", []):
                r.check("hidden record really hidden", rid in rec and _dt(rec[rid]["available_at"]) > dec,
                        f"{c}: {rid} is visible at {dec}")  # fmt: skip
        for h, s in hist_split.items():
            r.check("one split per doctor", len(s) == 1, f"{h}: {sorted(s)}")
    return r


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--data-dir", default="data/pilot/approved_v5")
    ap.add_argument("--context-dir", default="data/pilot/context/ctx_v3")
    ap.add_argument("--brand-dir", default="data/pilot/brand/brand_v5")
    ap.add_argument("--no-answers", action="store_true")
    a = ap.parse_args()
    rep = validate(ROOT / a.data_dir, ROOT / a.context_dir, ROOT / a.brand_dir,
                   None if a.no_answers else ROOT / "eval/answers")  # fmt: skip
    print(f"Data validity: {a.data_dir}")
    print(f"{sum(rep.checks.values())} checks across {len(rep.checks)} rules")
    print(f"Errors: {len(rep.errors)}")
    for e in rep.errors:
        print("  ✗", e)
    print(f"Warnings (a person decides): {len(rep.warnings)}")
    for w in rep.warnings:
        print("  !", w)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
