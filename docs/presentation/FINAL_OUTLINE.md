# Final presentation outline (20 minutes + 5 minutes Q&A): class Mon Dec 14, Johnson & Johnson Tue Dec 15

Draft by Kira, Dec 4; cut from 35 to 20 minutes on Dec 10; **re-timed to exactly 20:00 on Dec 11 after the final
review** (the professor timed the old plan at 22–25 minutes: the demo script alone ran 8½–10½ minutes plus a second
close). The instructor and the mentor will both be in the room. Every number comes from `docs/NUMBERS.md`
(`python scripts/numbers_sheet.py`): re-run it before building slides and again the night before. All data is
fictional; every dollar is a labeled estimate (A10). The same story in writing: the final report (https://claude.ai/artifact/B2n7ycqtEKwMc7Efwb8dGQ); on
one slide: `docs/deliverables/one_slider.html`.

Rule from `docs/BUSINESS_CASE.md`: each section answers **who** uses it, **what decision** changes and **which metric
the company already tracks** moves. Impact comes **before** the evaluation, and the talk ends on **one** close: the
recommendation. The demo no longer has a close of its own; it hands off to the impact slide.

## Time plan (20:00)

| # | Section | Time | Ends at | Speaker | Hand-off line (last words of the section) |
|---|---|---|---|---|---|
| 1 | The problem (opening, on the problem slide) | 1:30 | 1:30 | Candis | "That's why there are two apps." |
| 2 | Who uses it: two apps, one engine | 1:00 | 2:30 | Candis | "Let's follow one rep through a Monday." |
| 3 | Live demo, Acts 1–3 (rep → drug safety → leadership) | 6:30 | 9:00 | Candis | "That's this week. Kira, what about the quarter?" |
| 4 | Live demo, the quarter (Brand insights) | 1:00 | 10:00 | Kira | "So what is all of this worth? Back to the slides." |
| 5 | Business impact | 2:30 | 12:30 | Kira (confirm) | "Numbers like these only matter if the AI is right." |
| 6 | How we know it is right | 3:00 | 15:30 | Kira (confirm) | "Being right isn't enough in pharma: compliance has to say yes." |
| 7 | Why compliance can say yes, and what exists already | 1:30 | 17:00 | Candis (confirm) | "So here's what we recommend. Kira?" |
| 8 | Recommendation, limits and the close | 1:30 | 18:30 | Kira | (the close: the only one) |
| | Buffer for the live AI wait and clicks | 1:30 | 20:00 | | If the demo runs long, cut section 7's "what exists" line, then section 6's failure list. |

Speakers follow the demo script (Candis: opening and Acts 1–3; Kira: the quarter and the close). The slide sections
5–7 had no owner: alternated and marked **(confirm)**.

What was cut to fit: demo scenes 3 (*Where that flag came from*) and 4 (*My territory*) are now **optional, off by
default** (0:35 saved; show them only if a rehearsal comes in under time); the demo's own close (moved into section
8); the separate dollar walkthrough in section 1 (the Overview scene in Act 3 already explains $388k and 18%); the
backup five-stop demo path (kept in `docs/worklog/2026-12-04_demo_walkthrough.md`).

---

## 1. The problem (1:30) · Candis

Say the opening from `docs/worklog/2026-12-11_demo_script_word_for_word.md` (on the problem slide): reps don't want
to write notes and compliance reads them, so the notes are thin; yet the call note is often the only place the
company hears about a side effect, a patient stuck on insurance or a promise. IQVIA found 109 adverse events in
23,000 call notes (S068, vendor claim). One-line pitch: *PFNA turns a rep's note into a private, evidence-cited plan,
routes possible side effects to drug safety the same day, and shows leaders where access issues put patients at
risk, without anyone reading a rep's notes.*

## 2. Who uses it: two apps, one engine (1:00) · Candis

The rep tool and the management view must never be in one place (reps compete for incentive pay), so they are
separate apps with separate logins. One slide, one table; point at the firewall.

