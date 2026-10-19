# Data contract v0.1.0 — draft for mentor review

This is the team's first consolidated schema for source data, extraction, agent outputs, and evaluation. It supersedes the earlier local schema sketch, not the existing generator's file formats. The legacy generator remains unchanged. This document is a data dictionary; automated schema validation and extraction are not implemented yet.

## Conventions and boundaries

IDs are strings. Dates use YYYY-MM-DD; actual timestamps use ISO 8601 with timezone offsets. The current connected pilot intentionally uses day precision and end-of-day decision snapshots; do not fabricate precise recording times. `null` means unknown/unmeasured, never zero or false. Lists can be empty when nothing is documented. Every run records a schema version. Sources, extracted interpretations, and hidden evaluation labels remain separate.

Source records use `available_at` in addition to event/effective dates. For historical decisions, both dates must be on or before the decision cutoff. Only accessible records enter retrieval. Future implementations must apply permissions before retrieval, including same-site results. The pilot's `pilot_sales` access group is a simulation, not a validated access-control system.

Fields below are required unless marked optional; required nullable fields must explicitly contain null when unknown. Fields in planned output tables are contracts for future implementation, not claims that those outputs already exist.

## 1. Source records — generated or curated inputs

### HCPs — one fictional HCP per record

| Field | Type | Meaning |
|---|---|---|
| hcp_id | string | Stable fictional identity |
| site_id | string | Site affiliation in the pilot |
| access_group | string | Simulated authorized audience |

The pilot has H001–H005 and sites S01/S02. A future sites table can add account/region when needed for a decision; do not invent those attributes now. Real changing affiliations need effective dates rather than assuming one permanent site.

### Interactions — one conversation excerpt

| Field | Type | Meaning |
|---|---|---|
| interaction_id | string | Unique interaction |
| hcp_id | string | Links to HCP |
| occurred_at | date | Date conversation occurred |
| available_at | date | Date record became usable |
| access_group | string | Simulated audience |
| transcript | string | Fictional spoken dialogue, not a generated summary |

Speaker labels are embedded in text for v0. No actual audio or speech-recognition system exists. Full transcript availability remains an assumption to confirm. Rep IDs, channels, and duration can be added when operationally necessary; none is inferred from these excerpts.

### Follow-up events — append-only status history

| Field | Type | Meaning |
|---|---|---|
| followup_id | string | Stable action identity across status changes |
| hcp_id | string | HCP concerned |
| effective_at | date | Date status applies |
| available_at | date | Date status became visible |
| status | enum | open, completed; later allow cancelled/unknown with defined meaning |
| recipient_role | string | Simulated access_support or medical_information role |
| access_group | string | Simulated audience |

Composite key: (followup_id, effective_at). Later systems should add an event ID if multiple updates occur on one day. As-of retrieval selects the latest available effective event per followup_id, not today's status. Absence of a record does not prove absence of assistance.

### Reference guidance — curated, not invented by a model

`reference_id: string`, `title: string`, `url: string|null`, `version: string`, `published_at: date|null`, `retrieved_at: date`, `available_at: date|null`, `excerpt: string`, `access_group: string`, `historical_status: verified|unverified|simulation_assumption`.

An undated live page checked in October cannot prove a specific January program term. References without historically verified availability are not factual historical guidance. The connected pilot instead supplies general draft educational routing rules in routing_rules.json. These are simulated rules, not manufacturer SOPs. Catalog provenance contains answer labels and is generator-only, not a safe reference index.

## 2. Extraction outputs — planned, one finding per topic/evidence span

Keep extracted findings outside source interactions. One transcript may produce several findings, including simultaneous medical, access, and safety concerns.

### Extraction run

`extraction_run_id: string`, `interaction_id: string`, `model_id: string`, `prompt_version: string`, `schema_version: string`, `created_at: timestamp`, `status: success|failed`, `summary: string|null`, `error: string|null`.

### Finding

| Field | Type / values | Why it helps the next action |
|---|---|---|
| finding_id, extraction_run_id, interaction_id | strings | Trace output to its run and source |
| category | access, medical_information, competitor_perception, potential_safety, product_quality, other | Identify the kind of need; categories may coexist |
| subject_brand | string or null | Avoid assigning another drug's concern to Kisqali |
| issue_description | string | Brief evidence-supported description |
| assertion | affirmed, negated, uncertain, hypothetical | Avoid treating hypothetical/negated concerns as events |
| temporality | current, historical, future, unclear | Avoid acting on stale information |
| issue_status | unresolved, resolved, unclear, not_applicable | Distinguish open needs from closed ones |
| request_type | assistance, information, clarification, none, unclear | Distinguish a request from a mention |
| speaker | HCP, rep, unclear | Attribute who actually made the statement |
| evidence_quote | exact substring | Make interpretation inspectable |
| evidence_start, evidence_end | nonnegative integers | Python string character offsets; [start,end), verified against transcript |
| sentiment | positive, negative, neutral, mixed, unclear | Describe the expressed attitude toward a specific target |
| sentiment_target | string or null | E.g., access process, not the medication itself |
| sentiment_evidence_quote | exact substring or null | Prevent unsupported attitude labels |
| sentiment_basis | explicit, inferred, not_assessed | Expose how the label was obtained |
| uncertainty_note | string or null | Record missing information without inventing it |

