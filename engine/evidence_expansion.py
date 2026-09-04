from __future__ import annotations
import html,re,time
from copy import deepcopy
from html.parser import HTMLParser
from urllib.parse import urljoin,urlparse
from urllib.request import Request,urlopen

UA='Mozilla/5.0 (compatible; PSI-Pursuit-Intelligence/13.1; public-record-research)'
LINK_HINTS=('minutes','agenda','packet','budget','capital','cip','facility','facilities','finance','committee','board','plan','assessment','study','bond','grant','project','construction','procurement','rfq','rfp','report','resolution','architect','engineer','consultant')
DIMENSION_TERMS={
 'need':['deferred maintenance','replace','replacement','failure','failed','obsolete','hvac','boiler','chiller','mechanical','controls','building automation','roof','facility','public works','police station','fire station','wastewater','water treatment','capacity','space needs','renovation','modernization'],
 'timing':['study','assessment','feasibility','planning','future','proposed','committee','capital plan','capital improvement plan','five-year','5-year','consider','evaluate','reviewed','upcoming','discussion','strategic facilities plan'],
 'funding':['appropriated','adopted budget','budget','bond','referendum','financing','grant','loan','capital funds','funding','borrowing','finance committee','debt issuance','lease financing','financing agreement','private financing','third-party financing'],
 'competition':['architect','engineer','engineering firm','consultant','construction manager','selected firm','professional services agreement','awarded','contract with'],
 'procurement':['design-build','design build','rfq','rfp','request for qualifications','request for proposals','invitation for bid','procurement','delivery method'],
}
CRITICAL_DIMENSIONS=('need','timing','funding','competition','procurement')

class _Parser(HTMLParser):
 def __init__(self): super().__init__(); self.parts=[]; self.links=[]; self.skip=0; self.href=None; self.label=[]
 def handle_starttag(self,tag,attrs):
  tag=tag.lower()
  if tag in {'script','style','noscript','svg'}: self.skip+=1
  if tag=='a': self.href=dict(attrs).get('href'); self.label=[]
  if tag in {'p','li','div','section','article','br','h1','h2','h3','h4','td','tr'}: self.parts.append('\n')
 def handle_endtag(self,tag):
  tag=tag.lower()
  if tag in {'script','style','noscript','svg'} and self.skip: self.skip-=1
  if tag=='a' and self.href:
   self.links.append((self.href,re.sub(r'\s+',' ',' '.join(self.label)).strip())); self.href=None; self.label=[]
  if tag in {'p','li','div','section','article','h1','h2','h3','h4','td','tr'}: self.parts.append('\n')
 def handle_data(self,data):
  if not self.skip:
   self.parts.append(data)
   if self.href is not None: self.label.append(data)
 def text(self):
  raw=html.unescape(' '.join(self.parts)); raw=re.sub(r'[\t\r ]+',' ',raw); return re.sub(r'\n\s*\n+','\n',raw).strip()

