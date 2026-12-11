# Live demo script (final presentation, Mon Dec 14)

**One system, three seats, one note.** A rep logs a call by voice; the same minute drug safety sees
the safety part with a one-business-day timer; leadership sees the counts and the dollars, never the
case. Each login shows only what that job needs. About 7 minutes.

Opening line: *"Reps write thousands of free-text notes a year. Nobody reads them all, so safety
reports and access problems sit in them. We built one assistant with three seats: the rep, drug
safety and leadership. Let's follow one note through all three."*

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
| Rep Assistant | `rep1` | `demo-r01` | Rep R01, North territory (18 doctors). **Use this one in the demo.** |
| Rep Assistant | `rep2` | `demo-r02` | Rep R02, Central territory (17 doctors) |
| Rep Assistant | `rep3` | `demo-r03` | Rep R03, South territory (11 doctors) |
| Field Insights Hub | `safety_demo` | `change-me-safety` | Drug safety: Overview, Safety queue |
| Field Insights Hub | `leader_demo` | `change-me-leader` | Leadership: Overview, Brand insights (with HCP segments), Field leadership |
| Field Insights Hub | `admin_demo` | `change-me-admin` | Every Hub page (backup if a role login fails) |
| Field Insights Hub | `brand_demo` | `change-me-brand` | Same as `leader_demo` (old role name) |
| Field Insights Hub | `ops_demo` | `change-me-ops` | Same as `admin_demo` (old role name) |
| Field Insights Hub | `review_demo` | `change-me-review` | Same as `admin_demo` (old role name) |

These are the example passwords from the repo's `*.example` files. They work only on the laptop.
Change them before the apps go anywhere public.

### Before class checklist

1. Use the laptop, not the cloud deploy: the record button runs speech-to-text on the laptop. The
   first recording downloads a ~150 MB speech model, so do one test recording at home.
2. Reset the demo CRM (command above), then start both apps.
3. In Chrome, open three tabs: Rep Assistant (`rep1`), Hub (`safety_demo`), a second Hub tab
   (`leader_demo`). Each tab keeps its own sign-in. Allow the microphone. Don't reload a Hub tab
   during the demo: a reload signs it out.
4. Sign in as `rep1` once at home to see the tour, then **reset again** so it shows fresh in class.
5. Budget: each live note costs about $0.05 of the $50 live-demo budget. Never raise the limit
   without Candis.

Both apps use the same "today": **Monday Apr 13, 2026**, at the real time of day. You can't pick a
later date (that would make today's note look weeks late). Numbers below are what the screens show
after a reset.

## 1. Rep (rep1): the first sign-in tour (30 s)

- Sign in. A 3-step tour opens. Click through it while you talk:
  1. *"You're already set up."* The territory and the 18 doctors come from the company's call
     plan. The rep types nothing. A wrong doctor goes to sales operations.
  2. *Two choices*: talk or type, and tick the safety rule (*report possible side effects within 1
     business day; the assistant flags it, you still report it*). **Next** stays grey until it's
     ticked: that's the compliance moment.
  3. *Your day*: morning **Today**, before a visit **Visit prep**, after a visit **Log a call**. Who
     sees what: your notes stay yours, drug safety sees flags at once, your manager sees counts.
- Say why a rep comes back: *"Reps spend about 17% of their time on admin (S116). This gives them
  a 30-second voice note instead of typing, visit prep in one tap, and a to-do list that remembers
  their promises. It's for them first."*

## 2. Rep: Today (1 min)

- **Safety** comes first, always. Dr. Martin Kowalski: **"Drug safety has it."** On Apr 8 the nurse
  said a patient's heart "feels like it's racing". The rep logged it but never sent a report. The
  assistant flagged it the moment the note was saved, and drug safety took it in the next morning.
  Say: *"The assistant is a safety net, not a replacement. The rep still sees a coaching line:
  send it within 1 business day next time."*
- **To do**: 5 items, not 20. Order: a patient waiting on access first (Dr. Castellano: a first
  fill on hold for a prior authorization), then office requests and the rep's own promises, then
  answers the rep is waiting on from other teams. Oldest first in each group. Never by how much a
  doctor prescribes.
- The doctor's words sit right under each item, with who said it and when. Click **Full note**: the
  whole note opens with the words highlighted. *"No black box: every to-do points to the note."*
- Mark one **Done**. The three buttons: **Done** (I did it), **Handed off** (another team owns it
  now), **Not needed** (no longer relevant). That's the same set a real CRM gives (complete or
  dismiss).
- **Older items to check** (folded): things over 30 days old that nobody logged as finished. They
  don't crowd today's list.

## 3. Rep: Visit prep (45 s)

- Click **Dr. Owen Hartley** (prep saved Apr 1): 3 talking points, each with the rep's own words
  under it, open items, and questions to ask.
- Optional: **Dr. Henry Walsh** has no AI prep yet. The page still checks every note for safety
  words (free keyword check) and shows the last visit. *"It never says 'nothing to worry about' when
  it hasn't looked."*

## 4. Rep: My territory (20 s, optional)

- A map of the rep's own 18 doctors (orange = something open), by city, then the rep's goal vs
  actual. *"Group visits by city; see where you stand on the goal your pay is set against. Only your
  own territory."* The places are fictional practices at real New York places (towns and boroughs).

## 5. Rep: Log a call by voice (2 min)

- **Log a call** → Dr. Kowalski · *The doctor* · *In person*.
- Tap the **green microphone** (it turns red while recording) and say (practise it, about 18 s):

  > Saw Doctor Kowalski today. He said one of his patients on Kisqali had raised liver enzymes at
  > the last blood test, so he paused the dose. His nurse told me a prior authorization for another
  > patient was denied last week, and she asked for help with the appeal paperwork. I said I'd
  > connect her with our access contact.