| App | User | Decision it changes | Metric they already track |
|---|---|---|---|
| Rep Assistant | One rep, own call plan only | What to bring and resolve next visit; who handles a request | Open follow-ups |
| Field Insights Hub: field leadership | District and regional managers | Where to coach, and which practices still need the access team | NBRx vs goal, access issues at risk |
| Field Insights Hub: drug-safety queue | Drug safety intake | Is the field report complete and on time | Reports forwarded within one business day (A4) |
| Field Insights Hub: brand insights | Brand team, insights & analytics | Which themes and doctor segments need action | Field themes; new-patient share by segment |

## 3–4. Live demo (7:30) · Candis, then Kira

**Present `docs/worklog/2026-12-11_demo_script.md`** (word-for-word version beside it). Timing with clicks:
Act 1 1:45 (scenes 3–4 off) · Act 2 2:05 · Act 3 2:35 · Kira's quarter 1:00 (6:25 + 1:00, inside the 7:30 slot). What the room sees that is new since
Dec 11: Visit prep folds Dr. Feld's January report ("drug safety has it") and shows the company's call plan; the call
record shows a calm "Compliance check: nothing to flag" line under the live note; drug safety's Overview shows only
the safety tile; the Safety queue card shows **Company aware (Day 0)** and **Day 15 if serious and unexpected**; the
Overview shows revenue at risk as a **range** and **Access issues resolved 8 of 38** instead of "value protected".

Backup if the live call fails: the note shows "Incomplete" and still goes to drug safety. Say that's the design: a
failure never becomes "no action". Then play the rehearsal recording.

## 5. Business impact (2:30) · Kira (confirm)

Open on the impact slide (numbers from `docs/NUMBERS.md`, Jun 30, golden notes only; the live call adds one issue).

| Number | Value | Who acts on it |
|---|---|---|
| Access issues raised · known open · unknown · resolved | 38 · 21 · 9 · 8 | Field leadership, access team |
| Revenue at risk (range, list price, before rebates) | **$1.47M–$2.10M**: 21 known open (handed to the access contact, or the office says still open) up to 30 including 9 with no update or an unclear one | Access team gets every open issue, whatever the doctor prescribes |
| Per open issue | **$69,840** = 18% never picked up (S066) × $388,000 lifetime value at list price (S094 × 25.4 cycles, S064/S065) | Sizing |
| Same at the conservative $100k per patient | $0.38M–$0.54M | Sensitivity |
| Access issues the office reports resolved | **8 of 38** (value at stake $558,720; not proof we caused it) | Leadership, brand |
| Safety: forwarded by the rep within one business day · reached drug safety within one business day | 11 of 17 · **17 of 17** | Drug safety; manager coaching |
| Cost per brief (API-equivalent) | **$0.037**, median 6.4 s | Platform team |

- **Frame it as a sized opportunity for a pilot to test, not a result.** Say the three caveats before anyone asks:
  list price, not net; the 18% is a 90-day abandonment rate applied per open issue (A19), and many issues are older
  than 90 days; and the AI's reading moves between runs (21 → 26 open issues on identical notes in an earlier rerun),
  which is why it's a range and an estimate.
- How we counted: each access problem counts **once**; a follow-up about the same problem adds no dollars; an office
  note saying "it's handled" never resolves issues with different topics (A19).
- **Break-even, without inventing a cost:** each start kept is worth $388k at list ($100k conservative), so a pilot
  that costs C breaks even at C ÷ $388k starts kept (C ÷ $100k, conservative). The AI itself costs about 4 cents a
  note.
- Goals on screen are **illustrative** (fictional forecast split; district 97% of goal year to date): we show the
  mechanics of an IC scorecard, not a performance finding.
- Never claim PFNA raised prescriptions. Synthetic data can't show that (BUSINESS_CASE §7). That's what the pilot in
  section 8 is for.

## 6. How we know it is right (3:00) · Kira (confirm)

