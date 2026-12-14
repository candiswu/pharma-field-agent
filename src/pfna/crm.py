"""Mini-CRM for the demo (Proposed SPEC v1.15): one SQLite file both apps read and write.

It stands in for a company CRM (Veeva CRM, Salesforce Health Cloud, IQVIA OCE) plus its analytics
warehouse, in two layers:

- **CRM layer** (as it happens): every call note a rep writes, the AI's private result for the rep,
  the rep's thumbs up/down, the rep's own follow-up records (Done / Handed off / Not needed).
- **Validated layer** (what the Command Center reads): notes the rep confirmed (Dec 11: no review
  page; a rep-reported problem or unusable tags hold a note out), plus the historical pilot notes.

Rules it keeps:
- The golden data set (``data/pilot/approved_*``) is only ever **read**. ``reset()`` copies it into a
  fresh database, so the demo can be replayed from the same start every time.
- Safety never waits for review: a live safety flag is visible to drug safety at once.
- Reviewers never see the rep's name (project privacy choice, Candis 2026-12-04), only territory.
- Nothing here calls a model. ``pfna.live`` runs the AI steps and stores their results here.

The CSV exports (``rep_view/`` and ``validated/``) have the same columns as the approved data, so the
existing loaders work unchanged.

The database is gitignored, so a ``git pull`` never updates it. ``ensure()`` (called by both apps)
compares a fingerprint of the golden data with the one stored at the last reset and rebuilds
silently when they differ: after a pull that changes the data, every copy runs the current data.
"""

from __future__ import annotations

import csv
import fcntl  # file lock for the rebuild; the apps already need it (pfna.budget), Mac/Linux only
import functools
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import time
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = (
    ROOT / "data/pilot/approved_v5"
)  # app data: approved_v4 + pilot_v7 (9 reps). The frozen eval stays on approved_v4.
CRM_DIR = Path(os.environ.get("PFNA_CRM_DIR", ROOT / "demo_crm"))
# Drug safety's intake decisions on the pilot's flags, made by a stated rule (synthetic, A41,
# scripts/build_safety_intake_seed.py). Loaded on reset so the demo starts from a worked queue.
TRIAGE_SEED = ROOT / "data/pilot/demo/safety_intake_seed.csv"
# Drug safety's three intake actions on a queue item (Candis, Dec 11).
TRIAGE_DECISIONS = {
    "taken_in": "Taken in",
    "not_a_report": "Not a report",
    "asked_rep": "Asked the rep for details",
}

NOTE_COLS = [
    "note_id", "hcp_id", "site_id", "rep_id", "speaker_role",
    "occurred_at", "available_at", "channel", "text",
]  # fmt: skip
EVENT_COLS = [
    "event_id", "hcp_id", "site_id", "originating_record_id", "description",
    "status_level", "occurred_at", "available_at", "information_source",
]  # fmt: skip

# Review states. "historical" = loaded from the approved pilot data (reviewed before the pilot).
VALIDATED_STATES = ("historical", "approved", "corrected")
MARK_STATES = ("Done", "Handed off", "Not needed", "Waiting")

# The rep's safety reports, sent from the Rep Assistant (A44, Candis Dec 11). Read only by drug
# safety: the follow-up log gets one line with the report number and no report content.
SCHEMA_REPORTS = """
CREATE TABLE IF NOT EXISTS safety_reports (  -- one row per note the report cites
  report_id TEXT NOT NULL, note_id TEXT NOT NULL, hcp_id TEXT, rep_id TEXT, sent_at TEXT NOT NULL,
  patient TEXT, reporter TEXT, product TEXT, event TEXT, other TEXT,
  PRIMARY KEY (report_id, note_id)
);
"""
REPORT_FIELDS = ("patient", "reporter", "product", "event", "other")

