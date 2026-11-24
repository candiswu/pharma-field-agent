# Overnight summary: Nov 24 → 25, 2026

For Candis. Read this first (about 10 minutes). Details are in the other files in `docs/worklog/`.

## 1. What changed, in one paragraph

The repo now has **one branch, `main`**, holding everyone's work. Legacy files are removed, and a backup tag
`pre-cleanup-20261124` is on GitHub. SPEC v1.12 records your decisions: business impact first, and two products on
one engine. Five sessions built in parallel, and their work is merged into `main` (PRs #5–#9). **271 tests pass**
and CI is green. Both apps were checked in the browser: the logins, the pages and role-based access all work. All
model calls ran on your Claude subscription. **API spend: $0**; the $5 you allowed is untouched.

## 2. What exists now

| Piece | What it does | Where |
|---|---|---|
| **Rep Assistant** (front office) | Rep logs in and sees only their own call plan: today's follow-ups (ordered by documented open items, never by HCP value), pre-call brief with evidence and a safety banner, after-call results, own territory and goal progress, payer PA requirements | `app/rep_assistant/` |
| **Command Center** (back office) | Internal logins by role. Brand insights (aggregated themes, A14 suppression), Field leadership (goal gap, revenue at risk), Drug-safety queue, AI operations (cost, latency, cost for N reps), Quality (scores, eval gate), Lineage (rules → sources), About | `app/command_center/` |
| **Data spine** | Synthetic CRM calls, territory/call plan/goals (top-down from a forecast), payer formulary/PA, each with `available_at`; an as-of loader so nothing from the future leaks | `data/pilot/context/ctx_v1/`, `src/pfna/context.py` |
| **Insights pipeline** | Claude reads every note and extracts themes with a verbatim quote. 44/44 notes done, about 1 minute, $0.35 subscription-equivalent | `scripts/run_insights.py`, `runs/insights/` |
| **Trust layer** | An independent safety screen (keyword rules + Claude Haiku 5.5 classifier; flag if either fires) and an **eval gate** that fails CI if safety recall drops | `src/pfna/safety_screen.py`, `scripts/eval_gate.py` |
| **Research** | 25 new dated sources (S034–S058), the vendor landscape, a claim-by-claim research status | `research/source_register.csv`, `docs/BUSINESS_CASE.md` §5b, §8a |

**How to open the apps:** see `app/README.md`. In short:

```bash
.venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8501
```

```bash
.venv/bin/streamlit run app/command_center/Home.py --server.port 8502
```

Demo logins are in your local `.streamlit/secrets.toml`, which git ignores. Rep: `rep1` / `demo-r01`. Command
Center: `brand_demo` / `change-me-brand`, `leader_demo` / `change-me-leader`.

## 3. Honest results (say these before the professor does)

- **Safety.** The main agent never missed a safety flag in any saved run. The new screen also caught everything.
  But held-out has **only 2 safety cases**, so the second screen hasn't been truly tested yet. The *safety stress
  set* session was started to fix this, and it is **waiting for your answer** (see §5).
- **Cost.** A pre-call brief costs about $0.054 and takes about 19 s. An after-call result costs about $0.037 and
  takes about 9 s (Opus 5.5, list-price equivalent). For 500 reps × 10 calls/week × 46 weeks, that projects to about
  **$21.7k/year (≈ $3.60 per rep per month)**. The 10 calls/week figure is a placeholder.
- **Brand insights prove the mechanism, not insights.** The pilot has 44 notes from 2 reps. Under the real privacy
  rule (A14: ≥ 5 notes from ≥ 3 reps), the page correctly shows nothing; a labeled demo threshold shows the themes.
  To make this page convincing, we need **more reps and notes** (decision D3 below).
- **Known inconsistency.** Brand insights still uses the old region mapping, while Field leadership uses the new one.
  The fix is ready as a card ("Command Center consistency") that you can start with one click. It also wires the dual
  screen into the safety queue and adds a rule-based baseline to the Quality page.
- **Most new data rules are guesses**, clearly labeled. Territory size, call frequency, goals and Part D/Medicaid PA
  rules have no public source. They are listed in `docs/worklog/data-spine.md` §2 with "realistic vs guessed".

## 4. Decisions only you can make

| # | Decision | My recommendation |
|---|---|---|
| D1 | The sessions proposed about 20 assumptions, and **their numbers collide** (two sessions both used A15–A20). Approve them as a batch and I'll renumber them into `ASSUMPTIONS.md`? | Yes. I'll list each with a one-line reason so you can veto any |
| D2 | Today's follow-ups shows an unforwarded **potential safety item as the top to-do** ("forward to drug safety within 1 business day"). SPEC v1.6 says forwarding appears only in the separate safety result, never as an action. Keep it in the list (urgent, visible) or show it only in the safety banner? | Keep it, but render it as a safety banner row, not a task, and record that in SPEC |
| D3 | Generate more data: about 4–6 reps across 3 territories, roughly 100+ notes, so insights pass A14 for real. This needs your review time for approval | Yes, after the safety stress set |
| D4 | Deployment (shareable link): needs your Streamlit Community Cloud sign-in, which only you can do | Do it in week 3, on precomputed results only |
| D5 | Brand pack refactor (ROADMAP A3) touches prompts, so every evaluation has to be re-run. Do it now, or after the Dec 6 held-out freeze? | Now, so the freeze uses the final structure |

## 5. Waiting for you

- **[Safety stress set](#local_57d03613-adfc-4402-8aad-ab89c61ed660)** is paused on a request in its session.
  Open it and answer; it then finishes generating its hard cases. It will ask you to review its draft answers. It
  has a 20-minute checklist for that.
- **Card: Command Center consistency.** Start it when you're ready.

## 6. Questions for the mentor (collected from all sessions)

1. Size of a real adjuvant breast-oncology territory, and calls per HCP per month?
2. Are goals set on NBRx, TRx or dollars, and quarterly or by trimester?
3. How fast do calls reach the CRM, and are note-less calls common?
4. Which data may each role see (rep vs manager vs brand)? May managers see a per-territory goal gap?
5. Do Part D and Medicaid plans usually require PA for Kisqali in eBC? Is 12-month initial authorization typical?
6. Is the 24-hour / 1-business-day AE forwarding rule right for their company (A4 is a company convention, not law)?
7. Which official price (WAC) should the dollar model use?
8. Is "≥ 5 notes from ≥ 3 reps" (A14) a reasonable privacy threshold for field insights?

## 7. What I'd do next (in order)

1. Answer the safety-stress session, then review its drafts (about 20 minutes).
2. Start the "Command Center consistency" card.
3. Decide D1–D5.
4. More data (D3), then the brand pack (D5), then deployment (D4), then the demo script and Q&A practice.
