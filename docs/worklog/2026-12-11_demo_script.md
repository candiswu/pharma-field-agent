# Live demo script (final presentation, Mon Dec 14)

Three personas, one story: a rep misses a safety report, the assistant catches it, the rep logs a
new call by voice, and leadership and drug safety see the result. About 6 minutes.

## Before class (laptop, not the cloud deploy)

1. The record button runs speech-to-text on the laptop, so use the local apps:
   `pip install -r requirements-voice.txt` once (already installed in our shared `.venv`).
   The first recording downloads the ~150 MB speech model: do one test recording at home.
2. Reset the demo CRM so every run starts the same (Hub as `admin_demo` → About → reset button, or
   `PYTHONPATH=src python -c "from pfna import crm; crm.reset()"`).
3. Start both apps (Rep Assistant :8511, Field Insights Hub :8512) in Chrome and allow the microphone.
4. Logins: rep1 for the rep (`.streamlit/secrets.toml.example`); `leader_demo` and `safety_demo` for
   the Hub (`app/command_center/secrets.toml.example`).
5. Budget: each live note costs about $0.04–0.08 of the live-demo budget ($0.60 left on Dec 11).
   That is enough for one rehearsal and the demo. Never raise the limit without Candis.

The demo date defaults to **Monday Apr 13, 2026**. Don't change it.

## 1. Rep (rep1): Today, the safety catch (1.5 min)

- **Today** opens with **Dr. Martin Kowalski** and a red banner: *Safety · overdue by 4 days*.
- Open **Why: safety evidence**. On Apr 8 the nurse said a patient's heart "feels like it's
  racing". The rep logged it but never forwarded it.
- Say: companies require potential safety information to reach drug safety within 1 business day.
  The assistant flagged it the morning after. Without it, this sits in a free-text note.
- Tap **I forwarded it to drug safety**. The banner and the "1 safety" counter go away.

## 2. Rep: Visit prep (1 min)

- **Visit prep** → **Dr. Owen Hartley** (brief prepared Apr 1): recap, open items, talking points
  and questions. Open one **Why** to show that every point quotes the rep's own notes word for word.

## 3. Rep: Log a call by voice (2 min)

- **Log a call** → Dr. Kowalski · *The doctor* · *In person*.
- Tap the **red button** and say (practise it, about 18 seconds):

  > Saw Doctor Kowalski today. He said one of his patients on Kisqali had raised liver enzymes at
  > the last blood test, so he paused the dose. His nurse told me a prior authorization for another
  > patient was denied last week, and she asked for help with the appeal paperwork. I said I'd
  > connect her with our access contact.

- Tap again to stop. The words appear in the note box in about 10 seconds. Fix any word, then
  **Add record**. Show the result: a safety flag (liver enzymes, dose paused), the access next step,
  and who said what (the nurse's request stays the nurse's). **Confirm and submit**.
- If the mic fails, type the same text. If the AI step fails, the page says so plainly and the
  note is still saved: show **Saved calls** instead.

## 4. Leadership (leader_demo): what to act on (1 min)

- **Overview → What to act on**: safety reports past target, then access issues by territory with
  dollars at risk. The dollar estimate is $69,840 per open access issue (18% abandonment × $388K
  lifetime value): see `docs/NUMBERS.md` if asked.
- **Field leadership**: open access issues and follow-through by territory.
- **Brand insights**: top themes. Topics with too few notes, reps or doctors are held back for
  privacy.

- **Brand insights → Which doctors** (segments moved here, Kira Dec 11): Grow is 15 doctors writing 44% of
  CDK4/6 prescriptions, but Kisqali has only 45% of their new patients (all doctors: 55%). Reps hear education
  needs and access barriers: send access support to the 2 open issues (~$140K at risk) and plan education.
  Then the line prescription data alone would miss: Light touch doctors (19% of volume) hold 4 open access issues,
  $279,360 at risk, the most of any segment. Segments are built Jun 15 from Jan–May data and held until the next
  rebuild, like real target lists. Counts only: no doctor listed, reps never see a segment.

## 5. Drug safety (safety_demo, optional): the queue (30 s)

- **Safety queue** for Apr 13. Kowalski has moved to forwarded because the rep tapped the button.
  The note just logged by voice should be there too (check this in the rehearsal: not yet
  tested with a live note). Dr. Victor Nakamura is still *Past target by 4 days*.

## Questions to expect

- *Is the 102/105 real?* Quote **100/105** from the first held-out run, scored with keys frozen
  beforehand. The later 102 used keys that were changed after we saw the outputs.
- *Why only 3 reps?* Enough for the evaluation (the unit is a case). Not enough for territory
  trends: the next step is scaling the Hub data.
