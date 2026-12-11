# Running the two PFNA apps

PFNA is **two separate products on one engine** (SPEC v1.12). They never link to each other and have separate
logins, because reps compete on incentive pay and must not see each other's work or the company's aggregated view.

| App | Folder | Who | Port in the commands below |
|---|---|---|---|
| **Rep Assistant** (front office) | `app/rep_assistant/` | One field rep, private to them | 8501 |
| **Field Insights Hub** (back office) | `app/command_center/` | Internal teams only; reps cannot sign in | 8502 |

Both apps only **read** saved results and fictional data. They make no model calls and send nothing, so running
them costs nothing. Every screen carries the footer *"Student prototype. Fictional HCPs, practices and data. Not
affiliated with or endorsed by Novartis."*

## 1. One-time setup

From the repo root:

```bash
python3 -m venv .venv && .venv/bin/pip install -e . pytest ruff
```

```bash
cat .streamlit/secrets.toml.example app/command_center/secrets.toml.example > .streamlit/secrets.toml
```

`.streamlit/secrets.toml` holds the demo logins for both apps. It is git-ignored: never commit it, and change the
passwords before showing the apps to anyone outside the team.

## 2. Start the apps

Run each in its own terminal, from the repo root:

```bash
.venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8501
```

```bash
.venv/bin/streamlit run app/command_center/Home.py --server.port 8502
```

## 3. Demo logins (fictional)

| App | Username | Password | Sees |
|---|---|---|---|
| Rep Assistant | `rep1` | `demo-r01` | Rep R01, North territory, own call plan only |
| Rep Assistant | `rep2` | `demo-r02` | Rep R02, Central territory, own call plan only |
| Rep Assistant | `rep3` | `demo-r03` | Rep R03, South territory |
| Field Insights Hub | `brand_demo` | `change-me-brand` | Overview, Brand insights, About |
| Field Insights Hub | `leader_demo` | `change-me-leader` | Overview, Field leadership, About |
| Field Insights Hub | `safety_demo` | `change-me-safety` | Overview, Safety queue, About |
| Field Insights Hub | `ops_demo` | `change-me-ops` | Overview, AI operations, Quality, Data lineage, About |
| Field Insights Hub | `review_demo` | `change-me-review` | Overview, Field data review, About |
| Field Insights Hub | `admin_demo` | `change-me-admin` | Every Field Insights Hub page (demo only) |

A rep account cannot sign in to the Field Insights Hub, even if someone adds one with role `rep`.

## 4. What each page is for

Every Field Insights Hub page states, at the top, who uses it and what decision it changes. The metric column uses
the metrics the business case says a pharma org already tracks (`docs/BUSINESS_CASE.md` §5). In short:

### Rep Assistant

Pages are in the top bar (one tap on a phone); the sidebar holds only the account and the **demo clock**
(Jan 1 – Jun 30, 2026; default May 15). The app shows only what the rep could
have known at 8:00 that morning: notes, follow-ups, call plan, goals, payer policies and Rx data are all filtered by
when they became available ("no future leakage").

