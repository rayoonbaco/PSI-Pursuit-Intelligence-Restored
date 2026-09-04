import json, os, subprocess, sys, time, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PORT=8031
BASE=f"http://127.0.0.1:{PORT}"
REPORT=ROOT/'docs'/'RC3_INTERACTION_AUDIT_RESULTS.json'
SERVER_LOG=ROOT/'docs'/'RC3_AUDIT_SERVER.log'

def wait(url, timeout=15):
    end=time.time()+timeout; last=None
    while time.time()<end:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status==200:return True
        except Exception as e:last=e
        time.sleep(.2)
    raise RuntimeError(f"Server not ready: {last}")

def say(msg):
    print(msg, flush=True)

def main():
    say('[AUDIT] Starting PSI server...')
    env=os.environ.copy(); env.update({'PSI_HOST':'127.0.0.1','PSI_PORT':str(PORT),'PSI_OPEN_BROWSER':'0','PSI_ENABLE_QA':'1','PSI_RUNTIME_DIR':str(ROOT/'data'/'audit_runtime')})
    log=SERVER_LOG.open('w',encoding='utf-8')
    proc=subprocess.Popen([sys.executable,'app.py'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
    results=[]
    try:
        wait(BASE+'/api/health')
        say('[PASS] PSI audit server is ready.')
        try:
            from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
        except ModuleNotFoundError:
            print('[SETUP REQUIRED] Playwright is not installed for this Python interpreter.', flush=True)
            print(f'[SETUP REQUIRED] Interpreter: {sys.executable}', flush=True)
            print('[SETUP REQUIRED] Run RUN_PASS23_1.bat again; its bootstrap should install it.', flush=True)
            return 2
        say('[AUDIT] Launching headless browser...')
        with sync_playwright() as pw:
            try:
                browser=pw.chromium.launch(headless=True, executable_path='/usr/bin/chromium' if os.path.exists('/usr/bin/chromium') else None)
            except Exception as exc:
                say('[SETUP REQUIRED] Chromium could not be launched for the interaction audit.')
                say(f'[SETUP REQUIRED] {exc}')
                say('[FINAL] INCOMPLETE — the browser audit did not run and is not counted as PASS.')
                return 2
            page=browser.new_page(viewport={'width':1500,'height':1000}); errors=[]
            page.on('pageerror', lambda e: errors.append(str(e)))
            say('[AUDIT] Checking QA board and Sources...')
            page.goto(BASE+'/index.html?qa=1',wait_until='networkidle')
            status_text=page.locator('#tom-status').inner_text()
            results.append({'target':'First-use decision vocabulary','status':'WORKING' if 'MOVE EARLY' in status_text and 'INVESTIGATE NOW' in status_text and 'worth moving on now' not in status_text else 'BROKEN','text':status_text})
            results.append({'target':'First-use executive compression','status':'WORKING' if 'OPPORTUNITIES' in status_text and 'retained' not in status_text.lower() and 'Network:' not in status_text else 'BROKEN','text':status_text})
            page.click('#source-health'); results.append({'target':'Sources modal','status':'WORKING' if page.locator('#source-modal.open').count() else 'BROKEN'}); page.click('[data-close-source]')
            if page.locator('.row-brief-btn').count():
                page.locator('.row-brief-btn').first.click(); results.append({'target':'Open Brief','status':'WORKING' if page.locator('.row-brief').first.is_visible() else 'BROKEN'})
            for label in ['Cold Start Trial','Refresh bids']: results.append({'target':label,'status':'OPERATIONAL_CONTROL'})
            results.append({'target':'System Map QA route','status':'WORKING' if page.locator('a[href="knowledge.html"]').count() else 'BROKEN'})

            # RC2: the release gate must exercise the real post-hunt state. Merely
            # confirming that a Hunt button exists cannot validate live semantics.
            say('[POST-HUNT SEMANTIC TRUTH] Running the bounded live Hunt Illinois audit. Maximum wait: 120 seconds...')
            hunt_completed = False
            try:
                page.click('#hunt-illinois')
                page.wait_for_function("() => { const b=document.querySelector('#hunt-illinois'); return b && !b.disabled && (b.textContent.includes('Hunt complete') || b.textContent.includes('Hunt Illinois')); }", timeout=120000)
                hunt_completed = True
                say('[PASS] Live Hunt Illinois completed; validating the resulting board and receipts.')
                results.append({'target':'Hunt Illinois live execution','status':'WORKING'})
            except PlaywrightTimeoutError:
                results.append({'target':'Hunt Illinois live execution','status':'INCOMPLETE_TIMEOUT','note':'Live hunt exceeded 120 seconds; post-hunt product truth was not inferred.'})
                say('[INCOMPLETE] Live hunt exceeded 120 seconds. The release audit will not call this green.')
            except Exception as exc:
                results.append({'target':'Hunt Illinois live execution','status':'BROKEN','error':str(exc)})

            data=json.loads(urllib.request.urlopen(BASE+'/data.json').read().decode())
            if hunt_completed:
                live_records=[r for r in (data.get('early_signals') or []) if r.get('hunter_origin')]
                physical_ok=all((r.get('semantic_truth') or {}).get('board_eligible') is True and bool((r.get('semantic_truth') or {}).get('physical_assets')) for r in live_records)
                results.append({'target':'post-hunt:physical-need-source-evidence','status':'WORKING' if physical_ok else 'BROKEN','hunter_records':len(live_records)})
                coherence_ok=all((r.get('semantic_truth') or {}).get('display_coherent') is True for r in live_records)
                results.append({'target':'post-hunt:displayed-story-coherence','status':'WORKING' if coherence_ok else 'BROKEN','hunter_records':len(live_records)})
                why_ok=all(len(str(r.get('why_now') or r.get('need_statement') or '').strip())>=24 for r in live_records)
                results.append({'target':'post-hunt:meaningful-why-now','status':'WORKING' if why_ok else 'BROKEN'})
                retained=len(data.get('early_signals') or [])
                header=page.locator('#tom-status').inner_text()
                shown=min(5,retained)
                count_ok=f'{shown} OPPORTUNITIES' in header and 'retained' not in header.lower()
                results.append({'target':'post-hunt:five-opportunity-executive-count','status':'WORKING' if count_ok else 'BROKEN','retained_memory':retained,'shown':shown,'header':header})
                bad_receipts=[r for r in (data.get('rejected_stories') or []) if (r.get('decision_truth') or {}).get('status')=='NON-PHYSICAL NEED — REJECT' and r.get('board_eligible') is not False]
                results.append({'target':'post-hunt:semantic-rejections-stay-off-board','status':'WORKING' if not bad_receipts else 'BROKEN','bad':len(bad_receipts)})
            say('[AUDIT] Checking production-only surface...')
            prod=browser.new_page(); prod.goto(BASE+'/index.html',wait_until='networkidle'); results.append({'target':'Production hides Cold Start','status':'WORKING' if prod.locator('#cold-start-trial').count()==0 else 'BROKEN'}); results.append({'target':'Production hides System Map','status':'WORKING' if prod.locator('a[href="knowledge.html"]').count()==0 else 'BROKEN'}); prod.close()
            records=(data.get('early_signals') or [])+(data.get('opportunities') or [])
            detail_buttons=['#evidenceBtn','#requirementsBtn','#resolveBtn','#depthBtn','#qualBtn','#opsBtn','#moneyBtn','#regBtn','#sourceBtn','#scoreBtn']
            emerging_buttons=['#causalBtn','#storyBtn','#timelineBtn']
            # Full UI audit for every active record. Deep Dive truth is checked once through the real UI,
            # then every remaining active record is checked directly through the same API contract.
            ui_deep_done=False
            say(f'[AUDIT] Checking {len(records)} active opportunity record(s)...')
            for rec in records:
                rid=rec.get('id'); title=rec.get('title'); say(f'[AUDIT] Detail: {rid} — {title}') ; p=browser.new_page(viewport={'width':1500,'height':1000}); perr=[]; p.on('pageerror',lambda e,bag=perr: bag.append(str(e)))
                p.goto(BASE+f'/detail.html?id={rid}',wait_until='networkidle')
                h1=p.locator('#detail h1')
                if h1.count()==0 or not h1.inner_text().strip(): results.append({'target':f'detail:{rid}','status':'BROKEN_BLANK','title':title,'errors':perr}); p.close(); continue
                results.append({'target':f'detail:{rid}','status':'WORKING','title':title})
                if p.locator('details.evidence-tools').count():
                    p.locator('details.evidence-tools').evaluate("el => el.open = true")
                if rec.get('horizon')=='EARLY':
                    decision=(rec.get('executive_decision') or {}).get('answer','')
                    recommendation=rec.get('recommendation','')
                    results.append({'target':f'{rid}:board-brief-decision-consistency','status':'WORKING' if decision.startswith(recommendation) else 'BROKEN','recommendation':recommendation,'answer':decision})
                buttons=list(detail_buttons)+(emerging_buttons if rec.get('horizon')=='EARLY' and isinstance(rec.get('timeline'),list) else [])
                clock=rec.get('opportunity_clock')
                bxl=rec.get('bill_xray_lens')
                if isinstance(clock,dict):
                    if clock.get('applicable'):
                        buttons.append('#clockBtn')
                    else:
                        clock_ok=(p.locator('#clockBtn').count()==0 and clock.get('authority')=='SEPARATE AUTHORITY CHECK')
                        results.append({'target':f'{rid}:opportunity-clock-authority-boundary','status':'WORKING' if clock_ok else 'BROKEN','authority':clock.get('authority')})
                if isinstance(bxl,dict):
                    if bxl.get('applicable'):
                        buttons.append('#billXrayBtn')
                    else:
                        lens_ok=(p.locator('#billXrayBtn').count()==0 and bxl.get('status')=='SEPARATE AUTHORITY REQUIRED')
                        results.append({'target':f'{rid}:bill-xray-authority-boundary','status':'WORKING' if lens_ok else 'BROKEN','lens_status':bxl.get('status')})
                for sel in buttons:
                    if not p.locator(sel).count(): results.append({'target':f'{rid}:{sel}','status':'MISSING'}); continue
                    p.click(sel); body=p.locator('#modal .modal-body'); ok=p.locator('#modal.open').count() and body.inner_text().strip(); results.append({'target':f'{rid}:{sel}','status':'WORKING' if ok else 'BROKEN_EMPTY_MODAL'}); p.click('[data-close-modal]')
                if rec.get('horizon')=='EARLY' and p.locator('#resolveBtn').count():
                    p.click('#resolveBtn'); p.fill('#noteText','Test contradiction: delivery path may already be selected.'); p.fill('#noteSource','RC3 bounded browser audit'); p.select_option('#noteKind',label='CONTRADICTION'); p.click('#savePrivateNote')
                    note_ok='PRIVATE · NON-SCORING' in p.locator('#privateNotes').inner_text()
                    results.append({'target':f'{rid}:private-human-intelligence-boundary','status':'WORKING' if note_ok else 'BROKEN'})
                    p.evaluate("key => localStorage.removeItem(key)",f'psi-private-notes:{rid}'); p.click('[data-close-modal]')
                if p.locator('#deepDiveBtn').count():
                    if not ui_deep_done:
                        ui_deep_done=True; say(f'[DEEP DIVE] UI test starting for {rid}. Maximum wait: 90 seconds...'); p.click('#deepDiveBtn')
                        heading=''; bodytxt=''
                        try:
                            p.wait_for_function("() => { const t=document.querySelector('#modal .modal-body')?.innerText||''; return t.includes('Deep Dive complete') || t.includes('Live research error') || document.querySelector('#modal h2')?.innerText.includes('Deep Dive complete') || document.querySelector('#modal h2')?.innerText.includes('Deep Dive could not complete'); }", timeout=90000)
                        except PlaywrightTimeoutError:
                            results.append({'target':f'{rid}:#deepDiveBtn:UI-completion','status':'INCOMPLETE_TIMEOUT','note':'UI Deep Dive exceeded 90 seconds; product result not inferred.'})
                            say(f'[INCOMPLETE] UI Deep Dive exceeded 90 seconds for {rid}. Continuing audit without calling this a product failure.')
                        except Exception as exc:
                            results.append({'target':f'{rid}:#deepDiveBtn:UI-completion','status':'BROKEN_DEEP_DIVE','error':str(exc)})
                        else:
                            say(f'[PASS] UI Deep Dive completed for {rid}.')
                            heading=p.locator('#modal h2').inner_text() if p.locator('#modal h2').count() else ''
                            bodytxt=p.locator('#modal .modal-body').inner_text() if p.locator('#modal .modal-body').count() else ''
                        if heading or bodytxt:
                            ok='Deep Dive complete' in heading and 'Live research error' not in bodytxt
                            results.append({'target':f'{rid}:#deepDiveBtn:UI-result','status':'WORKING' if ok else 'BROKEN_DEEP_DIVE','heading':heading,'body':bodytxt[:300]})
                    else:
                        # Do not repeatedly launch slow live research during a browser torture audit.
                        # The first record exercises the real UI Deep Dive path. Remaining records
                        # verify that the control exists; live research is intentionally not repeated.
                        results.append({'target':f'{rid}:deep-dive-control','status':'WORKING','note':'Control present; repeated live Deep Dive intentionally skipped after one real UI exercise.'})
                bad=[a.get_attribute('href') or '' for a in p.locator('a.evidence-link').all() if not (a.get_attribute('href') or '').startswith(('http://','https://'))]
                results.append({'target':f'{rid}:external-evidence-links','status':'WORKING' if not bad else 'BROKEN','bad':bad})
                if perr: results.append({'target':f'{rid}:javascript-errors','status':'BROKEN','errors':perr})
                p.close()
            for rec in (data.get('rejected_stories') or [])[:12]:
                rid=rec.get('id'); p=browser.new_page(); p.goto(BASE+f'/detail.html?id={rid}',wait_until='networkidle'); ok=p.locator('.receipt-hero').count()>0; results.append({'target':f'rejection:{rid}','status':'WORKING' if ok else 'BROKEN'})
                if p.locator('#receiptEvidenceBtn').count(): p.click('#receiptEvidenceBtn'); results.append({'target':f'rejection:{rid}:evidence','status':'WORKING' if bool(p.locator('#modal .modal-body').inner_text().strip()) else 'BROKEN_EMPTY_MODAL'})
                p.close()
            if errors: results.append({'target':'home:javascript-errors','status':'BROKEN','errors':errors})
            browser.close()
    finally:
        proc.terminate()
        try: proc.wait(timeout=5)
        except: proc.kill()
        log.close()
    server_text=SERVER_LOG.read_text(encoding='utf-8',errors='replace') if SERVER_LOG.exists() else ''
    tracebacks=server_text.count('Traceback (most recent call last)')
    false500=sum(1 for line in server_text.splitlines() if '/api/deep-dive' in line and ' 500 ' in line)
    results.append({'target':'Server uncaught tracebacks','status':'WORKING' if tracebacks==0 else 'BROKEN','count':tracebacks})
    results.append({'target':'Deep Dive false HTTP 500s','status':'WORKING' if false500==0 else 'BROKEN','count':false500})
    bad=[r for r in results if r['status'].startswith('BROKEN') or r['status']=='MISSING']
    incomplete=[r for r in results if r['status'].startswith('INCOMPLETE')]
    REPORT.write_text(json.dumps({'summary':{'checks':len(results),'failures':len(bad),'incomplete':len(incomplete),'tracebacks':tracebacks,'deep_dive_500s':false500},'results':results},indent=2),encoding='utf-8')
    working=len(results)-len(bad)-len(incomplete)
    if bad:
        verdict='FAIL'
    elif incomplete:
        verdict='INCOMPLETE'
    else:
        verdict='PASS'
    print('', flush=True)
    print('='*60, flush=True)
    print(f'TOM RELEASE CANDIDATE 4 FULL INTERACTION AUDIT — {verdict}', flush=True)
    print(f'WORKING: {working}   FAILED: {len(bad)}   INCOMPLETE: {len(incomplete)}   TOTAL: {len(results)}', flush=True)
    print('='*60, flush=True)
    for r in bad: print('[FAIL]',r, flush=True)
    for r in incomplete: print('[INCOMPLETE]',r, flush=True)
    return 1 if bad else (2 if incomplete else 0)
if __name__=='__main__': raise SystemExit(main())
