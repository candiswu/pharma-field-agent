# Final presentation outline (20 minutes + 5 minutes Q&A): class Mon Dec 14, Johnson & Johnson Tue Dec 15

Draft by Kira, Dec 4; cut from 35 to 20 minutes on Dec 10 to match the course deliverable. The instructor and the
mentor will both be in the room. Every number comes from `docs/NUMBERS.md` (`python scripts/numbers_sheet.py`):
re-run it before building slides and again the night before. All data is fictional; every dollar is a labeled
estimate (A10). The same story in writing: `docs/deliverables/EXEC_MEMO.md`; on one slide:
`docs/deliverables/one_slider.html`.

Rule from `docs/BUSINESS_CASE.md`: each section answers **who** uses it, **what decision** changes and **which metric
the company already tracks** moves. The instructor always asks why it matters for the business, so impact comes
**before** the evaluation, and the talk ends on a recommendation, not on limits.

Time plan: 19 minutes of content plus 1 minute of buffer for the live demo. If the demo runs long, cut section 7.

| # | Section | Time | Ends at | Speaker |
|---|---|---|---|---|
| 1 | The problem, in dollars | 2:00 | 2:00 | |
| 2 | Who uses it: two apps, one engine | 1:30 | 3:30 | |
| 3 | Live demo: one note, end to end | 5:30 | 9:00 | |
| 4 | Business impact | 3:00 | 12:00 | |
| 5 | How we know it is right | 3:00 | 15:00 | |
| 6 | Why compliance can say yes | 1:30 | 16:30 | |
| 7 | What exists already, and what we add | 1:00 | 17:30 | |
| 8 | Recommendation: a controlled pilot, and our limits | 1:30 | 19:00 | |
| | Buffer | 1:00 | 20:00 | |

---

## 1. The problem, in dollars (2:00)

- A rep's call note holds three kinds of value that get lost: **promises to follow up**, **access problems** (a prior
  authorization stuck, a pharmacy hold), and **possible side effects** that the company must collect and report.