- **Method, in one sentence:** answer keys written and frozen (git tag) **before** the runs; prompt examples and
  tuning use the dev doctors only; the held-out doctors are kept for grading.
- **Headline (official, first run on the frozen keys, prompt v13):** held-out **100/105** pass all automatic checks
  (95% interval about 89–98%). Dev **126/126**. Show the bar chart.
- **Against simple rules** (same cases, same corrected keys): AI **102/105** (prompt v15) vs keyword rules **61/105**;
  open items before a visit **21/21** vs **11/21**.
- **Honestly (say it before anyone asks):** of the first run's 5 failures, 4 were errors in our own answer key,
  corrected with reasons (`eval/answers/CHANGELOG.md`), all in the model's favour, so 100/105 stays the official
  number. On the same corrected keys the official v13 run scores 104/105 and v15 102/105: **no measurable difference**
  in pass rate. We kept v15 because the main assistant alone then caught every safety case.
- **Safety:** no misses on 16 positive cases in either set (main assistant OR second check). Those 16 are **8 distinct
  events**, each scored after the call and in the pre-call brief, so the 95% lower bound is about 63%. The story:
  H032, "a lot of fatigue with CDK4/6 inhibitors": in the v13 run the main assistant missed it in a pre-call brief;
  the second check caught it. That's why we have two. Caveat: some lay-language keyword rules were written after that
  miss was known (A24). Precision 64%: drug safety sees some extra flags, never fewer.
- "Passed all automatic checks" means what code can check exactly; whether a finding is a bad inference is checked
  by the reviewed answer keys and by a person, not by code.

## 7. Why compliance can say yes, and what exists already (1:30) · Candis (confirm)

- Safety is **separate** from the sales suggestions, double-checked, and never hidden by them. One-business-day
  target (A4, company convention); the FDA's 15-day clock for serious, unexpected events starts at Day 0, when the
  company (the rep) first hears it (21 CFR 314.80, S013), and the queue shows both dates.
- The rep **confirms** each record. A free compliance keyword check coaches the rep when a note records a patient's
  access status, a comparison, a meal or a promise (A45); it never blocks and never touches the safety result.
- No access help steered by prescribing volume (OIG, A2); no new marketing messages (MLR-approved materials only);
  managers never read a rep's notes and never see a rep ranking.
- Veeva and IQVIA already ship field AI (S047–S050, S087): the need is proven. *"We built the part nobody shows: how
  you know it's right."*

## 8. Recommendation, limits and the close (1:30) · Kira

- **Ask:** run PFNA in pilot vs matched control territories for two quarters. Measure days from first mention to
  therapy start, NBRx before and after across both groups (difference-in-differences), share of safety reports
  reaching drug safety within one business day, and rep minutes saved.
- **Gates set in advance:** no safety misses on the audit; a blind human review of a sample of answer keys and notes;
  the eval gate blocks any change that lowers a score (A29).
- **Limits, said plainly:** fictional data written and graded by the same model family; one brand; 105 held-out cases
  (8 distinct safety events); dollars are list-price estimates; safety cases over-represented on purpose (about 1% of
  real notes, A35).
- **The close (the only one):** *"One conversation. By the time our rep reached the car, drug safety had the report,
  the access team had the appeal, leadership had it on the map, and brand had it in the quarter's story. Four cents a
  note, every quote checkable, every side effect routed. A two-quarter pilot tells us how many more patients it gets
  to therapy."*

---

## Q&A prep (5 minutes; mentor and instructor)

