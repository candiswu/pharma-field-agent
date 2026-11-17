"""Earlier scripted structural prototype; optional reference only. No LLM or real audio."""
import argparse
import calendar
from collections import Counter
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import random

VERSION = '0.2.0'
CATALOG_PATH = Path(__file__).with_name('scenario_catalog.json')
CATALOG = json.loads(CATALOG_PATH.read_text(encoding='utf-8'))
SCENARIO_RECORDS = {r['scenario_id']: r for r in CATALOG['scenarios']}
SCENARIOS = [(r['scenario_id'], r['fictional_transcript'], r['intended_actions'], r['intended_routes']) for r in CATALOG['scenarios']]


def validate_catalog(catalog):
    ids = [r['scenario_id'] for r in catalog['scenarios']]
    require(len(ids) == len(set(ids)), 'duplicate scenario ID')
    for record in catalog['scenarios']:
        require(bool(record['source_ids']), 'scenario without source')
        for sid in record['source_ids']:
            require(sid in catalog['sources'], 'unknown source')
            require(catalog['sources'][sid]['url'].startswith('https://'), 'invalid source URL')
        for key in ('supported_fact', 'source_locator', 'simulation_assumptions', 'learning_purpose', 'evidence_type'):
            require(bool(record[key]), 'missing evidence or assumption')


def stamp(value):
    return value.isoformat(timespec='seconds') + 'Z'


