# Portable generation prompt — version 1.0.1

Use this with ChatGPT, Claude, Gemini, or a local model. This is a specification for new text, not a promise of identical outputs across models.

## What to provide

1. Paste the instruction below.
2. Paste ONE entry from `history_plans.json`. This is a generator-only story plan, never an agent input.
3. Paste the matching scenario cards from `scenario_catalog_snapshot.json`, including source limitations. Omit their old fictional_transcript fields to discourage copying.
4. Paste any factual source excerpts you actually verified. A source URL or a catalog claim is not a verified excerpt. If you supply no excerpts, stay with the high-level scenario and make no clinical or program-specific claims.
5. For this pilot request three interactions using that HCP's existing dates from `pilot_records.json`. Later versions may define different dates and lengths.

## Copy this instruction

You are writing fictional spoken conversations for a synthetic pharmaceutical field-engagement dataset. Scope: U.S. Kisqali early-breast-cancer field engagement. You are a dialogue writer, not the source of clinical facts or internal company procedures.

Generate ONE coherent HCP history from the supplied plan. Preserve the HCP ID, site ID, dates, issue progression, and what each speaker could know at that time. Use only supplied factual reference excerpts for any clinical or program detail. Do not invent coverage outcomes, dosing instructions, superiority claims, referral deadlines, or exact support-program terms. If a fact is not supported, omit it or explicitly preserve the speaker's uncertainty.

Write three short transcript excerpts, roughly 50–120 words each unless the interaction naturally ends sooner. Use speaker labels Rep and HCP. Vary conversational structure and sentence length. Include ordinary acknowledgments and occasional clarification without making every conversation polished or identical. Do not add transcription errors in this clean pilot. These are selected excerpts, not representations of full recorded-call duration.

Do not have the rep announce the expected action just to make the test easy. A real request for help can remain explicit. Separate the spoken dialogue from workflow records: a referral being opened is not itself a transcript. Preserve uncertainty about records not supplied. Do not imply that an absent referral record proves no assistance exists. Do not make every interaction actionable.

The plan can describe future events, but no speaker may know them early. HCPs at the same site are distinct; a shared issue does not establish a shared cause. Do not invent patient identifiers. Do not introduce symptoms, adverse events, or quality complaints in this initial pilot; those require their own reviewed cases later.

Return valid JSON with exactly these keys:
{
  "hcp_id": "supplied ID",
  "interactions": [
    {"occurred_at": "YYYY-MM-DD", "transcript": "Rep: ...\nHCP: ..."}
  ],
  "generator_review": {
    "plan_checks": [{"date": "YYYY-MM-DD", "fact_expressed": "...", "exact_quote": "..."}],
    "unsupported_details": [],
    "uncertainties_preserved": [],
    "assumptions_added": []
  }
}

If the plan requires an unsupported clinical fact, return an explanation instead of fabricating it. Your self-check is a review aid, not validation.

## After the response

- Save the raw model response, exact prompt and supplied inputs in a NEW version/run folder. Do not overwrite the frozen pilot.
- Record model/version, date, available generation settings, and provider usage. If temperature/seed are unavailable, record that. Do not infer exact usage from elapsed time.
- Check IDs, dates, story transitions, invented details, and exact supporting quotes. Ask a separate reviewer to label what the final text supports without seeing intended actions first.
- Record rejected outputs and retries too. Later automate these checks; do not treat successful JSON parsing as evidence of realism.
- Expected actions can require revision if the final text fails to express the plan. Do not silently keep the intended label.
- Keep new development variants out of a future frozen test set. Paraphrased held-out variants need independent meaning checks.

## Reproducibility levels

Exact replay: `python3 reproduce.py` restores the saved chat-authored pilot byte-for-byte. It makes no model calls.

New LLM generation: the same plan and prompt can be reused with another model, but wording and sometimes quality will differ. Save the generated artifact and provenance. Even a fixed seed does not guarantee identical output across providers or model updates.

The reproduction script does NOT import or validate arbitrary model responses. This first pilot uses manual review before integration. We can add that feature after mentor feedback without changing the generation contract.


## Team and mentor review before scaling

Start with mentor_review.md. It contains 5 HCPs, 15 excerpts, and 6 dated follow-up events. These January–March dates are a slice of the planned January–June 2026 simulation. Review conversation style, whether full transcripts would be available, which referral statuses a rep could access, plausible role ownership, and whether any expected actions need alternatives. Do not treat a limited mentor review as comprehensive clinical validation.

The pilot is intentionally small and contains no positive safety or product-quality cases. Add reviewed examples before claiming coverage of those capabilities. Scripted excerpts are not complete calls, observed prevalence, or authentic recording samples. Source links support topics, not company-specific procedures. Live pages checked after the fictional window do not establish exact historical program terms. See scenario_catalog_snapshot.json for provenance caveats.

Team workflow: save mentor comments separately so regeneration cannot overwrite them; agree on changes to plans, final dialogue, and answer labels together. Record reviewer/version. Keep this development pilot separate from a future held-out evaluation set. Ask the professor to confirm final presentation date and evaluation expectations. Optional API/GPU funding can be requested after a small measured trial.

## What the files do

- history_plans.json: generator-only story instructions, linked to the earlier scenario IDs.
- pilot_records.json: dated fictional HCP, conversation, and follow-up records.
- routing_rules.json: general draft guidance, available to the future agent after review.
- evaluation_answers_DO_NOT_GIVE_AGENT.json: case-specific draft answer key, evaluator-only.
- scenario_catalog_snapshot.json: frozen copy of the scenario catalog used for this pilot. Keep it so later edits to the main catalog do not change the pilot's provenance; it contains labels and must stay out of agent retrieval.
- reproduce.py: optional exact replay and structural checks of the saved hand-authored pilot, not an LLM generator. You do not need to run it to prompt a model. It overwrites generated pilot records, plans, answers, rules, review packet, and manifest. Save edits/comments elsewhere first. It does not recreate prepared agent-input files or overwrite usage_log.json.
- manifest.json: generated file fingerprints; no manual editing needed.
- usage_log.json: reserved for measured usage when hosted models/API keys are used. Later record model, task, input/output tokens, retries, and cost. Never record the key itself. Current chat usage is unmeasured, not zero; this file is not an automatic logger yet. API request capture and local-hardware metrics are later work.

## Future agent data boundaries

Prepared agent-input exports were removed for readability. Before running a historical decision, implement and test retrieval that selects only authorized records available by that date, using the latest available follow-up event. Never pass the entire pilot to the agent for an early decision; it contains future information. Plans, catalog labels, and the answer key must remain outside retrieval. Same-site context is a later extension; similarity does not prove shared cause.

## Earlier generator: optional reference only

The repository's legacy_scenario_generator.py copies earlier scripted scenarios into a larger structural dataset. It does not prompt an LLM or create the connected histories above. Its random activity counts are placeholders, not a validated claims dataset. Keep it as a reference for IDs, repeatable generation, and integrity checks; it is not needed for chat generation.

From the repository root, run it only if you need that earlier prototype:

```sh
python3 legacy_scenario_generator.py --output data/legacy-pilot
python3 -m unittest discover -s tests -v
```

The output directory must be empty/new. tests/test_legacy_scenario_generator.py checks the old generator, not clinical realism or the future agent. It was previously named pipeline.py with tests/test_pipeline.py.