SCHEMA = (
    """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE hcps (hcp_id TEXT PRIMARY KEY, hcp_name TEXT, specialty TEXT, site_id TEXT, site_name TEXT);
CREATE TABLE notes (
  note_id TEXT PRIMARY KEY, hcp_id TEXT, site_id TEXT, rep_id TEXT, speaker_role TEXT,
  occurred_at TEXT, available_at TEXT, channel TEXT, text TEXT,
  origin TEXT NOT NULL,            -- historical | live
  review_status TEXT NOT NULL,     -- historical | awaiting_rep | pending | approved | corrected | rejected
  created_at TEXT,
  rep_confirmed_at TEXT,           -- the rep validated the call record (mentor, Dec 4)
  review_reasons TEXT              -- JSON list: why a person must check it ([] = auto-accepted)
);
CREATE TABLE events (
  event_id TEXT PRIMARY KEY, hcp_id TEXT, site_id TEXT, originating_record_id TEXT,
  description TEXT, status_level TEXT, occurred_at TEXT, available_at TEXT,
  information_source TEXT, origin TEXT NOT NULL
);
CREATE TABLE ai_results (
  note_id TEXT PRIMARY KEY,
  status TEXT,                     -- complete | incomplete (a failure is never "no action")
  recommendation_json TEXT,        -- the rep's private next steps + safety result (RunRecord)
  screen_json TEXT,                -- independent second safety check
  tags_json TEXT,                  -- proposed speaker/theme/topic/access issue (for the reviewer)
  tags_status TEXT,                -- complete | incomplete
  safety_result TEXT,              -- highest level from both checks
  errors TEXT, backend TEXT, models TEXT, cost_usd REAL, latency_s REAL, created_at TEXT
);
CREATE TABLE suggestion_ratings (
  id INTEGER PRIMARY KEY AUTOINCREMENT, note_id TEXT, rep_id TEXT, item_key TEXT,
  item_text TEXT, action_type TEXT, rating INTEGER, reason TEXT, created_at TEXT,
  UNIQUE (note_id, rep_id, item_key)
);
CREATE TABLE reviews (
  id INTEGER PRIMARY KEY AUTOINCREMENT, note_id TEXT, reviewer TEXT, decision TEXT,
  before_json TEXT, after_json TEXT, changed_fields TEXT, created_at TEXT
);
CREATE TABLE marks (
  rep_id TEXT, item_key TEXT, state TEXT, event_id TEXT, created_at TEXT,
  PRIMARY KEY (rep_id, item_key)
);
"""
    + """
CREATE TABLE safety_triage (       -- drug safety's intake log, append only (latest decision wins)
  id INTEGER PRIMARY KEY AUTOINCREMENT, item_key TEXT NOT NULL, decision TEXT NOT NULL,
  decided_at TEXT NOT NULL, decided_by TEXT NOT NULL, reason TEXT, origin TEXT NOT NULL
);
"""
    + SCHEMA_REPORTS
)


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def db_path(crm_dir: Path | None = None) -> Path:
    return Path(crm_dir or CRM_DIR) / "crm.sqlite"


def rep_dir(crm_dir: Path | None = None) -> Path:
    """CSV export of the CRM layer: what the Rep Assistant reads (each rep sees only their plan)."""
    return Path(crm_dir or CRM_DIR) / "rep_view"


def validated_dir(crm_dir: Path | None = None) -> Path:
    """CSV export of the validated layer: what the Command Center reads."""
    return Path(crm_dir or CRM_DIR) / "validated"


@contextmanager
def connect(crm_dir: Path | None = None):
    con = sqlite3.connect(db_path(crm_dir), timeout=10)
    con.row_factory = sqlite3.Row
    _migrate(con)
    try:
        yield con
        con.commit()
    finally:
        con.close()


def _migrate(con) -> None:
    """Add the Dec 4 columns and the Dec 11 intake log to a demo database made before them
    (gitignored, so no reset)."""
    cols = {r[1] for r in con.execute("PRAGMA table_info(notes)")}
    if cols and "rep_confirmed_at" not in cols:
        con.execute("ALTER TABLE notes ADD COLUMN rep_confirmed_at TEXT")
        con.execute("ALTER TABLE notes ADD COLUMN review_reasons TEXT")
        con.commit()
    tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if "notes" not in tables:
        return  # a fresh file: reset() builds everything
    if "safety_triage" not in tables:
        con.executescript(SCHEMA[SCHEMA.index("CREATE TABLE safety_triage") :])
    if "safety_reports" not in tables:
        con.executescript(SCHEMA_REPORTS)
    if not con.execute("SELECT 1 FROM meta WHERE key = 'triage_seed'").fetchone():
        # Once per database, also one made before the seed file existed (never twice).
        if con.execute("SELECT 1 FROM safety_triage WHERE origin = 'seed' LIMIT 1").fetchone():
            con.execute("INSERT OR REPLACE INTO meta VALUES ('triage_seed', ?)", (_now(),))
        else:
            _load_triage_seed(con)
    con.commit()


def _load_triage_seed(con) -> None:
    """Load drug safety's synthetic earlier intake decisions (A41) once; remembered in meta."""
    con.execute("INSERT OR REPLACE INTO meta VALUES ('triage_seed', ?)", (_now(),))
    if TRIAGE_SEED.exists():
        con.executemany(
            "INSERT INTO safety_triage (item_key, decision, decided_at, decided_by, reason, origin)"
            " VALUES (?,?,?,?,?,'seed')",
            [(r["item_key"], r["decision"], r["decided_at"], r["decided_by"], r["reason"])
             for r in _read_csv(TRIAGE_SEED)],
        )  # fmt: skip


def _read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def exists(crm_dir: Path | None = None) -> bool:
    return db_path(crm_dir).exists()


def _source_files(source_dir: Path) -> list[Path]:
    """Everything reset() copies in: the three golden CSVs and drug safety's intake seed."""
    golden = ("hcps.csv", "notes.csv", "followup_events.csv")
    return [source_dir / n for n in golden] + [TRIAGE_SEED]


@functools.lru_cache(maxsize=8)
def _hash_files(stamp: tuple) -> str:
    """Content hash; ``stamp`` (path, size, modified time per file) is only the cache key."""
    h = hashlib.sha256()
    for path, size, _ in stamp:
        p = Path(path)
        h.update(p.name.encode() + b"\0")
        h.update(p.read_bytes() if size is not None else b"<missing>")
        h.update(b"\0")
    return h.hexdigest()


