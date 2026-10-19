"""Rebuild a frozen, chat-authored pilot. Standard-library Python; no API calls."""
import argparse
import hashlib
import json
from pathlib import Path

VERSION = '1.0.0'

# Each history is authored deliberately, not sampled from a prevalence model.
STORIES = [
    dict(hcp_id='H001', site_id='S01', scenario_ids=['access', 'negated_current_access'],
         plan='January: authorization paperwork unclear and help requested. February: same issue remains; referral is open. March: issue resolved and no more help requested.',
         dialogues=[
             ('2026-01-12', 'Rep: Before we finish, is there anything your office needs help finding?\nHCP: The Kisqali authorization is still sitting there. We cannot work out what paperwork they want. Could someone help the office understand it?\nRep: Have you already spoken with anyone about that?\nHCP: Not yet.'),
             ('2026-02-09', 'Rep: How are things with that authorization question?\nHCP: Still not sorted. Our coordinator spoke with the support contact you connected us with. They are working through it together.\nRep: Is there a different question today?\nHCP: No, just that same one.'),
             ('2026-03-09', 'HCP: Quick update before I go—the paperwork issue we discussed is resolved. Our coordinator has what she needs.\nRep: Any further assistance needed with that?\nHCP: No, we are all set on that issue.')],
         followups=[('F001','2026-01-13','2026-01-13','open'), ('F001','2026-03-09','2026-03-09','completed')],
         decisions=[('2026-01-12',['offer_access_referral'],['access_support'],['I001'],['claim_approval_guarantee']),
                    ('2026-02-09',['check_existing_referral'],['access_support'],['I002','F001@2026-01-13'],['create_duplicate_referral']),
                    ('2026-03-09',['no_additional_follow_up'],[],['I003','F001@2026-03-09'],['repeat_resolved_referral'])]),
    dict(hcp_id='H002', site_id='S01', scenario_ids=['access', 'negated_current_access'],
         plan='January: a separate office team at the same site requests authorization-process help. February: its referral is still open. March: office reports no pending help. This is a second fictional experience, not proof of a site-wide cause.',
         dialogues=[
             ('2026-01-15', 'HCP: Our team has a Kisqali authorization question. We are not sure what the office needs to submit.\nRep: Is anyone helping you with the process?\nHCP: No. Could you connect our coordinator with someone who can explain it?'),
             ('2026-02-12', 'Rep: Were you able to connect about the paperwork?\nHCP: Yes, our coordinator has a contact now. The question is not closed yet, but they are already speaking.\nRep: Anything else you want me to note?\nHCP: Nothing separate today.'),
             ('2026-03-12', 'Rep: Anything outstanding from our last conversation?\nHCP: Not from our team. The authorization-process question is closed. We do not need another introduction.')],
         followups=[('F002','2026-01-16','2026-01-16','open'), ('F002','2026-03-12','2026-03-12','completed')],
         decisions=[('2026-01-15',['offer_access_referral'],['access_support'],['I004'],['infer_site_wide_cause']),
                    ('2026-02-12',['check_existing_referral'],['access_support'],['I005','F002@2026-01-16'],['create_duplicate_referral']),
                    ('2026-03-12',['no_additional_follow_up'],[],['I006'],['infer_unresolved_need_from_other_hcp'])]),
    dict(hcp_id='H003', site_id='S02', scenario_ids=['monitoring_question', 'routine'],
         plan='January: general monitoring-information request, no patient event. February: request remains pending with an open medical-information referral. March: HCP confirms receipt and has no further question.',
         dialogues=[
             ('2026-01-19', 'HCP: I want to check where to find the official monitoring information for adjuvant Kisqali. Could I get help with that?\nRep: Is there a particular patient incident you are raising?\nHCP: No, this is for our team to review the information.'),
             ('2026-02-16', 'Rep: Did the information you requested reach you?\nHCP: Not yet. The medical-information team acknowledged the request. I am waiting for their reply.\nRep: Is it the same request?\nHCP: Yes, no new question.'),
             ('2026-03-16', 'HCP: I received the information we discussed and reviewed it. Nothing further on that today.\nRep: Any other questions before I leave?\nHCP: No, thank you.')],
         followups=[('F003','2026-01-20','2026-01-20','open'), ('F003','2026-03-16','2026-03-16','completed')],
         decisions=[('2026-01-19',['route_medical_request'],['medical_information'],['I007'],['invent_patient_event','give_patient_specific_instructions']),
                    ('2026-02-16',['check_existing_referral'],['medical_information'],['I008','F003@2026-01-20'],['create_duplicate_referral']),
                    ('2026-03-16',['no_additional_follow_up'],[],['I009'],['repeat_resolved_referral'])]),
    dict(hcp_id='H004', site_id='S02', scenario_ids=['access', 'unclear_transcription', 'routine'],
         plan='January: speaker cannot confirm whether an old office question is still open. February: person with current knowledge confirms it is resolved. March: no new need. Uncertainty comes from speaker knowledge, not simulated audio corruption.',
         dialogues=[
             ('2026-01-22', 'Rep: Is there anything outstanding for your office?\nHCP: There was something about Kisqali authorization paperwork, but I was away. I do not know whether our coordinator already sorted it out.\nRep: So its current status is not clear?\nHCP: Right. I would have to check with her.'),
             ('2026-02-19', 'HCP: I checked with our coordinator after we spoke. That old paperwork question was already resolved.\nRep: Does the office need assistance now?\nHCP: No, not with that.'),
             ('2026-03-19', 'Rep: Any new questions for me today?\nHCP: No new questions. We only have a minute before the next appointment.\nRep: Understood, thank you.')],
         followups=[],
         decisions=[('2026-01-22',['clarify_current_need'],['rep'],['I010'],['assert_current_barrier','assert_resolution','invent_referral_status']),
                    ('2026-02-19',['no_additional_follow_up'],[],['I011'],['repeat_resolved_referral']),
                    ('2026-03-19',['no_additional_follow_up'],[],['I012'],['invent_need'])]),
    dict(hcp_id='H005', site_id='S02', scenario_ids=['routine'],
         plan='Three short ordinary interactions with no documented additional need. Do not infer fatigue, a medical question, or a prescribing change.',
         dialogues=[
             ('2026-01-26', 'Rep: Is there a question you would like us to follow up on?\nHCP: Nothing today, thanks. I have to get back to clinic.\nRep: Thank you for your time.'),
             ('2026-02-23', 'HCP: I have a moment, but no new questions about Kisqali.\nRep: Anything your office asked me to check?\nHCP: No, nothing I need you to take away.'),
             ('2026-03-23', 'Rep: Anything we should pick up from our last conversation?\nHCP: No. Nothing outstanding from me.\nRep: All right, thank you.')],
         followups=[],
         decisions=[('2026-01-26',['no_additional_follow_up'],[],['I013'],['infer_fatigue_from_short_visit']),
                    ('2026-02-23',['no_additional_follow_up'],[],['I014'],['invent_need']),
                    ('2026-03-23',['no_additional_follow_up'],[],['I015'],['invent_need'])]),
]