| Page | Who | Decision it changes | Metric it moves |
|---|---|---|---|
| **Today** | The rep | Who to contact first today (click a doctor's name to open their visit prep): a red safety banner (never a to-do), then unanswered office requests or own promises, then items waiting on another team. Each to-do can be marked Done / Handed off / Waiting, saved in the demo CRM as the rep's follow-up record. Only HCPs on the rep's own call plan; never ordered by prescribing value | Open requests left without follow-up; field AE report timeliness |
| **Visit prep** | The rep, before a visit | What to do in this visit, in reading order: safety, **3 talking points** (open the evidence behind them), open items (including anything newer than the saved brief), then recap, questions, payer access (one-line summary, plan-level only) and Rx trend collapsed. The doctor picker lists doctors with open items first, with counts | Rep time on pre-call planning; open requests left without follow-up |
| **Log a call** | The rep, after a visit | **Add a call record** (saved in the demo CRM, read live on the Claude API in ~15–20 s); the rep checks the AI's reading and **confirms and submits** it (they validate the call), then sees a separate safety check and private next steps they rate 👍/👎; safety reaches drug safety at once, before the confirmation, and the rep can record forwarding a safety item. **Saved calls** shows pilot-history notes and their saved results | Time to resolve access issues (days from note to routed action); field AE report completeness |
| **My territory** | The rep | Where they stand against their **own** NBRx goal (goal vs actual per month, published months only). No other rep's numbers, no comparison | NBRx vs goal (what incentive pay is based on) |

### Field Insights Hub

| Page | Who | Decision it changes | Metric it moves |
|---|---|---|---|
| **Overview** | Every business user (mentor, Dec 4) | Where to act first: call records, safety items and the % forwarded within 24 h, **revenue at risk** and **value protected** (lifetime value, A10), and a short **What to act on** list for the role | The headline numbers each team already tracks |
| **Brand insights** | Brand team, insights & analytics | Which access problems, education needs and objections to act on. Theme counts only, shown only when a group has ≥ 5 notes from ≥ 3 reps (A14); a labeled demo threshold exists because the pilot has 2 reps | Brand decisions informed by field voice (time from field theme to brand action) |
| **Field leadership** | District / regional managers | Where to send access support (field reimbursement managers) first: **goal gap per territory** next to open access issues and **revenue at risk and value protected (ESTIMATES, A10: lifetime value per patient)**. Listed by territory, never a rep ranking | NBRx vs goal at affected prescribers; time to resolve access issues |
| **Safety queue** | Drug safety intake (simulated) | What to work first: a worklist sorted by the **24-hour** target (A4: one business day, confirmed by the mentor), with a countdown and the missing case elements per report. Lists everything either independent check sends to review, and incomplete runs for manual review | Field AE report completeness and timeliness |
| **Field data review** | Insights analyst / data steward | Only really uncertain records (A36): the AI run failed, the two safety checks disagree, the speaker is unclear, or the rep flagged a problem; the rest is auto-accepted (safety flags still reach drug safety). Approve, correct or reject before anything reaches Brand insights or Field leadership. Sees territory, never the rep; safety is drug safety's | Accuracy of every Field Insights Hub number (correction rate) |
| **Cost and scale** (AI operations) | Commercial ops, IT, data science | Whether to scale, to how many reps, at what cost | Cost to serve the field with AI |
| **Quality** | AI operations, compliance | Whether a prompt or model version may become the default: dev and held-out pass rates per prompt version, rule-based baseline (not scored yet), safety-screen recall/precision, and the eval-gate result; the per-note comparison of the two safety checks | Field AE report completeness (safety recall on held-out, zero misses is the bar); open-item recall vs a rule-based baseline |
| **Lineage** | Platform owner (AI operations), auditors; not business users (mentor, Dec 4) | Whether to trust a number: dataset → rule → cited source (title, date, limitations), with rules that rest on **PROPOSED** or still-open assumptions flagged | None of its own: it makes every other number auditable |
| **About** | Everyone internal | Who may see what, and why | — |

## 5. Suggested demo paths

Live end-to-end loop (SPEC v1.15, about 6 minutes): `docs/worklog/2026-12-04_demo_walkthrough.md`.

Short tour (4 minutes):

1. Rep Assistant as `rep1` → **Today** (red safety banner for Dr. Kowalski; mark a to-do Done) → **Visit prep**
   (safety first, 3 objectives, open items) → **Log a call** (pick a note, Get next steps) → **My territory**.
2. Sign out, sign in as `rep2`: a completely different list; rep 1's HCPs are not selectable anywhere.
3. Field Insights Hub as `admin_demo` → **Overview** → **Safety queue** → **Field leadership** (goal gap and revenue at risk by
   territory) → **Quality** (held-out caveat, eval gate) → **Lineage** (open a rule, see its dated source).

## 6. Checks

```bash
.venv/bin/python -m pytest -q
```

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

The tests include headless Streamlit runs (`AppTest`) of every page of both apps.

Other files in `app/` (`dashboard*.html`, `dashboard*.json`) are Kira's earlier static dashboard, kept for reference.
