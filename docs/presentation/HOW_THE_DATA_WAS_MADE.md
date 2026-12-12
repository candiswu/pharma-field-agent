# How the data was made (and how every note went through the same flow)

For the final talk and Q&A. Every number here comes from a file in the repo: re-run
`python scripts/audit_flow.py` (writes `docs/DATA_FLOW_AUDIT.md`) and `python scripts/numbers_sheet.py`
(writes `docs/NUMBERS.md`) after any data change. All data is fictional; no real rep, doctor or patient.

## The one-sentence version
We planned every note on paper first, from dated public sources and the Kisqali label. AI wrote each note from that
plan. Rule checks, an AI reviewer, an independent review agent and a person then reviewed it. Only approved notes
reach the apps, and the CRM calls, territories and prescription data are all built on top of those notes. The
recommendation agent and the safety screen then ran on all 292 approved notes. An automated audit confirms that
none was skipped.

## The flow, stage by stage

```
 sources + label ─► scenario plan ─► AI writes notes ─► rule checks ─► AI reviewer ─► review agent ─► human sign-off
                                                                                                        │
            ┌───────────────────────────────────────────────────────────────────────────────────────────┘
            ▼
   approved set (approved_v5) ─► CRM calls + territories (ctx_v3) ─► synthetic Rx data (brand_v5)
            │
            ├─► brand insights run (every note)          → Field Insights Hub: Brand insights
            ├─► independent safety screen (every note)   → Hub: drug-safety queue
            └─► recommendation agent (every note)        → Rep Assistant follow-ups, Hub safety + AI ops
                                    │
                                    ▼
                        audit_flow.py: 292 / 292 notes pass all 10 stages
```

| # | Stage | What happens | Proof in the repo |
|---|---|---|---|
| 1 | **Sources** | 106 public sources (56 with a publication date): 34 label/research/guidance and 72 workflow/clinician. The FDA label (S024, Dec 2025 version) backs the drug facts. | `research/source_register.csv` |
| 2 | **Assumptions** | Anything a real company would decide (e.g. forward safety info within 1 business day, the privacy minimum) is an open assumption with an ID, not invented policy. There are 40 of them (A40 is still a proposal). | `docs/ASSUMPTIONS.md` |
| 3 | **Scenario plan** | Each doctor's story is written before any text exists: who said what, which issue, which allowed facts, which use case. Plans pilot_v1 to pilot_v7 cover 289 notes, plus the SPEC worked example (3 notes). | `data/scenarios/pilot_v*.yaml` |
| 4 | **AI writes notes** | The generator (prompt v8 for the newest 108 notes; earlier runs used older versions, see APPROVED.md; Claude via our subscription) turns one plan into rep notes. It sees only the facts the plan allows. | `runs/generation/<run>/` (input, raw output, model) |
| 5 | **Rule checks** | Code rejects banned content automatically: food/meals (A7), infusion wording (oral drug), notes that leak plan labels, and dates out of order. | `src/pfna_gen/checks.py` |
| 6 | **AI reviewer** | A second prompt (reviewer v5) checks speaker, facts and realism, and sends notes back for rewriting. | `review.json` per history |
| 7 | **Independent review agent** | A separate reviewer that never saw how the data was made reads plans and notes. For the newest 108 notes it ran 5 passes, with no reject and no drug-fact errors (details below). | `docs/worklog/2026-12-11_scale_reps.md` |
| 8 | **Human sign-off** | Every record has a person's decision (accept or edit) in its review log, and every edit has a written reason. For the 108 newest notes, Kira read the sign-off table and approved all records in one batch, after the reviewer passes. That is a batch approval, not a line-by-line read. Totals: 78 accepted, 48 edited. | `data/pilot/generated/*/review_log.csv`, `docs/worklog/gen-v7-signoff.md` |
| 9 | **Approved set** | Only runs listed in `APPROVED.md` are combined, and earlier sets are carried over unchanged. The result: **292 notes, 74 doctors, 9 reps, Jan to Jun 2026.** | `data/pilot/approved_v5/` |
| 10 | **CRM + territories** | Each note becomes one CRM call. Each doctor belongs to one of 9 territories with a call plan and goals. Only approved notes are used: an old unreviewed test run (smoke-1) was taken out of the current sets in the final review. | `data/pilot/context/ctx_v3/`, `config/territory_rules.yaml` |
| 11 | **Synthetic Rx data** | Monthly prescription estimates per doctor follow Kisqali's real direction: uptake since the Sept 2024 adjuvant approval, with share and trend held within sourced bands. The build fails if the data leaves those bands. | `data/pilot/brand/brand_v5/MANIFEST.md`, `config/brand_rules.yaml` |
| 12 | **Model runs** | Three AI steps read every approved note (next section). | `runs/insights/`, `runs/safety_screen/`, `runs/recommendation/` |
| 13 | **Audit** | One script follows each note through all 10 checkable stages and fails if any note misses one. | `scripts/audit_flow.py` → `docs/DATA_FLOW_AUDIT.md` |