def build(seed=42):
    rng = random.Random(seed)
    accounts = [{'account_id': f'ACCOUNT_{i:03}'} for i in range(1, 7)]
    sites = [{'site_id': f'SITE_{i:03}', 'account_id': accounts[(i-1)//2]['account_id']} for i in range(1, 13)]
    hcps = [{'hcp_id': f'HCP_{i:03}', 'site_id': sites[(i-1)//2]['site_id'], 'specialty': 'medical_oncology'} for i in range(1, 25)]
    activity, interactions, intentions, reviews = [], [], [], []
    # Balanced scenario coverage is deliberate enrichment, not real prevalence.
    for h, hcp in enumerate(hcps):
        for month in range(1, 7):
            month_end = datetime(2026, month, calendar.monthrange(2026, month)[1], 23, 59)
            for brand in ('Kisqali', 'Verzenio'):
                activity.append({'hcp_id': hcp['hcp_id'], 'month': f'2026-{month:02}-01', 'brand': brand, 'new_starts': rng.randint(0, 8), 'data_available_at': stamp(month_end + timedelta(days=45))})
            s = SCENARIOS[(h * 6 + month - 1) % len(SCENARIOS)]
            scenario_id, text, actions, routes = s
            when = datetime(2026, month, rng.randint(2, 26), 15, rng.randint(0, 59))
            iid = f'INTERACTION_{len(interactions)+1:04}'
            interactions.append({'interaction_id': iid, 'hcp_id': hcp['hcp_id'], 'interaction_datetime': stamp(when), 'note_available_datetime': stamp(when + timedelta(hours=rng.randint(1, 24))), 'field_user_id': f'REP_{h//6+1:02}', 'transcript_text': text})
            intentions.append({'interaction_id': iid, 'scenario_id': scenario_id, 'intended_actions': actions, 'intended_routes': routes, 'status': 'unreviewed_generator_intent', 'catalog_version': CATALOG['version'], 'source_ids': SCENARIO_RECORDS[scenario_id]['source_ids'], 'evidence_type': SCENARIO_RECORDS[scenario_id]['evidence_type']})
            reviews.append({'interaction_id': iid, 'reviewer': None, 'findings': None, 'acceptable_actions': None, 'required_routes': None, 'review_status': 'unreviewed'})
    return {'accounts': accounts, 'sites': sites, 'hcps': hcps, 'activity': activity, 'interactions': interactions, 'generation_intent': intentions, 'review_labels': reviews}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(data):
    """Validate structure and chronology, not pharmaceutical realism."""
    indexes = {}
    for table, key in [('accounts', 'account_id'), ('sites', 'site_id'), ('hcps', 'hcp_id'), ('interactions', 'interaction_id')]:
        values = [row[key] for row in data[table]]
        require(len(values) == len(set(values)), f'duplicate {key}')
        indexes[table] = set(values)
    for row in data['sites']:
        require(row['account_id'] in indexes['accounts'], 'orphan account')
    for row in data['hcps']:
        require(row['site_id'] in indexes['sites'], 'orphan site')
    keys = set()
    for row in data['activity']:
        require(row['hcp_id'] in indexes['hcps'], 'orphan activity HCP')
        require(type(row['new_starts']) is int and row['new_starts'] >= 0, 'invalid starts')
        month = datetime.strptime(row['month'], '%Y-%m-%d')
        require(month.year == 2026 and 1 <= month.month <= 6 and month.day == 1, 'invalid activity month')
        require(row['brand'] in ('Kisqali', 'Verzenio'), 'invalid brand')
        end = month.replace(day=calendar.monthrange(month.year, month.month)[1], hour=23, minute=59)
        require(row['data_available_at'] > stamp(end), 'activity available before period ends')
        key = (row['hcp_id'], row['month'], row['brand'])
        require(key not in keys, 'duplicate activity')
        keys.add(key)
    expected = {(h, f'2026-{m:02}-01', b) for h in indexes['hcps'] for m in range(1, 7) for b in ('Kisqali', 'Verzenio')}
    require(keys == expected, 'incomplete activity grid')
    for row in data['interactions']:
        require(row['hcp_id'] in indexes['hcps'], 'orphan interaction HCP')
        require(row['note_available_datetime'] >= row['interaction_datetime'], 'note available before interaction')
        datetime.strptime(row['note_available_datetime'], '%Y-%m-%dT%H:%M:%SZ')
        require('2026-01-01' <= row['interaction_datetime'] < '2026-07-01', 'interaction outside window')
        require(bool(row['transcript_text'].strip()), 'empty transcript')
        require(set(row) == {'interaction_id', 'hcp_id', 'interaction_datetime', 'note_available_datetime', 'field_user_id', 'transcript_text'}, 'unexpected source field / label leakage')
    for table in ('generation_intent', 'review_labels'):
        ids = [r['interaction_id'] for r in data[table]]
        require(len(ids) == len(set(ids)) and set(ids) == indexes['interactions'], 'label linkage mismatch')
    require({r['scenario_id'] for r in data['generation_intent']} == {s[0] for s in SCENARIOS}, 'missing scenario')


def write_pilot(output, seed=42):
    validate_catalog(CATALOG)
    data = build(seed)
    validate(data)
    # Refuse overwrites so reviewer annotations are not accidentally destroyed.
    output = Path(output)
    require(not output.exists() or not any(output.iterdir()), 'output directory is not empty; choose a new run directory')
    output.mkdir(parents=True, exist_ok=True)
    hashes = {}
    catalog_bytes = CATALOG_PATH.read_bytes()
    (output / 'scenario_catalog_snapshot.json').write_bytes(catalog_bytes)
    hashes['scenario_catalog_snapshot.json'] = hashlib.sha256(catalog_bytes).hexdigest()
    for table, rows in data.items():
        rel = Path('private_labels/generation_intent.jsonl') if table == 'generation_intent' else Path(table + '.jsonl')
        path = output / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        content = ''.join(json.dumps(r, ensure_ascii=False, sort_keys=True) + '\n' for r in rows)
        path.write_text(content, encoding='utf-8')
        hashes[str(rel)] = hashlib.sha256(content.encode()).hexdigest()
    by_id = {r['interaction_id']: r for r in data['interactions']}
    seen = set()
    packet = ['# Pilot review packet', '', 'All excerpts are scripted and fictional. No audio or ASR was used. These examples are for development, not held-out evaluation.', '', 'This packet has blank annotations; the separate research register contains draft actions. Do not consult it before independent labeling. Research supports topics, not real call frequencies.', '', 'For each example, independently record findings and exact evidence, brand/speaker, negation, temporality, acceptable actions, required parallel routes, realism concerns, and missing context. Do not consult generator intent before labeling. Mark uncertain rather than guessing. No answer key is included below.', '']
    for label in data['generation_intent']:
        if label['scenario_id'] in seen:
            continue
        seen.add(label['scenario_id'])
        row = by_id[label['interaction_id']]
        packet += [f"## {row['interaction_id']}", '', row['transcript_text'], '', 'Reviewer observations: ____________________', '']
    (output / 'review_packet.md').write_text('\n'.join(packet), encoding='utf-8')
    hashes['review_packet.md'] = hashlib.sha256((output / 'review_packet.md').read_bytes()).hexdigest()
    manifest = {'generator_version': VERSION, 'scenario_catalog_version': CATALOG['version'], 'research_date': CATALOG['researched_at'], 'research_scope': 'topic evidence; not transcript authenticity, prevalence, or company SOP validation', 'seed': seed, 'scope': 'US adjuvant Kisqali, HR+/HER2- stage II-III high recurrence risk eBC; Verzenio context', 'window': ['2026-01-01', '2026-06-30'], 'source_constants': {'field_role': 'sales', 'interaction_status': 'completed', 'synthetic_only': True, 'audio_generated': False}, 'counts': {k: len(v) for k, v in data.items()}, 'scenario_counts': dict(Counter(r['scenario_id'] for r in data['generation_intent'])), 'limitations': ['scripted, repeated short excerpts; no linguistic diversity validation', 'balanced scenarios are not population prevalence', 'independent synthetic initiation counts; no causal or market model', '45-day availability lag is an assumption', 'no real clinical, commercial, ASR, privacy, or agent validation'], 'sha256': hashes, 'structural_validation': 'passed'}
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('data/pilot'))
    parser.add_argument('--seed', type=int, default=42)
    args = parser.parse_args()
    result = write_pilot(args.output, args.seed)
    print(json.dumps({'status': 'structural_checks_passed', 'counts': result['counts'], 'output': str(args.output)}, indent=2))
