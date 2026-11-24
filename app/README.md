# Running the two PFNA apps

PFNA is **two separate products on one engine** (SPEC v1.12). They never link to each other and have separate
logins, because reps compete on incentive pay and must not see each other's work or the company's aggregated view.

| App | Folder | Who | Port in the commands below |
|---|---|---|---|
| **Rep Assistant** (front office) | `app/rep_assistant/` | One field rep, private to them | 8501 |
| **Command Center** (back office) | `app/command_center/` | Internal teams only; reps cannot sign in | 8502 |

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
| Command Center | `brand_demo` | `change-me-brand` | Brand insights, Lineage, About |
| Command Center | `leader_demo` | `change-me-leader` | Field leadership, Lineage, About |
| Command Center | `safety_demo` | `change-me-safety` | Drug-safety queue, Lineage, About |
| Command Center | `ops_demo` | `change-me-ops` | AI operations, Quality, Lineage, About |
| Command Center | `admin_demo` | `change-me-admin` | Every Command Center page (demo only) |

A rep account cannot sign in to the Command Center, even if someone adds one with role `rep`.

## 4. What each page is for

Every Command Center page states, at the top, who uses it and what decision it changes. The metric column uses
the metrics the business case says a pharma org already tracks (`docs/BUSINESS_CASE.md` §5). In short:

### Rep Assistant

The sidebar has a **demo clock** (Jan 1 – Jun 30, 2026; default May 15). The app shows only what the rep could
have known at 8:00 that morning: notes, follow-ups, call plan, goals, payer policies and Rx data are all filtered by
when they became available ("no future leakage").

| Page | Who | Decision it changes | Metric it moves |
|---|---|---|---|
| **Today's follow-ups** | The rep | Who to contact first today: drug-safety items, then unanswered office requests or own promises, then items waiting on another team. Only HCPs on the rep's own call plan; never ordered by prescribing value | Open requests left without follow-up; field AE report timeliness |
| **Pre-call brief** | The rep, before a visit | What to bring and ask: recap, open items with evidence and speaker, ≤ 3 objectives, a separate safety box, Rx trend with its "data as of" date, and the **payer PA requirements in the HCP's region** (plan-level only, never a patient's coverage) | Rep time on pre-call planning; open requests left without follow-up |
| **After-call results** | The rep, after a visit | Which next steps to take from their latest notes, each with who handles it, plus a separate safety result | Time to resolve access issues (days from note to routed action); field AE report completeness |
| **My territory** | The rep | Where they stand against their **own** NBRx goal (goal vs actual per month, published months only). No other rep's numbers, no comparison | NBRx vs goal (what incentive pay is based on) |

### Command Center

| Page | Who | Decision it changes | Metric it moves |
|---|---|---|---|
| **Brand insights** | Brand team, insights & analytics | Which access problems, education needs and objections to act on. Theme counts only, shown only when a group has ≥ 5 notes from ≥ 3 reps (A14); a labeled demo threshold exists because the pilot has 2 reps | Brand decisions informed by field voice (time from field theme to brand action) |
| **Field leadership** | District / regional managers | Where to send access support (field reimbursement managers) first: **goal gap per territory** next to open access issues and **revenue at risk (ESTIMATE, A10)**. Listed by territory, never a rep ranking | NBRx vs goal at affected prescribers; time to resolve access issues |
| **Drug-safety queue** | Drug safety intake (simulated) | Whether a field-sourced report is complete and on time; incomplete AI results are queued for manual review | Field AE report completeness and timeliness |
| **AI operations** | Commercial ops, IT, data science | Whether to scale, to how many reps, at what cost | Cost to serve the field with AI |
| **Quality** | AI operations, compliance | Whether a prompt or model version may become the default: dev and held-out pass rates per prompt version, rule-based baseline (not scored yet), safety-screen recall/precision, and the eval-gate result | Field AE report completeness (safety recall on held-out, zero misses is the bar); open-item recall vs a rule-based baseline |
| **Lineage** | Everyone internal, auditors | Whether to trust a number: dataset → rule → cited source (title, date, limitations), with rules that rest on **PROPOSED** or still-open assumptions flagged | None of its own: it makes every other number auditable |
| **About** | Everyone internal | Who may see what, and why | — |

## 5. Suggested 4-minute demo path

1. Rep Assistant as `rep2` → Today's follow-ups → open the top HCP's **Pre-call brief** (safety box first, evidence
   with speaker, payer PA table) → **My territory**.
2. Sign out, sign in as `rep1`: a completely different list; rep 2's HCPs are not selectable anywhere.
3. Command Center as `admin_demo` → **Drug-safety queue** → **Field leadership** (goal gap and revenue at risk by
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
