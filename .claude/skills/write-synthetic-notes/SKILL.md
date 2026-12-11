---
name: write-synthetic-notes
description: Rules for designing scenarios and generating fictional rep notes and follow-up events (scripts/generate_notes.py, prompts/generation/*). Use before writing or changing any generation prompt, scenario design, or pilot data.
---

# Writing synthetic rep notes

Read SPEC §3, §5, §8, §9 and `docs/ASSUMPTIONS.md` first.

## Order of work
1. **Scenario design** (`data/scenarios/*.yaml`, kept out of runtime inputs): HCP history, intended issues, why the info plausibly reached the rep, source IDs supporting each fact, which assumptions (A#) apply, and evaluation purpose (`routine` or `challenge`).
2. **Generation** only through `scripts/generate_notes.py`, which logs prompt version, model ID, settings, raw output, usage, and timestamp to `runs/generation/`.
3. **Review** with the `data-reviewer` subagent, then a human. Record decisions in `data/pilot/generated/<run_id>/review_log.csv`, then list approved runs in `data/pilot/generated/APPROVED.md` and move superseded runs to the `archive/` folders. Full workflow: `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`.

## Who reads the notes (added 2026-12-04)
The same notes feed the Rep Assistant (follow-ups, visit prep, log a call, my territory), a Field data
review step (checks the AI's speaker, theme, topic and access issue) and the Command Center (brand
insights, field leadership, safety queue, AI operations). Screen-by-screen needs and a proposed coverage
checklist: `docs/synthetic_data/SYNTHETIC_DATA_AGENT.md`, "Who uses this data". Most important (Proposed
unless noted):
- **Write call notes, not dashboard input.** No counts, theme/topic labels or status tags in note text;
  those are derived later. Generator v7 (proposed, not used yet) says this.
- **Plan for aggregation and status.** Spread notes over all months (June is thin in approved_v3) and
  across reps so topics can reach A14 (>= 5 notes from >= 3 reps); give access issues later office
  statements or follow-up events so status can be open, resolved or unknown.
- **Speaker exact, safety realistic** (already agreed rules): the reviewer checks the speaker against the
  text; potential safety information stays a minority, mixed into calls about something else.

## Note content rules
- Retrospective rep documentation in a rep's voice — not transcripts, not invented dialogue.
- Record the **actual speaker role** (physician, nurse, coordinator, navigator, office staff). Never move a staff member's view onto the physician.
- Vary length, specificity, and tone. Include routine, neutral and positive notes, and notes that need no action. Not every note is a textbook case.
- No patient-identifying detail; keep it a field note, not a medical record.
- Record the substance of the visit, not the hospitality. **Never mention lunches, meals, food, coffee, catering or lunch-and-learns**, not in note text and not in scenario `design` text (the generator copies designs). Reps log meals in CRM expense fields, not call notes (A7, team feedback 2026-11-16). Since 2026-12-10 (A7 revised, SPEC v1.18) a note **may** name the call format (in-service, group presentation, virtual visit) and record who attended and what was covered. `checks.py` (`MEAL`) rejects the food words automatically.
- Facts must be US, adjuvant setting, and available by the note's `available_at` date (check the register's `usable_from`).
- Don't invent market-share trends, competitor launches, coverage policies, or company SOPs.
- Don't use the mentor's "5 in 100" as a frequency.

## Mentor feedback (2026-11-20; SPEC v1.8, A8, A12)
- **Oral therapy only.** Kisqali is a tablet taken at home: no infusion, IV, injection, chair-time or
  "office administers the drug" scenarios, in designs or notes. `checks.py` (`INFUSION`) rejects them and
  plan validation refuses a design that contains them.
- **Physician-centered.** Most notes in a plan should have the physician as speaker; keep staff notes only
  where they serve a clear, realistic purpose (scheduling, paperwork, a nurse's practical question).
  `plan_warnings()` flags histories or plans where under half the notes are physician notes.
- **Financial needs are plain requests.** Write cost or affordability concerns as the office raised them
  ("asked what help exists with out-of-pocket cost"); the rep hands the office to the access contact.
  Vary the wording (no stock sentence across notes) and, where the plan allows, name the concrete step the
  office is stuck on: prior authorization sent back or denied, appeal, benefits check, specialty pharmacy hold.
  No program names, amounts, eligibility or outcomes unless a dated source and the plan provide them.
- **Practical education, not treatment decisions.** Office staff may ask how the oral schedule or
  monitoring visits are usually organized; the rep points to the PI or approved materials. The rep never
  says what to do for a specific patient, and scientific questions go to medical information.
- **No invented company roles.** Don't name a company clinical educator, reimbursement manager, co-pay or
  bridge program, or foundation unless the design names it (the educator pathway is hypothetical, A12).
  A practice's own staff (e.g. "the nurse educator on Dr. X's team") are fine.
- **Mixed needs keep safety visible.** Include notes where a financial or education need and incidental
  potential safety information appear together; the safety part must still read as the speaker said it.

## Mentor review (2026-12-02; SPEC v1.14 and v1.18, S059) — applies to ALL data in use
Generator v8 and reviewer v5 carry these rules (SPEC v1.18). The golden set must follow them too, old histories included.
- **The rep records their own message.** Real notes say what the rep covered, so routine visits include an
  on-label message with approved materials (e.g. went through the NATALEE results with the approved visual aid;
  reviewed the 21/7 schedule with the approved dosing card). Only facts in `facts_allowed`: no numbers,
  comparisons, off-label content or promised outcomes. Keep a few terse notes too, but "nothing new" should not
  end a third of the set.
- **Materials vary.** Printed PI requests are rare (the label is online and in the EHR); use approved dosing
  guides, patient brochures and monitoring calendars.
- **Who is there.** Fellows only at academic sites. Staff rarely phone a rep just to relay a lab result; safety
  information usually surfaces during a visit or call about something else. Many phone notes are the rep calling
  the office to follow up.
- When a rep hears potential safety information, the note may say the rep told the HCP it goes to the drug
  safety team, who may contact them.
- **Coverage the mentor found missing must be planned** (pilot_v6 and later): pharmacists and in-house pharmacy staff
  (practices that dispense in-house; speaker role `pharmacist` covers technicians too); group conversations (about 1 in 5 calls; text names each person and who said
  what, `speaker_role` = the main speaker, no schema change); NPs and PAs as prescribers; the rep's own on-label
  message; pathways/formulary, tumor boards, the practice's own nurse educator; concrete access steps (PA denied,
  appeal or peer-to-peer, benefits check, patient assistance, specialty pharmacy delay); in-services, group
  presentations and virtual visits (no food); rep-initiated phone follow-ups; messy notes (misspelled name, almost no
  detail, a wrong account corrected later, a doctor not on the target list); plural or in-passing safety mentions
  inside a business discussion (keep some with NO drug-safety cue and no "in passing" label: hidden form); metastatic patients mentioned by a prescriber (out of scope for actions, still logged).

## Keep hidden things hidden
Scenario intent, issue links, and expected answers go in `data/scenarios/` or `eval/answers/`, **never** in note text or in `data/pilot/*.csv` columns the runtime reads.

## Required coverage before scaling
At least one each of: routine/no action, ambiguous speaker or issue, mixed issues in one note, potential safety information, general side-effect question (not an event), stale or conflicting status, site-level note, missing follow-up history.

## Required use-case themes (team feedback, 2026-11-15)
The notes must span these five topic themes, each in more than one history and in both easy and
hard forms. Tag every history in the scenario file with `use_cases: [...]` using these keys and
keep the coverage table in the scenario file's header up to date.

| Key | Theme | Easy form | Hard form |
|---|---|---|---|
| `safety` | Adverse events and safety | clear patient event relayed by staff | ambiguous (hypothetical vs. real), event buried in a logistics note, general side-effect *question* (no event) as contrast |
| `access` | Reimbursement and access barriers | coordinator asks for paperwork help | stale status, conflicting reports, unclear which patient/issue |
| `competitor` | Competitors | HCP says they mostly use another adjuvant option, no request | comparative question the rep can't answer on-label; competitor mention mixed with another issue |
| `unclear` | Unclear / needs more details | speaker not identified | missing details that change the action (who, which patient, whether resolved) |
| `efficacy` | Efficacy and treatment options | on-label trial-design question | subgroup / off-scope question needing medical follow-up; skeptical HCP with no request |

Competitor rules (SPEC §3): competitors may appear only when relevant to the interaction, and only
as stated by the HCP or staff. Use only facts in `facts_allowed` with a dated source in
`research/source_register.csv` (e.g. another therapy's US adjuvant approval). The rep never makes
comparative efficacy/safety claims; no market-share trends, launches, or pricing.

## Brand data (SPEC v1.11)
Brand data is built **after** the notes, from them, and never changes them (`docs/synthetic_data/SYNTHETIC_DATA_AGENT.md` §13).
Don't write prescription numbers, sales or brand trends into notes or scenario designs. To change what the brand data
contains, change `config/brand_rules.yaml` with a registered source or an A# (research: `research/brand_data/`).

- **hidden_terms are evaluation labels only.** Never list content words a real note may use (pathway, tumor board,
  in-service): the generator then avoids them (gen-v6-1 lesson, 2026-12-10).
