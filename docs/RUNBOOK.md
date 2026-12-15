# Runbook: running PFNA with no Claude (from Sunday, Dec 13, 2026)

Written Dec 12 for Candis and Kira. After Sunday nobody on the team has Claude or Claude Code, so everything here is
done by hand, with commands you can copy. Run every command from the repo folder
(`~/Documents/GitHub/pharma-field-agent`), one app per terminal window.

Key dates: **Mon Dec 14**: final presentation (arrive 6:15 pm, start 7:00). **Tue Dec 15**: J&J lunch-and-learn.
**Dec 16**: the API key stops working.

## 1. What needs what

| Part | Needs | After Dec 16 (no key) |
|---|---|---|
| Both apps: Today, Visit prep, My territory, every Hub page, Safety queue | Nothing paid: they read saved results in `runs/` and the demo CRM | Works |
| **Log a call** (the live AI checks) | Internet, `ANTHROPIC_API_KEY` in `.env`, budget left in `live_demo` | The note is saved as *Incomplete*; the safety check goes to drug safety as "needs a person" |
| Record button (speech to text) | Runs on the laptop; downloads a ~150 MB model on the first recording | Works, offline after the first download |
| Tests, data check, numbers sheet, notebook | Nothing | Works |
| Scripts with `--backend claude-code` | The Claude subscription | **Stopped Dec 13.** The error says what to use instead |
| Scripts with `--backend api` | Key and a budget limit for that phase | Until Dec 16, or with a new key |
| Helper subagents in `.claude/agents/` | Claude Code | Stopped; nothing in the apps uses them |

Proof the stage path works without the subscription (Dec 12): the Dr. Feld call from the demo script ran on the
API in 23 seconds for $0.07: safety flag, next steps, speakers, drug safety report, confirm. The live-demo budget
had $49.48 left after it.

## 2. Start and stop the apps

One-time setup is already done on Candis's laptop (`docs/presentation/DEMO_SCRIPT.md`, "Commands").

