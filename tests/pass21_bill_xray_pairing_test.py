import json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT)
from engine.opportunity_clock import assess_opportunity_clock
from engine.bill_xray_lens import build_bill_xray_lens
LENS=json.load(open(os.path.join(ROOT,'data','regulatory','sb1570_business_development_lens.json'),encoding='utf-8'))

def rec(owner,text):
    r={'regulatory_path':{'owner_type':owner},'title':text,'summary':text,'signals':[],'timeline':[],'funding_intelligence':{'state':'UNKNOWN'}}
    r['opportunity_clock']=assess_opportunity_clock(r,LENS)
    return r

def main():
    checks=[]
    def ok(name,cond): checks.append((name,bool(cond)))
    x=build_bill_xray_lens(rec('Municipality','aging village hall deferred maintenance capital improvement plan'),LENS)
    ok('municipal lens activates',x['applicable'] and x['status']=='BILL X-RAY LENS ACTIVE')
    ok('lens translates law into field meaning',bool(x['law_change']) and bool(x['field_meaning']))
    ok('lens preserves non-adoption rule',any('adopted design-build' in z for z in x['not_proven']))
    ok('lens carries statutory trigger watch',any(t['label']=='NOTICE BEFORE RFP' for t in x['triggers']))
    ok('lens carries conflict boundary',any(t['label']=='CONFLICT BOUNDARY' for t in x['triggers']))
    ok('lens is explicitly non-scoring',x['decision_effect'].startswith('CONTEXT'))
    y=build_bill_xray_lens(rec('County','county capital plan design-build'),LENS)
    ok('county does not inherit act',not y['applicable'] and 'SEPARATE AUTHORITY' in y['status'])
    z=build_bill_xray_lens(rec('Municipality','notice of intent request for proposals rfp solicitation'),LENS)
    ok('formal procurement changes move',z['next_move'].startswith('PREPARE QUALIFICATIONS'))
    failed=[n for n,v in checks if not v]
    for n,v in checks: print(('[PASS] ' if v else '[FAIL] ')+n)
    print(f'{sum(v for _,v in checks)}/{len(checks)} checks passed')
    raise SystemExit(1 if failed else 0)
if __name__=='__main__': main()
