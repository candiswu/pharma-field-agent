# Final presentation outline (35 minutes, Dec 15; same format for the Dec 7 update)

Draft by Kira, Dec 4. Every number comes from `docs/NUMBERS.md` (`python scripts/numbers_sheet.py`): re-run it
before building slides and again the night before. All data is fictional; every dollar is a labeled estimate (A10).
Rule from `docs/BUSINESS_CASE.md`: each section answers **who** uses it, **what decision** changes and **which metric
the company already tracks** moves.

Time plan: 32 minutes of content, plus 3 minutes of buffer for the live demo. Q&A prep is at the end. Speaker column
to fill in with Candis.

| # | Section | Min | Speaker |
|---|---|---|---|
| 1 | The problem, in dollars | 3 | |
| 2 | Who uses it: two apps, one engine | 3 | |
| 3 | Live demo: one note, end to end | 8 | |
| 4 | How we know it is right | 6 | |
| 5 | Business impact | 5 | |
| 6 | Why compliance can say yes | 3 | |
| 7 | What exists already, and what we add | 2 | |
| 8 | Limits and what a real pilot would measure | 2 | |

---

## 1. The problem, in dollars (3 min)

- A rep's call note holds three kinds of value that get lost: **promises to follow up**, **access problems** (a prior
  authorization stuck, a pharmacy hold), and **possible side effects** that the company must collect and report.
- One adjuvant Kisqali patient is worth about **$386,000** at list price over the course of treatment. That's a lower
  bound: $15,200 per cycle × 25.4 expected cycles (S012, S064, S065).
- When access stalls, about **18%** of patients never start (S066). So each open access issue is about **$69,480 at
  risk**.
- One-line pitch (BUSINESS_CASE §1): *reps forget what they promised and which practices are stuck on access. PFNA
  turns a rep's note into a private, evidence-cited plan, routes possible side effects to drug safety the same day,
  and shows leaders where access issues put patients at risk, without anyone reading a rep's notes.*

## 2. Who uses it: two apps, one engine (3 min)

The professor said the rep tool and the management view must never be in one place, so they're separate apps.

| App | User | Decision it changes | Metric they already track |
|---|---|---|---|
| Rep Assistant | One rep, own call plan only | What to bring and resolve on the next visit; who should handle a request | Open follow-ups, call quality |
| Command Center: Overview / Field leadership | District and regional managers | Where to send access support first | Revenue at risk vs goal, time to therapy |
| Command Center: Drug-safety queue | Drug safety intake | Is the field report complete and on time | Reports forwarded within 24 h |
| Command Center: Brand insights | Brand and insights team | Which access, education and competitor themes need action | Field themes by region |
| Command Center: AI operations | Commercial ops and IT | Whether to scale, at what cost | Cost per brief, quality over time |

Slide visual: the two-app diagram (`docs/diagrams/`), with the firewall between them.

## 3. Live demo: one note, end to end (8 min)

Follow `docs/worklog/2026-12-04_demo_walkthrough.md` (reset the demo first). Short path:

1. **Rep, Today:** safety banner, to-dos; click the doctor → visit prep with **3 talking points** → "open the
   evidence".
2. **Add a call record:** type the nurse note (prior authorization + a new rash). The AI reads it in about 15 s.
3. **Rep confirms:** shows how the AI read it (the nurse said it, not the doctor) → **Confirm and submit** → next steps
   appear. Drug safety already has the rash, before the rep confirms.
4. **Command Center, Safety queue:** the item is listed with a 24-hour target and the missing case details.
5. **Field data review:** a person checks it, because it has a safety flag. Routine notes are auto-accepted.
6. **Overview:** call records, safety items, revenue at risk, value protected, "What to act on".

Backup if the live call fails: the note shows "Incomplete" and still goes to drug safety. Say that's the design:
a failure never becomes "no action". Then show a saved result.

## 4. How we know it is right (6 min)

- **Method:** reviewed answer keys written **before** the runs. The held-out set is 13 doctors the assistant was never
  tuned on, frozen with a git tag, and run **once**. The dev set is for tuning.
- **Headline:** held-out **74/80** cases pass every automatic check. Simple keyword rules pass **46/80** on the
  same cases. Pre-call open items with the right status: AI **16/16** vs rules **8/16**.
- **Never** put words in the wrong person's mouth (speaker kept 80/80). **Never** cited a record that doesn't exist;
  every quote is checked word for word.