Terminal 1, Rep Assistant (http://localhost:8511):

```bash
PYTHONPATH=src .venv/bin/streamlit run app/rep_assistant/Home.py --server.port 8511
```

Terminal 2, Field Insights Hub (http://localhost:8512):

```bash
PYTHONPATH=src .venv/bin/streamlit run app/command_center/Home.py --server.port 8512
```

Stop an app: click its terminal and press `Ctrl-C`. Code changes load only on a fresh start.

Reset the demo CRM (erases live notes, marks, drug safety reports and clicks; brings back the rep's welcome
tour), then reload both browser tabs and sign in again:

```bash
.venv/bin/python scripts/reset_demo.py
```

Or without the terminal: sign in to the Hub as `admin_demo` → sidebar → **Reset demo data** → tick the box → **Reset now**. Only the admin login
sees it (never `rep1`, `safety_demo` or `leader_demo`, so it can't be clicked on stage). Then reload the other tabs and sign in again.

You no longer need to reset after a `git pull` that changes the data: the apps rebuild the demo CRM by themselves
when they start (one "Demo CRM rebuilt" line in the terminal, nothing on screen). Reset by hand to clear live
notes before a rehearsal and before class.

Logins (local demo only): `app/README.md`. The demo uses `rep1`, `safety_demo` and `leader_demo`.

## 3. Rehearsal and backup recording (Sat Dec 12 or Sun Dec 13)

1. Pull and reset: stop both apps, `git switch main && git pull`, start both apps, run the reset, reload the tabs.
2. Check money: `python scripts/budget.py status` (the `live_demo` line must show more than $1 left), and the
   balance on console.anthropic.com → Billing. The local ledger cannot see the real balance.
3. Do one test recording with the microphone (downloads the speech model the first time).
4. **Record the rehearsal with your voice:** press `Cmd-Shift-5` → *Record Entire Screen* (or *Record Selected
   Portion* around Chrome) → *Options* → Microphone: *MacBook Microphone* → *Record*. Stop with the stop button in
   the menu bar. The video is saved on the Desktop (`.mov`).
5. Follow `docs/presentation/DEMO_SCRIPT.md` end to end. One live call costs about $0.07.
6. Keep the video in two places (laptop Desktop and Google Drive or a USB stick). Watch it once: sound, readable
   text, the live call's result visible.
7. Reset again so class starts clean.

## 4. Demo day (Mon Dec 14)

At home, before leaving:
- Stop both apps, `git switch main && git pull`, start both apps, reset, open every page once (the first render of
  each page takes about 4 s).
- Laptop charged, charger packed. The backup video is open in QuickTime and paused on the first frame.

In the room (from 6:15):
- Laptop on power, wifi connected (the live call needs internet; a phone hotspot is the plan B), Do Not Disturb
  on, Slack, mail and notifications closed.
- Start both apps, then reset. Open three Chrome tabs in this order: Rep Assistant (`rep1`, sign in after the
  tour shows), Hub (`safety_demo`), Hub (`leader_demo`, on the Overview). Allow the microphone.
- Don't reload a Hub tab during the demo: a reload signs it out.

## 5. If something goes wrong on stage

| What you see | What to do |
|---|---|
| The live call spins for more than a minute, or shows *Incomplete* | Say: "the AI step failed, and the app does the safe thing: the note is saved and the safety check goes to a person." Then play the backup video from the live call. |
| No wifi | Switch to the phone hotspot. If that fails too, play the backup video. |
| The microphone doesn't pick you up | Type the note: the text is in the demo script, Act 2. |
| A Hub tab shows the sign-in page | You reloaded it. Sign in again (`safety_demo` or `leader_demo`). |
| A page shows a red error box | `Ctrl-C` that app, start it again. If it still fails, stop both, reset, start both. |
| A number differs from the slides | `docs/NUMBERS.md` is the source; the slides came from it. Say so and move on. |

## 6. After Dec 16 (no API key)

- Everything still browses; **Log a call** saves notes as *Incomplete* (the safe behaviour, not a crash).
- A new key: put it in `.env` as `ANTHROPIC_API_KEY=...` (never in code, slides or a shell export), check
  `python scripts/budget.py status`, restart the Rep Assistant.
- Never raise a limit in `config/budget.yaml` without Candis.

## 7. Scripts without Claude

The saved runs in `runs/` are final. You only need these to change the data or re-run the evaluation.

| Script | Free option | Paid option | Note |
|---|---|---|---|
| `generate_notes.py` | `--backend mock` | `--backend api` (phase `generation_smoke` by default, $1.88 left; `--phase generation`, $3.11 left) | Default is `claude-code`: always pass `--backend` |
| `generate_brand.py` | `--backend rules` (default) | `--backend api` (phase `generation`) | |
| `run_eval_cases.py` | `--backend mock` | `--backend api` (phase `recommendation_eval`, **off**) | Default is `claude-code`: always pass `--backend` |
| `run_recommendation.py` | `--backend mock` (default) | `--backend api` (phase `recommendation_eval`, **off**) | |
| `run_insights.py` | `--backend mock` | none | Default is `claude-code`: always pass `--backend mock` |
| `run_safety_screen.py` | `--backend rules-only` | none | Default is `claude-code` |
| `score_eval.py`, `numbers_sheet.py`, `validate_data.py`, `budget.py` | always free | | No model |

A phase marked **off** has no limit in `config/budget.yaml`, so the budget guard refuses every call (it fails
closed). Only the project owner sets a limit. If you run a script on `claude-code` by mistake, every case fails
(an error or *incomplete*, never a pass or "no action") and the error text says to use the API or a free backend
and points back here. Delete that failed run folder; don't score it.

## 8. Before you change anything

The project rules (README, *Rules the code enforces*) still hold. Check them before any change:

```bash
.venv/bin/python -m pytest -q
```

```bash
.venv/bin/ruff check . && .venv/bin/ruff format --check .
```

```bash
.venv/bin/python scripts/validate_data.py
```

```bash
.venv/bin/python scripts/numbers_sheet.py
```

All tests must pass, the data check must show 0 errors, and re-run the numbers sheet after any data or run change.
Work on a branch, open a pull request, let GitHub's checks pass (about 2 minutes), then merge.

## 9. Hosting the apps online (optional)

Not needed for the class: the graded repo needs clear run instructions, which `README.md` has. If you want it
anyway, `docs/DEPLOY.md` is the guide: about 30–45 minutes for both apps if nothing goes wrong (15 minutes of
clicking, a few minutes of build per app, the 5-minute check), longer if a build fails, and nobody can help debug
after Sunday. The hosted apps have no API key on purpose, so **Log a call** works only on the laptop. Don't put a
QR code to the apps in the talk: audience clicks would change the shared demo data on screen, and every live note
would spend the API budget.

## 10. Where things are

| What | Where |
|---|---|
| Stage script, click by click | `docs/presentation/DEMO_SCRIPT.md` |
| Every number quoted anywhere | `docs/NUMBERS.md` |
| Logins and app pages | `app/README.md` |
| Budget rules | `docs/BUDGET.md`, `config/budget.yaml` |
| Decisions and their history | `docs/SPEC.md` (change log at the top) |
| Open assumptions (`A#`) | `docs/ASSUMPTIONS.md` |
