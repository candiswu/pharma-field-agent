# Brand packs

Everything brand-specific that PFNA's engine reads lives in `brands/<brand_id>/brand.yaml` (ROADMAP_V2 A3,
SPEC v1.13, decision D5, Dec 2 2026):

| Field | Used by |
|---|---|
| `product`, `generic`, `country`, `indication` | Prompt placeholders `{{brand.*}}` (post-interaction/pre-call v12, safety screen v2), rep app PA caption, the `dose_change` safety rule |
| `label_safety_rules` | The safety screen's label-based keyword rules (from the prescribing information's Warnings and Precautions) |
| `sources` | Source-register rows behind the pack's facts |

**What a pack does not cover yet** (say so if asked): the payer/PA, territory and goal rules are already separate files in
`config/`; the insights prompt (`insights_v1`) and the generation prompts still name Kisqali in their text; handler roles
(A8) are company-wide in `src/pfna/schemas.py`. A second brand would need its own synthetic notes, eval answers and a
review of A4/A6/A8 by that brand's team. Drug safety, MLR review and the project invariants (`tests/test_invariants.py`) are company-wide and stay in
the engine.

Loader: `src/pfna/brand.py`. Tests: `tests/test_brand_pack.py` (renders identical prompts for Kisqali; a fictional
second pack renders with no Kisqali text).
