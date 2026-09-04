import json
import os
import sys
from copy import deepcopy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from engine.unknown_resolution import build_unknown_resolution
from engine.regulatory_engine import assess_regulatory_path
from engine.bill_xray_lens import build_bill_xray_lens

checks = []
def ok(name, condition):
    checks.append(bool(condition)); print(f"[{'PASS' if condition else 'FAIL'}] {name}")

sample = {
    'recommendation':'INVESTIGATE', 'unknowns':['Execution funding is unresolved','Current engineer/consultant relationship'],
    'evidence_sufficiency':{'critical_unknowns':['Owner-specific procurement status / delivery path is unresolved']},
    'decision_integrity':{'status':'VERIFY BEFORE CALL','issues':['Funding is proposed/conditional.']},
    'regulatory_path':{'owner_type':'Municipality'}, 'real_opportunity_score':7.9,
}
before=deepcopy(sample)
loop=build_unknown_resolution(sample)
ok('Every unknown receives a remedy',len(loop['missing_evidence'])==3 and all(x.get('public_check') and x.get('human_check') and x.get('internal_check') for x in loop['missing_evidence']))
ok('Operating loop is non-scoring',sample==before and 'score' not in loop)
ok('Unverified human input cannot authorize a decision',loop['can_decide_now'] is False and 'never become PUBLIC EVIDENCE' in loop['human_note_rule'])
ok('Funding remedy preserves money truth',any('not execution money' in x['why_it_matters'] for x in loop['missing_evidence']))
ok('Consultant remedy tests conflict posture',any('conflict' in x['why_it_matters'] for x in loop['missing_evidence']))

rules=json.load(open(os.path.join(ROOT,'data','regulatory','illinois_procurement_rules.json'),encoding='utf-8'))['rules']
aviation=assess_regulatory_path({'entity_type':'Aviation','buyer':'Chicago Department of Aviation'},rules)
transit=assess_regulatory_path({'entity_type':'Transit Agency','buyer':'Pace Suburban Bus'},rules)
ok('Aviation uses separate owner authority',aviation['status']=='SEPARATE OWNER AUTHORITY — AVIATION PATHWAY' and aviation['score']<6)
ok('Pace uses separate owner authority',transit['status']=='SEPARATE OWNER AUTHORITY — TRANSIT PATHWAY' and transit['score']<6)

lens=build_bill_xray_lens({'opportunity_clock':{'level':2},'regulatory_path':{'owner_type':'Municipality'}},{})
ok('Bill X-Ray includes before-contact discipline',len(lens.get('before_contact',[]))==4)
ok('Bill X-Ray remains non-scoring','score' not in lens and lens['decision_effect'].startswith('CONTEXT / CONSTRAINT'))

registry=json.load(open(os.path.join(ROOT,'data','signal_sources','source_registry.json'),encoding='utf-8'))['sources']
families={x['entity_type'] for x in registry}
ok('CDA source wells are explicit',sum(x['entity_type']=='Aviation' for x in registry)>=2)
ok('Pace source wells are explicit',sum(x['entity_type']=='Transit Agency' for x in registry)>=2)
ok('K-12 source coverage is expanded',sum(x['entity_type']=='K-12' for x in registry)>=3)

js=open(os.path.join(ROOT,'web','detail.js'),encoding='utf-8').read()
ok('Unknown remedies are preserved inside the final disclosure','Open unknowns, guardrails & full evidence' in js and js.index('Open unknowns, guardrails & full evidence') < js.index('id="resolveBtn"') and 'Resolve what we do not know' in js)
ok('Private notes use browser-local storage','localStorage' in js and 'PRIVATE · NON-SCORING' in js)
ok('Human notes cannot change the server score','/api/note' not in js and 'does not change PSI' in js)
ok('Bill X-Ray is a before-call control','BEFORE YOU CALL · BILL X-RAY' in js)
ok('Supporting machinery is visually grouped','details class="evidence-tools"' in js)

print(f"\nRC3 TOM OPERATING LOOP: {sum(checks)}/{len(checks)} PASS")
raise SystemExit(0 if all(checks) else 1)
