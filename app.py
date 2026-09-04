import json
import os
import threading
import webbrowser
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

from collectors.normalizer import normalize_raw
from collectors.refresh import refresh_all
from collectors.public_record_hunter import hunt_all, load_cached_hunt, save_hunt_cache
from engine.match_engine import build_ranked_opportunities
from engine.emerging_opportunity import build_emerging_opportunities
from engine.story_assembler import merge_stories
from engine.evidence_engine import build_evidence_chain
from engine.requirement_intelligence import build_requirement_intelligence
from engine.regulatory_engine import attach_regulatory_path
from engine.opportunity_clock import attach_opportunity_clock
from engine.bill_xray_lens import attach_bill_xray_lens, build_bill_growth_map
from engine.funding_engine import attach_funding_intelligence
from engine.tom_judgment import attach_tom_judgment
from engine.qualification_engine import build_qualification_intelligence
from engine.operational_readiness import build_operational_readiness
from engine.deep_dive import run_deep_dive
from engine.evidence_expansion import expand_records, attach_evidence_sufficiency
from engine.causal_integrity import apply_causal_integrity, enrich_hunt_status
from engine.rejection_receipts import build_rejection_receipts
from engine.signal_network import network_summary
from engine.document_intelligence import harvest_records, source_yield
from engine.opportunity_memory import apply_memory
from engine.executive_decision import attach_executive_decisions
from engine.decision_integrity import attach_decision_integrity, deep_dive_integrity_advisory
from engine.decision_truth import apply_decision_truth_gate, mark_verified_primary_records
from engine.unknown_resolution import attach_unknown_resolution
from engine.source_learning import plan_budgets, annotate_statuses, record_run, learning_summary
from engine.state_store import initialize_state, state_status
from engine.profile_loader import load_deployment_profile, profile_path, public_profile

ROOT=os.path.dirname(os.path.abspath(__file__))
PROFILE=load_deployment_profile(ROOT, os.getenv('PSI_DEPLOYMENT_PROFILE','config/deployment_profile.json'))
WEB=os.path.join(ROOT,'web')
HOST=os.getenv('PSI_HOST', '0.0.0.0' if (os.getenv('RENDER') or os.getenv('PORT')) else '127.0.0.1')
PORT=int(os.getenv('PORT') or os.getenv('PSI_PORT') or '8010')
OPEN_BROWSER=os.getenv('PSI_OPEN_BROWSER', '1' if HOST in {'127.0.0.1','localhost'} else '0').strip().lower() not in {'0','false','no','off'}
QA_ENABLED=os.getenv('PSI_ENABLE_QA','0').strip().lower() in {'1','true','yes','on'}
RUNTIME_DIR=os.getenv('PSI_RUNTIME_DIR', os.path.join(ROOT,'data','memory'))
STATE_IMPORT_DIR=os.getenv('PSI_STATE_IMPORT_DIR')
os.makedirs(RUNTIME_DIR, exist_ok=True)
DATA_LOCK=threading.Lock()
OPERATION_LOCK=threading.Lock()
LAST_SOURCE_STATUS=[]
LAST_HUNT_STATUS=[]
MEMORY_PATH=os.path.join(RUNTIME_DIR,'opportunity_history.json')
SOURCE_LEARNING_PATH=os.path.join(RUNTIME_DIR,'source_learning_history.json')
STATE_MANIFEST=initialize_state(RUNTIME_DIR, ROOT, STATE_IMPORT_DIR, os.path.join(ROOT, PROFILE['operator']['judgment_profile']))
PASS_LABEL='Pass 25.2.1 — Record-Specific Tom Meaning Audit / Tom Release Candidate 4.3.6'
SIGNAL_REGISTRY=profile_path(ROOT, PROFILE, 'signal_registry')
HUNT_CACHE=profile_path(ROOT, PROFILE, 'hunt_cache')
MATCH_POLICY={'jurisdiction_name':PROFILE['jurisdiction']['name'],'jurisdiction_code':PROFILE['jurisdiction']['code'],'max_project_value':PROFILE['limits']['max_project_value'],'operator_name':PROFILE['operator']['display_name']}
HUNTER_POLICY={'max_project_value':PROFILE['limits']['max_project_value'],'operator_name':PROFILE['operator']['display_name'],'jurisdiction_name':PROFILE['jurisdiction']['name']}