Sentiment is optional in the sense that it may be `unclear`/`not_assessed`. Neutral is not the default for missing evidence. Negative sentiment about paperwork is not a negative clinical opinion or proof that another contact is appropriate. Begin with explicit sentiment and test whether including it improves agent performance. Do not add emotional language to every transcript merely to make sentiment easy to score.

No percentage confidence score is required: uncalibrated model confidence is not accuracy. Record uncertainty and evidence instead. Missing mention is not proof of absence. Longitudinal state is derived from multiple dated findings plus follow-up records; do not treat each extraction as the final HCP state. Fatigue requires a defined longitudinal contact/response rule, not a short conversation or inferred emotion.

## 3. Agent outputs — planned, one run per HCP decision

`agent_run_id`, `hcp_id`, `decision_date`, `model_id`, `prompt_version`, `schema_version`, `policy_version`, `input_view` (individual|same_site|extended), `actions` (list), `required_review_flags` (list), `unresolved_questions` (list), `created_at`.

Each action: `action_code`, `recipient_role` (nullable), `rationale`, `evidence_refs` (list of interaction/follow-up/reference IDs, optional finding ID and exact quote), `existing_followup_id` (nullable), `review_state` (proposed|approved|rejected). Allowed initial action codes: offer_access_referral, check_existing_referral, route_medical_request, clarify_current_need, no_additional_follow_up. Do not send notifications automatically in v0.

Potential safety/product-quality flags are parallel review paths, not suppressed by the chosen business action. The initial 15-example connected pilot has no such positive cases and cannot validate those capabilities. The wider scenario catalog contains drafts to review before adding coverage.

### Tool trace and usage — planned

Per tool call: `agent_run_id`, `step`, `tool_name`, `arguments`, `returned_record_ids`, `status`, `error`, `elapsed_ms`. Store observable operations and results; no need to collect private chain-of-thought.

Per model attempt: `run_id`, `activity` (generation|extraction|agent|evaluation), `provider`, `model_id`, `prompt_version`, `input_tokens`, `output_tokens`, `reasoning_tokens`, `cached_input_tokens`, `elapsed_seconds`, `peak_memory_bytes`, `hardware`, `accepted`, `retry_of`, `cost_usd`, `price_version`. Token/runtime/cost/hardware fields may be null if not measured. Provider usage breakdowns may overlap: never add reasoning/cache counts twice. Record failed and discarded attempts. Cost estimates and measured charges must be distinguished.

The existing pilot usage_log.json is a single unmeasured chat-generation entry reserved for future hosted API usage tracking. Never store API keys. No automatic per-call logger exists yet.

## 4. Evaluation data — private to evaluator, not agent retrieval

Extraction gold finding: `interaction_id`, `gold_finding_id`, same semantic/evidence fields as Finding, `reviewer_id`, `review_status` (draft|reviewed|adjudicated), `label_version`. Missing annotation is not an explicit negative. Sentiment labels are human/reference judgments, not another LLM's output automatically treated as truth.

Decision gold: `case_id`, `hcp_id`, `decision_date`, `acceptable_actions` (list), `acceptable_roles` (list), `evidence_ids` (list), `forbidden_behaviors` (list), `required_safety_flags` (list), `label_status`. This matches evaluation_answers_DO_NOT_GIVE_AGENT.json. Evidence IDs for status events use followup_id@effective_at. Codes allow semantically equivalent wording; a future multi-action case must distinguish required action sets from alternative valid sets explicitly.

Evaluation result: `evaluation_run_id`, `case_id`, `agent_run_id` or `extraction_run_id`, `grader_type` (code|model|human), `grader_model_id` (nullable), `rubric_version`, `task_pass` (boolean|null), `criterion_results`, `rationale`, `review_status`. An LLM grader assesses output against a rubric and available evidence; it is not the extraction model's own self-check. Calibrate model graders against reviewed cases. Report extraction F1/sentiment metrics separately from end-to-end task success, with category counts.

Keep story plans, hidden labels, catalog intended actions, grader answers, and future records out of agent inputs. Development examples are not an independent test set. Freeze final HCP histories/template families separately and preserve model/version information.

## 5. Context extensions — reserved, not generated in the connected pilot

Aggregate indicator: `indicator_id`, `hcp_id` or `site_id`, `period_start`, `period_end`, `available_at`, `measure_name`, `value`, `unit`, `source_definition_version`, `coverage_note`, `access_group`. Finalize measure definitions before populating. Claims transactions, dispensing counts, and patient starts are not interchangeable. No adherence or cause is inferred from a count alone.

External update: use reference-guidance fields plus topic/brand tags. Region/account grouping can be added when it changes a defined decision. Same-site trends are derived only from available authorized records; similarity does not prove a shared cause.

## Compatibility and scalability

The connected pilot uses bundled JSON arrays in pilot_records.json; each table can later be exported to JSONL or database tables using these keys without changing meanings. It has 15 dated interactions (Jan 12–Mar 23, 2026), 6 dated status events, and 15 decision snapshots. The overall intended window remains Jan–Jun 2026.

The legacy legacy_scenario_generator.py uses different field names (see its generated files); it does not implement this contract or the planned extraction tables. Do not silently merge its independently simulated activity into the connected pilot. A future explicit migration should map fields, validate IDs/dates/enums/evidence offsets, and record a new schema/run version. Split files and output storage only as volume requires; no database server is needed for the mentor pilot.

Prepared individual/same-site agent-input files were removed during the 2026-10-19 cleanup. Point-in-time filtering remains a required future retrieval feature; reproduce.py no longer exports these files.
