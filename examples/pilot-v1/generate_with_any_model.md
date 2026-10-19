# Portable generation prompt — version 1.0.0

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
