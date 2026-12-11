"""Brand pack (ROADMAP_V2 A3, decision D5): brand facts live in brands/<id>/, not in the engine."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from pfna import brand as bp
from pfna import safety_screen as ss

ROOT = Path(__file__).resolve().parents[1]
PROMPTS = ROOT / "prompts"


def _read(name: str) -> str:
    return (PROMPTS / name).read_text(encoding="utf-8")


def test_kisqali_pack_loads():
    b = bp.load_brand("kisqali")
    assert (b.product, b.generic, b.country) == ("Kisqali", "ribociclib", "US")
    assert b.indication == "adjuvant HR+/HER2- early breast cancer"
    assert len(b.label_safety_rules) == 9


def test_templates_hold_no_brand_facts():
    for name in ("post_interaction_v12.md", "pre_call_v12.md", "safety_screen_v2.md"):
        text = _read(name)
        assert "{{brand.product}}" in text
        for fact in ("Kisqali", "ribociclib", "HR+/HER2-"):
            assert fact not in text, (name, fact)


def test_screen_and_pre_call_render_byte_identical_to_previous_versions():
    """Same model input as the evaluated versions, so their scores still apply."""
    assert bp.render(_read("safety_screen_v2.md")) == _read("safety_screen_v1.md")
    assert bp.render(_read("pre_call_v12.md")) == _read("pre_call_v11.md")


def test_post_interaction_differs_only_by_one_line_break():
    old, new = _read("post_interaction_v11.md"), bp.render(_read("post_interaction_v12.md"))
    assert old.split() == new.split()
    diffs = [(a, b) for a, b in zip(old, new, strict=True) if a != b]
    assert sorted(diffs) == sorted([("\n", " "), (" ", "\n")])


def test_old_prompt_versions_are_sent_unchanged():
    for name in ("post_interaction_v11.md", "pre_call_v11.md", "safety_screen_v1.md"):
        assert bp.render(_read(name)) == _read(name)


def test_screen_rules_come_from_the_pack_in_order():
    b = bp.load_brand()
    ids = [r.rule_id for r in ss.RULES]
    assert ids[: len(b.label_safety_rules)] == [r.rule_id for r in b.label_safety_rules]
    assert ids[len(b.label_safety_rules) :] == [
        "dose_change", "hospital_death", "side_effect_words", "pregnancy", "overdose_error",
        "lack_of_effect", "recurrence_on_therapy", "off_label", "product_complaint",
        "drug_safety_reference",
    ]  # fmt: skip
    dose = next(r for r in ss.RULES if r.rule_id == "dose_change")
    assert "therapy|Kisqali|ribociclib)" in dose.pattern
    assert ss.PROMPT_VERSION == "safety_screen_v3"


def _write_pack(tmp_path: Path, **over) -> Path:
    d = {
        "brand_id": "demo",
        "product": "Brandx",
        "generic": "genericx",
        "country": "US",
        "indication": "an example indication",
        "sources": [],
        "label_safety_rules": [
            {
                "rule_id": "x_rule",
                "category": "adverse_event",
                "pattern": r"\bx\b",
                "basis": "LABEL x",
            }
        ],
    }
    d.update(over)
    (tmp_path / d["brand_id"]).mkdir()
    (tmp_path / d["brand_id"] / "brand.yaml").write_text(yaml.safe_dump(d), encoding="utf-8")
    return tmp_path


def test_a_second_brand_is_configuration_only(tmp_path):
    other = bp.load_brand("demo", _write_pack(tmp_path))
    for name in (
        "post_interaction_v12.md", "pre_call_v12.md", "safety_screen_v2.md",
        "post_interaction_v13.md", "pre_call_v13.md", "safety_screen_v3.md",
    ):  # fmt: skip
        text = bp.render(_read(name), other)
        assert "Brandx" in text and "Kisqali" not in text and "ribociclib" not in text
    rules = ss.build_rules(other)
    assert rules[0].rule_id == "x_rule"
    assert (
        "therapy|Brandx|genericx)" in next(r for r in rules if r.rule_id == "dose_change").pattern
    )


def test_unknown_placeholder_is_an_error():
    with pytest.raises(KeyError):
        bp.render("about {{brand.price}}")


def test_incomplete_pack_is_an_error(tmp_path):
    with pytest.raises(ValueError):
        bp.load_brand("demo", _write_pack(tmp_path, indication=""))


def test_v13_and_screen_v3_add_pharmacist_and_np_pa_roles():
    """SPEC v1.18 (mentor review 2026-12-02): new speaker roles reach the new prompts only."""
    from pfna.prompting import _schema_text

    assert "advanced_practice_provider" in _read("safety_screen_v3.md")
    assert "advanced_practice_provider" not in _read("safety_screen_v2.md")
    assert "pharmacist" in _schema_text("post_interaction", "v13")
    assert "pharmacist" not in _schema_text("post_interaction", "v12")