## The three AI steps that run on every note

| Step | What it does | Latest run | Result |
|---|---|---|---|
| Brand insights | Reads each note for topic, theme, speaker and access issue. Topics are shown only when they meet the privacy minimum (≥5 notes, ≥3 reps, ≥3 doctors, A14). | `runs/insights/20261211-160656-claude-code` | 292 of 292 read; **16 of 27 topics** now meet the minimum (6 before scaling); on the Brand insights page, which leaves safety topics out, 18 of 23 |
| Safety screen | A second, independent check for potential safety information (a smaller model). It feeds the drug-safety queue. | `runs/safety_screen/20261211-160553-field-…` | Both real safety notes in the new set were flagged |
| Recommendation agent | The product itself: findings, follow-up actions and a separate safety field for each note. | eval batches + `runs/recommendation/batch-20261211-160553-field-v15` | 292 of 292 complete |

**Two kinds of recommendation runs:**
- **Graded (eval).** These use approved_v4 and answer keys written before the run. The official held-out score is
  **100/105** (`batch-20261210-211118-heldout-v13`). That number is frozen and did not change when we added data.
- **Field (not graded).** The 108 new notes go through the same agent, prompt (v15) and model, so the apps show real
  output for every note. They are never scored: those notes have no answer keys, and inventing keys after
  seeing output would not be honest. The scripts refuse to score a field run.

Spot check of the field run, worth mentioning in Q&A:
- **Real safety notes:** the agent sent both to drug safety and listed the missing details. One was a nurse's report of
  high liver tests with treatment paused; the other was patients needing dose changes after ECGs.
- **Non-target doctor:** he had a returned prior authorization, and it went to the access team.
- **Wrong-account note:** a note was saved under the wrong doctor and fixed in a later note. On the later note, the
  agent treated the fix as routine record-keeping and did not invent an issue.

## How the newest 108 notes were made (scaling to 9 reps)

- **Why we scaled.** Brand insights hides any topic seen by fewer than 3 reps (the privacy minimum). With 3 reps,
  most topics were hidden. With 9 territories (North/Central/South regions, A39), 16 of 27 topics show.
- **Planned first:** 28 doctor stories (H050–H077) in `pilot_v7.yaml`, made in 3 generation runs. They include
  the cases the mentor said were missing:
  - pharmacists
  - group visits and in-services
  - NPs/PAs as prescribers
  - tumor boards
  - concrete access steps (PA returned or denied, appeal, benefits check)
  - a misspelled name, a wrong account corrected later, and a doctor not on the target list (A40)
  - safety mentioned in passing inside a business discussion
- **Reviewed 5 times** by the independent agent:

  | Pass | What it checked | Outcome |
  |---|---|---|
  | 1. The plan, before any text | 24 stories (H050–H073) | No drug-fact or compliance errors. Design fixes made: a hidden label leaked into designs; an implausible 3-month pending appeal (now denial → peer-to-peer → written appeal); two access statuses that broke A20; an unsourced payer story (now a benefits check, S040); group visits raised from 2% to about 1 in 5 |
  | 2–3. Runs 1 and 2 | 110 records | 87 accept, 23 edit, 0 reject |
  | 4. Gap notes (H074–H077) | 12 records | 8 accept, 4 edit, 0 reject |
  | 5. Our own rewording | the reworded openings and endings | 9 fixes, all applied |
  | 6. Final check before merge | all 108 final notes against the label | No blockers. 2 minor items, both fixed (below) |