def source_fingerprint(source_dir: Path | None = None) -> str:
    """Fingerprint of the golden data a reset would load. Content only, never file dates, so a fresh
    checkout of the same data matches. Files are re-read only when a size or modified time changes:
    the Rep Assistant calls ensure() on every click."""
    stamp = []
    for p in _source_files(Path(source_dir or SOURCE_DIR)):
        try:
            st = p.stat()
            stamp.append((str(p), st.st_size, st.st_mtime_ns))
        except FileNotFoundError:
            stamp.append((str(p), None, None))
    return _hash_files(tuple(stamp))


def reset(source_dir: Path = SOURCE_DIR, crm_dir: Path | None = None) -> None:
    """Rebuild the demo database from the golden data (read only). Erases every live note."""
    d = Path(crm_dir or CRM_DIR)
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    source_dir = Path(source_dir)
    with connect(d) as con:
        con.executescript(SCHEMA)
        for r in _read_csv(source_dir / "hcps.csv"):
            con.execute(
                "INSERT INTO hcps VALUES (?,?,?,?,?)",
                (r["hcp_id"], r["hcp_name"], r["specialty"], r["site_id"], r["site_name"]),
            )
        for r in _read_csv(source_dir / "notes.csv"):
            con.execute(
                "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,'historical','historical',NULL,NULL,NULL)",
                tuple(r[c] for c in NOTE_COLS),
            )
        for r in _read_csv(source_dir / "followup_events.csv"):
            con.execute(
                "INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,'historical')",
                tuple(r[c] for c in EVENT_COLS),
            )
        try:
            src = str(source_dir.resolve().relative_to(ROOT))
        except ValueError:
            src = str(source_dir)
        con.executemany(
            "INSERT INTO meta VALUES (?,?)",
            [
                ("source_dir", src),
                ("source_fingerprint", source_fingerprint(source_dir)),
                ("reset_at", _now()),
                ("version", str(time.time_ns())),
            ],
        )
        _load_triage_seed(con)
    export(d)


def _max_live_number(con, table: str, col: str, prefix: str) -> int:
    """Highest number used so far in live IDs (LIVE-0007, LIVE-E0012-...). New IDs take max + 1, not
    count + 1: undoing a mark deletes its event, and a count would then reuse an ID still in the table."""
    best = 0
    for (value,) in con.execute(f"SELECT {col} FROM {table} WHERE origin = 'live'"):
        digits = value[len(prefix) :].split("-")[0] if value.startswith(prefix) else ""
        if digits.isdigit():
            best = max(best, int(digits))
    return best


def _built_from(source_dir: Path, crm_dir: Path | None) -> bool:
    return meta(crm_dir).get("source_fingerprint") == source_fingerprint(source_dir)


