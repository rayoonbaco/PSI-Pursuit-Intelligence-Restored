import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import app


def hunter_records_are_clean(records):
    """Keep the directly launched Windows test independent of package imports."""
    hunter = [item for item in records if item.get("hunter_origin")]
    return all(
        (item.get("semantic_truth") or {}).get("board_eligible") is True
        and bool((item.get("semantic_truth") or {}).get("physical_assets"))
        and not str(item.get("id", "")).startswith(("TEST-", "FIXTURE-"))
        for item in hunter
    )

checks=[]
def ok(name, condition):
    checks.append(bool(condition)); print(f"[{'PASS' if condition else 'FAIL'}] {name}")

payload=app.build_payload()
home=open(os.path.join(ROOT,'web','app.js'),encoding='utf-8').read()
retained=payload.get('early_signals',[])
hunter=[x for x in retained if x.get('hunter_origin')]

ok('Executive board caps display at five', '.slice(0,5)' in home)
ok('Retained memory may safely exceed five', len(retained)>=5)
ok('A prior live hunt is not automatically contamination', all(not str(x.get('id','')).startswith(('TEST-','FIXTURE-')) for x in hunter))
ok('Every retained live story cleared physical semantic truth', all((x.get('semantic_truth') or {}).get('board_eligible') is True and bool((x.get('semantic_truth') or {}).get('physical_assets')) for x in hunter))
valid_live={'id':'HUNT-VALID-WATER','hunter_origin':True,'semantic_truth':{'board_eligible':True,'physical_assets':['wastewater treatment facility']}}
invalid_live={'id':'FIXTURE-FAKE','hunter_origin':True,'semantic_truth':{'board_eligible':True,'physical_assets':['facility']}}
ok('Valid remembered live story passes the rerun gate',hunter_records_are_clean([valid_live]))
ok('Fixture contamination still fails the rerun gate',not hunter_records_are_clean([invalid_live]))
ok('Rerun-safe pass identity is active', payload.get('pass_label')=='Pass 24.3.2 — Tom Carey Zero-Noise Surface / Tom Release Candidate 4.2.2')

print(f"\nRC3.1 RERUN SAFETY: {sum(checks)}/{len(checks)} PASS")
raise SystemExit(0 if all(checks) else 1)