- One adjuvant Kisqali patient is worth about **$388,000** at list price over the course of treatment, a lower
  bound: $15,280 per 4-week cycle (Novartis's published list price, S094) × 25.4 expected cycles (S064, S065).
- About **18%** of approved oral cancer prescriptions were abandoned within 90 days (S066: all oral oncology drugs,
  2014-15). Applied to each open access issue (our assumption, A19), that is about **$69,840 at risk** per issue.
- One-line pitch: *PFNA turns a rep's note into a private, evidence-cited plan, routes possible side effects to drug
  safety the same day, and shows leaders where access issues put patients at risk, without anyone reading a rep's
  notes.*

## 2. Who uses it: two apps, one engine (1:30)

The rep tool and the management view must never be in one place (reps compete for incentive pay), so they are
separate apps with separate logins. One slide, one table; point at the firewall.

| App | User | Decision it changes | Metric they already track |
|---|---|---|---|
| Rep Assistant | One rep, own call plan only | What to bring and resolve next visit; who handles a request | Open follow-ups |
| Field Insights Hub: field leadership | District and regional managers | Where to coach and send access support first | NBRx vs goal, access issues at risk |
| Field Insights Hub: drug-safety queue | Drug safety intake | Is the field report complete and on time | Reports forwarded within 24 h |
| Field Insights Hub: brand insights | Brand team, insights & analytics | Which themes and doctor segments need action | Field themes; new-patient share by segment |

## 3. Live demo: one note, end to end (5:30)

**The script to present is `docs/worklog/2026-12-11_demo_script.md`** (Candis, SPEC v1.29–v1.30: three acts, the
rep's Monday on Apr 13, a live call on Jun 29, the Hub the same minute; word-for-word version beside it). The five
stops below are the earlier short path (`docs/worklog/2026-12-04_demo_walkthrough.md`), kept as a backup:

1. **Rep, Today:** safety banner and to-dos; click the doctor → visit prep with **3 talking points** → "open the
   evidence". (1:00)
2. **Add a call record:** paste the nurse note (prior authorization + a new rash). The AI reads it in about 15 s;
   talk over the wait: "it only sees what was logged before now". (1:15)
3. **Rep confirms:** the nurse said it, not the doctor → **Confirm and submit** → next steps appear. (1:00)
4. **Field Insights Hub, Safety queue:** the rash is already there with a 24-hour target and the missing case
   details, before the rep confirmed. (1:00)
5. **Overview:** revenue at risk, value protected, "What to act on". Hand off to section 4 from this screen. (1:15)

Backup if the live call fails: the note shows "Incomplete" and still goes to drug safety. Say that's the design:
a failure never becomes "no action". Then show a saved result.

## 4. Business impact (3:00)

Start from the Overview screen the demo ended on.

| Number | Value | Who acts on it |
|---|---|---|
| Open or unknown access issues (Jun 30) | 30 | Field leadership |
| Revenue at risk | **$2,095,200** | Send access support to the top territories first |
| Value protected (8 issues the office reports resolved) | **$558,720** (estimate, not proof of causation) | Leadership, brand |
| Same two at the conservative $100k per patient | $540,000 at risk · $144,000 protected | Sensitivity |
| Safety flags forwarded within 24 h | 11 of 17 (the queue shows the 6 not forwarded on time) | Drug safety |
| Cost per brief (API-equivalent) | **$0.037**, median 6.4 s | Platform team (slide; the AI operations page was removed from the demo app) |

- How we counted: each access problem counts **once**. A follow-up about the same problem doesn't add dollars. An
  office note saying "it's handled" never resolves issues with different topics: we don't guess which one it meant.
- The line that lands: about **4 cents** per brief against about **$70,000** at risk per stalled patient.
- Never claim PFNA raised prescriptions. Synthetic data can't show that (BUSINESS_CASE §7). That is what the pilot
  in section 8 is for.

## 5. How we know it is right (3:00)

- **Method, in one sentence:** answer keys written and frozen (git tag) **before** the runs; prompt examples and
  tuning use the dev doctors only; the held-out doctors are kept for grading.
- **Headline (official, first run on the frozen keys, prompt v13):** held-out **100/105** pass all automatic checks
  (95% interval about 89-98%). Dev **126/126**. Show the bar chart.
- **Against simple rules** (same cases, same corrected key): AI **102/105** (prompt v15) vs keyword rules **61/105**;
  open items before a visit **21/21** vs **11/21**.
- **How we got there, honestly (say this before anyone asks):** reviewing the first run's 5 failures, 4 were errors
  in our own answer key, corrected with reasons (`eval/answers/CHANGELOG.md`); all 4 corrections went the model's
  way, which is why 100/105 stays the official number. The fifth was a real safety miss (H032). We fixed that pattern
  in v15 using dev examples, but the fix was prompted by a held-out miss, so v15's 102/105 is not a blind test. A
  clean test of v15 needs new held-out cases.
- **Safety:** no misses on 16 positives in either set (main assistant OR second check); these are 8 distinct events (each scored after the call and pre-call), so the 95% lower bound is about 63%.
  The story: H032, "a lot of fatigue with CDK4/6 inhibitors". In the v13 run the main assistant missed it in a
  pre-call brief; the second check caught it. That's why we have two. Caveat: some lay-language keyword rules were
  written after that miss was known (A24).
- One sentence on the 3 v15 failures: promised materials logged as a general follow-up, one unneeded follow-up,
  and one skipped clarification of a conflicting coverage status. Details in Q&A if asked.

## 6. Why compliance can say yes (1:30)

- Safety is **separate** from the sales suggestions, double-checked, and never hidden by them. 24-hour target
  (A4, company convention, not regulation).
- The rep **confirms** each record. Every safety flag goes straight to drug safety; a record is held back from
  reports only when the rep says something is wrong or the AI produced no usable tags (A36).
- No new marketing messages (approved MLR materials only). Managers never read a rep's notes and never see a rep
  ranking.

## 7. What exists already, and what we add (1:00)

- Veeva and IQVIA already ship pre-call and field AI (S047–S050, S087); Aktana is a next-best-action vendor (S051).
  The market wants this.
- Pitch line: *"Veeva and IQVIA proved the industry wants this. We built the part nobody shows: how you know it's
  right."*

## 8. Recommendation: a controlled pilot, and our limits (1:30)

- **Ask:** run PFNA in pilot vs matched control territories for two quarters. Measure days from first mention to
  therapy start, NBRx before and after across both groups (difference-in-differences), share of safety reports
  within 24 h, and rep minutes saved.
- **Gates set in advance:** no safety misses on the audit; held-out pass rate does not drop by more than the gate
  allows (A29); the eval gate blocks any change that lowers a score.
- **Limits, said plainly:** fictional data, one brand, 105 held-out cases, dollars are list-price estimates,
  safety cases over-represented on purpose (about 1% of real notes, A35).
- Close: *"4 cents a brief, every quote checkable, every side effect routed. The pilot tells us how many patients
  it gets to therapy."*

---

## Q&A prep (5 minutes; mentor and instructor)

| Likely question | Short answer |
|---|---|
| Is the data real? | No, it's fictional by design. The mentor approved it. The scenarios follow sourced industry practice (125 sources in the register, 59 with a publication date). How every note was made and checked: `HOW_THE_DATA_WAS_MADE.md`. |
| How did you get $388k? | List price × expected cycles: 62.8% finish 39 cycles, 19.7% stop early after about 4.5. Anyone who stops for another reason counts as 0, so it's a lower bound. $100k is the conservative scenario. |
| Did the AI improve outcomes? | We don't claim that. We measure decisions it makes correctly; outcomes need the pilot. |
| No safety misses: is it perfect? | No. No misses on 16 positives (8 distinct events) shows recall is likely above about two in three, not that it is perfect, and some keyword rules were added after the H032 miss (A24). That's why the pilot gate is no misses on the audit, measured continuously. |
| Does a real quote prove the finding is right? | No. Code proves the quote is really in the note (ignoring capitals and spacing). Whether it supports the finding is checked by the answer keys in evaluation and by a person in review. |
| Is v15 better than v13? | Not measurably on pass rate: on the same corrected keys v13 scores 104/105 and v15 102/105. We kept v15 because the main assistant alone then caught every safety case (v13 needed the second check for one). |
| Isn't your held-out set used up? | Partly, and we say so. The official score is the first run on frozen keys (100/105). The v15 fix was prompted by a held-out miss, so v15's 102/105 is not blind; a clean re-test needs new held-out cases. |
| The same Claude writes the notes, reviews them and takes the test: circular? | Same model family, yes. What breaks the loop: answer keys reviewed by a person, an independent review agent and a human sign-off on the notes, code checks, and a keyword-rule baseline. Only real notes in a pilot settle it. |
| Why not have a person review every note? | The mentor said no company can. Drug safety sees every flag; records go to a person only when the rep flags a problem or the AI fails. A real pilot would add a 1-in-10 random audit to measure what auto-accept misses. |
| What if the AI is down? | The record is marked incomplete and goes to review and drug safety. It's never treated as "no action" (tested, including when the AI client cannot even start). |
| Why two safety checks? | A commercial assistant alone can miss a vague remark (H032). The second check doesn't depend on it. |
| Could a rep be monitored or ranked? | Ratings are private; managers see territory totals only; no rep ranking. |
| What were the held-out failures? | v13 (first run): 5, of which 4 turned out to be answer-key errors and 1 a safety miss the second check caught. v15: 3 action choices (promised materials logged as a general follow-up, an unneeded follow-up, a skipped clarification); no safety misses. |
| Cost at scale? | About $0.037 per brief at API prices (`docs/NUMBERS.md`); the AI operations page was taken out of the demo app, so show it on a slide. |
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