@contextmanager
def _rebuild_lock(crm_dir: Path | None):
    """One rebuild at a time when both apps start together. The lock file sits beside the CRM
    folder, because reset() deletes the folder."""
    d = Path(crm_dir or CRM_DIR)
    d.parent.mkdir(parents=True, exist_ok=True)
    with (d.parent / f".{d.name}.lock").open("w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)


def ensure(crm_dir: Path | None = None, source_dir: Path | None = None) -> None:
    """Make sure the demo CRM exists and holds the golden data on this branch.

    Builds it when missing. Rebuilds it when the golden data changed since the last reset (a pull
    brought new data) or when it predates this check (no fingerprint stored). A rebuild is a reset:
    live notes, marks, forwards and drug safety's clicks are erased, the same as the documented
    reset before a rehearsal. Nothing is shown in the apps; one line goes to the server's terminal.
    """
    src = Path(source_dir or SOURCE_DIR)
    if exists(crm_dir) and _built_from(src, crm_dir):
        return
    with _rebuild_lock(crm_dir):
        if not exists(crm_dir):
            reset(source_dir=src, crm_dir=crm_dir)
            return
        if _built_from(src, crm_dir):
            return  # the other app rebuilt it while this one waited for the lock
        old = meta(crm_dir)
        reset(source_dir=src, crm_dir=crm_dir)
        print(
            f"[pfna.crm] Demo CRM rebuilt from {meta(crm_dir)['source_dir']}: the copy from "
            f"{old.get('reset_at', 'an earlier start')} ({old.get('source_dir', 'unknown data')}) "
            "did not match the data on this branch. Live demo notes, marks and forwards were cleared.",
            file=sys.stderr,
        )


def meta(crm_dir: Path | None = None) -> dict[str, str]:
    with connect(crm_dir) as con:
        return {r["key"]: r["value"] for r in con.execute("SELECT key, value FROM meta")}


def onboarded(rep_id: str, crm_dir: Path | None = None) -> bool:
    """True once the rep finished the first-sign-in tour (cleared by reset, like any demo data)."""
    return meta(crm_dir).get(f"onboarded_{rep_id}") is not None


def mark_onboarded(rep_id: str, crm_dir: Path | None = None) -> None:
    with connect(crm_dir) as con:
        con.execute("INSERT OR REPLACE INTO meta VALUES (?,?)", (f"onboarded_{rep_id}", _now()))


def version(crm_dir: Path | None = None) -> int:
    """Bumped on every write: apps use it as a cache key so they re-read after a change."""
    if not exists(crm_dir):
        return -1
    return int(meta(crm_dir).get("version", "0"))


def _bump(con) -> None:
    con.execute("UPDATE meta SET value = CAST(value AS INTEGER) + 1 WHERE key = 'version'")


def _write_csv(path: Path, cols: list[str], rows) -> None:
    tmp = path.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([r[c] if r[c] is not None else "" for c in cols])
    tmp.replace(path)  # atomic: a reader never sees a half-written file


def export(crm_dir: Path | None = None) -> None:
    """Write both CSV views. Rep view: every note (the rep's own records, unreviewed).
    Validated view: historical + approved/corrected notes only; all follow-up records (the rep's
    own report of what they did is a fact, not an AI interpretation, so it is not reviewed)."""
    for target in (rep_dir(crm_dir), validated_dir(crm_dir)):
        target.mkdir(parents=True, exist_ok=True)
    with connect(crm_dir) as con:
        hcps = con.execute("SELECT * FROM hcps ORDER BY hcp_id").fetchall()
        notes = con.execute("SELECT * FROM notes ORDER BY available_at, note_id").fetchall()
        events = con.execute("SELECT * FROM events ORDER BY available_at, event_id").fetchall()
    cols = ["hcp_id", "hcp_name", "specialty", "site_id", "site_name"]
    for target in (rep_dir(crm_dir), validated_dir(crm_dir)):
        _write_csv(target / "hcps.csv", cols, hcps)
        _write_csv(target / "followup_events.csv", EVENT_COLS, events)
    _write_csv(rep_dir(crm_dir) / "notes.csv", NOTE_COLS, notes)
    _write_csv(
        validated_dir(crm_dir) / "notes.csv",
        NOTE_COLS,
        [n for n in notes if n["review_status"] in VALIDATED_STATES],
    )


# ---------------------------------------------------------------- rep: notes


def site_of(hcp_id: str, crm_dir: Path | None = None) -> str:
    with connect(crm_dir) as con:
        r = con.execute("SELECT site_id FROM hcps WHERE hcp_id = ?", (hcp_id,)).fetchone()
    if r is None:
        raise KeyError(f"unknown HCP {hcp_id}")
    return r["site_id"]


def add_note(
    *,
    rep_id: str,
    hcp_id: str,
    speaker_role: str,
    channel: str,
    text: str,
    occurred_at: datetime,
    crm_dir: Path | None = None,
) -> str:
    """Save a call note exactly as the rep wrote it. Returns the new note ID (LIVE-0001, ...).

    The record waits for the rep to confirm it (`confirm_note`) before it goes to review or
    reports. Safety does not wait: a flag on the note is visible to drug safety at once."""
    text = text.strip()
    if len(text) < 10:
        raise ValueError("note is too short to save")
    site_id = site_of(hcp_id, crm_dir)
    with connect(crm_dir) as con:
        n = _max_live_number(con, "notes", "note_id", "LIVE-")
        note_id = f"LIVE-{n + 1:04d}"
        at = occurred_at.isoformat(timespec="seconds")
        con.execute(
            "INSERT INTO notes VALUES (?,?,?,?,?,?,?,?,?,'live','awaiting_rep',?,NULL,NULL)",
            (note_id, hcp_id, site_id, rep_id, speaker_role, at, at, channel, text, _now()),
        )
        _bump(con)
    export(crm_dir)
    return note_id


def get_note(note_id: str, crm_dir: Path | None = None) -> dict | None:
    with connect(crm_dir) as con:
        r = con.execute("SELECT * FROM notes WHERE note_id = ?", (note_id,)).fetchone()
    return dict(r) if r else None


def live_notes(rep_id: str | None = None, crm_dir: Path | None = None) -> list[dict]:
    q = "SELECT * FROM notes WHERE origin = 'live'"
    args: tuple = ()
    if rep_id:
        q += " AND rep_id = ?"
        args = (rep_id,)
    with connect(crm_dir) as con:
        return [dict(r) for r in con.execute(q + " ORDER BY created_at DESC", args)]


def save_ai_result(note_id: str, result: dict, crm_dir: Path | None = None) -> None:
    cols = [
        "status", "recommendation_json", "screen_json", "tags_json", "tags_status",
        "safety_result", "errors", "backend", "models", "cost_usd", "latency_s",
    ]  # fmt: skip
    with connect(crm_dir) as con:
        con.execute(
            f"INSERT OR REPLACE INTO ai_results (note_id, {', '.join(cols)}, created_at) "
            f"VALUES (?, {', '.join('?' for _ in cols)}, ?)",
            (note_id, *[result.get(c) for c in cols], _now()),
        )
        _bump(con)


def ai_result(note_id: str, crm_dir: Path | None = None) -> dict | None:
    with connect(crm_dir) as con:
        r = con.execute("SELECT * FROM ai_results WHERE note_id = ?", (note_id,)).fetchone()
    if r is None:
        return None
    out = dict(r)
    for k in ("recommendation_json", "screen_json", "tags_json"):
        out[k] = json.loads(out[k]) if out[k] else None
    return out


# ---------------------------------------------------------------- rep: ratings and marks


def rate(
    *,
    note_id: str,
    rep_id: str,
    item_key: str,
    item_text: str,
    action_type: str,
    rating: int | None,
    reason: str = "",
    crm_dir: Path | None = None,
) -> None:
    """The rep's private thumbs up (1) / down (0) on one suggestion. It never hides anything:
    the suggestion stays visible, and safety results have no rating at all."""
    with connect(crm_dir) as con:
        if rating is None:
            con.execute(
                "DELETE FROM suggestion_ratings WHERE note_id=? AND rep_id=? AND item_key=?",
                (note_id, rep_id, item_key),
            )
        else:
            con.execute(
                "INSERT INTO suggestion_ratings (note_id, rep_id, item_key, item_text, action_type,"
                " rating, reason, created_at) VALUES (?,?,?,?,?,?,?,?)"
                " ON CONFLICT (note_id, rep_id, item_key) DO UPDATE SET rating=excluded.rating,"
                " reason=excluded.reason, created_at=excluded.created_at",
                (note_id, rep_id, item_key, item_text, action_type, rating, reason, _now()),
            )
        _bump(con)


def ratings_for(note_id: str, rep_id: str, crm_dir: Path | None = None) -> dict[str, dict]:
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT * FROM suggestion_ratings WHERE note_id=? AND rep_id=?", (note_id, rep_id)
        ).fetchall()
    return {r["item_key"]: dict(r) for r in rows}


