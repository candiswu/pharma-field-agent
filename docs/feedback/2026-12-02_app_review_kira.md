# App review: Rep Assistant and Command Center

Kira · December 2, 2026 · reviewed `origin/main` at `6d33f66` (after PR #15)
**Status: PROPOSED.** None of this is agreed in SPEC yet. Candis, please mark each item
**agree / disagree / later** (edit the `Decision` column, or reply in the PR). Agreed items go through `update-spec`.

How I reviewed: read every page's code and `docs/BUSINESS_CASE.md`, and ran both apps locally. I did not click through
every screen, so a few points may need checking in the browser.

The lens: for each user, what pain do they open the app to fix, and does the screen get them there fast?

**Top 3 if we only do three:** R1 (log a call), R2 (mark done), S1 (safety queue sorted by deadline).

---

## Rep Assistant

Rep's pain (BUSINESS_CASE §1): *"I forget what I promised and which practices are stuck on access, and paperwork eats
my day."* They read this on a phone, between calls, in a couple of minutes.

| # | Feedback | Why it matters to the rep | Suggestion | Where | Decision |
|---|---|---|---|---|---|
| R1 | **The rep can't put anything into the app.** The pitch is "jot a 30-second debrief and get next steps," but After-call results only shows previously saved runs. There's no way to type or paste a note. | The core daily loop (note → next steps) is missing from the product the rep sees. | A "Log a call" page. For the demo it can pick a fictional note and show its saved result, so the note → next-steps flow is visible end to end (no live model call needed). | `app/rep_assistant/views/after_call.py` | |
| R2 | **No way to close the loop.** A to-do only disappears when a record appears in the data. No "Done" / "Handed to access team" / "Waiting on office". | The list fills with things the rep already did, and they stop trusting it. | One tap writes a follow-up event (demo store only). This also feeds Field leadership's follow-through time. | `views/followups.py` | |
| R3 | **Too much compliance wording.** Most blocks carry a caption ("Missing history stays unknown", prompt version, "quotes re-checked word for word", data-lag text). | Right for professor/auditors, noise for a rep on a phone. | Keep one short line per section; move the rest into the "How this works" expanders. Keep the safety banner exactly as is. | all rep views | |
| R4 | **Pre-call brief is ordered for completeness, not a 2-minute read.** Current: safety → newer-records warning → recap → open items → objectives → Rx chart → 7-column payer table → empty "Approved resources". | The rep wants "what do I do in this visit" first. | Order: safety → 3 objectives → open items → everything else in expanders. Summarize payer access in one line ("60% of lives need PA; common criteria: …"), table in an expander. | `views/brief.py` | |
| R5 | **Empty "Approved resources" section.** | An empty section makes the app look unfinished. | Hide until there's data. | `views/brief.py` | |
| R6 | **Rep has to cross-check three pages.** When records arrive after a brief was saved, the brief says "check After-call results and Today's follow-ups." | Extra navigation exactly when the rep is short on time. | Show the newer items inline on the brief. | `views/brief.py` | |
| R7 | **HCP picker gives no hints.** It lists every HCP on the call plan, including ones with no notes. | The rep can't see who needs attention. | Show "2 open" next to names, or sort HCPs with open items first (not by Rx value, so the no-ranking rule holds). | `common.py` `pick_hcp` | |

## Command Center

Each internal role opens it to answer "what do I do first?"

| # | Page · user | Feedback | Suggestion | Where | Decision |
|---|---|---|---|---|---|
| S1 | Drug-safety queue · safety intake | **The page is mostly about how the AI works** (main assistant vs keyword rules vs small model, a "test split" column). | List sorted by overdue / due soon, with a countdown to the 1-business-day target (A4) and the missing case elements. Move the two-check comparison to Quality or AI operations. | `pages/3_Drug_safety_queue.py` | |
| L1 | Field leadership · district manager | **Sliders** for abandonment rate and value per patient ask managers to tune assumptions, which they won't do. | Fix the A10 values and state the range in text. | `pages/2_Field_leadership.py` | |
| L2 | Field leadership · district manager | **Hard to act on.** The open-access-issues table shows HCP IDs and raw column names (`status_source`, `nbrx_latest`). | To decide where to send a reimbursement manager they need HCP name, practice, topic and days open, with readable column labels. | `pages/2_Field_leadership.py` | |
| B1 | Brand insights · brand team | **Opens empty.** Default is the A14 threshold (≥ 5 notes from ≥ 3 reps); with 2 pilot reps everything is suppressed. | Keep A14 as the rule, but make the demo threshold clearly labeled and easy to find for the demo. | `pages/1_Brand_insights.py` | |
| B2 | Brand insights · brand team | **No headline.** Even at scale there's no "what changed this month". | Add a top-3 rising themes summary above the tables. | `pages/1_Brand_insights.py` | |

## Across both apps

| # | Feedback | Suggestion | Decision |
|---|---|---|---|
| X1 | IDs like H003 and N02 show up everywhere. People think in doctor and practice names. | Show names first, IDs as secondary text (fictional names, so no privacy issue). | |
| X2 | No "this was wrong / useful" control for reps. | Cheapest way to get real quality signal into the Quality page; fits the "proof, not claims" pitch (BUSINESS_CASE §5b). | |
