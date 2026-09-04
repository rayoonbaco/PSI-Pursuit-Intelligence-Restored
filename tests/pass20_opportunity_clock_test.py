import json, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT)
from engine.opportunity_clock import assess_opportunity_clock
LENS=json.load(open(os.path.join(ROOT,'data','regulatory','sb1570_business_development_lens.json'),encoding='utf-8'))

def rec(owner,text,funding='UNKNOWN'):
    return {'regulatory_path':{'owner_type':owner},'title':text,'summary':text,'signals':[],'timeline':[], 'funding_intelligence':{'state':funding}}

def main():
    checks=[]
    def ok(name, cond):
        checks.append((name,bool(cond)))
    x=assess_opportunity_clock(rec('Municipality','aging village hall deferred maintenance repair'),LENS)
    ok('municipal need forms 3-5 year research horizon',x['level']==1 and '3–5' in x['horizon'])
    x=assess_opportunity_clock(rec('Municipality','aging public works facility condition assessment capital improvement plan committee discussed'),LENS)
    ok('planning plus need forms project',x['level']==2 and x['golden_window'])
    x=assess_opportunity_clock(rec('Municipality','public works facility assessment capital improvement plan bond financing'),LENS)
    ok('funding plus project forms 6-18 month research horizon',x['level']==3 and '6–18' in x['horizon'])
    x=assess_opportunity_clock(rec('Municipality','design-build performance criteria architect selected'),LENS)
    ok('scope activity closes early window',x['level']==4 and not x['golden_window'] and x['closing_signals'])
    x=assess_opportunity_clock(rec('Municipality','notice of intent request for proposals rfp solicitation'),LENS)
    ok('formal procurement hardens',x['level']==5)
    x=assess_opportunity_clock(rec('County','county facility assessment capital plan bond'),LENS)
    ok('county does not inherit SB1570 municipal clock',not x['applicable'])
    x=assess_opportunity_clock(rec('K-12','school facility assessment capital plan'),LENS)
    ok('school uses parallel separate authority',x['applicable'] and 'SCHOOL' in x['authority'])
    ok('no clock claims forecast',all('forecast' in assess_opportunity_clock(rec('Municipality',t),LENS)['reason'] for t in ['aging facility','capital plan']))
    failed=[n for n,v in checks if not v]
    for n,v in checks: print(('[PASS] ' if v else '[FAIL] ')+n)
    print(f'{sum(v for _,v in checks)}/{len(checks)} checks passed')
    raise SystemExit(1 if failed else 0)
if __name__=='__main__': main()