def load_profile_json(key):
    with open(profile_path(ROOT, PROFILE, key), encoding='utf-8') as f:
        return json.load(f)


def load_json(rel):
    with open(os.path.join(ROOT,rel),encoding='utf-8') as f:
        return json.load(f)


def _verified_snapshot():
    payload=load_profile_json('verified_procurement')
    return [normalize_raw(x) for x in payload.get('records',[])]


def _verified_emerging():
    payload=load_profile_json('verified_signals')
    return mark_verified_primary_records(payload.get('records',[]))


def _dedupe(items):
    by_id={}
    for item in items:
        key=item.get('id') or item.get('source_url') or item.get('title')
        old=by_id.get(key)
        if old is None or (item.get('source_live') and not old.get('source_live')):
            by_id[key]=item
    return list(by_id.values())


def _decorate(items,caps,public_evidence,quals,qualification_payload,operational_profile):
    cap_lookup={c['name']:c for c in caps}
    for item in items:
        matched=[cap_lookup[n] for n in item.get('matched_capabilities',[]) if n in cap_lookup]
        item['evidence_intelligence']=build_evidence_chain(item,matched,public_evidence,quals)
        item['requirement_intelligence']=build_requirement_intelligence(item,item['evidence_intelligence'])
        item['qualification_intelligence']=build_qualification_intelligence(item,qualification_payload,public_evidence)
        item['operational_readiness']=build_operational_readiness(item,operational_profile)
        item.setdefault('source_excerpt',item.get('raw_excerpt') or item.get('summary',''))
    return items


