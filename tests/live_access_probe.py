import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
"""Advisory live-network probe. It never blocks app launch and never bypasses access controls."""
import json,ssl
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from engine.access_lab import classify_access
root=Path(__file__).resolve().parents[1]
sources=json.loads((root/'data/signal_sources/source_registry.json').read_text())
if isinstance(sources,dict): sources=sources.get('sources',[])
print('PASS 12.1 LIVE ACCESS PROBE — advisory only')
for s in sources:
 url=s.get('url',''); name=s.get('name',url)
 if not url: continue
 try:
  r=urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0 PSI-Pursuit-Intelligence/12.1'}),timeout=12)
  d=classify_access(getattr(r,'status',200),r.headers.get('Content-Type',''),''); r.close()
  print(f'[{d.state}] {name} — {url}')
 except HTTPError as e:
  d=classify_access(e.code,e.headers.get('Content-Type','') if e.headers else '',str(e)); print(f'[{d.state}] {name} — HTTP {e.code}')
 except (URLError,TimeoutError,ssl.SSLError) as e:
  d=classify_access(None,'',str(e)); print(f'[{d.state}] {name} — {str(e)[:90]}')
print('Probe complete. BLOCKED/ERROR is a reported outcome, not a hidden failure.')