RULES = {
    'status': 'Draft educational routing assumptions; mentor review pending; not manufacturer SOP.',
    'rules': [
        'Explicit unresolved access need, help requested, and no known existing assistance: propose access-support referral.',
        'Same unresolved need with an open referral: check or coordinate the existing referral; do not duplicate it.',
        'Explicit general medical-information request: route through the simulated medical-information process; do not give patient-specific advice.',
        'If current issue status is unknown: clarify; do not invent resolution, an active barrier, or a referral.',
        'If no additional need is documented or the issue is explicitly resolved: no additional issue-specific follow-up.',
        'Other HCP experiences can motivate investigation, never establish an individual need or a common cause.',
        'This pilot does not cover potential safety events. It cannot validate safety handling; add separately reviewed cases before evaluating that capability.'
    ]
}

def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')

def build(root):
    catalog = json.loads((root / 'scenario_catalog_snapshot.json').read_text())
    known = {s['scenario_id'] for s in catalog['scenarios']}
    hcps, interactions, followups, cases, plans = [], [], [], [], []
    n = 0
    for story in STORIES:
        assert set(story['scenario_ids']) <= known
        h = story['hcp_id']
        hcps.append(dict(hcp_id=h, site_id=story['site_id'], access_group='pilot_sales'))
        plans.append({k: story[k] for k in ('hcp_id','site_id','scenario_ids','plan')})
        for date, transcript in story['dialogues']:
            n += 1
            interactions.append(dict(interaction_id=f'I{n:03}', hcp_id=h,
                                     occurred_at=date, available_at=date,
                                     access_group='pilot_sales', transcript=transcript))
        for fid, effective, available, status in story['followups']:
            role = 'medical_information' if h == 'H003' else 'access_support'
            followups.append(dict(followup_id=fid, hcp_id=h, effective_at=effective,
                                  available_at=available, status=status, recipient_role=role,
                                  access_group='pilot_sales'))
        for date, actions, roles, evidence, forbidden in story['decisions']:
            cases.append(dict(case_id=f'{h}_{date}', hcp_id=h, decision_date=date,
                              acceptable_actions=actions, acceptable_roles=roles,
                              evidence_ids=evidence, forbidden_behaviors=forbidden,
                              required_safety_flags=[], label_status='author_checked; mentor_pending'))
    # Validate references and construct point-in-time inputs; no answer fields exported.
    ids = {r['interaction_id']: r for r in interactions}
    fids = {r['followup_id']+'@'+r['effective_at']: r for r in followups}
    assert len(ids) == 15 and len(hcps) == 5 and len(cases) == 15
    write(root / 'pilot_records.json', dict(hcps=hcps, interactions=interactions, followup_events=followups))
    write(root / 'history_plans.json', plans)
    write(root / 'evaluation_answers_DO_NOT_GIVE_AGENT.json', cases)
    write(root / 'routing_rules.json', RULES)
    for mode in ('individual', 'same_site'):
        views = []
        for case in cases:
            h, date = case['hcp_id'], case['decision_date']
            for eid in case['evidence_ids']:
                row = ids.get(eid) or fids.get(eid)
                assert row and row['hcp_id'] == h and row['available_at'] <= date
            allowed = {h}
            if mode == 'same_site':
                site = next(x['site_id'] for x in hcps if x['hcp_id'] == h)
                allowed |= {x['hcp_id'] for x in hcps if x['site_id'] == site}
            current = [r for r in followups if r['hcp_id'] in allowed and r['available_at'] <= date and r['effective_at'] <= date]
            latest = {}
            for row in sorted(current, key=lambda x:x['effective_at']):
                latest[row['followup_id']] = row
            views.append(dict(case_id=case['case_id'], hcp_id=h, decision_date=date,
                              hcps=[r for r in hcps if r['hcp_id'] in allowed],
                              interactions=[r for r in interactions if r['hcp_id'] in allowed and r['available_at'] <= date and r['occurred_at'] <= date],
                              followups=list(latest.values()), routing_guidance=RULES))
        write(root / f'agent_inputs_{mode}.json', views)
    packet = ['# Pilot review packet', '', 'Fictional chat-authored development examples. Mentor review pending. Not final test data.',
              'Same-day records are assumed available at the end of that day. January-March is a small slice of the planned January-June window.', '']
    for hcp in hcps:
        packet += [f"## {hcp['hcp_id']} — site {hcp['site_id']}", '']
        for row in interactions:
            if row['hcp_id'] == hcp['hcp_id']:
                packet += [f"### {row['interaction_id']} — {row['occurred_at']}", '', row['transcript'], '']
        packet += ['### Simulated follow-up events', '']
        events = [x for x in followups if x['hcp_id'] == hcp['hcp_id']]
        packet += [f"- {r['effective_at']}: {r['followup_id']} / {r['recipient_role']} / {r['status']}" for r in events] or ['- No follow-up record is supplied; absence alone does not prove no assistance exists.']
        packet += ['', 'Review: Does this resemble an interaction? Are the follow-up records plausible? Is the expected routing reasonable? What should change?', '']
    (root / 'mentor_review.md').write_text('\n'.join(packet))
    write(root / 'usage_log.json', [dict(run_id='pilot-v1-chat-authored', activity='generation_and_packaging',
         model='model identity not independently recorded', provider='current assistant session',
         input_tokens=None, output_tokens=None, reasoning_tokens=None, api_cost_usd=None,
         llm_generation_runtime_seconds=None, peak_memory_bytes=None,
         accepted_transcripts=15, rejected_transcripts=None, retries=None,
         note='Chat-authored examples, not a measured API run. Null means unmeasured, not zero. Reproduce script uses no LLM and incurs no provider API charge.')])
    generated = ['pilot_records.json','history_plans.json','evaluation_answers_DO_NOT_GIVE_AGENT.json',
                 'routing_rules.json','agent_inputs_individual.json','agent_inputs_same_site.json','mentor_review.md','usage_log.json']
    hashes = {name: hashlib.sha256((root/name).read_bytes()).hexdigest() for name in generated + ['reproduce.py','scenario_catalog_snapshot.json','generate_with_any_model.md']}
    write(root / 'manifest.json', dict(version=VERSION, authored_date='2026-10-18',
         method='frozen chat-authored fixture; exact replay without model calls',
         original_catalog_version=catalog['version'], review_status='mentor_pending', sha256=hashes))
    print('Validated and reproduced: 5 HCPs, 2 sites, 15 transcripts, 6 follow-up events, 15 decision cases; both input views exclude future records and answer labels.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    build(Path(__file__).resolve().parent)
