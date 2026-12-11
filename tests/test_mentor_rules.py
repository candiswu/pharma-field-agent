"""Mentor feedback for the synthetic-data agent (2026-11-20; SPEC v1.8, A8, A12)."""

import copy
from pathlib import Path

import pytest
import yaml

from pfna_gen.checks import COMPANY_ROLE, INFUSION, check_history
from pfna_gen.pipeline import GEN_PROMPT, REVIEW_PROMPT
from pfna_gen.plan import load_plan, plan_warnings, validate_plan

ROOT = Path(__file__).resolve().parents[1]
V4 = ROOT / "data/scenarios/pilot_v4.yaml"


@pytest.mark.parametrize("text", ["the infusion center called", "IV line placement", "chair time",
                                  "infused on Tuesday", "her injection"])  # fmt: skip
def test_infusion_wording_is_caught(text):
    assert INFUSION.search(text)


@pytest.mark.parametrize("text", ["stage IV disease", "takes the tablets at home", "ECG visit"])
def test_oral_wording_is_not_caught(text):
    assert not INFUSION.search(text)


def test_v4_plan_loads_and_is_physician_centered():
    plan = load_plan(V4)
    assert plan_warnings(plan) == []
    for h in plan["histories"]:
        assert sum(n["speaker_role"] == "physician" for n in h["notes"]) >= 3


def test_plan_with_infusion_design_is_rejected():
    plan = yaml.safe_load(V4.read_text(encoding="utf-8"))
    plan["histories"][0]["notes"][0]["design"] += " The patient comes in for her infusion."
    assert any("infusion" in e for e in validate_plan(plan))


def test_staff_heavy_plan_gets_a_warning():
    plan = yaml.safe_load(V4.read_text(encoding="utf-8"))
    for n in plan["histories"][0]["notes"]:
        n["speaker_role"] = "nurse"
    assert any("H013" in w for w in plan_warnings(plan))


def _generated(plan, h, text_for):
    return {
        "notes": [{"note_id": n["id"], "text": text_for(n)} for n in h["notes"]],
        "followup_events": [{"event_id": e["id"], "description": e["design"]}
                            for e in h.get("followup_events", [])],
    }  # fmt: skip


def test_generated_infusion_mention_is_an_error_and_invented_role_a_warning():
    plan = load_plan(V4)
    h = copy.deepcopy(plan["histories"][0])
    first = h["notes"][0]["id"]

    def text(n):
        if n["id"] == first:
            return ("Visit with Dr. Moreno. She asked how the schedule is organized; I said our "
                    "clinical educator could help, and mentioned the infusion chair.")  # fmt: skip
        return "Visit with Dr. Moreno. Brief."

    issues = check_history(plan, h, _generated(plan, h, text))
    mine = [i for i in issues if i.record_id == first]
    assert any(i.severity == "error" and "infusion" in i.message for i in mine)
    assert any(i.severity == "warning" and "company role" in i.message for i in mine)


def test_role_named_in_the_design_is_allowed():
    # A practice's own nurse educator (H006) is named in that note's design, so no warning.
    m = COMPANY_ROLE.search("spoke with the nurse educator on Dr. Kowalski's team")
    assert m and m.group(0).lower() in "spoke with the nurse educator on dr. kowalski's team"


def test_pipeline_uses_the_new_prompt_versions_with_the_rules():
    assert (
        GEN_PROMPT.name == "generate_history_v8.md" and REVIEW_PROMPT.name == "review_history_v5.md"
    )
    gen = GEN_PROMPT.read_text(encoding="utf-8")
    rev = REVIEW_PROMPT.read_text(encoding="utf-8")
    assert "oral tablet" in gen and "never says what to do for a specific" in gen
    assert "Never name a company team" in gen and "Do not\n  add amounts" in gen
    for issue in ("oral_route", "invented_role", "treatment_advice", "financial_detail"):
        assert f"`{issue}`" in rev
    # mentor review 2026-12-02 (SPEC v1.17): the rep's own message, varied materials, group calls
    assert "The rep records their own message" in gen and "attribute every statement" in gen
    assert "never the food" in gen and "fellows at a practice" in rev