| Likely question | Short answer |
|---|---|
| Is the data real? | No, fictional by design (real notes are confidential); the mentor approved it. The scenarios follow sourced industry practice (125 sources in the register, 59 with a publication date). How every note was made and checked: `HOW_THE_DATA_WAS_MADE.md`. |
| How did you get $388k? | List price × expected cycles: 62.8% finish 39 cycles, 19.7% stop early after about 4.5. Anyone who stops for another reason counts as 0, so it's a lower bound on cycles, but at list price, before rebates. $100k is the conservative scenario. |
| Is that net revenue? The 18% is a 90-day number. | No: list price (WAC), before gross-to-net, so net is lower. And yes, 18% is 90-day abandonment applied per open issue (A19); many issues are older than 90 days. That's why it's a range and "a sized opportunity for a pilot to test", not a forecast. |
| Why is revenue at risk a range? | 21 issues are known open (handed to the access contact, or the office says still open); 9 more have no update or an unclear one. Missing history stays unknown, so the 9 widen the range instead of counting as losses. |
| Does it move if you rerun the AI? | Yes. On identical notes an earlier rerun moved open issues 21 → 26. That's run-to-run variation in the topic tags, and why every dollar figure is labelled an estimate. |
| Your notes say "the patient got her first fill". Isn't that patient-level PA status in the CRM? | Yes, and compliance would flag it. The rep only asked whether the office still needs help; the office volunteered it. The Rep Assistant now coaches office-level wording with a free compliance check (A45, fires on 10 of 292 notes, all this pattern). In production the CRM stays office-level and status comes from an FRM case-closed event, behind the hub wall. |
| Do you steer access help to big prescribers? | No. Every open issue goes to the access team whatever the doctor prescribes; there are no access counts or dollars per segment and no prescription volumes next to access issues (OIG inducement concern, A2). |
| Why are territories near goal? Is 97% a result? | No: goals are illustrative, a fictional forecast split by market potential and recalibrated so attainment sits around 100% with spread, like a working IC plan. We show the mechanics, not a performance finding. |
| Did the AI improve outcomes? | We don't claim that. We measure decisions it makes correctly; outcomes need the pilot. |
| No safety misses: is it perfect? | No. 16 cases are 8 distinct events, so recall is likely above about two in three, not perfect, and some keyword rules were added after the H032 miss (A24). The pilot gate is no misses on the audit, measured continuously. |
| Why does an off-label question not go to drug safety? | In the US an unsolicited off-label question with no patient event is a Medical Information request (safety rules v4, A46). With a patient event, or beside any safety words, it still flags. EU-aligned SOPs may differ, so it's marked Proposed. |
| What's Day 0 and Day 15 on the safety card? | Day 0 is when the company first knew: the day the rep heard it. Day 15 is the FDA deadline for serious, unexpected events (21 CFR 314.80, S013). Cards with serious-outcome words (hospital, ER, death) sort first; the AI doesn't judge seriousness. A patient is identifiable from any detail (age, sex, that the doctor knows them); no name needed. |
| Does a real quote prove the finding is right? | No. Code proves the quote is really in the note (ignoring capitals and spacing). Whether it supports the finding is checked by the answer keys in evaluation and by a person. |
| Is v15 better than v13? | Not measurably on pass rate: on the same corrected keys v13 scores 104/105 and v15 102/105. We kept v15 because the main assistant alone then caught every safety case (v13 needed the second check for one). |
| Isn't your held-out set used up? | Partly, and we say so. The official score is the first run on frozen keys (100/105). The v15 fix was prompted by a held-out miss, so v15's 102/105 is not blind; a clean re-test needs new held-out cases. |
| The same Claude writes the notes, the keys and takes the test: circular? | Same model family, yes. What limits it: answer keys reviewed by a person, an independent review agent and a human sign-off on the notes, code checks, and a keyword-rule baseline. Next step: a blind human review of a sample of keys; only real notes in a pilot settle it. |
| Why not have a person review every note? | The mentor said no company can. Drug safety sees every flag; records go to a person only when the rep flags a problem or the AI fails. A real pilot would add a random audit to measure what auto-accept misses. |
| What if the AI is down? | The record is marked incomplete and goes to drug safety. It's never treated as "no action" (tested, including when the AI client cannot even start). |
| Could a rep be monitored or ranked? | Ratings are private; managers see territory totals only; no rep ranking. |
| Cost at scale? | About $0.037 per brief at API prices (`docs/NUMBERS.md`). |
| How is this different from Veeva's agents? | Same need; we show the evaluation method, evidence checking, speaker integrity and open items tracked across months. Vendor-neutral. |
| Can I re-run it? | Yes: clone, README quick start, run `notebooks/PFNA_walkthrough.ipynb`. Free, under a minute. |

