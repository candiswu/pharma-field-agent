"""HCP segments for leadership planning: potential (CDK4/6 class volume) x Kisqali adoption.

Who uses it: brand and sales leadership. The decision it changes: which kind of support each group
of target doctors gets (access team, medical information, rep calls, approved materials sent
remotely). Metrics they already track: new-patient share by segment, call coverage of
high-potential doctors, open access issues and starts at risk.

How real companies do it (A38, A37; S032, S090, S091, S095, S096): volume deciles from syndicated
prescription data, combined with an adoption measure, rebuilt once or twice a year. Ours are
simple, labeled rules on synthetic data. Counts only: a doctor's segment is never shown on its own
and never orders a rep's work (SPEC v1 scope: no HCP ranking). Missing data stays unknown.

Known limits (Kira's review, 2026-12-11): the synthetic Rx data is adjuvant-only by design (A13), but
real prescriber Rx data has no diagnosis, so real class volume mixes adjuvant and metastatic use (and
palbociclib); an adjuvant team would add claims-based estimates of eligible early-breast-cancer patients.
With few new patients per doctor, one patient can move a doctor between adoption groups. A segment sets call time only: an open access issue gets the access team in every segment.
"""

from __future__ import annotations

from datetime import datetime

from .insights import A14_MIN_HCPS

# ---------- adoption: Kisqali's share of the doctor's new CDK4/6 patients (A37, Kira) ----------

KISQALI_FIRST = "Kisqali-first"
USES_BOTH = "Uses both"
MAINLY_ABEMA = "Mainly abemaciclib"
NOT_YET = "Not yet prescribing Kisqali"
TOO_FEW = "Too few starts to judge"
NO_STARTS = "No CDK4/6 starts yet"
ADOPTION = (KISQALI_FIRST, USES_BOTH, MAINLY_ABEMA, NOT_YET, TOO_FEW, NO_STARTS)
SHARE_CUTS = (0.6, 0.3)  # >= 60% Kisqali-first; >= 30% uses both; below that mainly abemaciclib
# A share on one or two patients swings on a single patient, so a doctor needs this many CDK4/6
# starts year to date before getting a share-based group (A37: our design choice, no source).
MIN_CLASS_STARTS = 5


def adoption_of(nbrx: float, class_nbrx: float) -> str:
    if class_nbrx <= 0:
        return NO_STARTS
    if class_nbrx < MIN_CLASS_STARTS:
        return TOO_FEW
    if nbrx <= 0:
        return NOT_YET
    share = nbrx / class_nbrx
    if share >= SHARE_CUTS[0]:
        return KISQALI_FIRST
    return USES_BOTH if share >= SHARE_CUTS[1] else MAINLY_ABEMA


# ---------- potential: volume tiers, the way prescription deciles are built (A38) ----------

HIGH, MEDIUM, LOW = "High", "Medium", "Low"
POTENTIAL = (HIGH, MEDIUM, LOW)
# Doctors are sorted by CDK4/6 class volume. Those writing the top 50% of all volume are high
# potential, the next 30% medium, the last 20% low: the same idea as deciles 6-10 / 3-5 / 1-2
# when each decile holds a tenth of the volume. Cut points are a team convention (A38).
POTENTIAL_CUTS = (0.5, 0.8)


def potential_tiers(volume: dict[str, float]) -> dict[str, str]:
    """Potential tier per doctor from class volume (e.g. CDK4/6 prescriptions year to date).

    A doctor's tier depends on how much of the total volume the doctors above them write, so a
    few very large prescribers fill the high tier. Ties are broken by id, so it is repeatable."""
    total = sum(v for v in volume.values() if v > 0)
    tiers: dict[str, str] = {}
    above = 0.0
    for hcp, v in sorted(volume.items(), key=lambda kv: (-kv[1], kv[0])):
        if total <= 0 or v <= 0:
            tiers[hcp] = LOW
            continue
        before = above / total
        tiers[hcp] = (
            HIGH if before < POTENTIAL_CUTS[0] else MEDIUM if before < POTENTIAL_CUTS[1] else LOW
        )
        above += v
    return tiers


