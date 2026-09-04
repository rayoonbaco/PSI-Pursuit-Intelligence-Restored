import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from engine.access_lab import classify_access,fallback_plan
cases=[(403,'text/html','', 'BLOCKED'),(429,'text/html','', 'RATE LIMITED'),(500,'text/html','', 'SOURCE ERROR'),(None,'','timed out','TIMEOUT'),(200,'application/pdf','', 'PUBLIC PDF'),(200,'text/html','','READABLE')]
for status,ct,err,want in cases:
 d=classify_access(status,ct,err); assert d.state==want,(status,d,want)
 plan=fallback_plan('https://example.gov/meeting',classify_access(403,'text/html',''))
 assert 'No login bypass' in plan['guardrail']
print('ACCESS LAB: 7/7 checks passed')