MARK_STATUS = {"Done": "request_addressed", "Handed off": "request_submitted"}


def marks(rep_id: str, crm_dir: Path | None = None) -> dict[str, str]:
    with connect(crm_dir) as con:
        rows = con.execute("SELECT item_key, state FROM marks WHERE rep_id = ?", (rep_id,))
        return {r["item_key"]: r["state"] for r in rows}


def mark_event_ids(rep_id: str, crm_dir: Path | None = None) -> set[str]:
    """The follow-up records the rep's own Done / Handed off marks wrote (see ``set_mark``)."""
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT event_id FROM marks WHERE rep_id = ? AND event_id IS NOT NULL", (rep_id,)
        )
        return {r["event_id"] for r in rows}


def set_mark(
    *,
    rep_id: str,
    item_key: str,
    state: str | None,
    reason: str,
    origin_record_id: str | None,
    hcp_id: str,
    at: datetime,
    crm_dir: Path | None = None,
) -> None:
    """Save the rep's mark as a follow-up record, like logging a follow-up in a real CRM.

    Done → status ``request_addressed`` (as recorded by the rep); Handed off → ``request_submitted``;
    Not needed (and the older Waiting) → a mark only, no status change: the rep closed it, the outcome
    stays unknown. Clearing the mark removes the record it created.
    """
    site_id = site_of(hcp_id, crm_dir)
    with connect(crm_dir) as con:
        old = con.execute(
            "SELECT event_id FROM marks WHERE rep_id=? AND item_key=?", (rep_id, item_key)
        ).fetchone()
        if old and old["event_id"]:
            con.execute("DELETE FROM events WHERE event_id = ?", (old["event_id"],))
        con.execute("DELETE FROM marks WHERE rep_id=? AND item_key=?", (rep_id, item_key))
        if state:
            if state not in MARK_STATES:
                raise ValueError(f"unknown mark {state!r}")
            event_id = None
            level = MARK_STATUS.get(state)
            if level and origin_record_id:
                n = _max_live_number(con, "events", "event_id", "LIVE-E")
                event_id = f"LIVE-E{n + 1:04d}-{item_key[:6]}"
                when = at.isoformat(timespec="seconds")
                verb = "completed" if state == "Done" else "handed off"
                con.execute(
                    "INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,'live')",
                    (
                        event_id, hcp_id, site_id, origin_record_id,
                        f"Rep recorded the item as {verb}: {reason}",
                        level, when, when, "rep_recorded",
                    ),
                )  # fmt: skip
            con.execute(
                "INSERT INTO marks VALUES (?,?,?,?,?)", (rep_id, item_key, state, event_id, _now())
            )
        _bump(con)
    export(crm_dir)


def send_safety_report(
    *,
    note_ids: list[str],
    rep_id: str,
    at: datetime,
    details: dict[str, str] | None = None,
    crm_dir: Path | None = None,
) -> str:
    """The rep's report to drug safety, sent from the Rep Assistant (A4, A44). This is the report,
    not a claim that one was made elsewhere: drug safety's queue shows it with the send time, and
    that time is the rep's forwarding time for each note it cites. Details are what the rep knows
    (blank = unknown; never a patient's name). Returns the report number (SR-0001)."""
    notes = [n for n in (get_note(i, crm_dir) for i in dict.fromkeys(note_ids)) if n is not None]
    if not notes:
        raise KeyError(note_ids)
    d = {k: ((details or {}).get(k) or "").strip() or None for k in REPORT_FIELDS}
    when = at.isoformat(timespec="seconds")
    with connect(crm_dir) as con:
        used = [int(r[0][3:]) for r in con.execute("SELECT report_id FROM safety_reports")]
        report_id = f"SR-{max(used, default=0) + 1:04d}"
        for note in notes:
            con.execute(
                "INSERT INTO safety_reports VALUES (?,?,?,?,?,?,?,?,?,?)",
                (report_id, note["note_id"], note["hcp_id"], rep_id, when,
                 *(d[k] for k in REPORT_FIELDS)),
            )  # fmt: skip
            n = _max_live_number(con, "events", "event_id", "LIVE-E")
            con.execute(
                "INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,'live')",
                (
                    f"LIVE-E{n + 1:04d}-fwd", note["hcp_id"], note["site_id"], note["note_id"],
                    f"Forwarded the potential safety information to drug safety (report "
                    f"{report_id}, sent from the Rep Assistant).",
                    None, when, when, "rep_recorded",
                ),
            )  # fmt: skip
        _bump(con)
    export(crm_dir)
    return report_id


