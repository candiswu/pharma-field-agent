# UI redesign (December 2026)

Goal (Candis): look human-designed, not generated; formal and credible for executives; calm and modern in the spirit of
Notion, Linear and Bear; make the rep's day easier; let each back-office user find their answer fast. Backbone: Kira's
app review (PR #16, items R1–R7, S1, L1–L2, B1–B2, X1–X2).

## Visual identity

- **One theme for both apps** (`.streamlit/config.toml`): warm paper background, ink text, a single evergreen accent,
  hairline borders, system font stack (San Francisco on Apple devices, Segoe UI on Windows). No blue/orange or
  purple/pink, so nothing reads as Novartis or Kisqali branding.
- **Shared building blocks** (`app/pfna_ui.py`): page header (small section label, title, one muted line), white cards
  on the paper background, small status chips (red = safety, amber = needs attention, green = done, gray = neutral).
- **Fine print in one place.** Each page keeps at most one short line under a section; the rest moved into a single
  "How this works" expander (Kira R3). The safety banner wording and behavior are unchanged.

## Rep Assistant (front office)

| Screen | What changed | Why |
|---|---|---|
| Navigation | Pages in a top bar (Today · Visit prep · Log a call · My territory); sidebar keeps only the account and demo clock | One tap between pages; on a phone the list folds behind the menu button |
| Today | One card per doctor, safety banner first (unchanged D2 behavior), to-dos with **Done / Handed off / Waiting** (R2); marked items sink to the bottom; counts at the top | Reps stop trusting a list they can't close. Demo store is session-only; in a real CRM a mark writes a follow-up log entry |
| Visit prep | Order: safety → up to 3 objectives → open items → background collapsed (R4); items newer than the saved brief appear inline (R6); empty sections hidden (R5); payer access as a one-line summary with the table collapsed | "What do I do in this visit" first, in a two-minute read |
| Doctor picker | Doctors with open items first, in Today's order, with "N open" (R7) | Never by prescription value: the ordering function takes only open-item counts and names (tested) |
| Log a call | New page (R1): pick one of your saved notes → **Get next steps** → safety check, next steps (with who handles each), what was said with its speaker, still unknown | Makes the core loop (note in, next steps out) visible. Demo only: no live model call |
| Feedback | Thumbs up/down on a brief and a call result (X2), session-only | Cheapest path to a real quality signal |

## Command Center (back office)

| Screen | What changed | Why |
|---|---|---|
| Navigation | Built per role: each person sees only the pages they may open, grouped by team (Commercial · Drug safety · AI operations · Reference). Nothing is listed before sign-in | Least privilege you can see; faster to find your page |
| Overview | New landing page: one card per page the role may open, with the decision it supports and one headline number | "Where do I start?" answered in one glance |
| Safety queue | A worklist sorted by deadline (S1): past target / due in N hours / needs a person's decision, each with the missing case elements chips; already forwarded and unknown-status items collapsed. It also lists every note that only the second check sent to review, so moving the comparison table did not hide anything | Intake works the queue; the AI comparison is for AI operations |
| Quality | Gained the per-note comparison of the two safety checks (moved from the queue) | Right audience for model diagnostics |
| Field leadership | Sliders replaced with the fixed A10 values and their stated range in text (L1); doctor names, practice, topic and days open with readable column labels (L2) | Managers act on names, not IDs; nobody tunes assumptions in a meeting |
| Brand insights | A14 stays the default; a clearly labeled **Demo view** switch next to a status chip (B1); a "Top themes" headline of the three largest topics that pass the privacy rule (B2) | Opens with a message instead of an empty page, without weakening A14 |

## Screenshots

`rep-1-today.jpg`, `rep-2-today-marked.jpg`, `rep-3-today-phone.jpg`, `rep-4-visit-prep.jpg`, `rep-5-log-a-call.jpg`,
`cc-1-overview.jpg`, `cc-2-safety-queue.jpg`, `cc-3-field-leadership.jpg`, `cc-4-brand-insights-demo.jpg`.
All data is fictional.
