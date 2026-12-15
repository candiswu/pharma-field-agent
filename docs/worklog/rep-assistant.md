# Worklog: Rep Assistant (ROADMAP_V2 tier B: B1, B2, B4)

Nov 24, 2026 (night session, branch `claude/rep-assistant-3c678c`). Status: **proposal for review**, not merged.
Nothing here changes the SPEC; items not already agreed are labeled `PROPOSED`.

## Explain it to Candis (5 bullets)

- **What it is:** a private app for one rep. Sign in, and you get *today's follow-ups* (who has something
  documented and overdue), a *pre-call brief* per HCP, and *after-call results* for your recent notes. Run it with
  `streamlit run app/rep_assistant/Home.py`.
- **Why a rep would use it:** it gives memory back. "Coordinator asked for an access contact 11 days ago, here is
  her exact sentence" saves digging through old notes, and it only works if notes are written: the give-to-get loop.
- **How the list is ordered:** drug-safety items first, then office requests or your own promises with no
  documented completion, then things waiting on another team (Medical Information). Oldest first within each.
  **Never by prescribing value**: the ordering code doesn't even receive Rx data (HCP ranking stays out of scope).
- **Why we can trust what it shows:** it reads the saved, already-validated results, and re-checks every quote
  word for word against the notes before showing it. If a saved result fails, the app says "incomplete" and falls
  back to simple, listed rules; it never shows "nothing to do" by default. Every quote shows who was speaking.
- **What it doesn't do:** no live model calls, no messages to HCPs, no patient-level access status, no peeking at
  other reps' HCPs, and nothing newer than the chosen date (including Rx, which shows "data as of" with its lag).

## What I built

| File | What it does |
|---|---|
| `src/pfna/followups.py` | B1 engine: call plan per rep, saved-run loader and re-checker, open items (from saved briefs, with a rule-based fallback), ordering, Rx trend with publication lag, brief view with rep check |
| `app/rep_assistant/Home.py` | Entry point: login gate, page navigation, footer on every page |
| `app/rep_assistant/common.py` | Login (B4), demo clock, cached data, safety box, evidence rendering with speaker |
| `app/rep_assistant/views/followups.py` | Today's follow-ups (B1) + "How this list is built" |
| `app/rep_assistant/views/brief.py` | Pre-call brief (B2): safety first, staleness warning, recap, outstanding items, ≤3 objectives, questions, Rx sparkline, approved-resources note |
| `app/rep_assistant/views/after_call.py` | After-call results (B2): last 3 saved post-interaction results for the HCP, each with its own safety result |
| `.streamlit/secrets.toml.example` | Two fictional demo users (R01, R02); passwords stored as SHA-256 |
| `tests/test_followups.py` | 17 tests: ordering, as-of filtering, rep isolation, tampered saved result, safety-forwarded rule, headless app smoke test |

### How B1 decides what is open

1. **Saved brief first.** For each HCP on the rep's plan, take the latest saved `pre_call` run whose own
   `decision_at` ≤ today (newest batch wins for the same date, even if incomplete: no silent fallback to an older
   prompt). Re-validate it with `pfna.validation.validate_output` against records visible at its date.
   Outstanding items not `request_addressed`/`ultimate_outcome` become open items; a non-`none_detected` safety
   result becomes a Drug-safety item **unless** the follow-up log shows every cited note was already forwarded
   to drug safety (A11: drug safety owns it; the brief still shows the flag).
2. **Records after the brief** go through the rules below, and the card says how many records arrived after it.
3. **No valid brief** → rules only, labeled as such in the UI.

Rules (shown in the app under "How this list is built"):
- R1 drug safety asked for follow-up, no later log entry → Drug safety.
- R2 request submitted, no later log entry with contact made/addressed/outcome → Office request (access) or
  Waiting on another team (medical information).
- R3 a note records an office request or a rep promise and no log entry points to it → Office request.
  Sentences reporting something done ("dropped off", "sent") are not requests.

Urgency categories come from keywords on the item text (`safety|adverse|pharmacovigilance` → Drug safety;
`medical information|MSL` → Waiting on another team; else Office request). Age = days since the earliest cited
record. Speaker = the note's recorded speaker ("note of a conversation with the coordinator"), or "rep's
follow-up log" for events; the app never says the physician said something unless the note's speaker is the
physician.

