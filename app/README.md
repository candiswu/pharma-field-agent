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
| Field Insights Hub | `brand_demo` | `change-me-brand` | Same as `leader_demo` (old brand role) |
| Field Insights Hub | `leader_demo` | `change-me-leader` | Overview, Brand insights (with HCP segments), Field leadership |
| Field Insights Hub | `safety_demo` | `change-me-safety` | Overview, Safety queue |
| Field Insights Hub | `ops_demo` | `change-me-ops` | Same as `admin_demo` (old platform role) |
| Field Insights Hub | `admin_demo` | `change-me-admin` | Every Field Insights Hub page (demo only); **Reset demo data** in the sidebar |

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
| **Today** | The rep | Who to contact first today (click a doctor's name to open their visit prep): a red safety banner (never a to-do), then unanswered office requests or own promises, then items waiting on another team. Each to-do can be marked Done / Handed off (saved in the demo CRM as the rep's follow-up record) or Not needed (closed on the rep's word, no outcome recorded). Only HCPs on the rep's own call plan; never ordered by prescribing value | Open requests left without follow-up; field AE report timeliness |
| **Visit prep** | The rep, before a visit | What to do in this visit, in reading order: safety, **up to 3 talking points** (open the evidence behind them), open items (including anything newer than the saved brief), then recap, questions, payer access (one-line summary, plan-level only) and Rx trend collapsed. The doctor picker lists doctors with open items first, with counts | Rep time on pre-call planning; open requests left without follow-up |
| **Log a call** | The rep, after a visit | **Add a call record** (saved in the demo CRM, read live on the Claude API in ~15–20 s); the rep checks the AI's reading and **confirms and submits** it (they validate the call), then sees a separate safety check and private next steps they rate 👍/👎; safety reaches drug safety at once, before the confirmation, and the rep can record forwarding a safety item. **Saved calls** shows pilot-history notes and their saved results | Time to resolve access issues (days from note to routed action); field AE report completeness |
| **My territory** | The rep | Where they stand against their **own** NBRx goal (goal vs actual per month, published months only). No other rep's numbers, no comparison | NBRx vs goal (what incentive pay is based on) |

### Field Insights Hub

| Page | Who | Decision it changes | Metric it moves |
|---|---|---|---|
| **Overview** | Every business user (mentor, Dec 4) | Where to act first: new patients vs goal (illustrative goals), **revenue at risk as a range** (known open up to open or unknown access issues; lifetime value at list price, A10), **access issues resolved** (a count), the % of safety reports the rep forwarded within one business day (drug safety sees only this tile), and a short **What to act on** list for the role | The headline numbers each team already tracks |
| **Brand insights** | Brand team, insights & analytics | Two tabs. *What the field hears*: which access problems, education needs and objections to act on (theme counts only, shown only when a group has ≥ 5 notes from ≥ 3 reps, A14; a labeled pilot threshold exists). *HCP segments*: which groups of target doctors hold the opportunity (prescription volume × Kisqali use, A38) and what support each group needs. Counts only; no doctor listed or ranked; reps never see segments | Brand decisions informed by field voice; new-patient share by segment |
| **Field leadership** | District / regional managers | Where to coach, and which practices still need the access team (every open issue does, whatever the doctor prescribes: no Rx volume beside access issues, A2): **goal gap per territory** (illustrative goals; territories are samples of accounts), open access issues and **revenue at risk as a range (ESTIMATE, A10: lifetime value per patient at list price)**, with resolved issues as a count. Safety timeliness as counts only. Listed by territory, never a rep ranking | NBRx vs goal at affected prescribers; time to resolve access issues |
| **Safety queue** | Drug safety intake (simulated); drug safety and admin only (firewall) | What to work first: open reports sorted by the **one-business-day** target (A4), possible serious outcomes first, each showing the company-aware date (Day 0) and the Day 15 date if serious and unexpected (21 CFR 314.80, S013), with a product-complaint chip (A34), the missing case elements, why the rep may have missed it, and three actions: *Taken in*, *Not a report* (with a reason), *Asked the rep for details* (A41). Earlier pilot decisions are a synthetic seed | Field AE report timeliness (rep forwarded on time; reached drug safety on time) and completeness |

Removed Dec 11 (SPEC v1.26): Field data review (the rep's confirmation is final, A36), Cost and scale, Quality,
Data lineage and About. Their numbers (cost per note, held-out score, baseline gap, sources) are presentation
material; the functions stay in `cc_data`. Reset the demo CRM from the command line:
`PYTHONPATH=src python -c "from pfna import crm; crm.reset()"`. The demo CRM is gitignored, so a
pull never updates it; instead both apps compare it with the golden data when they start
(`crm.ensure`) and rebuild it silently if the data changed. Only the terminal says so.

## 5. Suggested demo paths

Live end-to-end loop, click by click (about 7 minutes): `docs/presentation/DEMO_SCRIPT.md`.

Short tour (4 minutes):

1. Rep Assistant as `rep1` → first sign-in tour (3 steps; reopens from *App tour*) → **Today** (Dr. Kowalski's
   report: "Drug safety has it"; mark a to-do Done) → **Visit prep** (up to 3 talking points with the rep's own words) →
   **Log a call** → **My territory** (map of the rep's own doctors).
2. Sign out, sign in as `rep2`: a completely different list; rep 1's HCPs are not selectable anywhere.
3. Field Insights Hub as `safety_demo` → **Safety queue** (click *Taken in*), then as `leader_demo` → **Overview** →
   **Field leadership** (goal gap, revenue at risk, map of open access issues by city) → **Brand insights** →
   *HCP segments*.
   Full script: `docs/presentation/DEMO_SCRIPT.md`.

## 6. Checks

```bash
.venv/bin/python -m pytest -q
```

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

The tests include headless Streamlit runs (`AppTest`) of every page of both apps.

Other files in `app/` (`dashboard*.html`, `dashboard*.json`) are Kira's earlier static dashboard, kept for reference.
