# Live demo script (final presentation, Mon Dec 14)

**One conversation, four teams helped.** A rep's call note usually just sits in the CRM. Our agents
read every note and get each part to the person who acts on it: the rep (what to do next), drug
safety (a possible side effect, on a one-business-day clock), field leadership and the access team
(a patient stuck on insurance, in dollars), and brand (what doctors are saying). People still make
every decision. Each login shows only what that job needs. About 7½ minutes, in three acts, Candis
then Kira (Acts 1–3 6:25, Kira's quarter 1:00; the talk's only close comes later, on the slides,
`docs/presentation/FINAL_OUTLINE.md` §8).

Opening line: *"Reps write thousands of free-text notes a year. Nobody reads them all, so side
effects, insurance problems and promises sit in them. Our agents read every note and route each
piece to the team that acts on it, the same day. People still make every decision. Let's follow one
rep through a Monday, then one live call through the company."*

## 0. Everything you need in one place

### Commands (run from the repo root, each app in its own terminal)

One-time setup (already done on Candis's laptop):

```bash
python3 -m venv .venv && .venv/bin/pip install -e . pytest ruff
```

```bash
.venv/bin/pip install -r requirements-voice.txt
```

```bash
cat .streamlit/secrets.toml.example app/command_center/secrets.toml.example > .streamlit/secrets.toml
```

Start the Rep Assistant (opens on http://localhost:8511):

```bash
PYTHONPATH=src .venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8511
```

Start the Field Insights Hub (opens on http://localhost:8512):

```bash
PYTHONPATH=src .venv/bin/streamlit run app/command_center/Home.py --server.port 8512
```

Reset the demo CRM (erases live notes, marks, forwards and drug safety's clicks; also brings back
the first sign-in tour). **Do it before the rehearsal and again right before class:**

```bash
PYTHONPATH=src .venv/bin/python -c "from pfna import crm; crm.reset()"
```

Stop an app: press `Ctrl-C` in its terminal. After a reset, reload both browser tabs.

After a pull that changes the data, the apps rebuild the demo CRM by themselves when they start
(Dec 12): nothing shows on screen, the terminal prints one "Demo CRM rebuilt" line, and live notes
are cleared as in a reset. The reset above is still how you clear live notes before a rehearsal.

Only if the doctor list changes, rebuild the fictional map points:

```bash
.venv/bin/python scripts/build_site_geography.py
```

Check everything still works (free, no model calls):

```bash
.venv/bin/pytest -q
```

### Logins (fictional demo accounts, local laptop only)

| App | Username | Password | What it shows |
|---|---|---|---|
| Rep Assistant | `rep1` | `demo-r01` | Rep R01, Westchester territory (18 doctors). **Use this one in the demo.** |
| Rep Assistant | `rep2` | `demo-r02` | Rep R02, Manhattan territory (17 doctors) |
| Rep Assistant | `rep3` | `demo-r03` | Rep R03, Brooklyn territory (11 doctors) |
| Field Insights Hub | `safety_demo` | `change-me-safety` | Drug safety: Overview, Safety queue |
| Field Insights Hub | `leader_demo` | `change-me-leader` | Leadership: Overview, Brand insights (with HCP segments), Field leadership |
| Field Insights Hub | `admin_demo` | `change-me-admin` | Every Hub page (backup if a role login fails); **Reset demo data** in the sidebar |
| Field Insights Hub | `brand_demo` | `change-me-brand` | Same as `leader_demo` (old role name) |
| Field Insights Hub | `ops_demo` | `change-me-ops` | Same as `admin_demo` (old role name) |

These are the example passwords from the repo's `*.example` files. They work only on the laptop.
Change them before the apps go anywhere public.

### Before class checklist

1. Use the laptop, not the cloud deploy: the record button runs speech-to-text on the laptop. The
   first recording downloads a ~150 MB speech model, so do one test recording at home.
2. Reset the demo CRM (command above), then start both apps.
3. In Chrome, open three tabs in this order: Rep Assistant (`rep1`, signed in after the tour
   shows), Hub (`safety_demo`), a second Hub tab (`leader_demo`, on the Overview). Each tab keeps
   its own sign-in. Allow the microphone. Don't reload a Hub tab during the demo: a reload signs it
   out. Kira takes over the `leader_demo` tab at the handoff.
4. Sign in as `rep1` once at home to see the tour, then **reset again** so it shows fresh in class.
5. Budget: each live note costs about $0.05 of the $50 live-demo budget. Never raise the limit
   without Candis.
6. **Pre-flight:** pull the latest `main`, restart both apps (code loads only on a fresh start), run
   `python scripts/reset_demo.py`, then open every page once to warm it up (the first render of a page
   takes about 4 s).
7. Rehearse once end to end and screen-record it, then reset again. The recording is the backup if
   the mic, the wifi or the AI step fails on stage.
8. Live notes use the API (key in `.env`, valid through Dec 16; the Dec 12 run of this exact call
   took 23 s and $0.07). There is **no other live fallback**: the Claude subscription ended Dec 13.
   If the call fails on stage (no wifi, key or budget problem), the note is still saved as
   *Incomplete* and reaches drug safety; say so, then play the backup recording of this scene.
   Full troubleshooting: `docs/RUNBOOK.md`.

**Who presents what.** Candis tells the rep's story and follows the call into the back office:
Acts 1–3, through Field leadership. Kira takes the last scene, the brand's quarter, and closes. One
handoff, near the end, from "this week" to "this quarter".

**How to read this script.** Each scene has three parts. **Say** is the story, in words you can
speak (make them yours; don't read them). **Click** is the path on screen. **Numbers** says where
every number on that screen comes from, so you can answer "is that real?" without hesitating. The
apps stay clean; the explanations live here.

**Is any of this real? (know this cold; the head of forecasting will ask).** Four layers, and you
can say which is which:

1. **The people, notes and prescriptions are fictional, on purpose.** Real call notes and
   prescriber data are confidential and can hold patient information, so a student project can't
   use them. 74 doctors, 9 reps and 292 call notes were written by an AI generator from scenario
   plans, checked by a script (7,810 checks, 0 errors) and approved by Kira. Prescription numbers
   were generated too.
2. **The rules that shaped them are real.** Every generation rule cites a public source:
   prescriptions arrive about two weeks late like real syndicated data, Kisqali's share of new
   patients sits near the published US level (above 60%, S084), the course lasts 3 years (S009).
   So the numbers are made up, but they behave like the real ones.
3. **The dollar inputs are real public figures**: Novartis's list price (S094), how long patients
   stay on therapy (NATALEE, S064/S065), how often new oral cancer prescriptions go unfilled (S066).
   The result is an estimate, and the screen says so.
4. **The AI output is real.** The safety flags, next steps and topic tags are actual model runs on
   those notes, every quote checked word for word. On 105 held-out test cases with answers written
   before the run, it passed all automatic checks on **100** (`docs/NUMBERS.md`).

Every number on screen is computed by code from those layers, the same code as `docs/NUMBERS.md`.
Nothing is typed into a slide by hand. One line for the room: *"The data is fictional because real
call notes are confidential; the rules behind it and the dollar inputs come from public sources,
and the AI results are real runs."*

**Two dates, forward only.** Act 1 is a busy Monday in the pilot, **Apr 13**: look, don't log. Then
we move the date forward once to **Mon Jun 29**, "today", the last week of the quarter, for the live
call and the back office. Never log a call on Apr 13: it would carry that date and the Hub (always
on Jun 29) would show it 77 days late.

**Timing, about 7½ minutes with clicks (re-timed Dec 11 to fit the 20:00 talk):** Act 1 1:45 ·
Act 2 2:05 · Act 3 2:35 · Kira 1:00, ending on the hand-off to the slides (no close here). Scenes 3
and 4 are **optional, off by default**: add them back only if a rehearsal comes in under time. The rest
is clicking and the 30-second AI wait (talk over it). If a rehearsal still runs long, shrink the parts
marked *short* to one sentence each (saves about 45 s).

## Act 1: Monday morning (Candis · Rep Assistant · `rep1` · Apr 13 · 1:45)

### 1. Sign in (0:35)

**Say:** "Meet our rep: eighteen doctors in Westchester, about three calls a day, and a pile of
notes nobody else will ever read. Signing in the first time, there's nothing to set up: the doctors
come from the company's call plan. The one thing the app won't let you skip is the safety rule. A
possible side effect gets reported within one business day. The assistant flags it; the rep still
reports it. Reps lose about a sixth of their week to admin. This is built for them first."

**Click:** sign in as `rep1` → walk the 3-step tour (Next stays grey until the safety rule is
ticked) → point at the sidebar's call plan line and **App tour** → **Demo date: Apr 13, 2026**.

**Numbers:** 18 doctors = the rep's fictional Q2 call plan (`ctx_v3`, the list sales operations
publishes each quarter). 17% admin time = Veeva (S116). About 3 oncology calls a day = S112.

### 2. Today (1:05)

**Say:** "Monday, 8 a.m. Nobody typed this list. Overnight the assistant read the rep's notes and
the follow-up log, and kept five things.

Safety comes first. Last Wednesday a nurse told our rep a patient's heart 'feels like it's racing'.
The rep wrote it down but never sent a report. The assistant flagged it when the note was saved,
and drug safety took it in the next morning. So the rep gets a coaching line, not an alarm.

Then the to-dos. A patient waiting on insurance goes first: Dr. Castellano's pharmacist says a first
fill is stuck on a prior authorization. Then promises to offices, oldest first. Last, Dr. Osei's
medical question. Reps aren't allowed to answer those, so it waits on Medical Information, and the
app keeps that line. Nothing here is ranked by how much a doctor prescribes. And every item shows
the words it came from, who said them, and when."

**Click:** point at the chips → the **Drug safety has it** box → the 5 to-dos and their labels →
**Full note** on one item (the words light up) → mark Dr. Stone's item **Done** (leadership will see
it later) → point at the folded **Older items** and **Closed**.

**Numbers:** the to-dos and the safety flag are the AI's reading of fictional notes, saved before
Apr 13 and re-checked: every quote must appear word for word in the note, or the item isn't shown.
"Next morning" is drug safety's intake rule in the pilot (synthetic, A41). Five at a time and 30 days
because reps ignore long lists (S115, A43).

### 3. Where that flag came from (0:20, optional, off by default)

**Say:** "Where did that safety flag come from? Every call keeps its record. Here's Wednesday's note,
and what the assistant proposed that day. The thumbs are how reps tell us when it's wrong."

**Click:** **Log a call** → **Saved calls** → Dr. Kowalski → the Apr 8 call → **Show next steps**.

**Numbers:** a saved AI run on the Apr 8 note (fictional), shown as it was produced.

### 4. My territory (0:15, optional, off by default)

**Say:** "And the rep's own scorecard: the doctors on a map to plan visits by town, and the goal the
rep's bonus is set against. Nobody else's territory, no league table."

**Click:** **My territory** → the map → **Your goal** → **Month by month**.

**Numbers:** places are real New York towns from the US Census (S107, S124, S125) with fictional
practices on them. Goal and actuals are fictional prescription data, about two weeks behind, the way
syndicated data really arrives (S026, A13).

### The jump (0:05)

**Say:** "Let's fast-forward to today. Monday, June 29, the last week of the quarter. Our rep is
about to walk into Dr. Feld's office."

**Click:** **Demo date: Jun 29, 2026**. Check the header says **Monday, Jun 29, 2026**.

## Act 2: one live call (Candis · Rep Assistant · Jun 29 · 2:05)

### 5. Visit prep: Dr. Marcus Feld (0:30)

**Say:** "Thirty seconds in the parking lot. Safety first: there's an old report from January, and
drug safety already has it, so it's folded away, not a red alarm. Then two things to cover. In February Dr. Feld
asked how often ECGs are needed early on. The rep isn't allowed to answer that, so it went to
Medical, and there's no record the answer ever arrived. So: ask if it did. And it reminds the rep to
stick to approved materials."

**Click:** **Visit prep** → Dr. Marcus Feld → point at the call plan line in the doctor card
(*"the company's plan, not an AI ranking"*) → the blue **Safety: drug safety has it** box → **2 talking points** (open the words behind
them) → **Open items** → **Before you go** (recap, questions to clarify). *Short:* open
**Prescriptions, for your planning**: "about 44% of his CDK4/6 prescriptions are Kisqali, data to
May. It's for planning, never for the conversation."

**Numbers:** the prep is the AI's reading of Dr. Feld's own notes up to 8:00 that morning (generated
Dec 11 for every doctor; it never sees anything later). His prescriptions are fictional, generated
by rules that each cite a public source (`config/brand_rules.yaml`).

### 6. The call (1:35)

**Say (after the visit):** "The visit's over. Our rep doesn't open a laptop, just talks."

**Click:** **Log a call** → Dr. Marcus Feld · *The doctor* · *In person* → tap the green microphone and
say, at a normal pace (about 20 s):

> Saw Doctor Feld at Bayview today. He got the written answer from Medical about ECG timing. He
> said one of his patients on Kisqali had a low white blood cell count at her last blood test,
> so he's holding the dose. His coordinator said a prior authorization for a new patient was
> denied, and asked for help with the appeal. I said I'd connect her with our access contact.

→ tap to stop → fix any word → **Add record**. Under the note a gray line appears: *Compliance
check (keyword aid, not a review): nothing to flag in your wording.* Point at it in passing: "it
also coaches the rep's wording; this note is clean." (This exact note triggers nothing; checked Dec 11.)

**Say (while it runs, about 30 s):** "Three checks are running. An independent safety check. The
rep's next steps, where every quote gets checked word for word against what was just said. And
topic tags for leadership. Watch what comes back."

**Click and say, in the order the screen shows them** (checked on the API run of Dec 12: *Next
steps* and *What was said* appear only after **Confirm and submit**):

- The red box: "It caught the side effect, a low white count with the dose on hold, and it knows
  the doctor said it."
- **Send to drug safety**: "The report is already filled in from the note. Patient stays blank:
  never a name." Scroll down in the form and click **Send to drug safety**. "SR-0001, with a time
  stamp. That's the report itself, not a box saying 'I did it'."
- **Check your call record**, *The AI read it as*: "The denial is the coordinator's words, not the
  doctor's."
- **Confirm and submit**: "No reviewer in between. The rep confirms, and owns it. If the AI got it
  wrong, 'Something's wrong' keeps it out of every report."
- **Next steps** (now on screen): "The appeal goes to the access and reimbursement team." Give it a
  **thumbs up**. Its quote is labelled *You, in your note (talking with the doctor)*: the rep's own
  write-up.
- **What was said**: "The rep's own promise is labelled as the rep's. And Dr. Feld got his answer
  from Medical, so February's open question is closed."
- **Today**: the receipt says the report is waiting for drug safety's intake. (The appeal to-do
  joins Today tomorrow morning: Today covers notes up to 8:00.)

**Numbers:** the rehearsal of this exact call (Dec 11) flagged the side effect, attributed both
speakers correctly, closed the February question and routed the appeal. Our held-out test score for
this reading is on the slides (100 of 105, answers written before the run).

**If something breaks:** mic fails → type the same words. AI step fails → the page says so, the note
is still saved; play the rehearsal recording.

## Act 3: the back office, the same minute (Candis · Field Insights Hub · 2:35)

### 7. Drug safety (`safety_demo` tab) (0:55)

**Say:** "Same system, different login. Drug safety sees safety and nothing else: its Overview has
one tile, no dollars, no sales numbers. Our report is already here, the only open card, with a clock
on it. Day 0 is today, when our rep heard it; if it turns out serious and unexpected, the FDA's
15-day deadline is on the card too. And it tells intake what's missing: a patient detail, like age
or sex, not a name. So drug safety asks."

**Click:** **Safety queue** → the card (*Due in … h*, *Company aware (Day 0)*, *Day 15 if serious and
unexpected*, *Report SR-0001 from the rep*, *Missing: identifiable patient*) → **Asked the rep for
details**.

**Say:** "On the rep's phone, Today now says drug safety has a question."

**Click:** rep tab → **Today** → **Send more details** → *Patient*: `woman, 50s` → send (*SR-0002*) →
back to the safety tab → the card says *Rep sent more details* → **Taken in** → *Open 0*.

**Say:** "No email, no phone tag, and every step has a time stamp. Now look at what the assistant
did across the pilot." Open **Taken in by drug safety**. "Reps never forwarded six of the seventeen
side-effect mentions in these notes. The assistant caught all six. And we still count the rep's own
record honestly: twelve of eighteen on time. The safety net doesn't excuse the rep."

**Numbers:** 18 = notes with possible safety information (17 in the pilot + today's call). 12 = the
rep's report within one business day (A4). 18 of 18 reached drug safety on time = the rep's report
or the assistant's flag, whichever came first. Earlier intake decisions in the pilot are synthetic,
one stated rule (A41). The pilot has more safety mentions than real notes on purpose (about 1% in
real notes, A35). Why a day matters: the FDA's 15-day clock for serious, unexpected events starts
when the company first knows (21 CFR 314.80, S013): that is the Day 0 / Day 15 on the card. A red
"Possible serious outcome" chip (words like hospital or ER, no AI judgement) sorts a card first; in
the pilot only H025-N02 has one.

### 8. Overview (`leader_demo` tab) (0:40)

**Say:** "Now the people who run the business. One page: new patients against goal, revenue at risk
as a range, access issues resolved, safety reports on time. Counts only; leaders never see a case.

Where do the dollars come from? A patient who starts Kisqali after surgery is worth about $388,000
at list price over the course. About 18% of new oral cancer prescriptions are never picked up. So
each open access issue puts about $70,000 at risk.

Why a range? Twenty-one issues are known to be open; the rest have no update, and we don't guess. It's
a sized opportunity for a pilot to test, not a forecast. And Westchester now has eleven open access issues.
This morning it had ten. That's our call, on a VP's screen the same day, weeks before it would show
up in prescription data."

**Click:** the four tiles → **How these numbers are calculated** (open it for the dollar) → **What to
act on** → **Westchester → Open**.

**Numbers:** $15,280 per 28-day cycle = Novartis's published list price (S094) × about 25.4 expected
cycles (most patients finish 3 years, about 1 in 5 stop early for side effects: S065, S064) ≈
$388,000. × 18% never picked up (S066) ≈ $69,840 per open access issue. Estimates at list price,
before rebates, not a forecast (A10, `docs/DOLLAR_MODEL.md`). Tiles before the live call: **New
patients vs goal (NBRx) 97%** (+4 pts vs Mar 31's 93%), **Revenue at risk $1.47M–$2.10M** (21 known
open up to 30 open or unknown; the call adds one open issue, so the top moves to about $2.17M),
**Access issues resolved 8 of 38** (the value at stake, $558,720, is only in its help: not proof we
caused it), **AE reports forwarded on time 65%** (11 of 17). Goals are illustrative: fictional incentive
goals split from a forecast, recalibrated Dec 11 so the district sits near goal, like a working plan.

### 9. Field leadership (1:00)

**Say:** "This is the district manager's Monday. Are we on goal? The district is close, at 97%. This
quarter Manhattan, Central Nassau, Hudson Valley and South Suffolk are over goal; Brooklyn is lowest, at 78%. Are reps reaching their doctors? Then the question that changes this week's
plan: where are patients stuck on insurance? Here's Mount Vernon, a new blue dot. That's Dr. Feld's
coordinator, a few minutes ago, and it's where the access team goes this week. Territories are
listed, not ranked, and there are no prescription numbers next to access issues: offering help
based on how much a doctor writes is what regulators call an inducement.

Last: is anyone using this? One call logged, one suggestion rated helpful, one to-do done. That's
this demo. Leaders see whether reps use it, never who."

**Click:** month picker **Mar** then **Jun** → **Scorecard** → **Goal attainment** (district by month
beside the red/green territory chart, then the **Territory scorecard**: gap to goal, reach, calls vs plan)
→ **Access**: the live-call chip, the map (hover Mount Vernon), **Access by territory** (incl. median
hand-off hours), the **New · live call** row in **Open access issues** → *short:* **AE reporting
compliance** → **Assistant adoption**.

**Say (handoff):** "That's this week. Kira, what about the quarter?"

**Numbers:** scorecard: NBRx vs goal **97%, −3 pts to goal** (gray: a gap, not good or bad news),
revenue at risk **$1.47M–$2.10M** before the call (Mar → Jun: $1.05M–$1.61M → $1.47M–$2.10M; open
issues 23 → 30; NBRx 93% → 97%). Goal table = Q2 to date (Apr–May): Manhattan 121%, Central Nassau
114%, South Suffolk 115%, Hudson Valley 113%, North Suffolk 96%, South Nassau 91%, Westchester 90%, Rockland
86%, Brooklyn 78%. The access card reads *Known open · unknown*, *Starts at stake $69,840 each* and
*Access issues resolved 8 of 38*. Goal attainment, field execution and access counts all come from the same fictional
district: 9 reps, 74 doctors, 292 notes (`approved_v5`, `ctx_v3`). The map uses real Census place
points (S107, S124, S125); the practices on them are fictional. Adoption counts come straight from
the demo CRM: what we just clicked.

## Kira: the quarter (Brand insights · 1:00)

**The point of this minute:** Candis showed the *same* agents working on one call. Kira shows them
working on *all* 292 notes at once, for a different person, **the brand team** (brand manager, brand
insights), and a different decision: what to fix and where to focus next quarter. One engine, two apps,
every number traceable. The page answers the brand team's three questions in order (BUSINESS_CASE §3):
**are we winning → what is the field hearing (what education to build, where to fix access) → where to
focus** (Week 1 metrics, Week 7 "what the field hears", Week 4 segment card).

**Say** (about 150 words; pause on each click):

"Candis showed you one call, for one rep. Same notes, same agents, but now I'm the brand team, and my
question is quarterly: are we winning new patients, and what do we fix?

*[headline and tiles]* Kisqali's share of new patients slipped two points to 54%, while the market grew
21%.

*[What the field is hearing]* Why? This is all 292 pilot notes plus the call Candis just logged, read by the theme agent. Education needs lead:
patient materials and the monitoring schedule. That tells us what education to build.

*[Access and education by payer region]* Where to fix access: 31 insurance problems have no fix logged,
counting the one Candis just logged, up to about $2.2 million at risk, highest in the North region.
(Read the tile first: 31 and $1.54M–$2.17M expected after the confirmed live call; if the call didn't
go through it shows 30 and $1.47M–$2.10M, so say "30… up to $2.1 million".) These go to the access team for every doctor.

*[segment table]* And where to focus: the Week 4 segment card. Grow doctors write 36% of the market,
give Kisqali only 41% of their new patients, and their education asks are rising, 44% to 61%. That's
where the materials go.

So what is all of this worth? Back to the slides."

**Click:** headline → **What the field is hearing** (tiles, then topic bars) → **Access and education by
payer region** (the two tiles, then the North bar) → **HCP segmentation** (the Grow row, then the Grow
line). Open **TRx** only if asked.

**Read the segment table left to right, like the Week 4 card:** segment → play → exit trigger ("Moves
when") → size (HCPs) → worth (% of market) → loyalty (Kisqali share of new patients) → what reps hear
(% of the segment's notes asking for education: a rate, so the 45-doctor Light touch segment doesn't
win by size). Play and exit trigger are the Week 4 persona; triggers come straight from our cut points
(60% Kisqali share; bottom 20% of volume), not new data.

**Q&A answers:**
- *Why is access by region and not by segment?* "By law (OIG) you can't offer access help based on how much
  a doctor prescribes, so access never appears by segment. By region is fine: it points the brand team at
  payers." The 30 = 21 confirmed still open + 9 with nothing logged; $1.47M–$2.10M = problems × 18% who give
  up × lifetime value, at list price. An estimate, not a forecast.
- *Why is North highest on access (23% vs 15–16%)?* "Consistent with our fictional payer rules, which require
  prior authorization more often there. The generator builds that in, so it's a demonstration, not a discovery."
- *Where are competitors and objections by region?* "Too few notes per region to pass the privacy minimum
  (for example 3 competitor notes in North). We name them under the chart instead of showing empty bars."
- *Why not by territory?* "Each territory is one rep. The minimum is three reps, so a territory is never shown."
- *Is the 44% → 61% real?* "It's on 36 and 23 notes, so directional; shown only because both quarters pass the
  privacy minimum."
- *What about calls per doctor?* "Our fictional call plan is about one call a month for every doctor, so
  calls don't vary by segment. That's the Week 4 problem segmentation fixes; we left calls off the page
  because they're a sales-operations number, not the brand team's."
- *How accurate is the theme agent?* "On 40 randomly drawn notes labeled blind, it scored 94% precision and
  94% recall on the 28 clear-cut notes (87% and 93% counting the 12 arguable ones). The labels are a draft
  the team still reviews." (`python scripts/score_themes.py`; labels in `eval/answers/themes/`.)

**Numbers:** themes and topics = the theme agent's tags on all 292 fictional notes, counted only above a
privacy minimum (5 notes, 3 reps, 3 doctors, A14). Share and growth = fictional prescription data
(`brand_v5`) generated within sourced limits: Kisqali's US share of new adjuvant CDK4/6 patients is
above 60% (S084), so the district was allowed 50–70%; courses of 3 vs 2 years (S009, S010). Payer regions
= A39 (North, Central, South; three reps each). Segments = illustrative cut points on Jan–May
prescriptions (A38): counts only, never shown to reps. Education rate = segment's notes with an
education theme ÷ segment's notes read (Grow 30 of 59). Too early to tell (1 doctor) is a count only,
left out of every share.

## No close here

The demo hands off to the impact slide. The close ("One conversation. By the time our rep reached
the car…") is said once, at the end of the talk (`docs/presentation/FINAL_OUTLINE.md` §8), so the
room doesn't hear two endings.

## Everything we built, and where it is in the story

Shown means clicked on stage; said means one sentence while it's on screen; Q&A means it's ready if
asked.

| Feature | Where | How |
|---|---|---|
| Rep sign-in, own call plan only, sidebar call plan | 1 | shown |
| First sign-in tour with the safety rule; App tour | 1 | shown |
| Demo date (two dates, forward only) | 1, jump | shown |
| Today: safety first, "Drug safety has it" coaching | 2 | shown |
| Today: 5 to-dos, access first, labels, quotes, Full note, Unknown | 2 | shown |
| Done / Handed off / Not needed; Older; Closed | 2 | shown / said |
| Saved calls, thumbs feedback | 3, 6 | shown |
| My territory: map, own goal, month by month | 4 | shown |
| Visit prep: safety (folded when drug safety has it), call plan line, talking points, open items, before you go | 5 | shown |
| Visit prep: Rx for planning; payer access (shows when an access item is open) | 5 / Q&A | said / Q&A |
| Visit prep without an AI prep (free keyword check, last visit) | Q&A | Q&A |
| Record button, speech to text, Add record, three AI checks | 6 | shown |
| Compliance check on the rep's wording (A45; this note: nothing to flag) | 6 | said |
| Call record: safety, next steps by team, speakers, still unknown | 6 | shown |
| Send to drug safety (report SR-####), Confirm and submit, Something's wrong | 6 | shown / said |
| Safety queue: due timer, Day 0 / Day 15, rep's report, missing details, two on-time numbers | 7 | shown |
| Serious-outcome chip, product-complaint chip | Q&A | Q&A |
| Asked the rep → Send more details → Taken in; Not a report | 7 | shown / said |
| Taken in by drug safety, why each was missed | 7 | shown |
| Safety queue as-of date; Second look; Forwarding unknown | Q&A | Q&A |
| Overview: four tiles vs last quarter (revenue at risk as a range, resolved as a count), dollar explainer, what to act on | 8 | shown |
| Industry terms (removed from the Hub Dec 14; `INDUSTRY_TERMS.md`, for Q&A) | 8 | said |
| Field leadership: month picker, scorecard, IC goal attainment, territory scorecard | 9 | shown / said |
| Access issues, New York map, live-call tag, all issues | 9 | shown |
| Access by territory (hand-off hours), AE reporting compliance, assistant adoption | 9 | shown / said |
| Brand insights: headline, new patients and share, all prescriptions | Kira | shown / said |
| What the field is hearing: theme tiles, top topics, privacy minimum | Kira | shown |
| Access and education by payer region; HCP segment card table (play, exit trigger, size, worth, education rate) | Kira | shown |

## Backup for Q&A (ready, not on stage)

- **Not a report** (Safety queue): drug safety closes a flag with a required reason; it never
  silently drops.
- **Forwarding unknown** and **Second check only**: when the record can't show whether the rep
  forwarded, or only the independent check flagged it, the card says so and a person decides.
- **Safety queue date**: pick an earlier day to see the queue as it stood; it can't go past today.
- **Admin login**: sees every page, for setup and support.
- **Payer access in Visit prep**: shows only when the doctor has an open access item (Dr. Castellano
  on Apr 13). Never patient-level coverage: that's hub data, walled off from sales.
- **A doctor without an AI prep**: Visit prep still shows the free keyword safety check and the
  last visit.
- **All prescriptions** (Brand insights): total prescriptions and share, and Kisqali vs abemaciclib
  by month. TRx keeps rising because the course is 3 years, which is why new-patient share is the
  headline.

## What we cut, and where it went

- Field data review, Cost and scale, Quality, Data lineage and About are gone from the Hub: they
  were for us, not for a commercial team. Cost per note, the held-out score and the sources go on
  the slides.
- Maps are back (Dec 11) on a New York district: fictional practices at real New York towns and
  boroughs, one per Kira's nine territories (A42). The leadership map sits on Field leadership under
  *Open access issues*.

## Your questions from Dec 11, answered

- **Why did the safety queue look like it started late?** It doesn't: the assistant read every note
  from January. The pilot's earlier drug safety decisions are a synthetic log (A41) that takes each
  flag in the next business morning, starting in January.
- **Why were there safety items 75 days overdue?** That was the **rep's** Today page: reports the rep
  never forwarded kept their red banner even though drug safety had taken them in the next morning.
  Now a report drug safety already has leaves the rep's list (a short coaching note stays 7 days).
  A second cause in the Hub: the date picker allowed dates after "today", which made today's live
  note look weeks late. The date now stops at today.
- **"A possible safety topic was spotted … H044-N03"?** A cross-check: the topic tagger saw a
  safety mention that no safety check flagged. For H044-N03 it was a stale screen: that note
  (Dr. Whitfield, "a few of their patients had liver problems") is flagged and was forwarded on time
  on Apr 14. With the current code it doesn't appear. If it ever does, it's now a card
  drug safety decides (Taken in / Not a report), not a warning.
- **"Your call plan 2026-Q2 (published Mar 16, 2026)"?** The list of doctors sales operations assigns
  each rep for the quarter, published two weeks before the quarter starts. The sidebar now says that in
  plain words.
- **Why 19 to-dos, and is that normal?** No. Oncology reps make about 3 calls a day (S112), and too
  many suggestions get ignored (S115). The 19 were mostly items 49–94 days old that nobody had marked
  finished. Today now shows the last 30 days, 5 at a time; older ones fold away (A43).
- **How are to-dos ordered?** Patient access first (a patient may be waiting on a first fill), then
  office requests and promises, then answers from other teams; oldest first in each group. This
  helps the company (patients start therapy, promises kept, an audit trail) and the rep (the most
  urgent thing is on top). Never by doctor value.
- **Done / Handed off / Waiting?** *Waiting* is gone: an item you're waiting on stays on the list by
  itself. Now **Done**, **Handed off**, **Not needed**, matching how CRMs let reps complete or
  dismiss a suggestion (S113).
- **How many doctors does a rep have?** We didn't find a public number for oncology. Our pilot reps
  `rep1`–`rep3` have 11–18 on the call plan and Kira's six added reps 4–6; oncology plans are
  account-based and small (S056).
- **Why did Dr. Walsh's visit prep say "safety screen not available"?** On Apr 13 only the test
  dates had a saved AI prep. Now all 74 doctors have one for the Jun 29 morning (generated Dec 11
  through the Claude subscription), which is why visit prep is shown in Act 2. A doctor without a
  prep still gets the free keyword check and the last visit.
- **Is the Background section needed?** Trimmed to *Before you go*: payer access shows only when the
  doctor has an open access item; prescriptions are labeled "for your planning".
- **What is My territory for?** The rep's own scorecard: the goal their incentive pay is set
  against, actual from prescription data (about two weeks behind), and now a map to plan visits by
  city. Never compared with other reps. In the demo it's optional: 20 seconds, or skip it.
- **What did "I forwarded it to drug safety" do, and was it realistic?** It only recorded the rep's
  own claim; nothing was sent, and companies don't accept a self-check as proof. It's now **Send to
  drug safety**: the report itself, filled in from the note, sent to drug safety's queue with a report
  number and time (A44). The assistant's automatic flag stays as the safety net.
- **Is the evidence format better?** Yes: research (NN/g, Google PAIR, S118–S122) says show the key
  quote inline, say who and when, and put the full source one tap away. Drop-downs now hold only
  extra quotes.

## Questions to expect from the audience

- *Is the data real?* See "Is any of this real?" at the top: fictional people and notes, sourced
  rules and dollar inputs, real AI runs.
- *Is the 102/105 real?* Quote **100/105** from the first held-out run, scored with keys frozen
  beforehand. The later 102 used keys changed after we saw the outputs; on those same keys the first
  run scores 104, so v13 and v15 are not measurably different.
- *How many reps?* Nine in one district (Kira's scale-up, A39): enough for the privacy minimum to
  work at district level. The evaluation unit is still a case (held-out score above).
- *Would a report sit open for weeks?* No. Drug safety takes each flag in by the next business
  morning (the pilot's earlier decisions are synthetic). What can be late is the rep's own forward:
  6 of 17 were never forwarded by the rep, and all 6 still reached drug safety through the
  assistant. The FDA clock (15 calendar days for serious, unexpected events, S013) runs from when
  the company first knew, so day 1 matters.
- *Why two dates?* Apr 13 is a busy Monday from the pilot, to show a rep's morning list. Jun 29 is
  "today", the last week of the quarter, where the live call happens so it shows as new in every
  seat. We only move forward in time, never back.
- *Is this really agents?* Each note goes through three AI steps (an independent safety check, the
  rep's next steps with every quote checked word for word against the note, and topic tags), and
  the software routes each result to the team that owns it. The agents read and route; people
  decide: the rep confirms and sends, drug safety takes it in. That's what makes it deployable in a
  regulated company.
- *Do you have a time-saved number?* Not one we measured. Admin takes about 17% of rep time (S116);
  we don't claim how much of it this removes.
- *Why two on-time numbers?* "Reached drug safety on time" is the company's view; "Rep forwarded on
  time" is the rep's habit. The first protects patients and the deadline; the second is what a
  manager coaches.
- *Why can't leaders open safety cases?* Commercial teams don't handle individual adverse-event
  cases; they see timeliness counts for coaching.
- *Are these real places?* Real New York towns and boroughs, fictional practices and doctors,
  place-level points only, never a real practice or address. Why New York: it's our audience's
  region, and a nine-rep oncology district covering one metro area is realistic.
