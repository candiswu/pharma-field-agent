# Final review before submission (Dec 11, Kira + Claude)

Four independent reviews (professor, J&J-style industry mentor, data scientist, app QA from data to screen), then
fixes on branch `kira/final-review`. Class presentation Mon Dec 14; Johnson & Johnson presentation Tue Dec 15.

## Grades given
| Reviewer | Grade | One line |
|---|---|---|
| Professor | B+/A- | Strong, honest evaluation; talk runs long (22–25 min) and the memo is ~4.5 pages |
| Industry mentor | B+ (A- with fixes) | Safety lane and firewall better than most real pilots; watch access-by-volume, "value protected", rep PA chasing |
| Data scientist | B+ | Every number reproduces from raw files; weak points are inference (small samples, run-to-run variance, circular data) |
| App QA | no blockers | No exceptions on any page/role/date; 3 demo-critical display bugs (fixed below) |

## Fixed
- **OIG / access by prescriber value:** Brand insights no longer shows access counts or dollars per segment (chart
  tooltip, table); "in every segment" → "whatever the segment" (Develop has 0); dead `segments_view.py` removed;
  pitch and docstrings no longer say access support is aimed at high-volume prescribers.
- **Visit prep safety nag:** a flag already forwarded / sent / taken in by drug safety shows "drug safety has it",
  with the separate safety result folded under it (red box only while it may still be on the rep).
- **Wrong evidence quotes:** sentence split no longer breaks after "Dr."; a follow-up's originating quote is the
  sentence sharing most words with the event (Dr. Osei's MI question, not his brochure request).
- **Doctor picker** kept every second pick from snapping back (keyed widget).
- **Firewall:** drug safety's Overview shows the safety tile only, no dollars or NBRx.
- **Preserve the speaker:** the rep's own words ("Told her I'd connect…") are labelled as the rep's.
- **Consistency:** NBRx tile on Field leadership shows a gray gap to goal (no opposite arrow); safety metric worded
  "forwarded by the rep within one business day" everywhere; missing previous values give no arrow, not "+80 pts";
  Overview cache includes the CRM version; goal-by-month table formatted.
- **Honest numbers:** safety recall lower bound by event (16 cases = 8 distinct events → ~63%, was "81%"); v13 vs
  v15 (104 vs 102 on the same corrected keys: no measurable gain; v15 kept because the main assistant alone caught
  every safety case); 83 of 84 speaker in the official run; sources 125 (59 dated); WAC now sourced (S094).
- **NUMBERS.md:** "reached drug safety within one business day: 17 of 17" row; segment rows without access dollars.
- **Notebook** prints the official 100/105 first; README reference fixed. **README**: Log a call costs ~$0.05/note
  (mock is free); demo script linked; "Waiting" → "Not needed"; no AI-ops row; `review_demo` login removed from docs.
- **Reproducibility:** `generate_brand.py --check` defaults to brand_v5 / approved_v5 (now matches);
  ctx_v3 check documented with `--notes data/pilot/approved_v5` (matches).
- Dates: outline and PROJECT_GUIDE say class Dec 14, J&J Dec 15.

## Not changed (team decision needed, or too risky 3 days out)
- Rewriting ~8 notes where the office volunteers a patient's PA/fill status (would break verbatim evidence in eval
  keys and every saved run). Q&A answer: the rep asks "does the office still need anything on access?"; production
  would add a compliance check that keeps CRM entries office-level, or take status from an FRM case-closed event.
- "Value protected" headline, net vs list price, 90-day window, run-to-run insights variance (25 vs 30 open issues on
  the same notes): reframe in the talk as a sized opportunity for a pilot, not a result.
- Memo length (~400 words over), talk re-timing to 20:00, PV-intake features (Day 0 / Day 15, serious first),
  off-label routing to Medical Information, compliance-drift notes, territory size/goal calibration.

Checks after the fixes: pytest 465 passed · ruff clean · validate_data 7,811 checks, 0 errors · audit_flow 292/292 ·
notebook 0 errors · brand_v5 and ctx_v3 rebuild identically.
