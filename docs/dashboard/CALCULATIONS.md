# Dashboard calculations and assumptions

Companion to `app/dashboard.html` (v1.2, November 22, 2026). The dashboard shows numbers; this file
explains where each one comes from and what it does **not** prove.

## 1. How the dashboard is built

```
python scripts/build_dashboard.py --source-root <repo with data/ and runs/>
```

| Input | Used for |
|---|---|
| `data/pilot/approved_v2/notes.csv`, `hcps.csv`, `followup_events.csv` | Call dates, speakers, note text, follow-up status, safety forwards |
| `runs/recommendation/batch-*/<case>/run.json` (latest batch per case wins) | Agent output per note: teams, actions, evidence, safety result |
| `runs/recommendation/batch-*/score.csv` | Operations tiles (checks passed, cost, speed) |
| `app/dashboard_config.json` | Dollar inputs and file paths (§4) |
| `data/dashboard/territories.csv` | HCP → territory (**Proposal**: pilot data has no territory field) |
| `data/dashboard/nbrx_sample.csv` | NBRx per territory per month (**Sample** until brand data exists, A9) |

The script writes `app/dashboard_data.json` and a self-contained `app/dashboard.html`.
**Integrating real data = replacing these input files and re-running the script.** There is no timer
and no model call; the page changes only when new data is saved. To swap in real NBRx, point
`nbrx_file` at the real file and set `nbrx_is_sample` to `false`; the "Sample" tag disappears.

## 2. Who the page is for

| View | Audience | Question it answers |
|---|---|---|
| Impact | Brand, market access and medical leads; the mentor | What did reps hear, where did it go, what is it worth? |
| Rep workbench | Field rep | What should I do after this call / before the next one? |
| Operations | Project team | Is the agent reliable and affordable enough to trust? |

Impact order follows dashboard practice (summary first, most important top-left, one topic per
section): headline tiles → market access (the only dollars) → handoffs → territory → **safety last**
(mentor: visible, but not the commercial headline).

## 3. Teams

| Dashboard team | `handled_by` | Meaning |
|---|---|---|
| Access team | `access_reimbursement` | Prior authorization, coverage process, reimbursement paperwork |
| Medical (MSL / med info) | `medical_information`, `msl` | Unsolicited clinical questions. One pathway (mentor), counted once per note |
| Patient assistance (free drug / cost help) | `patient_support` | Company programs that give free drug or cost help to eligible patients in need |
| Rep | `rep` | Materials, scheduling: shown only as a count under the chart |
| Drug safety | safety result `potential_safety_information` | Separate field on every result, never a commercial action |

## 4. Revenue at risk (the only dollar figure)

```
revenue at risk = access issues in period × chance the patient never starts × value per patient
                =          6               ×          18%                     ×     $100,000      ≈ $108k
```

| Input | Value | Source |
|---|---|---|
| Access issues | count from agent runs | Pilot data |
| Chance the patient never starts | 18% (range 10%–49%) | Doshi et al., J Clin Oncol 2018;36(5):476-482: 18% of new prescriptions for oral cancer drugs were abandoned; 10% when the patient paid ≤ $10, 49% above $2,000 (38,111 patients, 2014–2015 claims). **Read from secondary summaries; confirm against the abstract (PubMed 29261440) before registering.** |
| Value per patient | $100,000 | A10, mentor's figure ≈ 6 months of list-price therapy (`docs/DOLLAR_MODEL.md`) |

Why this design (pharma nuances):
- **At risk, not won.** Without a comparison group nobody can say what would have happened without the
  agent. The honest claim is how much revenue sat in the issues reps surfaced. Proving impact needs
  pilot territories compared with control territories.
- **Only abandonment is valued, not speed.** Adjuvant Kisqali is a fixed 3-year course, so starting
  sooner moves revenue rather than adding it. Revenue is lost only if the patient never starts.
- **Open issues = revenue still at risk.** That is why status matters to the access team.
- **No dollars on medical, safety or patient assistance.** Medical affairs is kept separate from sales
  metrics (S017). Free drug earns no revenue, and valuing it would look like an inducement.
- **List price is not net revenue**, which is why $100k and not the ≈ $600k list price of the full course.
- Limits of the 18%: all oral cancer drugs, mostly metastatic, 2014–2015, and abandonment by cost, not
  by prior-authorization outcome. No CDK4/6- or adjuvant-specific rate was found.

## 5. Other tiles and panels

| Item | Calculation |
|---|---|
| Access issue status | Matched to a follow-up event by originating note. `request_submitted`/`contact_made` → Waiting for outcome; `request_addressed`/`ultimate_outcome` → Resolved; no event → No follow-up logged (unknown, not "dropped"). Declined needs a new status level (**Proposal**). |
| Barrier | Keyword label from the note and its event text: prior authorization, patient cost, coverage process, else "type not stated" |
| Time from call to handoff | Median days from the note to its first follow-up event (pilot: same or next day) |
| "Without the agent" | **Proxy:** median gap between consecutive calls to the same HCP (36 days, 32 gaps). Assumes an unrouted need waits for the next visit. The mentor's estimate was about 60 days. No published figure exists. |
| Notes processed / handoffs | Notes in period; notes with at least one access, medical or patient-assistance action |
| Territory insight | Generated sentence: lowest-NBRx territory and the territory with most access issues. A pattern to check, not a cause |
| Safety forwarded | Forward event (`Forwarded … safety …`) for that note; "Already reported earlier" if the safety evidence cites an earlier record that was forwarded; otherwise **Not recorded**. Target 1 business day (A4, S014); the FDA 15-day clock starts when any employee learns of the event (S013) |
| Operations | Latest score per case: passed all checks, evidence verbatim, safety correct, mean cost, median latency |

## 6. KPI choices

On the page: revenue at risk, access issues and status, time to handoff, notes processed, handoffs by
team, NBRx by territory with note themes, safety reports and forwarding, agent quality and cost.

Next, when data exists: access resolved rate and time to resolution (from access colleagues);
recommendation accepted/dismissed (workbench logs); safety forwarded within 1 business day as a %;
medical questions by topic; payer coverage by territory.

Never: revenue or prescriptions credited to the agent, or any sales measure on medical work.

## 7. Open questions for the mentor

1. Is "revenue at risk" with an 18% abandonment rate an acceptable way to show dollar impact?
2. Is "next visit" (36 days) a fair stand-in for the manual handoff time?
3. Can access colleagues report resolved / declined outcomes?
4. Can we run a test vs control territory comparison in a real pilot?
5. Confirm the territory grouping and the patient-assistance definition.

## Changes

| Version | Change |
|---|---|
| v0.2–v0.3 | Mockups (`docs/dashboard/mockups.html`): text moved out, teams merged, safety moved to bottom |
| v1.0 | Built from real runs by `scripts/build_dashboard.py`. Sliders removed: the value uses a published abandonment rate. Access status shown per issue. Manual baseline = next-visit gap from data. Workbench shows the agent's real suggestions and pre-call briefs. |
| v1.1 | Pharma-style layout: navy header with a compact strip of headline numbers and monthly sparklines, access journey (heard → handed off → contacted → resolved), territory scorecard, panels sized to content. |
| v1.2 | Less text on screen: short labels, quotes moved to hover, explanations kept in this file. |