- **Two style problems fixed before sign-off:** too many notes opened with "Went through the approved…", and group
  visits ended the same way. Both were reworded and re-reviewed.
- **Signed off** on 2026-12-11. The apps then moved to approved_v5 / ctx_v3 / brand_v5, and all three AI steps were rerun.

**Final review before merge.** Two independent reviewers ran on the finished data:
- **Note text against the label.** No blockers. It found 2 minor items:
  - 3 group notes were tagged as the physician speaking when staff did the talking. They are now tagged nurse,
    nurse practitioner and office staff.
  - One note named a manufacturer support program, but the only source for that is undated. It now just says the
    patient got help with her cost.
- **Loopholes in the pipeline and the audit.** Every agent run and safety screen still read the right data, and
  every quote was verbatim (1,228 agent, 74 screen, 265 insights). It found 4 weaknesses, all fixed:
  1. The context and Rx data still contained 2 doctors from an old unreviewed test run. They were removed, and the
     district forecast was re-derived with the same method.
  2. The audit accepted any latest run. It now requires a complete run on the current prompt that saw the current
     text and speaker.
  3. The sign-off was described as per-record, but it was a batch approval. It is now described honestly.
  4. The facts check covers the plan, not the note text. It is now worded that way.
- **Reruns.** After the fixes, the agent, the safety screen and insights were rerun on the final text.

## The audit (what to say if someone asks "how do you know?")

`scripts/audit_flow.py` uses saved files only, with no AI calls. For every note it checks:

| Check | Notes that pass |
|---|---|
| Designed in a plan | 292/292 |
| Every drug fact the plan allows has a source usable by the note's date | 292/292 |
| A person approved it (accept or edit in the review log) | 292/292 |
| The app shows exactly the approved text | 292/292 |
| One CRM call carries it | 292/292 |
| The doctor sits in a territory | 292/292 |
| The doctor has Rx rows, or is listed as not reported | 292/292 |
| Brand insights read it from the current notes file (fingerprint match), quotes verbatim | 292/292 |
| The latest safety screen is complete, saw the current speaker, excerpts verbatim | 292/292 |
| The latest agent run is complete, on prompt v15, saw the current text and speaker, and saw nothing dated after its decision time | 292/292 |

Reverse checks also pass. No CRM call points to a note outside the set, and no doctor has a territory or Rx rows
without being in the set (plan-only target doctors excepted).

**What the audit does not prove** (say it before someone asks):
- **Insights vary from run to run.** Brand insights is an AI reading. Rerunning it on the same notes changed the
  access themes on 13 notes and the topics on 41 of 292. That moved the open access issues from 21 to 26, and
  revenue at risk from $1.47M to $1.82M (before the Dec 11 cautious rule for office status notes, A19; now $2,095,200). The apps show the latest run on the final text. This is why the Rep
  Assistant's field data review step has a person check the AI's theme, topic and access status: the headline is
  an estimate from an AI reading, not a count.
- **Note text vs facts.** The audit checks that each fact the plan allows has a dated source. That the note text
  stays within those facts was checked by the independent reviewer, not by the script.
- **Human review.** For the newest notes, the human review was a batch approval.
- **Source status.** The register still marks the plan's sources "unreviewed" by the team or mentor.

The audit found two real gaps, and both are now fixed:
1. **Undated sources.** One label fact (F2, the QT/ECG and liver-test monitoring warnings) cited two sources with no
   usable date. It now cites the dated FDA label (S024, sections 5.3 QT/ECG and hepatobiliary toxicity), checked
   against the label file.
2. **108 notes the agent hadn't run on.** The new notes had gone through insights and the safety screen but not the
   recommendation agent, so we ran it on all 108.

## Limits to say out loud
- **The data is synthetic.** It is realistic in direction and process, not real Kisqali counts. US prescriber-level
  Rx data is not public (A13).
- **Agreed vs proposed rules.** Rules the team or mentor confirmed are agreed. The rest are tagged with an assumption
  ID (A#) and listed as proposed.
- **What the grade covers.** Only the held-out eval on approved_v4 is graded. The 108 newest notes show the agent
  working at scale but are not part of the score.
- **What the AI wrote.** The AI wrote the note text from our plans. People decided what happens in each note and
  approved every record.
