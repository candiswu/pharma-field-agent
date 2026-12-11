# Check-in 2 script (Mon, Dec 7): read it top to bottom

Deck: https://claude.ai/artifact/U8tHLDdYnE887cDEatxBNB. Slides 1–7 are the talk (7 is Thank you). Backup: slide 8
explains the AI agents; slides 9–14 are screenshots. The same "Say" lines are in each slide's speaker notes (press **S** in the deck for presenter view).

**About 15 minutes, then Q&A.** All data is fictional. Every number below is from `docs/NUMBERS.md`.
Fill in the **Who** column before you start (proposed split: one person for slides 1–3, one runs the demo, one
for slides 5–7).

| # | Slide | Time | Who |
|---|---|---|---|
| 1 | Title | 0:45 | |
| 2 | How it runs | 2:30 | |
| 3 | Business impact | 2:00 | |
| 4 | Live demo | 7:00 | |
| 5 | Held-out results | 1:30 | |
| 6 | What's left | 1:00 | |
| 7 | Thank you, questions and feedback | 0:15 | |

---

## 10 minutes before

1. In Terminal, from the repo folder:
   ```bash
   .venv/bin/python scripts/reset_demo.py
   .venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8511      # tab 1
   .venv/bin/streamlit run app/command_center/Home.py --server.port 8512     # tab 2
   ```
2. Browser tab A: http://localhost:8511, signed in as `rep1` / `demo-r01`.
   Browser tab B: http://localhost:8512, signed in as `admin_demo` / `change-me-admin`.
3. Copy the demo note (below, under slide 4) to the clipboard.
4. Open the deck on slide 1, in full screen.

---

## Slide 1: Title (0:45)

**Say:** "We're the Pharma Field Note Assistant team. Our example drug is Kisqali, Novartis's breast cancer pill. In
early breast cancer, patients take it for 3 years after surgery, with hormone therapy, to lower the chance the cancer
comes back. All our data is fictional. PFNA reads a sales rep's call notes. The rep gets a private
follow-up plan, drug safety gets possible side effects the same day, and managers see where access problems put
patients at risk. Since our last check-in we built Ender's Dec 4 feedback: the rep now confirms each call record, visit
prep gives three talking points with evidence, and a person reviews only uncertain or safety records. You'll see
all of it in the demo. Today: how it runs, the business impact, then a live demo."

→ Next slide.

## Slide 2: How it runs (2:30)

The slide reads left to right in three columns: the data, the AI agents, then the apps. Point at each column as you
talk about it.

**1. Left column, the data.** Point at the first column.

"Everything here is fictional, in three parts."
- **Call notes:** "144 notes about 36 doctors, plus 30 follow-ups that record what happened next. Each note says who
  spoke, when it happened and when it was logged. These are the only records the AI reads."
- **Brand data:** "How many Kisqali prescriptions each doctor wrote each month. Companies buy this from vendors like
  IQVIA, and it arrives late, so each month only shows up 2 weeks after it ends."
- **Sales plan:** "Which doctors each rep covers, how often to visit them, and each territory's goal."
- "The brand data and the sales plan feed the apps' lists, trends and goals. The AI never reads them."

**2. Middle column, the agents.** Point at the boxes from top to bottom.

"When a rep logs a call, three AI agents run, each with one job."
1. **Safety agent:** "First, the safety agent, Claude Haiku plus keyword rules based on the drug label. It reads
   only the new note and looks for possible side effects."
2. **Retrieve:** "Next, our code pulls this doctor's past records, only the ones logged before now, so the AI can
   never see the future."
3. **Recommendation agent:** "The recommendation agent, Claude Opus, reads the note and that history, then suggests
   the rep's next steps and who should handle each one, for example the rep, the office's access contact or medical.
   The same agent writes visit prep before the next call."
4. **Tagging agent:** "Then the tagging agent, Claude Sonnet, labels each note: who spoke, what was discussed, and
   whether there's an access problem. Those labels feed the reports in the Command Center, including the dollars."
5. **Check:** "Last, our code checks every answer and every quote word for word. If anything fails, the result is
   marked *incomplete*, never 'no action'."

**3. Right column, the apps.** Point at the last column.

"Everything is saved in a small demo CRM that stands in for Veeva. Two separate apps read it: the Rep Assistant for
the rep, and the Command Center for the back office. Reps can't open the Command Center, and managers see territory
totals, never a rep's notes."

**4. Close.** "Automatic tests run on every code change to enforce these rules."

### Slide 2: questions you may get