- Tap again to stop. The words appear in about 10 seconds. Fix any word, then **Add record**. Show
  the result: a safety flag (liver enzymes, dose paused), the access next step, and who said what
  (the nurse's request stays the nurse's).
- **Safety first: tap Send to drug safety.** The form is already filled in from the note: the
  doctor's words, *Who told you* = Dr. Kowalski, *Drug* = Kisqali, and a marker on each part saying
  whether the note has it. Leave *Patient* blank (*"drug safety follows up; never a name"*) and tap
  **Send to drug safety**. The page shows *Report SR-0001 sent*. Say: *"This is the report itself,
  not a checkbox saying 'I did it somewhere else'. The send time is the proof."*
- **Confirm and submit** the call record. No reviewer sits in between: the rep's confirmation is the
  check.
- If the mic fails, type the same text. If the AI step fails, the page says so and the note is still
  saved: show **Saved calls** instead.

## 6. Drug safety (safety_demo): the note arrives, drug safety acts (1.5 min)

- Switch tabs: *"Same system, different login. Drug safety sees only safety."* No dollars, no sales
  numbers.
- **Safety queue**: *Open 1*. The note you just logged is the only card: the doctor's words, a green
  **Report SR-0001 from the rep** with the send time and what the rep filled in, and what intake
  still needs (e.g. no identifiable patient). *Reached drug safety on time* is already 15 of 15 and
  *Rep forwarded on time* 10 of 15: the rep's report counted the moment it was sent.
- Click **Taken in**. The card moves to *Taken in by drug safety* and *Open* drops to 0. The other
  buttons: **Asked the rep for details** (the rep sees it on Today and answers with *Send more
  details*) and **Not a report** (needs a reason). Every click is saved with who and when.
- Optional, back on the rep tab: **Today** shows the receipt *Report SR-0001 sent … Now: drug safety
  took it in at …*. One system: the rep knows it landed.
- Open **Taken in by drug safety**: *"Nothing is weeks old. Drug safety takes each flag in by the
  next business morning. Five reports reached drug safety only because the assistant flagged them:
  the rep never sent a report."* The table says why each was easy to miss (speaker not identified,
  no patient named, the drug not named, another company's drug, a medical question sent instead).
- *Rep forwarded on time 10 of 15* stays on purpose: the assistant catching it doesn't excuse the rep.

## 7. Leadership (leader_demo): what to act on (1 min)

- **Overview**: *Safety reports forwarded on time 10 of 15* (9 of 14 before today's report), "5 never
  forwarded by the rep, 5 of them caught by the assistant". Counts only: *"Leaders see whether reports are on time, never the cases.
  That's the firewall."* Revenue at risk and value protected are estimates (see `docs/NUMBERS.md`).
- **What to act on** → **Field leadership**: goal attainment by territory, then under **Open access
  issues** the **map** (bigger dot = more open issues at practices in that place; hover for the
  count). Today's call shows as a **blue dot** and a **New · live call** row in the list. *"White
  Plains has 4 open access issues, New Rochelle and Manhattan 3 each: that's where access &
  reimbursement support goes first."* Territories are listed, never ranked (numbers as of Jun 30,
  before the live call).
- **Brand insights** (Kira's one-page story, read top to bottom): the bold headline first (new-patient
  share vs the CDK4/6 market, and what reps hear from Grow doctors), then the prescription tiles, then
  **What the field is hearing** (topics as a share of notes; small topics held back for privacy, safety
  topics never shown here), then **Which doctors** (HCP segments: counts only, no doctor listed, reps
  never see it) and **Where to act** (open access issues go to the access team in every segment).
  Read the numbers off the screen on the day: they changed with the 9-rep data.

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
  on Apr 14, after demo day. With the current code it doesn't appear. If it ever does, it's now a card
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
  have 11–18 on the call plan; oncology plans are account-based and small (S056).
- **Why did Dr. Walsh's visit prep say "safety screen not available"?** Only 7 of 46 doctors have a
  saved AI prep by Apr 13 (we generated prep only for the test dates). Now the page runs the free
  keyword check on his notes and shows the last visit instead. Generating more preps costs money:
  ask Candis first.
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

- *Is the 102/105 real?* Quote **100/105** from the first held-out run, scored with keys frozen
  beforehand. The later 102 used keys changed after we saw the outputs.
- *How many reps?* Nine in one district (Kira's scale-up, A39): enough for the privacy minimum to
  work at district level. The evaluation unit is still a case (held-out score above).
- *Would a report sit open for weeks?* No. Drug safety takes each flag in by the next business
  morning (the pilot's earlier decisions are synthetic). What can be late is the rep's own forward:
  5 of 14 were never forwarded by the rep, and all 5 still reached drug safety through the
  assistant. The FDA clock (15 calendar days for serious, unexpected events, S013) runs from when
  the company first knew, so day 1 matters.
- *Why two on-time numbers?* "Reached drug safety on time" is the company's view; "Rep forwarded on
  time" is the rep's habit. The first protects patients and the deadline; the second is what a
  manager coaches.
- *Why can't leaders open safety cases?* Commercial teams don't handle individual adverse-event
  cases; they see timeliness counts for coaching.
- *Are these real places?* Real New York towns and boroughs, fictional practices and doctors,
  place-level points only, never a real practice or address. Why New York: it's our audience's
  region, and a nine-rep oncology district covering one metro area is realistic.