- **Safety:** two independent checks, the main assistant plus a separate keyword-and-small-model screen. Together they
  caught **10 of 10** held-out safety cases. The story to tell: H032, a vague remark about "a lot of fatigue with
  CDK4/6 inhibitors". The main assistant missed it and the second check caught it. That's why we have two.
- **The 6 failures, honestly** (`docs/worklog/2026-12-04_heldout_results.md`): two cautious over-calls on safety
  (both still go to drug safety), one wrong handler, one extra action, one skipped clarification, and the one safety
  miss that the second check caught.
- **Data quality:** an automatic data check (3,433 checks, 0 errors) runs with every test. It caught two duplicate
  doctor names, which were fixed at the source.

## 5. Business impact (5 min)

| Number | Value | Who acts on it |
|---|---|---|
| Open or unknown access issues (Jun 30) | 11 | Field leadership |
| Revenue at risk | **$764,280** | Send access support to the top territories first |
| Value protected (issues the office reports resolved) | **$208,440** (estimate, not proof of causation) | Leadership, brand |
| Same two figures at the conservative $100k per patient | $198,000 at risk · $54,000 protected | Sensitivity |
| Safety items forwarded within 24 h | 7 of 10 (the queue shows the 3 late ones) | Drug safety |
| Cost per brief (API-equivalent) | **$0.037**, median 6.3 s | AI operations |

- Say how we counted: each access problem counts **once**. A follow-up about the same problem doesn't add dollars.
- The comparison that lands: about **4 cents** per brief against about **$69k** at risk per stalled patient.
- Never claim PFNA raised prescriptions. Synthetic data can't show that (BUSINESS_CASE §7).

## 6. Why compliance can say yes (3 min)

- The safety result is **separate** from the sales suggestions and is never hidden by them. Possible side effects go
  to drug safety right away, with a 24-hour target (A4, confirmed by the mentor).
- The rep **confirms** the call record. They were there, so they validate it (mentor, Dec 4).
- A person reviews only what needs it: uncertain records, safety flags, records the rep flagged, and a 1-in-10 random
  audit (A36). The rest is auto-accepted.
- No new marketing messages: the assistant only points to approved (MLR) materials. It isn't trained on notes.
  Managers never read a rep's notes and never see a rep ranking.
- Context: in real field notes about 1% carry a safety signal (mentor, A35). Our test data has more on purpose,
  to test the hard cases.

## 7. What exists already, and what we add (2 min)

- Veeva, IQVIA and Aktana already ship pre-call and note AI (S047–S051). The market wants this.
- Our contribution (BUSINESS_CASE §5b): **proof, not claims** (held-out evaluation, a rule baseline, an eval gate),
  **evidence and speaker integrity**, **open items tracked across months**, and **field voice turned into brand
  decisions**.
- Pitch line: *"Veeva and IQVIA proved the industry wants this. We built the part nobody shows: how you know it's
  right."*

## 8. Limits and what a real pilot would measure (2 min)

- Limits: fictional data, one brand, a SQLite demo instead of the company CRM, and dollar estimates.
- A real pilot: pilot vs control territories; days from first mention to therapy start; new-patient prescriptions
  (NBRx) compared before and after across the two groups (difference-in-differences); share of field safety reports
  within 24 h; rep minutes saved.
- Next improvements, tuned on dev and proven on a **new** held-out set: keep side-effect remarks in later briefs, and
  drop the unconfirmed "clinical educator" route.

---

## Q&A prep

| Likely question | Short answer |
|---|---|
| Is the data real? | No, it's fictional by design. The mentor approved it. The scenarios follow sourced industry practice (source register S001–S071). |
| How did you get $386k? | List price × expected cycles: 62.8% finish 39 cycles, 19.7% stop early after about 4.5. Anyone who stops for another reason counts as 0, so it's a lower bound. $100k is the conservative scenario. |
| Did the AI improve outcomes? | We don't claim that. We measure decisions the AI makes correctly; outcomes need the pilot in §8. |
| Why not have a person review every note? | The mentor said no company can. We use risk-based review plus a 1-in-10 audit that measures what auto-accept misses. |
| What if the AI is down? | The record is marked incomplete and goes to review and drug safety. It's never treated as "no action". |
| Why two safety checks? | A commercial assistant alone can miss a vague remark (H032). The second check doesn't depend on it. |
| Could a rep game it or be monitored? | Ratings are private; managers see territory totals only; no rep ranking. |
| Cost at scale? | About $0.037 per brief at API prices. Cost and speed are shown live on the AI operations page. |