# ---------- segment: potential x adoption, named for what leadership does with it ----------

GROW, DEFEND, DEVELOP, MAINTAIN, LIGHT, EARLY = (
    "Grow",
    "Defend",
    "Develop",
    "Maintain",
    "Light touch",
    "Too early to tell",
)
SEGMENTS = (GROW, DEFEND, DEVELOP, MAINTAIN, LIGHT, EARLY)
# Below this many doctors a segment's rates (share of volume, Kisqali share) would be one or two
# doctors' own numbers, so they are hidden; same floor as the A14 doctor minimum.
MIN_SEGMENT_DOCTORS = A14_MIN_HCPS

# ---------- rebuild schedule: segments are built on fixed dates and held in between ----------
# Real target lists and segments are rebuilt once or twice a year (S090, S098; definitions reviewed at
# least semi-annually, S095) and held so call plans stay stable. Ours: twice a year, on the day a plan
# is published, about 2 weeks before the half-year starts (same timing as the call plans, territory
# rules A#T4). Each build uses the prescription data published by that day, last 12 months only.
# The pilot's prescription data starts January 2026, so the Dec 15, 2025 build has no data: it shows
# as unknown, never as zero, and fills in by itself if earlier data is ever added (A38).
BUILD_DATES = (datetime(2025, 12, 15, 9, 0), datetime(2026, 6, 15, 9, 0))
WINDOW_MONTHS = 12


def latest_build(as_of: datetime) -> datetime | None:
    """The newest segment build published by ``as_of`` (None before the first one)."""
    done = [b for b in BUILD_DATES if b <= as_of]
    return max(done) if done else None


def next_build(as_of: datetime) -> datetime | None:
    later = [b for b in BUILD_DATES if b > as_of]
    return min(later) if later else None


def window_start(build: datetime) -> str:
    """First month (YYYY-MM) in a build's 12-month window."""
    m = build.year * 12 + build.month - 1 - WINDOW_MONTHS
    return f"{m // 12:04d}-{m % 12 + 1:02d}"


# What each segment is and the support it usually gets. Generic industry practice for targeting
# (S090, S091, S096), not company policy (A38): the brand team sets the real playbook.
DESCRIPTION = {
    GROW: "Many CDK4/6 patients; Kisqali is under 60% of new ones",
    DEFEND: "Many CDK4/6 patients; Kisqali-first",
    DEVELOP: "Some CDK4/6 patients; Kisqali is under 60% of new ones",
    MAINTAIN: "Some CDK4/6 patients; Kisqali-first",
    LIGHT: "Few CDK4/6 patients",
    EARLY: "Enough patients, but too few new ones this year to read a share",
}
# One distinct play per segment (Week 4 course rule: if two segments get the same play, merge them; Kira, Dec 13).
TYPICAL_SUPPORT = {
    GROW: "Invest: more calls",
    DEFEND: "Protect: keep calls",
    DEVELOP: "Educate: materials",
    MAINTAIN: "Sustain: remote + email",
    LIGHT: "Digital first",
    EARLY: "Revisit next build",
}
# Exit trigger per segment (Week 4, slide 28: every persona has one). Not new data or policy: each is the
# cut point in segment_of() that moves a doctor to another segment at the next build.
_KF = f"{SHARE_CUTS[0]:.0%}"
EXIT_TRIGGER = {
    GROW: f"Kisqali ≥{_KF} → Defend",
    DEFEND: f"Kisqali <{_KF} → Grow",
    DEVELOP: f"Kisqali ≥{_KF} → Maintain",
    MAINTAIN: f"Kisqali <{_KF} → Develop",
    LIGHT: f"Leaves bottom {1 - POTENTIAL_CUTS[1]:.0%} → up",
    EARLY: f"{MIN_CLASS_STARTS}+ new patients → assigned",
}


def segment_of(tier: str, adoption: str) -> str:
    if tier == LOW:
        return LIGHT
    if adoption in (TOO_FEW, NO_STARTS):
        return EARLY
    if tier == HIGH:
        return DEFEND if adoption == KISQALI_FIRST else GROW
    return MAINTAIN if adoption == KISQALI_FIRST else DEVELOP