## Assumptions proposed (need Candis/mentor review)

- **PROPOSED-A15 (temporary call plan):** until `data/pilot/context/<ctx>/call_plan.csv` (columns `rep_id,hcp_id`)
  exists, each HCP is on the plan of the rep who wrote most of its notes. In the data this gives R01 = H001, H002,
  H004, H006, H008, H012 and R02 = H003, H005, H007, H009, H011. The app labels it "temporary". When the
  data-spine session's call plan lands, `load_call_plan()` uses it automatically (path in `CALL_PLAN_CANDIDATES`).
- **PROPOSED-A16 (urgency order):** drug safety > office request / rep promise > waiting on another team, then
  age. Rationale: R7 (safety is same-day), and an unanswered office request is what the rep personally owes.
  Not a company policy; no source.
- **PROPOSED-A17 (demo clock):** "today" means 8:00 on the chosen day; records logged later that day are not
  seen. Demo default is May 15, 2026 (the date of the H001 worked example brief).
- **PROPOSED-A18 (already-forwarded safety is not a rep to-do):** extends A11 to the follow-up list. Evidence of
  forwarding = a follow-up log entry for the same note saying "forwarded … safety". Anything less stays a to-do.

## Limits (say these before someone else does)

- The rules are keyword-based and can miss or over-flag (e.g. a later note saying "the team got what they needed"
  does not close a rule-based item). They are a labeled fallback, not the engine.
- A saved brief can be older than today. The app shows how many records arrived since; the items from the brief
  may already be settled by them (e.g. H006 on May 15: the brief of Apr 15 still lists the promised materials that
  note H006-N04 of Apr 22 says were dropped off). The fix is re-running the brief (nightly, or live mode later).
- Only HCPs with saved runs or notes in `data/pilot/approved_v2` appear (H001–H012). brand_v2 Rx exists for 38
  prescribers; HCPs without notes are on nobody's temporary plan.
- No approved resource library exists in the data yet, so the brief names none (R6).
- Login is a demo: SHA-256 of a password in a local secrets file, no rate limiting or SSO. Fine for fictional data
  on a laptop; a deployment (D3) needs Streamlit's auth (OIDC) or similar.
- No live model mode was added (not needed; it would need the budgeted client and owner approval).
- `.streamlit/secrets.toml` is **not in `.gitignore`** (I'm not allowed to edit it). I added it to the local
  `.git/info/exclude`; the coordinator should add it to `.gitignore` when merging.
- Streamlit shows a "Deploy" button in the toolbar; hide it with `client.toolbarMode = "viewer"` in
  `.streamlit/config.toml` if no other app needs that file.

## Demo path (screenshot-worthy)

1. `cp .streamlit/secrets.toml.example .streamlit/secrets.toml` then `streamlit run app/rep_assistant/Home.py`.
2. Sign in as `rep2` / `demo-r02` (demo clock May 15, 2026). Top card: **Dr. Hannah Lindqvist**, Drug safety:
   drug safety asked the rep to help reach the nurse who mentioned the ECG result (64 days), with the evidence and
   "rep's follow-up log" as the source.
3. Open her pre-call brief: red safety box first ("already forwarded on 2026-03-12; drug safety owns the case"),
   then recap, outstanding items with status and "Unknown:", objectives, Rx sparkline with "Data as of 2026-04
   (published May 14…)".
4. After-call results → note H011-N04: findings with speaker, suggested next steps ("handled by you"), separate
   safety result.
5. Sign out, sign in as `rep1` / `demo-r01`: a completely different list (Dr. Martin Kowalski first: unforwarded
   potential safety information from a nurse call). Rep 2's HCPs are not selectable anywhere.
6. Change the demo clock to Mar 20: lists shrink; nothing from after that morning appears, Rx moves back to Feb.
7. Phone width: the app is single-column and works at 375 px (checked).

## Checks run

- `pytest -q`: all pass (17 new in `tests/test_followups.py`).
- `ruff check . && ruff format --check .`: clean.
- Real app started headless and checked in a browser at desktop and 375 px width; AppTest smoke test in the suite.
