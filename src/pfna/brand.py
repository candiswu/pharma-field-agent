"""Brand pack loader (ROADMAP_V2 A3, SPEC v1.13, decision D5).

Everything brand-specific lives in `brands/<brand_id>/brand.yaml`: product and generic name,
country, indication, the sources behind them, and the label-based safety keyword rules. The engine
reads the pack; prompts carry `{{brand.<field>}}` placeholders that `render` fills in.

A second brand is a new folder, not new code. Unknown placeholders are an error, never left in a
prompt silently.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml

BRANDS_DIR = Path(__file__).resolve().parents[2] / "brands"
DEFAULT_BRAND = "kisqali"
_PLACEHOLDER = re.compile(r"\{\{\s*brand\.(\w+)\s*\}\}")
TEXT_FIELDS = ("brand_id", "product", "generic", "country", "indication")


@dataclass(frozen=True)
class LabelRule:
    rule_id: str
    category: str
    pattern: str
    basis: str


@dataclass(frozen=True)
class Brand:
    brand_id: str
    product: str
    generic: str
    country: str
    indication: str
    sources: tuple[str, ...]
    label_safety_rules: tuple[LabelRule, ...]
    competitors: tuple[str, ...] = ()  # names a comparative claim would mention (compliance check)


@cache
def load_brand(brand_id: str = DEFAULT_BRAND, brands_dir: Path = BRANDS_DIR) -> Brand:
    path = brands_dir / brand_id / "brand.yaml"
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    missing = [f for f in TEXT_FIELDS if not str(d.get(f) or "").strip()]
    if missing:
        raise ValueError(f"brand pack {path} is missing {missing}")
    if d["brand_id"] != brand_id:
        raise ValueError(f"brand pack {path} says brand_id={d['brand_id']!r}")
    rules = tuple(LabelRule(**r) for r in d.get("label_safety_rules") or [])
    for r in rules:
        re.compile(r.pattern)  # fail at load time, not mid-screen
    return Brand(
        brand_id=d["brand_id"],
        product=d["product"],
        generic=d["generic"],
        country=d["country"],
        indication=d["indication"],
        sources=tuple(d.get("sources") or ()),
        label_safety_rules=rules,
        competitors=tuple(d.get("competitors") or ()),
    )


def render(text: str, brand: Brand | None = None) -> str:
    """Fill `{{brand.<field>}}` placeholders. Text without placeholders comes back unchanged."""
    b = brand or load_brand()

    def sub(m: re.Match) -> str:
        field = m.group(1)
        if field not in TEXT_FIELDS:
            raise KeyError(f"unknown brand placeholder {{{{brand.{field}}}}}")
        return getattr(b, field)

    return _PLACEHOLDER.sub(sub, text)