| Question | Answer |
|---|---|
| Why fictional data? | "Real rep notes contain patient and doctor information, and no public set exists. The drug facts are real and sourced; every doctor and note is made up. Our mentor approved the data." |
| How do you know the fake data is realistic? | "Each scenario is based on dated sources in our source register. The mentor reviewed the notes on Dec 2 and we edited them. Every history was checked by two reviewers and approved by a person. An automatic data check runs 3,441 checks with 0 errors." |
| Isn't testing on data you made yourselves circular? | "Partly, and we say so. People wrote the answer keys before any run, the agent never sees the hidden test intent, and the held-out set was frozen and run once. Testing on real notes is the next step." |
| Who made the data? | "A writer agent drafted the notes from our scenario plans, Python checked them, a reviewer agent and a subagent reviewed them, and a person approved each one. A script, not an AI, wrote the prescription numbers and the sales plan." |
| Does the AI use the prescription numbers? | "No. The agents read only call notes and follow-ups. Prescription data is shown in the apps for trends and goals. That keeps the rep's next steps about what the office needs, not about sales volume." |
| Why is the brand data 2 weeks old? | "Real prescription data comes from pharmacies through a vendor like IQVIA and always arrives late. A survey says 2 to 4 weeks; we assumed the short end." |
| Is the sales plan real-world data? | "Yes, every pharma company's sales operations team sets territories, call plans and goals. Ours is a simple fictional version." |
| Why three agents instead of one? | "Each has one job. Safety is checked separately, so it never depends on the sales-focused agent. And we use the cheapest model that does each job well." |
| What if the two safety checks disagree? | "We keep the more serious answer. If the keyword rules and the small model disagree, a person reviews it." |
| How do you stop the AI making things up? | "Every quote it uses must appear word for word in the record, and the speaker must match. If not, the result is marked incomplete." |
| What does 'no future leakage' mean? | "The AI only sees records logged before the moment it's helping with, like a real rep. Tests check this on every code change." |
| What is the demo CRM? Why not Veeva? | "A small database file that stands in for Veeva. A real deployment would connect to the company's CRM instead." |
| Is the AI trained on the notes? | "No. We change prompts, not the model. Every new prompt version must pass our evaluation gate before it's used." |
| What does it cost? | "About 4 to 5 cents per note for all three agents." |

→ Next slide.

## Slide 3: Business impact (2:00)

**Say:**
- "Here's why it matters. One adjuvant Kisqali patient is worth about **$386,000** at list price over the full
  course of treatment. Across all new oral cancer prescriptions, about **18%** are never filled. We apply that rate
  to each open access issue, so each one puts about **$69,000** at risk."
- "In our data, 11 access issues are still open or unknown. That's **$764,280 at risk**. Three were resolved, which
  is **$208,440** of value protected. That's an estimate, not proof that our tool caused it."
- "It costs about **4 cents** per brief."
- Point at the table: "Each user changes a real decision and moves a number their team already tracks. Reps:
  open follow-ups. Managers: where access support goes first. Drug safety: reports forwarded within 24 hours.
  Brand: field themes by region."

**If asked about the dollars:** "At a conservative $100,000 per patient, it's still $198,000 at risk."

→ Next slide.

## Slide 4: Live demo (7:00)

**Say:** "Now let's follow one note through both apps."

Switch to the browser.

| Step | Where | Do | Say |
|---|---|---|---|
| 1 | Tab A · **Today** | Point at the red safety banner and the to-dos. Click **Dr. Martin Kowalski** → Visit prep. Open **"Why these points"**. | "Today lists only the doctors on my call plan, ordered by open items, not by sales. Each talking point shows the notes behind it." |
| 2 | Tab A · **Log a call → Add a call record** | Doctor: **Dr. Martin Kowalski**. Who: **A nurse**. Paste the note. Click **Add record**. | "The note is saved first, exactly as I wrote it. The AI reads it in about 15 seconds." |
| 3 | Tab A · result | Point at the red banner. Under **Check your call record**, show that the **nurse** said it. Click **Confirm and submit**. | "Drug safety has the rash before I even confirm. I check the AI's reading, because I was there. The nurse's words stay the nurse's." |
| 4 | Tab B · **Drug safety queue** | Find the new item: due time and missing details. | "Safety doesn't wait for any review. The target is 24 hours." |
| 5 | Tab B · **Field data review** | Show the line "Why a person checks this: safety flag". Click **Approve as proposed**. | "Nobody can review every note. A person sees only uncertain records, safety flags, records the rep flagged, and 1 in 10 at random. The rest is accepted automatically." |
| 6 | Tab B · **Home / Overview** | Point at revenue at risk, value protected and "What to act on". | "Managers see totals by territory. They never see note text, and there's no rep ranking." |

**Demo note to paste** (fictional):

> Met with the oncology nurse at Northgate. She said two patients are stuck on prior authorization with BlueRiver
> and asked who can help with the paperwork. She also mentioned one patient on Kisqali called about a new rash
> last week. I said I would connect the office with our access contact.