## Talking points: how we made the data and the leadership view realistic (added 2026-12-10)
Use in section 2 (apps), 4 (impact) or Q&A. Each point: what was unrealistic, what we changed, the source.

- **App name.** The back office app is now **Field Insights Hub** (was "Command Center"; professor's feedback).
- **Brand data follows Kisqali's real direction** (designed in brand_v4; current set brand_v5). Before: TRx went up 2.6x in five months while new
  patients fell, which no real brand does. Now each doctor's patients build up from the Sept 2024 adjuvant approval
  (S001) on therapy for up to 3 years (S009, S039): new patients level off at ~56% of new CDK4/6 starts (Novartis
  claims above 60% in the US, S084) while TRx keeps rising ~+32% Jan to Jun (design targets on the build's true counts; quote the screen numbers below). Novartis's global sales (all settings,
  direction only) were still growing in early 2026 but more slowly (S083). On the demo screen (Jun 30, Jan-May
  published; approved_v5, 9 reps) TRx reads +18% (Apr–May vs Jan–Feb); Kisqali new patients +16% while CDK4/6 new
  patients grew 21%, so new-patient share slipped 2 pts to 54% (55% year to date): June data is not out yet. The build
  fails if the data leaves these bands. Researched by our researcher agent; US prescription counts are not public,
  so we match direction and size, not exact numbers (A13).
- **Looks like syndicated data.** Values are projected estimates with decimals (e.g. 3.4 TRx), like IQVIA
  prescriber data (S026); carton shipments stay whole numbers.
- **Competitor shown the way reps really see it.** Kisqali next to abemaciclib and the CDK4/6 total per doctor
  (mentor: reps see the class view, A9; the mentor's Dec 2 review). Generic name, context only, never for comparisons.
- **Field leadership screen built on what leaders actually track** (research S085-S088): NBRx attainment vs goal
  (drives incentive pay, S025), share, TRx trend, reach and call-plan adherence (leading indicators), access
  starts at risk in dollars, safety reports forwarded on time, assistant adoption. Time to first fill and PA
  approval are left off on purpose: that is hub data walled off from sales.
- **Reach was 100%, now 78-85%.** Our first call plan only listed doctors who appear in the notes, and every one
  got a call each quarter, so coverage could never drop. Real target lists include doctors a rep does not reach;
  we added never-noted target doctors with occasional calls (ctx_v2, assumption A#T9/A#C7). Call-plan adherence
  is now 70-80%.
- **Known limits to say out loud** (brand_v4 MANIFEST): metastatic use left out (real counts mix both); volume per
  doctor is an assumption; specialty-pharmacy under-capture not modeled; monthly only.
- **Territory attainment chart and adoption segments (proposed, A37).** Managers compare territories against goal
  because incentive pay runs on territory goals (S025). In industry, doctors are ranked into deciles by prescription
  volume and share (S032, S091), segment lists are traditionally rebuilt once or twice a year (S090), and marketing
  builds adopter segments while sales operations builds call plans (S091). We show a simple, explainable version
  instead of clustering (our judgement: about 115 prescribers, 105 with data, are too few for stable clusters; HCP ranking is out of v1 scope).
  Competitor: abemaciclib is the only other CDK4/6 inhibitor in adjuvant use; palbociclib has no early-breast-cancer
  indication (S089). Verzenio dates and duration: check the label before quoting (not yet in the register). Demo line, as of June 30: read the territory with the most
  "uses both / mainly abemaciclib" doctors off the attainment screen (the old "Central 17 of 25" line was from the
  3-rep data). Every target doctor now has syndicated-style data (incl. never-noted targets, as in real data);
  10 prescribers are "not reported" and shown as unknown, not zero.