def safety_reports(crm_dir: Path | None = None) -> list[dict]:
    """Every report reps sent from the Rep Assistant, oldest first. For drug safety's queue and the
    rep's own receipts; never for commercial pages."""
    with connect(crm_dir) as con:
        return [dict(r) for r in con.execute("SELECT * FROM safety_reports ORDER BY sent_at")]


def safety_forwarded(note_id: str, crm_dir: Path | None = None) -> str | None:
    with connect(crm_dir) as con:
        r = con.execute(
            "SELECT MIN(available_at) AS at FROM events WHERE originating_record_id = ?"
            " AND lower(description) LIKE 'forwarded%safety%'",
            (note_id,),
        ).fetchone()
    return r["at"] if r else None


def record_triage(
    *,
    item_key: str,
    decision: str,
    at: datetime,
    by: str,
    reason: str = "",
    crm_dir: Path | None = None,
) -> None:
    """Drug safety's intake decision on a queue item, with who and when (append only: a later
    decision replaces an earlier one on screen, the log keeps both)."""
    if decision not in TRIAGE_DECISIONS:
        raise ValueError(f"unknown decision {decision!r}")
    with connect(crm_dir) as con:
        con.execute(
            "INSERT INTO safety_triage (item_key, decision, decided_at, decided_by, reason, origin)"
            " VALUES (?,?,?,?,?,'live')",
            (item_key, decision, at.isoformat(timespec="seconds"), by, reason.strip() or None),
        )
        _bump(con)


def triage_log(as_of: datetime | None = None, crm_dir: Path | None = None) -> dict[str, dict]:
    """item_key -> drug safety's latest intake decision made by ``as_of`` (no future decisions)."""
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT item_key, decision, decided_at, decided_by, reason, origin FROM safety_triage"
            " ORDER BY decided_at, id"
        ).fetchall()
    cut = as_of.isoformat(timespec="seconds") if as_of else None
    return {r["item_key"]: dict(r) for r in rows if cut is None or r["decided_at"] <= cut}


# ---------------------------------------------------------------- reviewer


def _territory(hcp_or_site: str, territories: dict[str, str] | None) -> str:
    return (territories or {}).get(hcp_or_site, "unassigned")


def review_queue(
    territories: dict[str, str] | None = None, crm_dir: Path | None = None
) -> list[dict]:
    """Live notes a person must check (routed by `review_reasons`), oldest first. No rep ID or
    name: territory only. Notes the rep has not confirmed yet, and auto-accepted ones, are not here."""
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT n.note_id, n.hcp_id, n.site_id, n.speaker_role, n.channel, n.occurred_at,"
            " n.text, n.review_reasons, h.hcp_name, h.site_name, a.tags_json, a.tags_status,"
            " a.safety_result, a.errors FROM notes n LEFT JOIN hcps h ON h.hcp_id = n.hcp_id"
            " LEFT JOIN ai_results a ON a.note_id = n.note_id"
            " WHERE n.origin = 'live' AND n.review_status = 'pending' ORDER BY n.created_at"
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["tags"] = json.loads(d.pop("tags_json")) if d.get("tags_json") else None
        d["reasons"] = json.loads(d.pop("review_reasons") or "[]")
        d["territory"] = _territory(d["hcp_id"], territories)
        out.append(d)
    return out


FLAGS = ("potential_safety_information", "unclear_review_needed")


HELD_REASON = "the AI could not produce valid tags"


def review_reasons(note: dict, result: dict | None, rep_problem: str = "") -> list[str]:
    """A36, narrowed Dec 11 (Candis: review "only for really uncertain scenarios"): why a person
    must check this record. Mentor, Dec 4: nobody can read everything.

    A person checks a confirmed record only when the AI run or its tags failed or were incomplete,
    the two safety checks disagree, the speaker is unclear, or the rep said something is wrong.
    A safety flag alone does not send it here: drug safety already has every flag, whatever this
    returns. A change to an access status and the old 1-in-10 random audit no longer do either.
    An empty list means the tags are accepted without a person. Deterministic rules, not a model's
    self-reported confidence."""
    out: list[str] = []
    if rep_problem:
        out.append(f"the rep says something is wrong: {rep_problem}")
    if result is None or result.get("status") != "complete":
        out.append("the AI run was incomplete")
    tags = (result or {}).get("tags_json")
    if isinstance(tags, str):
        tags = json.loads(tags) if tags else None
    if not tags or (result or {}).get("tags_status") != "complete":
        out.append(HELD_REASON)
    if result is not None and result.get("safety_result") is None:
        # A safety check that could not finish is never "no concern" (drug safety has it too).
        out.append("a safety check could not finish")
    screen = (result or {}).get("screen_json")
    rec = (result or {}).get("recommendation_json")
    if isinstance(screen, str):
        screen = json.loads(screen) if screen else None
    if isinstance(rec, str):
        rec = json.loads(rec) if rec else None
    main = (((rec or {}).get("result") or {}).get("safety") or {}).get("result")
    if screen and main and screen.get("result") and screen["result"] != main:
        out.append("the two safety checks disagree")
    if tags:
        roles = {t.get("speaker_role") for t in tags.get("themes", [])}
        if "unknown" in roles or (roles and roles != {note.get("speaker_role")}):
            out.append("the AI's speaker differs from the rep's record")
    return out