**If the AI call fails:** Say: "This is by design. A failure shows *Incomplete* and still goes to drug safety. It's
never treated as 'no action'." Then open **Log a call → Saved calls**, or skip to the backup screenshots, slides 9–14.

Switch back to the deck → Next slide.

## Slide 5: Held-out results (1:30)

**Say:**
- "How do we know it's right? We wrote the answer keys first and froze them. Then we ran the assistant **once** on
  13 doctors it had never seen."
- "It passed **74 of 80** cases. Keyword rules passed 46."
- "In all 80 cases it kept the right speaker, and every quote matched its record word for word."
- "The main assistant and the second safety check together caught **all 10** safety cases. One vague fatigue
  remark slipped past the main assistant and the second check caught it. That's why we run two."

→ Next slide.

## Slide 6: What's left (1:00)

**Say:**
- "Three things left. By **Dec 10**: deploy both apps privately and share the links, and rehearse one live call
  record end to end."
- "By **Dec 11**, two app features. First, a **voice debrief**: the rep talks through the visit, the AI drafts the
  note, and the rep edits and approves it. Second, **visit prep will keep side-effect remarks** from earlier visits;
  that was one of the misses in our held-out test. We tune it on the practice set and prove it on a new held-out
  set."
- "Third, the **new generated data**: we load the newest approved batch into both apps. Then we rerun the
  automatic data check and every number in this deck, so the apps and the slides always match."
- "The limits we'll state: fictional data, one brand, a demo CRM and estimated dollars."

**If asked about open questions:** "All 16 open assumptions were decided from research, as Ender asked. For example,
brand themes need at least 5 notes from 3 reps about 3 doctors, and when the two safety checks disagree, a person
reviews it."

→ Next slide.

## Slide 7: Thank you, questions and feedback (0:15)

**Say:** "Thank you. We'd love your questions, and any feedback for the final presentation on December 15. We'd
especially like feedback on three things: the dollar model, which demo screen is most convincing, and what to go
deeper on or cut."

If asked how the agents work in detail, go to slide 8.

## Backup slide 8: The AI agents

Use only if asked. It updates the agents slide from check-in 1, which showed two agents, both on Opus. The safety
and tagging agents were added on Nov 24, and since Dec 4 every new note runs through all three.

| Group | Agent | Model | What it does |
|---|---|---|---|
| Live, every note | Safety agent | Haiku + keyword rules | Runs first, on the note alone. Flags possible side effects; if the two layers disagree, a person reviews. |
| Live, every note | Recommendation agent | Opus | Reads the note and this doctor's past records: next steps, who handles them, a safety result. Also prepares visit prep. |
| Live, every note | Tagging agent | Sonnet | Tags who spoke, themes and access status, for field data review, brand insights and the dollars. |
| Offline, builds the data | Researcher subagent | Claude | The only agent with web search, read-only: dated facts for the source register. |
| Offline, builds the data | Writer | Opus | Turns our scenario plans into fictional call histories; Python sets the facts and checks the text. |
| Offline, builds the data | Reviewers | Opus + data-reviewer subagent | Check every history; then a person approves it. |
| Offline, builds the data | Brand anchors | Opus | Finds prescribing statements in the notes; a script, not a model, writes the prescription numbers. |

Grading has no AI in it. People write the answer keys before a run and freeze them, and no agent ever sees them. A
script scores each saved run. The eval gate blocks a new prompt version if the pass rate drops by more than 5 points.

If asked why a fixed workflow instead of a free agent: "In pharma you must know exactly what the AI saw and why.
Fixed steps are auditable, can't see future records, and always produce a safety result."

---

## Q&A: short answers

| Question | Answer |
|---|---|
| Is the data real? | "No, it's fictional by design. Ender approved it. The scenarios follow sourced industry practice." |
| How did you get $386k? | "List price per cycle, $15,200, times 25.4 expected cycles. 62.8% finish 3 years, 19.7% stop early. It's a lower bound." |
| Did the AI raise prescriptions? | "We don't claim that. Synthetic data can't show it. A real pilot would compare territories." |
| Why not review every note? | "No company can. We review risky records plus a 1-in-10 audit that measures what auto-accept misses." |
| Why two safety checks? | "One assistant alone can miss a vague remark. In the held-out test, the second check caught one." |
| What were the 6 failures? | "Two cautious safety over-calls, which still go to drug safety; one wrong handler; one extra action; one skipped clarification; and the fatigue remark the second check caught." |
| What did you decide on the 16 assumptions? | "Examples: brand themes need at least 5 notes from 3 reps about 3 doctors. Safety keywords now follow the July 2026 label. When the two safety checks disagree, a person reviews it. Details are in ASSUMPTIONS.md, SPEC v1.17." |
| Can managers monitor reps? | "No. Ratings are private, managers see territory totals only, and there's no rep ranking." |
| What does it cost? | "About 4 cents per brief at API prices, about 6 seconds." |
