from __future__ import annotations
import html,re,time
from urllib.parse import quote_plus,urlparse,parse_qs,unquote
from urllib.request import Request,urlopen
UA='Mozilla/5.0 (compatible; PSI-Pursuit-Intelligence/12.0; public-research)'; SEARCH='https://html.duckduckgo.com/html/?q='
DIMENSIONS={'money':'funding financing bond budget capital improvement grant loan appropriation','competition':'architect engineer consultant construction manager awarded selected contract','qualification':'design-build qualifications experience bonding insurance license registration','facility':'facility assessment deferred maintenance HVAC boiler controls capital plan','regulatory':'procurement design-build statute ordinance RFQ RFP public works','operations':'staffing equipment availability parts lead time service commissioning'}
def _get(url,timeout=10):
 req=Request(url,headers={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml'}); r=urlopen(req,timeout=timeout); ct=r.headers.get('Content-Type',''); raw=r.read(700000); r.close(); return (raw.decode('utf-8','ignore') if ('text' in ct or 'html' in ct) else ''),ct
def _text(raw):
 raw=re.sub(r'(?is)<script.*?</script>|<style.*?</style>',' ',raw); raw=re.sub(r'(?s)<[^>]+>',' ',raw); return re.sub(r'\s+',' ',html.unescape(raw)).strip()
def _links(raw):
 out=[]
 for m in re.finditer(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>',raw,re.I|re.S):
  u=html.unescape(m.group(1)); title=_text(m.group(2))
  if 'uddg=' in u:
   try:u=unquote(parse_qs(urlparse(u).query).get('uddg',[u])[0])
   except Exception:pass
  if u.startswith('http') and u not in [x[0] for x in out]:out.append((u,title))
 return out[:5]
def _authority(url):
 host=urlparse(url).netloc.lower()
 if host.endswith('.gov') or '.gov.' in host:return 'AUTHORITATIVE'
 if host.endswith('.edu'):return 'INSTITUTIONAL'
 if 'performanceservices.com' in host:return 'PSI PRIMARY'
 return 'PUBLIC SECONDARY'
def _hits(text,terms):
 low=text.lower(); return [t for t in terms.split() if len(t)>3 and t.lower() in low][:10]
def run_deep_dive(item,max_seconds=70):
 started=time.time(); owner=item.get('buyer',''); title=item.get('title',''); location=item.get('location','Illinois'); results=[]; errors=[]; seen=set(); queries=[]
 primary=item.get('source_url')
 if primary:
  try:
   raw,_=_get(primary); txt=_text(raw); results.append({'url':primary,'title':'Primary opportunity source','authority':_authority(primary),'dimensions':['primary'],'hits':[],'excerpt':txt[:420]}); seen.add(primary)
  except Exception as e:errors.append({'source':primary,'error':str(e)[:180]})
 for dim,terms in DIMENSIONS.items():queries.append({'dimension':dim,'query':f'"{owner}" "{title}" {terms} {location}'})
 for q in queries:
  if time.time()-started>max_seconds:break
  try:raw,_=_get(SEARCH+quote_plus(q['query']),12); links=_links(raw)
  except Exception as e:errors.append({'source':'web search','dimension':q['dimension'],'error':str(e)[:180]}); continue
  for url,ttl in links[:4]:
   if time.time()-started>max_seconds:break
   if url in seen:continue
   seen.add(url)
   try:
    raw,_=_get(url,9); txt=_text(raw)
    if not txt:continue
    h=_hits(txt,DIMENSIONS[q['dimension']]); entity_terms=[x.lower() for x in re.findall(r'[A-Za-z]{4,}',owner)[:4]]; entity_ok=not entity_terms or any(x in txt.lower() for x in entity_terms)
    if h and entity_ok:
     positions=[txt.lower().find(x.lower()) for x in h if txt.lower().find(x.lower())>=0]; pos=min(positions or [0]); results.append({'url':url,'title':ttl or urlparse(url).netloc,'authority':_authority(url),'dimensions':[q['dimension']],'hits':h,'excerpt':txt[max(0,pos-120):pos+360]})
   except Exception as e:errors.append({'source':url,'dimension':q['dimension'],'error':str(e)[:180]})
 merged={}
 for r in results:
  if r['url'] in merged:
   merged[r['url']]['dimensions']=sorted(set(merged[r['url']]['dimensions']+r['dimensions'])); merged[r['url']]['hits']=sorted(set(merged[r['url']]['hits']+r['hits']))
  else:merged[r['url']]=r
 rows=list(merged.values()); auth={'AUTHORITATIVE':0,'INSTITUTIONAL':1,'PSI PRIMARY':1,'PUBLIC SECONDARY':2}; rows.sort(key=lambda x:(auth.get(x['authority'],9),-len(x['hits']))); covered=sorted(set(d for r in rows for d in r['dimensions'] if d!='primary')); unresolved=[d for d in DIMENSIONS if d not in covered]
 return {'status':'COMPLETE' if rows else 'NO PUBLIC EVIDENCE FOUND','elapsed_seconds':round(time.time()-started,1),'queries_attempted':len(queries),'sources_examined':len(seen),'evidence_sources':rows[:18],'dimensions_covered':covered,'unresolved':unresolved,'errors':errors[:12],'note':'Deep Dive searched openly reachable public sources only. Results are evidence/leads for human review, not proof that the public web has been exhausted.'}