def confirm_note(
    note_id: str,
    *,
    rep_problem: str = "",
    at: datetime | None = None,
    crm_dir: Path | None = None,
) -> list[str]:
    """The rep validates the call record (mentor, Dec 4: "rep confirms, no review page"; Candis,
    Dec 11: the Field data review page is gone). The rep's confirmation makes the record count in
    reports. It is held out of reports (``pending``) only when the rep says something is wrong or
    the AI produced no usable tags: there is nothing trustworthy to count. The other
    `review_reasons` are kept on the record for the platform team's quality numbers. Safety flags
    reach drug safety either way. Returns the reasons.

    `at` is the app's clock (the demo day with the real time of day); default: now."""
    note = get_note(note_id, crm_dir)
    if note is None or note["origin"] != "live":
        raise KeyError(note_id)
    if note["review_status"] != "awaiting_rep":
        return json.loads(note["review_reasons"] or "[]")
    result = ai_result(note_id, crm_dir)
    reasons = review_reasons(note, result, rep_problem.strip())
    confirmed = at.isoformat(timespec="seconds") if at else _now()
    held = bool(rep_problem.strip()) or HELD_REASON in reasons
    with connect(crm_dir) as con:
        con.execute(
            "UPDATE notes SET rep_confirmed_at = ?, review_reasons = ?, review_status = ?"
            " WHERE note_id = ?",
            (confirmed, json.dumps(reasons), "pending" if held else "approved", note_id),
        )
        if not held:
            row = con.execute(
                "SELECT tags_json FROM ai_results WHERE note_id = ?", (note_id,)
            ).fetchone()
            who, decision = (("auto (fully certain)", "auto_accept") if not reasons
                             else ("rep confirmed", "rep_confirmed"))  # fmt: skip
            con.execute(
                "INSERT INTO reviews (note_id, reviewer, decision, before_json, after_json,"
                " changed_fields, created_at) VALUES (?,?,?,?,?,?,?)",
                (note_id, who, decision, row["tags_json"], row["tags_json"], "[]", confirmed),
            )  # fmt: skip
        _bump(con)
    export(crm_dir)
    return reasons


def review(
    *,
    note_id: str,
    reviewer: str,
    decision: str,
    after: dict | None = None,
    crm_dir: Path | None = None,
) -> None:
    """approve (tags as proposed) · correct (``after`` replaces the tags; the AI's version is kept
    for AI operations) · reject (nothing goes downstream; the note stays in the rep's record)."""
    if decision not in ("approve", "correct", "reject"):
        raise ValueError(decision)
    status = {"approve": "approved", "correct": "corrected", "reject": "rejected"}[decision]
    with connect(crm_dir) as con:
        row = con.execute(
            "SELECT tags_json FROM ai_results WHERE note_id = ?", (note_id,)
        ).fetchone()
        before = json.loads(row["tags_json"]) if row and row["tags_json"] else None
        if decision == "approve" and before is None:
            raise ValueError("no AI tags to approve; correct or reject instead")
        final = after if decision == "correct" else (before if decision == "approve" else None)
        changed = _changed_fields(before, final) if decision == "correct" else []
        con.execute(
            "INSERT INTO reviews (note_id, reviewer, decision, before_json, after_json,"
            " changed_fields, created_at) VALUES (?,?,?,?,?,?,?)",
            (
                note_id, reviewer, decision, json.dumps(before),
                json.dumps(final), json.dumps(changed), _now(),
            ),
        )  # fmt: skip
        con.execute("UPDATE notes SET review_status = ? WHERE note_id = ?", (status, note_id))
        _bump(con)
    export(crm_dir)


def _changed_fields(before: dict | None, after: dict | None) -> list[str]:
    """Which kinds of field the reviewer changed (for AI operations' correction rates)."""
    if before is None:
        return ["all (AI tags missing)"]
    b, a = before.get("themes", []), (after or {}).get("themes", [])
    out = set()
    # Themes have no ID: pair them by their verbatim evidence span, so removing one theme doesn't make
    # every later theme look corrected. Themes whose evidence the reviewer edited pair up in order only
    # when the counts left over match; otherwise they count as added or removed.
    left_a = list(a)
    pairs, left_b = [], []
    for x in b:
        match = next((y for y in left_a if y.get("evidence") == x.get("evidence")), None)
        if match is None:
            left_b.append(x)
        else:
            left_a.remove(match)
            pairs.append((x, match))
    if len(left_b) == len(left_a):
        pairs.extend(zip(left_b, left_a, strict=True))
    else:
        out.add("theme added or removed")
    for x, y in pairs:
        for f in ("theme_type", "topic", "speaker_role"):
            if x.get(f) != y.get(f):
                out.add(f)
    if (before.get("access_status_update") or {}).get("status") != (
        (after or {}).get("access_status_update") or {}
    ).get("status"):
        out.add("access status")
    return sorted(out)