def build_payload(live_items=None, source_status=None, include_verified=True, cold_records=None, cold_status=None, hunt_records_override=None):
    caps=load_profile_json('capabilities')
    quals=load_profile_json('qualifications')
    qualification_payload=load_profile_json('qualification_evidence')
    operational_profile=load_profile_json('operational_readiness')
    sources=load_profile_json('procurement_registry')
    public_evidence=load_profile_json('public_evidence')
    client_profile=load_profile_json('client_profile')
    regulatory_payload=load_profile_json('regulatory_rules')
    regulatory_rules=regulatory_payload.get('rules',[])
    sb1570_lens=load_json(os.path.join(ROOT,'data','regulatory','sb1570_business_development_lens.json'))
    tom_profile=load_json(PROFILE['operator']['judgment_profile'])

    # Emerging opportunities are the V1 primary object. Combine verified seed evidence
    # with the most recent automated public-record hunt, then assemble related records
    # into one evolving owner/need story before scoring.
    hunted_records, cached_hunt_status = load_cached_hunt(HUNT_CACHE)
    if cold_records is not None:
        active_hunt_records = cold_records
        base_early = [x for x in active_hunt_records if x.get('horizon') == 'EARLY' and (x.get('causal_integrity') or {}).get('board_eligible', True)]
    else:
        active_hunt_records = hunt_records_override if hunt_records_override is not None else hunted_records
        active_hunt_records = apply_decision_truth_gate(active_hunt_records)
        # PASS 14.1.1: the deepest evidence verdict is authoritative. A hunter
        # hypothesis rejected by causal/document reconstruction can never leak back
        # onto Tom's active board, regardless of its earlier candidate score.
        surviving_hunt = [x for x in active_hunt_records if x.get('horizon') == 'EARLY' and (x.get('causal_integrity') or {}).get('board_eligible', True)]
        base_early = ([x for x in _verified_emerging()] if include_verified else []) + surviving_hunt
    # Preserve failed hunter hypotheses as non-scoring receipts in BOTH normal Hunt
    # Illinois and Cold Start modes. The audit trail survives; the opportunity does not.
    rejected_stories = build_rejection_receipts(active_hunt_records)
    early_records = merge_stories(base_early)
    early_records = attach_regulatory_path(early_records, regulatory_rules)
    early_records = attach_funding_intelligence(early_records)
    early_records = attach_tom_judgment(early_records, tom_profile)
    early=build_emerging_opportunities(early_records,caps)
    early=_decorate(early,caps,public_evidence,quals,qualification_payload,operational_profile)
    early=attach_evidence_sufficiency(early)
    # PASS 19.1: conclusions are bounded by proposal/approval semantics, evidence breadth,
    # reconstruction depth and unresolved decision-critical questions.
    early=attach_decision_integrity(early)
    # PASS 23: maturity and legal context read the adjudicated evidence state.
    # They cannot outrun or contradict the Evidence Sufficiency Gate.
    early=attach_opportunity_clock(early, sb1570_lens)
    early=attach_bill_xray_lens(early, sb1570_lens)
    # Re-run Tom judgment after integrity can reclassify funding certainty.
    early=attach_tom_judgment(early, tom_profile)
    # PASS 16: compress the deep stack into Tom's bounded time-allocation decision.
    early=attach_executive_decisions(early)
    # RC3: uncertainty becomes a non-scoring, inspectable investigation plan.
    early=attach_unknown_resolution(early)
    early, memory_summary = apply_memory(early, MEMORY_PATH, save_run=False)

    # Published procurement remains a secondary watch lane. Keep the verified snapshot
    # and supplement it with fresh adapter results when available.
    published=[x for x in _verified_snapshot() if x.get('horizon')!='EARLY']
    if live_items:
        published.extend([x for x in live_items if x.get('horizon')!='EARLY'])
    published=_dedupe(published)
    published = attach_regulatory_path(published, regulatory_rules)
    published = attach_funding_intelligence(published)
    published = attach_tom_judgment(published, tom_profile)
    ranked=build_ranked_opportunities(published,caps,policy=MATCH_POLICY)
    ranked=_decorate(ranked,caps,public_evidence,quals,qualification_payload,operational_profile)

    metrics={
        'early':len(early),
        'strong':sum(x.get('real_opportunity_score',0)>=8 for x in early),
        'move_early':sum(x.get('recommendation')=='MOVE EARLY' for x in early),
        'investigate_now':sum(x.get('recommendation')=='INVESTIGATE' for x in early),
        'spend_time_now':sum(x.get('recommendation') in {'MOVE EARLY','INVESTIGATE'} for x in early),
        'weekly_target':PROFILE['operator']['weekly_target'],
        'published':len(ranked),
    }
    statuses=source_status if source_status is not None else LAST_SOURCE_STATUS
    hunt_status = cold_status if cold_status is not None else (LAST_HUNT_STATUS or cached_hunt_status)
    source_metrics={
        'live':sum(s.get('state')=='live' for s in statuses),
        'needs_key':sum(s.get('state')=='needs_key' for s in statuses),
        'error':sum(s.get('state')=='error' for s in statuses),
        'total':len(statuses),
    }
    return {
        'opportunities':ranked,
        'early_signals':early,
        'bill_growth_map':build_bill_growth_map(early),
        'rejected_stories':rejected_stories,
        'metrics':metrics,
        'capability_graph':caps,
        'qualifications':quals,
        'qualification_evidence':qualification_payload,
        'operational_readiness_profile':operational_profile,
        'source_registry':sources,
        'pass_label':PASS_LABEL,
        'public_evidence':public_evidence,
        'regulatory_rules':regulatory_rules,
        'regulatory_meta':{
            'as_of':regulatory_payload.get('as_of'),
            'purpose':regulatory_payload.get('purpose'),
            'rule_count':len(regulatory_rules),
            'direct_authority_count':sum(r.get('status') in {'direct_authority','temporal_authority'} for r in regulatory_rules)
        },
        'client_profile':client_profile,
        'tom_judgment_profile':tom_profile,
        'source_status':statuses,
        'hunt_status':hunt_status,
        'hunt_metrics':{
            'sources':len(hunt_status),
            'live':sum(x.get('state')=='live' for x in hunt_status),
            'candidates':sum(x.get('decision')=='CANDIDATE' for x in hunt_status),
            'too_late':sum(x.get('decision')=='TOO LATE' for x in hunt_status),
            'errors':sum(x.get('state')=='error' for x in hunt_status),
            'automated_records':sum(bool(x.get('hunter_origin')) for x in early),
        },
        'signal_network': network_summary(hunt_status),
        'source_learning': learning_summary(hunt_status),
        'opportunity_memory': memory_summary,
        'document_intelligence': {
            'sources_with_document_metrics': sum(bool(x.get('document_yield')) for x in hunt_status),
            'documents_examined': sum((x.get('document_yield') or {}).get('documents_examined',0) for x in hunt_status),
            'documents_retained': sum((x.get('document_yield') or {}).get('documents_retained',0) for x in hunt_status),
            'html_read': sum((x.get('document_yield') or {}).get('html_read',0) for x in hunt_status),
            'pdf_links_unread': sum((x.get('document_yield') or {}).get('pdf_links_unread',0) for x in hunt_status),
        },
        'source_metrics':source_metrics,
        'product_profile':public_profile(PROFILE),
        'data_mode':('INTERNAL COLD START QA' if cold_records is not None else PROFILE['product']['mode_label'].upper()),
        'cold_start':{
            'active': cold_records is not None,
            'curated_seed_count': 0 if cold_records is not None else len(_verified_emerging()),
            'sources_attempted': len(hunt_status),
            'sources_read': sum(x.get('state')=='live' for x in hunt_status),
            'source_errors': sum(x.get('state')=='error' for x in hunt_status),
            'candidate_sources': sum(x.get('decision')=='CANDIDATE' for x in hunt_status),
            'watch_sources': sum(x.get('decision')=='WATCH' for x in hunt_status),
            'too_late_sources': sum(x.get('decision')=='TOO LATE' for x in hunt_status),
            'no_signal_sources': sum(x.get('decision')=='NO SIGNAL' for x in hunt_status),
            'stories_retained': len(early),
            'hypotheses_failed': sum(x.get('post_reconstruction')=='HYPOTHESIS FAILED' for x in hunt_status),
            'rejection_receipts': len(rejected_stories),
            'rule':'Cold-start mode excludes curated seeds. Every retained story must originate from the live hunter and survive causal reconstruction.'
        },
        'emerging_model':{
            'mission':'Find the public need before procurement defines the game.',
            'success_test':f"{PROFILE['operator']['weekly_target']} credible pre-RFP {PROFILE['jurisdiction']['name']} opportunities per week that {PROFILE['company']['short_name']} might otherwise miss.",
            'scoring_note':f"PRIORITY answers one question: should {PROFILE['operator']['display_name']} spend time on this now? Six transparent factors compress the deeper evidence stack. Evidence truth outranks score; capability is not qualification proof."
        }
    }


