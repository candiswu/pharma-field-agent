# Mentor demo walkthrough: one note, end to end (SPEC v1.15, updated v1.16 after the Dec 4 mentor feedback)

For Candis's 8:00 meeting, Dec 4. About 6 minutes. All data is fictional. Branch `candis/mini-crm` (built on Kira's
PR #17). Apps run on `approved_v2` until the pilot_v5 held-out answers are frozen.

## Before the meeting (5 minutes)

1. Laptop plugged in, lid open. In Terminal, from the repo folder `.claude/worktrees/mini-crm`:

   ```bash
   .venv/bin/python scripts/reset_demo.py
   ```

   Then start the two apps in two Terminal tabs:

   ```bash
   .venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8511
   ```

   ```bash
   .venv/bin/streamlit run app/command_center/Home.py --server.port 8512
   ```

2. Open http://localhost:8511 (rep) and http://localhost:8512 (back office) in two browser tabs.
3. Do one practice note (below), then **reset again** (About and access → Reset demo, as `admin_demo`, or the
   command above) so the meeting starts clean.

**If the live call fails** (no internet, API error, the $1.00 demo limit is reached): the rep sees
"Incomplete" and the note still goes to drug safety. Say so: that is the designed behavior (a failure is
never "no action"). Then show **Log a call → Saved calls** for a saved result.

## The story in one line

A rep writes one note → the AI reads it in ~15 s → the rep gets private next steps → drug safety sees the
side effect at once → a reviewer confirms the AI's reading → leadership and brand numbers update → AI
operations sees cost and quality, in totals only.

## Step by step

| # | Screen (login) | Do | Say |
|---|---|---|---|
| 1 | Rep Assistant · `rep1` / `demo-r01` → **Today** | Point at the red safety banner and one to-do; mark it **Handed off**. Then **click the doctor's name** → Visit prep: **3 talking points**, open "Why these points" to show the evidence | "Today lists only doctors on my call plan, ordered by open items, never by prescribing value. I click a doctor, see what's happening, and every talking point shows the notes behind it." |
| 2 | **Log a call** → **Add a call record** | Doctor: Dr. Martin Kowalski. Who: **A nurse**. Type the note below. **Add record** | "The note is saved first, exactly as I wrote it. The AI reads it in about 15 seconds." |
| 3 | (result, ~15 s) | The red banner is there already. Under **Check your call record**, show how the AI read it (topics, said by the **nurse**), then **Confirm and submit**. Now the safety block with missing case elements and the next step "Request access support → Access & reimbursement" appear | "Drug safety has it before I even confirm. I validate the call: I'm the one who was there. Then I get my next steps. The nurse's words stay the nurse's." |
| 4 | same | 👎 one suggestion, reason "Wrong person handles this". Then **I forwarded it to drug safety** | "My rating is private. Only totals across all reps reach AI operations, so it improves the assistant without monitoring me." |
| 5 | Command Center · `admin_demo` / `change-me-admin` → **Safety queue** | The note is listed with "Due in …" and missing elements; it's already in the safety queue | "Safety does not wait for any review. The target is 24 hours, one business day (A4, confirmed by our mentor)." |
| 6 | **Field data review** | Show the note with territory but **no rep name**, and the line **"Why a person checks this: safety flag…"**. **Approve as proposed** (or change "Said by" and **Save corrections**). Point at **Auto-accepted** | "Nobody can read every note, so a person sees only what the AI isn't sure about, anything with a safety flag, anything the rep flagged, and 1 in 10 at random as an audit. The rest is accepted automatically. Hiding the rep's name is our privacy choice so reps keep writing honest notes." |
| 7 | **Overview**, then **Field leadership** | Overview: call records, safety items (forwarded within 24 h), **revenue at risk** and **value protected**, and "What to act on". Field leadership: open access issues in North went up by one | "One patient on adjuvant Kisqali is worth about $386k at list price on average; 18% never start when access stalls, so each open issue is about $69k at risk. Only checked data reaches managers, by territory, never as a rep ranking." |
| 8 | **Brand insights** | Default A14 view; switch to Demo view to show prior-auth counts | "Brand sees themes only when ≥ 5 notes from ≥ 3 reps support them. With 2 reps in this data set, A14 hides everything; the demo view is labeled." |
| 9 | **Cost and scale**, then **Quality** | Live notes: cost per note (~$0.05), time (~16 s), API spent vs $1.00. Quality: thumbs by suggestion type, review corrections | "This runs on the Claude API, like a real deployment, with a hard cap. The model isn't trained on notes: ratings and corrections guide the next prompt version, which must pass the eval gate." |

**Note to type in step 2** (fictional):

> Met with the oncology nurse at Northgate. She said two patients are stuck on prior authorization with BlueRiver
> and asked who can help with the paperwork. She also mentioned one patient on Kisqali called about a new rash
> last week. I said I would connect the office with our access contact.

## Questions the mentor may ask

- **Why doesn't a reviewer look at every note?** (Mentor, Dec 4.) A person sees only uncertain, safety-flagged or rep-flagged records and a 1-in-10 random audit (A36). The audit measures how often the auto-accepted ones would have been corrected. (Earlier answer, before Dec 4: the review measures how often the AI is right
  (the correction rate on Quality).)
- **Does the AI learn from the notes?** No training on notes. It improves through more context per doctor,
  aggregate signals (ratings, corrections) and human-reviewed prompt versions that must pass the eval gate.
- **Why the API and not a subscription?** A company product runs on the API, with a budget, an audit log and
  measured cost per note. Batch evaluation stays on the subscription only because the student budget is $5.
- **What is not real here?** Fictional data; SQLite instead of Veeva/Salesforce; no hosted database; one brand;
  the dollar figures are estimates (A10) and every open assumption is listed in Data lineage.

## Ask the mentor (open items)

- H022: does a rep report a side effect on a competitor's drug? (held-out case marked ambiguous)
- Is hiding the rep's name from data reviewers reasonable for a US company, or would they always see it?
- What review rate after the pilot would a compliance team accept?
