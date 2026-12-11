# Review of HCP segments (Candis, `candis/segmentation` 6c12e56) — Kira, 2026-12-11

Improvements are on `kira/segments-review`, branched from Candis's commit (her branch is unchanged). SPEC v1.23, A38.

## How segmentation is done in industry (for the talk)
1. **Owner:** brand team and commercial analytics, not reps.
2. **Data:** syndicated prescriber-level prescription data (about 2 weeks lag).
3. **Potential:** doctors sorted by drug-class volume and cut into deciles (each holds a tenth of the volume).
4. **Adoption:** the brand's share of the doctor's new patients (NBRx), preferred over total Rx (S095, S097).
5. **Segments:** potential × adoption → named segments → call frequency and support type.
6. **Cycle:** rebuilt once or twice a year and held in between so call plans stay stable (S090, S095, S098).

Gap: it says *who*, never *why*. PFNA adds the barriers reps documented, per segment, under the privacy minimum.
Unsourced (find a source before it goes on a slide): deciles built on a trailing 12 months of data.

## How Candis's version works
- Potential: top 50% of CDK4/6 class prescriptions (year to date) = High, next 30% = Medium, last 20% = Low.
- Adoption: A37 groups (60% / 30% Kisqali share of new patients; at least 5 new patients).
- High + under 60% = Grow; High + Kisqali-first = Defend; Medium = Develop / Maintain; Low = Light touch.

June 30: 63 doctors with data (7 unknown). Grow 15 (44% of volume), Maintain 9, Develop 7, Defend 2, Too early 1,
Light touch 29 (19% of volume). Open access issues 12 in total ($838,080, matches the headline).

## Findings
| # | Finding | Status |
|---|---|---|
| 1 | Segments use year-to-date data: none on Jan 31; on Feb 28, 32 of 63 are "Too early"; 8–16 doctors change segment each month (Mar–Jun). Real segments are held for 6–12 months. Prescription data starts Jan 2026. | **Fixed**: built Dec 15 and Jun 15 and held in between (Jun 15 build = Jan–May data). Extending Rx data into 2025 would fill the Dec 15 build by itself (after the demo). |
| 2 | Light touch holds the most open access issues (4, $279,360) but was told "fewer in-person calls". | **Fixed**: the segment sets call time only; the card adds "Prescription data alone would miss". |
| 3 | Privacy minimum: 2 of 52 segment × topic cells and 5 of 16 segment × theme cells pass with 3 reps. "Grow: access barriers, 5 notes, 3 reps, 4 doctors" passes. | Needs more reps (`kira/scale-reps`). |
| 4 | Defend (2 doctors) and Too early (1) showed shares, i.e. one or two doctors' own numbers. | **Fixed**: shares hidden under 3 doctors, with A18 complementary hiding. |
| 5 | Potential = CDK4/6 class volume. Our synthetic Rx is adjuvant-only by design (A13); real prescriber Rx has no diagnosis, so it mixes adjuvant and metastatic use (and palbociclib). An adjuvant team would add claims-based eligible-patient estimates. (Corrected after the independent review: the first version wrongly said our class volume was mostly metastatic.) | Stated as a limit on the page. |
| 6 | Gray captions and inline sources on the main page (against the Dec 10 readability rule). | **Fixed**: tooltips and expanders. |
| 7 | Separate page with its own colours (blue/orange/pink), duplicating Field leadership's adoption chart. | **Fixed**: moved into Brand insights ("Which doctors"); app colours (validated); duplicate chart removed. |
| 8 | Brand insights tiles compared Q2 vs Q1 raw counts (Q2 has 72 notes vs 112), so themes looked like they fell. | **Fixed**: share of notes analysed; e.g. education requests 34% → 24% (−10 pts), not −21 notes. |

## Second round (Dec 11 afternoon): two independent reviews
- **Analytics review** (recomputed every on-page number from raw files: no arithmetic mismatch). Applied: Rx tiles on
  one baseline with an NBRx-share tile (NBRx +38% = class +38%, share flat ~54%); dollars labelled estimates; "open or
  unknown" issues; small segments hide issues and dollars too; corrected caveat (synthetic Rx is adjuvant-only, A13;
  real prescriber Rx has no diagnosis); A10 price synced to S094.
- **Pharma business and compliance review**. Applied: no safety themes on the commercial page (A4); access support never
  assigned by segment (OIG inducement concern, A2/S075), one access line across all segments; "lifetime value at list
  price, not a forecast"; fictional-data chip; data-built top line (directional); "Hidden" wording; competitor mentions
  colour-neutral; Medical Information only for unsolicited questions beyond approved materials (A3); draft-rules chip.
- **Kira, Dec 11:** Field leadership's open access issues now oldest first, no prescription columns (same OIG concern).
- **Kept as is (Kira: "change what makes sense"):** dollars stay exact (e.g. $838,080) to match the Overview and the numbers sheet rather than rounded;
  the "lower bound" wording for lifetime value (mentor-agreed, A10); volumes not calibrated per doctor (data rebuild).

Cross-checks run: segment totals = district Rx tiles (63 prescribers, Jan–May, Kisqali 55% of new patients);
open access issues across segments = 12 = the $838,080 headline; numbers sheet unchanged except new segment rows;
`validate_data.py` 0 errors.

Tests: `tests/test_segments.py` 12 tests; full suite 436 passed.