def write_payload(payload):
    with DATA_LOCK:
        with open(os.path.join(WEB,'data.json'),'w',encoding='utf-8') as f:
            json.dump(payload,f,indent=2)


def write_runtime_data():
    payload=build_payload()
    write_payload(payload)
    return payload


def do_signal_hunt():
    global LAST_HUNT_STATUS
    registry = load_profile_json('signal_registry').get('sources',[])
    budget_plan = plan_budgets(SOURCE_LEARNING_PATH, registry)
    records, statuses = hunt_all(registry_path=SIGNAL_REGISTRY, cache_path=HUNT_CACHE, policy=HUNTER_POLICY, persist_cache=False)
    records = harvest_records(records, document_budgets=budget_plan)
    records = apply_causal_integrity(expand_records(records))
    records = apply_decision_truth_gate(records)
    statuses = source_yield(enrich_hunt_status(statuses, records), records)
    statuses = annotate_statuses(statuses, budget_plan)
    # Persist only the post-reconstruction, post-truth-gate records. Raw hunter
    # candidates must never reappear as accepted stories after restart.
    save_hunt_cache(records, statuses, HUNT_CACHE)
    record_run(SOURCE_LEARNING_PATH, statuses, mode='HUNT')
    LAST_HUNT_STATUS = statuses
    payload = build_payload(hunt_records_override=records, cold_status=statuses)
    payload['early_signals'], payload['opportunity_memory'] = apply_memory(payload.get('early_signals',[]), MEMORY_PATH, save_run=True, mode='HUNT')
    write_payload(payload)
    return payload



def do_cold_start_trial():
    global LAST_HUNT_STATUS
    registry = load_profile_json('signal_registry').get('sources',[])
    budget_plan = plan_budgets(SOURCE_LEARNING_PATH, registry)
    records, statuses = hunt_all(registry_path=SIGNAL_REGISTRY, cache_path=HUNT_CACHE, policy=HUNTER_POLICY, persist_cache=False)
    records = harvest_records(records, document_budgets=budget_plan)
    records = apply_causal_integrity(expand_records(records))
    records = apply_decision_truth_gate(records)
    statuses = source_yield(enrich_hunt_status(statuses, records), records)
    statuses = annotate_statuses(statuses, budget_plan)
    LAST_HUNT_STATUS = statuses
    payload = build_payload(include_verified=False, cold_records=records, cold_status=statuses)
    write_payload(payload)
    return payload


