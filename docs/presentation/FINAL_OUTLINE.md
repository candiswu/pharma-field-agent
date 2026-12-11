# Final presentation outline (20 minutes + 5 minutes Q&A, Dec 15)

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
| Field Insights Hub: brand insights, AI ops | Brand team; commercial ops / IT | Which themes need action; whether to scale | Field themes; cost per brief |

## 3. Live demo: one note, end to end (5:30)

Follow `docs/worklog/2026-12-04_demo_walkthrough.md` (reset the demo first). Short path, five stops:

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
| Open or unknown access issues (Jun 30) | 12 | Field leadership |
| Revenue at risk | **$838,080** | Send access support to the top territories first |
| Value protected (7 issues the office reports resolved) | **$488,880** (estimate, not proof of causation) | Leadership, brand |
| Same two at the conservative $100k per patient | $216,000 at risk · $126,000 protected | Sensitivity |
| Safety flags forwarded within 24 h | 10 of 15 (the queue shows the 5 not yet forwarded) | Drug safety |
| Cost per brief (API-equivalent) | **$0.037**, median 6.4 s | AI operations |

- How we counted: each access problem counts **once**. A follow-up about the same problem doesn't add dollars.
- The line that lands: about **4 cents** per brief against about **$70,000** at risk per stalled patient.
- Never claim PFNA raised prescriptions. Synthetic data can't show that (BUSINESS_CASE §7). That is what the pilot
  in section 8 is for.

## 5. How we know it is right (3:00)

- **Method, in one sentence:** answer keys written **before** the runs; held-out doctors the model was never tuned
  on, frozen with a git tag, each prompt version run on them **once**; prompt changes are made on dev only.
- **Headline (prompt v15, approved_v4):** held-out **102/105** pass every check vs keyword rules **61/105** on the
  same cases and key. Open items before a visit: **21/21** vs **11/21**. Dev **126/126**. Show the bar chart.
- **How we got there, honestly:** v13 scored 100/105 on the first held-out run. Reviewing its 5 failures, 4 were
  errors in our own answer key (logged with reasons in `eval/answers/CHANGELOG.md`, re-frozen before the next run);
  the real errors were fixed in the prompt on dev only (v15), and the eval gate passed it (`runs/eval_gate/`).
- **Safety:** no misses on 16 positives in either set (main assistant OR second check). The story: H032, "a lot of
  fatigue with CDK4/6 inhibitors". In the v13 run the main assistant missed it in a pre-call brief; the second check
  caught it. That's why we have two. v15 now catches it on its own.
- One sentence on the 3 v15 failures: promised materials logged as a general follow-up, one unneeded follow-up,
  and one skipped clarification of a conflicting coverage status. Details in Q&A if asked.

## 6. Why compliance can say yes (1:30)

- Safety is **separate** from the sales suggestions, double-checked, and never hidden by them. 24-hour target
  (A4, company convention, not regulation).
- The rep **confirms** each record. A person reviews only what needs it: safety flags, failures, rep-flagged
  records and a 1-in-10 random audit (A36).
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
| Is the data real? | No, it's fictional by design. The mentor approved it. The scenarios follow sourced industry practice (105 sources in the register, 55 with a publication date). How every note was made and checked: `HOW_THE_DATA_WAS_MADE.md`. |
| How did you get $388k? | List price × expected cycles: 62.8% finish 39 cycles, 19.7% stop early after about 4.5. Anyone who stops for another reason counts as 0, so it's a lower bound. $100k is the conservative scenario. |
| Did the AI improve outcomes? | We don't claim that. We measure decisions it makes correctly; outcomes need the pilot. |
| No safety misses: is it perfect? | No. No misses on 16 positives shows recall is likely above about 80%, not that it is perfect. That's why the pilot gate is no misses on the audit, measured continuously. |
| Why not have a person review every note? | The mentor said no company can. We use risk-based review plus a 1-in-10 audit that measures what auto-accept misses. |
| What if the AI is down? | The record is marked incomplete and goes to review and drug safety. It's never treated as "no action". |
| Why two safety checks? | A commercial assistant alone can miss a vague remark (H032). The second check doesn't depend on it. |
| Could a rep be monitored or ranked? | Ratings are private; managers see territory totals only; no rep ranking. |
| What were the held-out failures? | v13 (first run): 5, of which 4 turned out to be answer-key errors and 1 a safety miss the second check caught. v15: 3 action choices (promised materials logged as a general follow-up, an unneeded follow-up, a skipped clarification); no safety misses. |
| Cost at scale? | About $0.037 per brief at API prices; shown live on the AI operations page. |
| How is this different from Veeva's agents? | Same need; we show the evaluation method, evidence checking, speaker integrity and open items tracked across months. Vendor-neutral. |
| Can I re-run it? | Yes: clone, README quick start, run `notebooks/PFNA_walkthrough.ipynb`. Free, under a minute. |

## Talking points: how we made the data and the leadership view realistic (added 2026-12-10)
Use in section 2 (apps), 4 (impact) or Q&A. Each point: what was unrealistic, what we changed, the source.

- **App name.** The back office app is now **Field Insights Hub** (was "Command Center"; professor's feedback).
- **Brand data follows Kisqali's real direction** (brand_v4). Before: TRx went up 2.6x in five months while new
  patients fell, which no real brand does. Now each doctor's patients build up from the Sept 2024 adjuvant approval
  (S001) on therapy for up to 3 years (S009, S039): new patients level off at ~56% of new CDK4/6 starts (Novartis
  claims above 60% in the US, S084) while TRx keeps rising ~+32% Jan to Jun. Novartis's global sales (all settings,
  direction only) were still growing in early 2026 but more slowly (S083). On the demo screen (Jun 30, Jan-May
  published) TRx reads +21% (Apr–May vs Jan–Feb) and new-patient share 54%, flat while CDK4/6 new patients grew
  38% (55% year to date): June data is not out yet. The build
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
  instead of clustering (our judgement: 70 target prescribers, 63 with data, are too few for stable clusters; HCP ranking is out of v1 scope).
  Competitor: abemaciclib is the only other CDK4/6 inhibitor in adjuvant use; palbociclib has no early-breast-cancer
  indication (S089). Verzenio dates and duration: check the label before quoting (not yet in the register). Demo line, as of June 30: "Central has 17 of 25 doctors on
  both drugs or mainly abemaciclib; North is mostly Kisqali-first, so Central is where coaching and medical
  questions go." Every target doctor now has syndicated-style data (incl. never-noted targets, as in real data);
  7 prescribers are "not reported" and shown as unknown, not zero.