def fetch_page(url,timeout=12,max_bytes=1500000):
 req=Request(url,headers={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/pdf'})
 with urlopen(req,timeout=timeout) as r: ct=(r.headers.get('Content-Type') or '').lower(); raw=r.read(max_bytes)
 if 'pdf' in ct or raw[:4]==b'%PDF': return {'kind':'pdf','text':'','links':[],'content_type':ct}
 p=_Parser(); p.feed(raw.decode('utf-8','replace')); return {'kind':'html','text':p.text(),'links':p.links,'content_type':ct}

def analyze_text(text):
 low=text.lower(); return {d:[t for t in terms if t in low] for d,terms in DIMENSION_TERMS.items()}
def _sentences(text): return [re.sub(r'\s+',' ',x).strip() for x in re.split(r'(?<=[.!?])\s+|\n+',text) if len(x.strip())>=28]
def _excerpt(text,hits,limit=520):
 terms=[t for vals in hits.values() for t in vals]; scored=[]
 for s in _sentences(text):
  low=s.lower(); score=sum(2 for t in terms if t in low)
  if score: scored.append((score,s))
 scored.sort(key=lambda x:(-x[0],len(x[1]))); chosen=' '.join(s for _,s in scored[:2]) if scored else text[:limit]; return chosen[:limit].strip()
def _same_domain(a,b):
 ha=urlparse(a).netloc.lower().replace('www.',''); hb=urlparse(b).netloc.lower().replace('www.',''); return bool(ha and hb and (ha==hb or ha.endswith('.'+hb) or hb.endswith('.'+ha)))
def _candidate_links(base,links,max_links=12):
 out=[]; seen=set()
 for href,label in links:
  if not href or href.startswith(('mailto:','tel:','javascript:','#')): continue
  url=urljoin(base,href); text=(url+' '+label).lower()
  if not url.startswith('http') or not _same_domain(base,url) or not any(h in text for h in LINK_HINTS) or url in seen: continue
  seen.add(url); out.append((url,label or urlparse(url).path.rsplit('/',1)[-1] or 'Related public record'))
  if len(out)>=max_links: break
 return out
def _authority(url):
 host=urlparse(url).netloc.lower()
 if host.endswith('.gov') or '.gov.' in host: return 'AUTHORITATIVE'
 if host.endswith('.edu'): return 'INSTITUTIONAL'
 return 'OWNER PRIMARY'

def expand_record(record,fetcher=fetch_page,max_pages=6,max_seconds=35):
 item=deepcopy(record); started=time.time(); primary=item.get('source_url'); evidence=[]; errors=[]; docs=0; pdfs=[]
 if not primary:
  item['story_reconstruction']={'status':'NO PRIMARY SOURCE','documents_examined':0,'evidence':[],'errors':[],'note':'No source URL was available.'}; return item
 try: page=fetcher(primary); docs+=1
 except Exception as exc:
  item['story_reconstruction']={'status':'PRIMARY SOURCE UNREADABLE','documents_examined':0,'evidence':[],'errors':[{'url':primary,'error':str(exc)[:220]}],'note':'No evidence was invented. Use Deep Dive or alternate official evidence.'}; return item
 ph=analyze_text(page.get('text',''))
 if any(ph.values()): evidence.append({'url':primary,'title':item.get('source_name') or 'Primary public record','authority':_authority(primary),'kind':page.get('kind','html'),'dimensions':[d for d,v in ph.items() if v],'hits':ph,'excerpt':_excerpt(page.get('text',''),ph),'relationship':'PRIMARY'})
 for url,label in _candidate_links(primary,page.get('links',[]),max_pages*2):
  if docs>=max_pages or time.time()-started>max_seconds: break
  try:
   pg=fetcher(url); docs+=1
   if pg.get('kind')=='pdf': pdfs.append({'url':url,'title':label,'relationship':'LINKED PDF — TEXT NOT EXTRACTED'}); continue
   text=pg.get('text',''); hits=analyze_text(text)
   if not any(hits.values()): continue
   words=[w.lower() for w in re.findall(r'[A-Za-z]{4,}',item.get('buyer',''))]; low=text.lower()
   if words and not any(w in low for w in words[:4]): continue
   evidence.append({'url':url,'title':label,'authority':_authority(url),'kind':'html','dimensions':[d for d,v in hits.items() if v],'hits':hits,'excerpt':_excerpt(text,hits),'relationship':'RELATED OWNER RECORD'})
  except Exception as exc: errors.append({'url':url,'error':str(exc)[:220]})
 dedup={r['url']:r for r in evidence}; evidence=list(dedup.values()); evidence.sort(key=lambda r:(0 if r['relationship']=='PRIMARY' else 1,-len(r['dimensions'])))
 item['related_evidence']=evidence; item['linked_public_documents']=pdfs[:8]
 item['story_reconstruction']={'status':'EXPANDED' if len(evidence)>1 else 'PRIMARY ONLY','documents_examined':docs,'evidence_records':len(evidence),'linked_pdfs':len(pdfs),'evidence':evidence,'errors':errors[:8],'elapsed_seconds':round(time.time()-started,1),'note':'Standard expansion follows openly reachable source-adjacent public records. Deep Dive is reserved for decision-critical unknowns.'}
 joined=' '.join(r.get('excerpt','') for r in evidence[1:4] if r.get('excerpt'))
 if joined:
  item['expanded_public_context']=joined[:1800]; item.setdefault('timeline',[])
  for r in evidence[1:4]:
   if r.get('excerpt'): item['timeline'].append({'date':'related public record','event':r['excerpt'],'source_url':r['url']})
 dims={d for r in evidence for d in r.get('dimensions',[])}; factors=item.setdefault('factor_inputs',{})
 if 'need' in dims: factors['need_strength']=max(float(factors.get('need_strength',0) or 0),7)
 if 'timing' in dims: factors['timing_openness']=max(float(factors.get('timing_openness',0) or 0),6)
 if 'funding' in dims: factors['funding_movement']=max(float(factors.get('funding_movement',0) or 0),6)
 if 'competition' in dims:
  factors['competitive_openness']=min(float(factors.get('competitive_openness',8) or 8),5); item['competitive_context']='Related owner records contain architect/engineer/consultant or contract signals; verify who is shaping the path.'
 return item

def attach_evidence_sufficiency(items):
 labels={'need':'Need is not sufficiently evidenced','timing':'Timing / influence window is unresolved','funding':'Execution funding is unresolved','competition':'Incumbent / competitor position is unresolved','procurement':'Owner-specific procurement status / delivery path is unresolved'}
 for item in items:
  hit={d:False for d in CRITICAL_DIMENSIONS}
  ci=item.get('causal_integrity') or {}
  if item.get('hunter_origin') and ci:
   # PASS 13.2: a keyword on a same-owner page is no longer enough. Only evidence
   # classified CONNECTED by the Story Identity Gate may satisfy a dimension.
   for row in item.get('related_evidence') or []:
    if row.get('causal_status')!='CONNECTED': continue
    for d in row.get('causal_dimensions',[]):
     if d in hit: hit[d]=True
   # Regulatory authority answers what may be legally possible; it does NOT prove
   # which procurement route this owner has chosen for this specific project.
  else:
   hunter=item.get('hunter_terms') or {}
   if hunter.get('themes'): hit['need']=any(bool(v) for v in hunter.get('themes',{}).values())
   if hunter.get('early'): hit['timing']=True
   if hunter.get('funding'): hit['funding']=True
   base_text=' '.join([str(item.get('need_statement','')),str(item.get('source_excerpt','')),str(item.get('expanded_public_context','')),' '.join(map(str,item.get('signals',[]))),' '.join(str(t.get('event','')) for t in item.get('timeline',[]) if isinstance(t,dict))])
   base_hits=analyze_text(base_text)
   for d in ('need','timing','funding','competition','procurement'):
    if base_hits.get(d): hit[d]=True
   # A statement that no competitor was found is still an unknown, not proof of
   # an open field. General legal authority is context, not proof that this owner
   # selected a procurement path for this project.
   for row in item.get('related_evidence') or []:
    for d in row.get('dimensions',[]):
     if d in hit: hit[d]=True
   if item.get('funding_intelligence',{}).get('source_backed'): hit['funding']=True
  confirmed=sum(hit.values()); missing=[d for d,v in hit.items() if not v]; unknowns=[labels[d] for d in missing]
  public_unknowns=list(unknowns)
  qi=item.get('qualification_intelligence',{})
  if qi.get('internal_count',0) and float(item.get('real_opportunity_score',0) or 0)>=7.2: unknowns.append('PSI qualification proof still needs internal verification')
  status='STRONG EVIDENCE' if confirmed==5 else 'GOOD EVIDENCE' if confirmed==4 else 'PARTIAL EVIDENCE' if confirmed==3 else 'THIN EVIDENCE'
  high=float(item.get('real_opportunity_score',0) or 0)>=7.2
  item['evidence_sufficiency']={'status':status,'depth':confirmed,'out_of':5,'percent':int(round(confirmed/5*100)),'dimensions':hit,'critical_unknowns':unknowns,'deep_dive_recommended':bool((high or ci.get('status')=='PLAUSIBLE — NOT YET CORROBORATED') and public_unknowns),'decision_rule':'This is decision-question coverage, not a five-star evidence rating. Only causally CONNECTED evidence may satisfy a hunter dimension. Legal authority, generic context, and unsuccessful searches cannot fill an evidence gap.'}
 return items

def expand_records(records,fetcher=fetch_page,max_records=5):
 return [expand_record(r,fetcher=fetcher) if i<max_records else r for i,r in enumerate(records)]
