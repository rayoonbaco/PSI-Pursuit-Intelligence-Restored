from __future__ import annotations
import re,time
from copy import deepcopy
from urllib.parse import urljoin,urlparse
from engine.evidence_expansion import fetch_page, analyze_text

DOC_TERMS={
 'board_record':('minutes','agenda','packet','board','committee','resolution'),
 'capital_plan':('capital improvement','capital plan','cip','five-year','5-year','capital projects'),
 'budget_finance':('budget','finance','bond','financing','appropriation','debt','referendum'),
 'facility_plan':('facility','facilities','master plan','assessment','study','condition','modernization'),
 'infrastructure':('water','wastewater','sewer','scada','hvac','boiler','chiller','mechanical','public works','police','fire'),
}
FUTURE_TERMS=('future','proposed','planned','planning','consider','evaluate','study','assessment','replace','replacement','renovation','modernization','capital','five-year','5-year')
GENERIC_NEGATIVE=('calendar','contact us','employment','privacy','accessibility','meeting room','interlibrary loan','book a room','news archive','staff directory')


def _same_domain(a,b):
 a=urlparse(a).netloc.lower().removeprefix('www.'); b=urlparse(b).netloc.lower().removeprefix('www.')
 return bool(a and b and (a==b or a.endswith('.'+b) or b.endswith('.'+a)))

def classify_link(url,label=''):
 text=(url+' '+label).lower(); hits={k:[t for t in terms if t in text] for k,terms in DOC_TERMS.items()}
 score=sum(4*len(v) for v in hits.values())
 if url.lower().endswith('.pdf'): score+=3
 if any(x in text for x in ('2026','2027','2028','2029','2030','fy26','fy27','fy28')): score+=2
 score-=sum(5 for x in GENERIC_NEGATIVE if x in text)
 family=max(hits,key=lambda k:len(hits[k])) if any(hits.values()) else 'other'
 return score,family

def rank_document_links(base_url,links,limit=16):
 rows=[]; seen=set()
 for href,label in links:
  if not href or href.startswith(('mailto:','tel:','javascript:','#')): continue
  url=urljoin(base_url,href)
  if not url.startswith('http') or not _same_domain(base_url,url) or url in seen: continue
  seen.add(url); score,family=classify_link(url,label)
  if score<=0: continue
  rows.append({'url':url,'title':(label or urlparse(url).path.rsplit('/',1)[-1] or 'Public record').strip(),'rank_score':score,'document_family':family})
 rows.sort(key=lambda x:(-x['rank_score'],x['title'].lower()))
 return rows[:limit]

def prequalify_text(text):
 low=(text or '').lower(); dims=analyze_text(text or '')
 physical=bool(dims.get('need'))
 capital=bool(dims.get('funding') or any(x in low for x in ('capital','facility','infrastructure','renovation','modernization','replacement')))
 future=bool(dims.get('timing') or any(x in low for x in FUTURE_TERMS))
 score=sum((physical,capital,future))
 return {'physical_need':physical,'capital_context':capital,'future_action':future,'passed':score>=2 and physical,'signals':score}

def harvest_record(record,fetcher=fetch_page,max_documents=10,max_seconds=45):
 item=deepcopy(record); primary=item.get('source_url'); started=time.time()
 result={'status':'NOT RUN','documents_discovered':0,'documents_examined':0,'documents_retained':0,'html_read':0,'pdf_links_unread':0,'errors':[],'documents':[],'prequalification':{}}
 if not primary:
  item['document_intelligence']=result; return item
 try: landing=fetcher(primary)
 except Exception as exc:
  result.update(status='PRIMARY UNREADABLE',errors=[{'url':primary,'error':str(exc)[:220]}]); item['document_intelligence']=result; return item
 links=rank_document_links(primary,landing.get('links',[]),limit=max_documents*2)
 result['documents_discovered']=len(links)
 combined=[landing.get('text','')]
 retained=[]
 for row in links:
  if result['documents_examined']>=max_documents or time.time()-started>max_seconds: break
  result['documents_examined']+=1
  try: page=fetcher(row['url'])
  except Exception as exc:
   result['errors'].append({'url':row['url'],'error':str(exc)[:180]}); continue
  if page.get('kind')=='pdf':
   result['pdf_links_unread']+=1; row.update({'read_status':'LINKED PDF — TEXT NOT EXTRACTED','dimensions':[],'excerpt':''}); retained.append(row); continue
  result['html_read']+=1; text=page.get('text',''); pq=prequalify_text(text); dims=analyze_text(text)
  row.update({'read_status':'READ','dimensions':[d for d,v in dims.items() if v],'prequalification':pq,'excerpt':re.sub(r'\s+',' ',text)[:420]})
  combined.append(text)
  if pq['passed'] or len(row['dimensions'])>=2: retained.append(row)
 result['documents_retained']=sum(x.get('read_status')=='READ' for x in retained)
 result['documents']=retained[:12]
 result['prequalification']=prequalify_text(' '.join(combined))
 result['status']='HARVESTED' if result['html_read'] else ('LINKS FOUND — NO CHILD TEXT READ' if links else 'NO DOCUMENT LINKS FOUND')
 result['elapsed_seconds']=round(time.time()-started,1)
 item['document_intelligence']=result
 return item

def harvest_records(records,fetcher=fetch_page,max_records=8,max_documents=10,document_budgets=None):
 document_budgets=document_budgets or {}
 out=[]
 for i,r in enumerate(records):
  if i>=max_records:
   out.append(r); continue
  sid=r.get('source_id')
  budget=int((document_budgets.get(sid) or {}).get('document_budget',max_documents))
  item=harvest_record(r,fetcher=fetcher,max_documents=budget)
  item.setdefault('document_intelligence',{})['allocated_budget']=budget
  out.append(item)
 return out

def source_yield(statuses,records):
 by_source={}
 for r in records:
  sid=str(r.get('id','')).replace('HUNT-','').split('-')[0]
  # IDs may contain hyphens; source_url is safer for joining below.
  di=r.get('document_intelligence') or {}
  by_source[r.get('source_url')]={'documents_examined':di.get('documents_examined',0),'documents_retained':di.get('documents_retained',0),'html_read':di.get('html_read',0),'pdf_links_unread':di.get('pdf_links_unread',0),'prequalified':bool((di.get('prequalification') or {}).get('passed')),'story_status':(r.get('causal_integrity') or {}).get('status','NOT ASSESSED')}
 out=[]
 for s in statuses:
  m=by_source.get(s.get('url'),{}); examined=m.get('documents_examined',0); retained=m.get('documents_retained',0)
  if m.get('story_status')=='CORROBORATED': y='HIGH'
  elif retained>=2 or m.get('prequalified'): y='MEDIUM'
  elif examined: y='LOW'
  else: y='INSUFFICIENT HISTORY'
  row=dict(s); row['document_yield']={**m,'yield_class':y}; out.append(row)
 return out
