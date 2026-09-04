from __future__ import annotations
import json, os, re, shutil
from copy import deepcopy
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

SCHEMA_VERSION=2
DECISION_MODEL_VERSION='executive-v2-evidence-integrity'

def _norm(s): return re.sub(r'\s+',' ',str(s or '')).strip()
def _url_key(url):
    try:
        p=urlsplit(str(url or ''))
        return urlunsplit((p.scheme.lower(),p.netloc.lower().removeprefix('www.'),p.path.rstrip('/'),'',''))
    except Exception: return str(url or '')

def story_key(item):
    sid=str(item.get('id') or '')
    if sid and not sid.startswith('HUNT-'): return 'id:'+sid
    src=_url_key(item.get('source_url'))
    if src: return 'source:'+src
    return 'story:'+('|'.join((_norm(item.get('buyer')).lower(),_norm(item.get('location')).lower(),_norm(item.get('title')).lower())))

def compact_story(item):
    es=item.get('evidence_sufficiency') or {}; fi=item.get('funding_intelligence') or {}; ci=item.get('causal_integrity') or {}
    return {
      'story_key':story_key(item),'id':item.get('id'),'buyer':item.get('buyer'),'location':item.get('location'),'title':item.get('title'),
      'score':round(float(item.get('real_opportunity_score') or 0),1),'recommendation':item.get('recommendation') or 'UNKNOWN',
      'funding_state':fi.get('state') or 'UNKNOWN','evidence_depth':int(es.get('depth') or 0),'evidence_out_of':int(es.get('out_of') or 5),
      'causal_status':ci.get('status') or 'NOT ASSESSED','source_url':item.get('source_url') or '',
      'decision_model_version':DECISION_MODEL_VERSION
    }

def _load(path):
    if not os.path.exists(path): return {'schema_version':SCHEMA_VERSION,'runs':[]}
    try:
        with open(path,encoding='utf-8') as f: data=json.load(f)
        return data if isinstance(data,dict) else {'schema_version':SCHEMA_VERSION,'runs':[]}
    except Exception: return {'schema_version':SCHEMA_VERSION,'runs':[]}

def _save(path,data):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    if os.path.exists(path):
        backup_dir=os.path.join(os.path.dirname(path),'backups'); os.makedirs(backup_dir,exist_ok=True)
        shutil.copy2(path,os.path.join(backup_dir,'opportunity_history.previous.json'))
    tmp=path+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f: json.dump(data,f,indent=2)
    os.replace(tmp,path)

def compare_story(now,prev):
    if not prev: return {'status':'NEW','summary':'First time retained on the active board.','changes':[{'field':'story','from':None,'to':'retained'}]}
    if prev.get('decision_model_version') and prev.get('decision_model_version') != now.get('decision_model_version'):
        return {'status':'MODEL RECALIBRATION','summary':'Decision model changed; world-state movement is not inferred.','changes':[]}
    changes=[]
    def add(field,a,b,label):
        if a!=b: changes.append({'field':field,'from':a,'to':b,'label':label})
    if abs(float(now.get('score',0))-float(prev.get('score',0)))>=0.3: add('score',prev.get('score'),now.get('score'),'REAL OPPORTUNITY')
    add('recommendation',prev.get('recommendation'),now.get('recommendation'),'MOVE')
    add('funding_state',prev.get('funding_state'),now.get('funding_state'),'MONEY')
    add('evidence_depth',prev.get('evidence_depth'),now.get('evidence_depth'),'EVIDENCE')
    add('causal_status',prev.get('causal_status'),now.get('causal_status'),'STORY INTEGRITY')
    if _norm(prev.get('title')).lower()!=_norm(now.get('title')).lower(): add('title',prev.get('title'),now.get('title'),'STORY')
    if not changes: return {'status':'QUIET','summary':'No decision-changing movement since the last hunt.','changes':[]}
    lead=changes[0]; summary=f"{lead.get('label')}: {lead.get('from')} → {lead.get('to')}"
    if len(changes)>1: summary+=f" · {len(changes)-1} more change{'s' if len(changes)>2 else ''}"
    return {'status':'CHANGED','summary':summary,'changes':changes}

def apply_memory(items,path,save_run=False,mode='HUNT'):
    history=_load(path); runs=history.get('runs') or []; previous=(runs[-1].get('stories') if runs else []) or []
    prev_by={x.get('story_key'):x for x in previous}
    enriched=[]; current=[]
    for raw in items:
        item=deepcopy(raw); compact=compact_story(item); mem=compare_story(compact,prev_by.get(compact['story_key']))
        item['opportunity_memory']=mem; enriched.append(item); current.append(compact)
    current_keys={x['story_key'] for x in current}
    dropped=[{**x,'status':'DROPPED','summary':'No longer survives the active evidence gates.'} for x in previous if x.get('story_key') not in current_keys]
    summary={'has_baseline':bool(runs),'run_count':len(runs)+(1 if save_run else 0),'new':sum(x['opportunity_memory']['status']=='NEW' for x in enriched),'changed':sum(x['opportunity_memory']['status']=='CHANGED' for x in enriched),'model_recalibration':sum(x['opportunity_memory']['status']=='MODEL RECALIBRATION' for x in enriched),'quiet':sum(x['opportunity_memory']['status']=='QUIET' for x in enriched),'dropped':len(dropped),'dropped_stories':dropped[:12]}
    if save_run:
        run={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'mode':mode,'stories':current}
        runs.append(run); history={'schema_version':SCHEMA_VERSION,'runs':runs[-26:]}; _save(path,history)
    return enriched,summary
