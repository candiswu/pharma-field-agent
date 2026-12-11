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
- One adjuvant Kisqali patient is worth about **$386,000** at list price over the course of treatment, a lower
  bound: $15,200 per cycle × 25.4 expected cycles (S012, S064, S065).
- About **18%** of new oral cancer prescriptions are never filled (S066). So each open access issue is about
  **$69,480 at risk**.
- One-line pitch: *PFNA turns a rep's note into a private, evidence-cited plan, routes possible side effects to drug
  safety the same day, and shows leaders where access issues put patients at risk, without anyone reading a rep's
  notes.*

## 2. Who uses it: two apps, one engine (1:30)

The rep tool and the management view must never be in one place (reps compete for incentive pay), so they are
separate apps with separate logins. One slide, one table; point at the firewall.

| App | User | Decision it changes | Metric they already track |
|---|---|---|---|
| Rep Assistant | One rep, own call plan only | What to bring and resolve next visit; who handles a request | Open follow-ups |
| Command Center: field leadership | District and regional managers | Where to send access support first | Revenue vs goal, time to therapy |
| Command Center: drug-safety queue | Drug safety intake | Is the field report complete and on time | Reports forwarded within 24 h |
| Command Center: brand insights, AI ops | Brand team; commercial ops / IT | Which themes need action; whether to scale | Field themes; cost per brief |

## 3. Live demo: one note, end to end (5:30)

Follow `docs/worklog/2026-12-04_demo_walkthrough.md` (reset the demo first). Short path, five stops:

1. **Rep, Today:** safety banner and to-dos; click the doctor → visit prep with **3 talking points** → "open the
   evidence". (1:00)
2. **Add a call record:** paste the nurse note (prior authorization + a new rash). The AI reads it in about 15 s;
   talk over the wait: "it only sees what was logged before now". (1:15)
3. **Rep confirms:** the nurse said it, not the doctor → **Confirm and submit** → next steps appear. (1:00)
4. **Command Center, Safety queue:** the rash is already there with a 24-hour target and the missing case
   details, before the rep confirmed. (1:00)
5. **Overview:** revenue at risk, value protected, "What to act on". Hand off to section 4 from this screen. (1:15)

Backup if the live call fails: the note shows "Incomplete" and still goes to drug safety. Say that's the design:
a failure never becomes "no action". Then show a saved result.

## 4. Business impact (3:00)

Start from the Overview screen the demo ended on.

| Number | Value | Who acts on it |
|---|---|---|
| Open or unknown access issues (Jun 30) | 11 | Field leadership |
| Revenue at risk | **$764,280** | Send access support to the top territories first |
| Value protected (issues the office reports resolved) | **$208,440** (estimate, not proof of causation) | Leadership, brand |
| Same two at the conservative $100k per patient | $198,000 at risk · $54,000 protected | Sensitivity |
| Safety items forwarded within 24 h | 7 of 10 (the queue shows the 3 late ones) | Drug safety |
| Cost per brief (API-equivalent) | **$0.037**, median 6.3 s | AI operations |

- How we counted: each access problem counts **once**. A follow-up about the same problem doesn't add dollars.
- The line that lands: about **4 cents** per brief against about **$69,000** at risk per stalled patient.
- Never claim PFNA raised prescriptions. Synthetic data can't show that (BUSINESS_CASE §7). That is what the pilot
  in section 8 is for.

## 5. How we know it is right (3:00)

- **Method, in one sentence:** answer keys written **before** the runs; 13 held-out doctors the model was never
  tuned on, frozen with a git tag, run **once**.
- **Headline:** held-out **74/80** pass every check vs keyword rules **46/80** (95% ranges 85–97% vs 47–68%, no
  overlap). Open items before a visit: **16/16** vs **8/16**. Show the bar chart from the notebook.
- Speaker kept 80/80; every quote checked word for word; no record that doesn't exist was ever cited.
- **Safety:** main assistant 9/10, with the second check **10/10**. The story: H032, "a lot of fatigue with CDK4/6
  inhibitors". The main assistant missed it in a brief; the second check caught it. That's why we have two.
- One sentence on the 6 failures: two cautious safety over-calls, one wrong handler, one skipped clarification, one
  extra action, and the H032 miss. Details in Q&A if asked.

## 6. Why compliance can say yes (1:30)

- Safety is **separate** from the sales suggestions, double-checked, and never hidden by them. 24-hour target
  (A4, company convention, not regulation).
- The rep **confirms** each record. A person reviews only what needs it: safety flags, failures, rep-flagged
  records and a 1-in-10 random audit (A36).
- No new marketing messages (approved MLR materials only). Managers never read a rep's notes and never see a rep
  ranking.

## 7. What exists already, and what we add (1:00)

- Veeva, IQVIA and Aktana already ship pre-call and note AI (S047–S051). The market wants this.
- Pitch line: *"Veeva and IQVIA proved the industry wants this. We built the part nobody shows: how you know it's
  right."*

## 8. Recommendation: a controlled pilot, and our limits (1:30)

- **Ask:** run PFNA in pilot vs matched control territories for two quarters. Measure days from first mention to
  therapy start, NBRx before and after across both groups (difference-in-differences), share of safety reports
  within 24 h, and rep minutes saved.
- **Gates set in advance:** safety recall stays 100% on the audit; held-out pass rate at or above 92.5%; the eval
  gate blocks any change that lowers a score.
- **Limits, said plainly:** fictional data, one brand, 80 held-out cases, dollars are list-price estimates,
  safety cases over-represented on purpose (about 1% of real notes, A35).
- Close: *"4 cents a brief, every quote checkable, every side effect routed. The pilot tells us how many patients
  it gets to therapy."*

---

## Q&A prep (5 minutes; mentor and instructor)

| Likely question | Short answer |
|---|---|
| Is the data real? | No, it's fictional by design. The mentor approved it. The scenarios follow sourced industry practice (84 dated sources in the register). |
| How did you get $386k? | List price × expected cycles: 62.8% finish 39 cycles, 19.7% stop early after about 4.5. Anyone who stops for another reason counts as 0, so it's a lower bound. $100k is the conservative scenario. |
| Did the AI improve outcomes? | We don't claim that. We measure decisions it makes correctly; outcomes need the pilot. |
| 10 of 10 on safety: is it perfect? | No. With 10 cases, it shows recall is very likely above about 72%. That's why the pilot gate is a 100% recall on the audit, measured continuously. |
| Why not have a person review every note? | The mentor said no company can. We use risk-based review plus a 1-in-10 audit that measures what auto-accept misses. |
| What if the AI is down? | The record is marked incomplete and goes to review and drug safety. It's never treated as "no action". |
| Why two safety checks? | A commercial assistant alone can miss a vague remark (H032). The second check doesn't depend on it. |
| Could a rep be monitored or ranked? | Ratings are private; managers see territory totals only; no rep ranking. |
| What were the 6 held-out failures? | Two safe-side safety over-calls, one wrong handler (the unconfirmed "clinical educator" route), one skipped clarification, one extra action, one safety miss the second check caught. |
| Cost at scale? | About $0.037 per brief at API prices; shown live on the AI operations page. |
| How is this different from Veeva's agents? | Same need; we show the evaluation method, evidence checking, speaker integrity and open items tracked across months. Vendor-neutral. |
| Can I re-run it? | Yes: clone, README quick start, run `notebooks/PFNA_walkthrough.ipynb`. Free, under a minute. |