def do_live_refresh():
    global LAST_SOURCE_STATUS
    live_items,statuses=refresh_all()
    LAST_SOURCE_STATUS=statuses
    payload=build_payload(live_items,statuses)
    write_payload(payload)
    return payload


class PSIHandler(SimpleHTTPRequestHandler):
    def log_message(self,fmt,*args):
        print('[local]',fmt%args)

    def _json(self,payload,status=200):
        raw=json.dumps(payload).encode('utf-8')
        try:
            self.send_response(status)
            self.send_header('Content-Type','application/json; charset=utf-8')
            self.send_header('Cache-Control','no-store')
            self.send_header('Content-Length',str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return True
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            # Normal browser navigation/tab-close behavior: the work may have completed
            # after the client stopped listening. Never convert that into a false 500.
            print('[client-disconnect]', self.path)
            return False

    def do_GET(self):
        path=urlparse(self.path).path
        if path=='/api/health':
            return self._json({'status':'ok','service':'PSI Pursuit Intelligence','pass':PASS_LABEL})
        if path=='/api/readiness':
            required=[profile_path(ROOT, PROFILE, key) for key in ('capabilities','qualification_evidence','regulatory_rules','signal_registry')] + [os.path.join(WEB,'index.html')]
            missing=[os.path.relpath(x,ROOT) for x in required if not os.path.exists(x)]
            return self._json({'ready':not missing,'missing':missing,'profile_id':PROFILE.get('profile_id'),'runtime_dir':RUNTIME_DIR,'state':state_status(RUNTIME_DIR)},200 if not missing else 503)
        if path in {'/knowledge.html','/knowledge.js'} and not QA_ENABLED:
            self.send_error(404,'Not found')
            return
        if path=='/favicon.ico':
            self.send_response(204)
            self.send_header('Cache-Control','public, max-age=86400')
            self.end_headers()
            return
        if path=='/api/status':
            return self._json(build_payload().get('source_status',[]))
        if path=='/api/hunt':
            if not OPERATION_LOCK.acquire(blocking=False):
                return self._json({'error':'A research operation is already running. Please wait for it to finish.'},409)
            try:
                return self._json(do_signal_hunt())
            except Exception as exc:
                return self._json({'error':str(exc)},500)
            finally:
                OPERATION_LOCK.release()
        if path=='/api/cold-start':
            if not QA_ENABLED:
                return self._json({'error':'Not available on the production surface.'},404)
            if not OPERATION_LOCK.acquire(blocking=False):
                return self._json({'error':'A research operation is already running. Please wait for it to finish.'},409)
            try:
                return self._json(do_cold_start_trial())
            except Exception as exc:
                return self._json({'error':str(exc)},500)
            finally:
                OPERATION_LOCK.release()
        if path=='/api/deep-dive':
            try:
                from urllib.parse import parse_qs
                target_id=parse_qs(urlparse(self.path).query).get('id',[''])[0]
                payload=build_payload()
                pool=payload.get('early_signals',[])+payload.get('opportunities',[])
                item=next((x for x in pool if str(x.get('id'))==target_id),None)
                if not item:return self._json({'error':'Opportunity not found'},404)
                result = run_deep_dive(item)
                result["decision_integrity_advisory"] = deep_dive_integrity_advisory(item, result)
                return self._json(result)
            except Exception as exc:
                return self._json({'error':str(exc)},500)
        if path=='/api/refresh':
            try:
                return self._json(do_live_refresh())
            except Exception as exc:
                return self._json({'error':str(exc)},500)
        return super().do_GET()


if __name__=='__main__':
    write_runtime_data()
    os.chdir(WEB)
    local_url=f'http://127.0.0.1:{PORT}/index.html'
    if OPEN_BROWSER:
        threading.Timer(.8,lambda:webbrowser.open(local_url)).start()
    print('PSI Pursuit Intelligence - '+PASS_LABEL)
    print('Durable state:', state_status(RUNTIME_DIR))
    print('Serving on:',f'http://{HOST}:{PORT}')
    if OPEN_BROWSER:
        print('Opening:',local_url)
    print('Health check: /api/health | Readiness check: /api/readiness')
    print(f"Hunt {PROFILE['jurisdiction']['name']} scans the configured signal network, then sends every candidate through the existing evidence and skepticism gates.")
    print('Press Ctrl+C to stop the local server.')
    ThreadingHTTPServer((HOST,PORT),PSIHandler).serve_forever()