def validated_live_tags(crm_dir: Path | None = None) -> list[tuple[dict, dict]]:
    """(note row, final tags) for every live note a reviewer approved or corrected."""
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT n.*, r.after_json FROM notes n JOIN reviews r ON r.note_id = n.note_id"
            " WHERE n.origin = 'live' AND n.review_status IN ('approved', 'corrected')"
            " AND r.id = (SELECT MAX(id) FROM reviews WHERE note_id = n.note_id)"
        ).fetchall()
    return [(dict(r), json.loads(r["after_json"])) for r in rows if r["after_json"]]


# ---------------------------------------------------------------- drug safety (no review wait)


def live_safety_flags(crm_dir: Path | None = None) -> list[dict]:
    """Live notes either check flagged (or whose run failed). Visible at once, before any review."""
    with connect(crm_dir) as con:
        rows = con.execute(
            "SELECT n.*, a.safety_result, a.status, a.recommendation_json, a.screen_json, a.errors"
            " FROM notes n JOIN ai_results a ON a.note_id = n.note_id WHERE n.origin = 'live'"
            " AND (a.safety_result IN ('potential_safety_information', 'unclear_review_needed')"
            " OR a.safety_result IS NULL OR a.status = 'incomplete')"
        ).fetchall()
        fwd = {
            r["originating_record_id"]: r["available_at"]
            for r in con.execute(
                "SELECT originating_record_id, MIN(available_at) AS available_at FROM events"
                " WHERE lower(description) LIKE 'forwarded%safety%' GROUP BY originating_record_id"
            )
        }
    out = []
    for r in rows:
        d = dict(r)
        d["recommendation"] = json.loads(d.pop("recommendation_json") or "null")
        d["screen"] = json.loads(d.pop("screen_json") or "null")
        d["forwarded_at"] = fwd.get(d["note_id"])
        out.append(d)
    return out


# ---------------------------------------------------------------- AI operations (aggregated)


def ratings_summary(crm_dir: Path | None = None) -> list[dict]:
    """Thumbs by suggestion type, across all reps. Never per rep."""
    with connect(crm_dir) as con:
        return [
            dict(r)
            for r in con.execute(
                "SELECT action_type, COUNT(*) AS ratings, SUM(rating) AS thumbs_up,"
                " COUNT(*) - SUM(rating) AS thumbs_down FROM suggestion_ratings"
                " GROUP BY action_type ORDER BY ratings DESC"
            )
        ]


def down_reasons(crm_dir: Path | None = None) -> list[dict]:
    with connect(crm_dir) as con:
        return [
            dict(r)
            for r in con.execute(
                "SELECT reason, COUNT(*) AS n FROM suggestion_ratings WHERE rating = 0"
                " AND reason != '' GROUP BY reason ORDER BY n DESC"
            )
        ]


def review_summary(crm_dir: Path | None = None) -> dict:
    with connect(crm_dir) as con:
        dec = {
            r["decision"]: r["n"]
            for r in con.execute("SELECT decision, COUNT(*) AS n FROM reviews GROUP BY decision")
        }
        fields: dict[str, int] = {}
        for r in con.execute("SELECT changed_fields FROM reviews WHERE decision = 'correct'"):
            for f in json.loads(r["changed_fields"] or "[]"):
                fields[f] = fields.get(f, 0) + 1
        pending = con.execute(
            "SELECT COUNT(*) FROM notes WHERE origin='live' AND review_status='pending'"
        ).fetchone()[0]
        awaiting_rep = con.execute(
            "SELECT COUNT(*) FROM notes WHERE origin='live' AND review_status='awaiting_rep'"
        ).fetchone()[0]
        historical = con.execute(
            "SELECT COUNT(*) FROM notes WHERE review_status='historical'"
        ).fetchone()[0]
    return {"decisions": dec, "corrected_fields": fields, "pending": pending,
            "awaiting_rep": awaiting_rep, "historical": historical}  # fmt: skip


def live_costs(crm_dir: Path | None = None) -> dict:
    """Measured cost and time of live notes (list-price equivalent for subscription runs)."""
    with connect(crm_dir) as con:
        rows = [
            dict(r)
            for r in con.execute(
                "SELECT backend, status, cost_usd, latency_s FROM ai_results ORDER BY created_at"
            )
        ]
    costs = [r["cost_usd"] for r in rows if r["cost_usd"] is not None]
    lat = [r["latency_s"] for r in rows if r["latency_s"] is not None]
    return {
        "notes": len(rows),
        "api_notes": sum(1 for r in rows if r["backend"] == "api"),
        "incomplete": sum(1 for r in rows if r["status"] != "complete"),
        "total_usd": round(sum(costs), 4),
        "mean_usd": round(sum(costs) / len(costs), 4) if costs else None,
        "mean_latency_s": round(sum(lat) / len(lat), 1) if lat else None,
    }
