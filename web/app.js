const esc=s=>String(s??'').replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
let currentData=null;
let huntTimer=null;
function startHuntProgress(){
 const started=Date.now(), label=document.querySelector('#hunt-time'), bar=document.querySelector('#hunt-progress-bar');
 if(huntTimer)clearInterval(huntTimer);
 const tick=()=>{const sec=Math.floor((Date.now()-started)/1000);label.textContent=`Usually 20–40 sec · ${sec} sec elapsed`;bar.style.width=`${Math.min(94,8+(sec/40)*86)}%`;};
 tick();huntTimer=setInterval(tick,250);
}
function stopHuntProgress(){if(huntTimer){clearInterval(huntTimer);huntTimer=null;}const bar=document.querySelector('#hunt-progress-bar');if(bar)bar.style.width='100%';}

function sourceBadge(o){const live=o.source_live?'<span class="live-mark">LIVE</span>':'<span class="snapshot-mark">VERIFIED</span>';return `<span class="source-chip">${esc(o.entity_type||o.level||'PUBLIC')}</span>${live}`;}
function realScore(o){return Number(o.real_opportunity_score??Math.max(1,Math.min(10,(o.score||0)/10))).toFixed(1).replace('.0','');}
function compactText(text,max=92){const s=String(text||'').replace(/\s+/g,' ').trim();if(s.length<=max)return s;const cut=s.slice(0,max);const stop=Math.max(cut.lastIndexOf('. '),cut.lastIndexOf('; '),cut.lastIndexOf(', '));return (stop>45?cut.slice(0,stop):cut.replace(/\s+\S*$/,'')).trim()+'…';}
function tomQuestion(o){
 const q=o.unknown_resolution?.fastest_confidence_upgrade?.question;
 if(q)return q;
 const kind=String(o.entity_type||o.level||'').toLowerCase();
 if(kind.includes('k-12')||kind.includes('school'))return 'Who owns the facilities plan, what money is available, and who is shaping the delivery path?';
 if(kind.includes('aviation'))return 'Who controls this project, what funding conditions apply, and when will the delivery path be set?';
 if(kind.includes('pace')||kind.includes('transit'))return 'Who owns the program, where is the execution money, and what procurement authority controls it?';
 return 'Who owns this project, where is the execution money, and who is shaping the scope?';
}
function emergingRow(o){
 const mem=o.opportunity_memory||{status:'QUIET',summary:''}; const memoryBadge=mem.status==='NEW'?'<span class="memory-badge new">NEW</span>':mem.status==='CHANGED'?'<span class="memory-badge changed">CHANGED</span>':'';
 const reason=o.why_now||o.need_statement||(o.signals||[])[0]||o.summary||'Public need requires review.'; const money=o.funding_intelligence||{state:'UNKNOWN'}; const es=o.evidence_sufficiency||{depth:0,out_of:5,status:'NOT ASSESSED'};
 const why=compactText(reason,88), move=compactText((o.next_move||'Review the evidence and decide the next move.').split(';')[0],92); const moneyLabel=String(money.state||'').toUpperCase()==='UNKNOWN'?'PUBLIC RECORD SIGNAL':money.state;
 const briefId=`brief-${String(o.id).replace(/[^a-zA-Z0-9_-]/g,'')}`;
 return `<article class="emerging-row-wrap">
  <div class="emerging-row">
   <div class="em-owner"><div class="source-line">${sourceBadge(o)}${memoryBadge}</div><a href="detail.html?id=${encodeURIComponent(o.id)}"><strong>${esc(o.buyer)}</strong></a><span>${esc(o.location)}</span></div>
   <div class="em-title"><a href="detail.html?id=${encodeURIComponent(o.id)}"><strong>${esc(o.title)}</strong></a><span>${esc(o.procurement_stage||o.stage_label||'Early public signal')}</span></div>
   <div class="em-why"><b class="money-inline">${esc(moneyLabel)}</b><span>${esc(why)}</span><small class="evidence-inline">${o.source_live?'LIVE PUBLIC RECORD':'VERIFIED PUBLIC RECORD'} · ${esc(es.source_count||1)} SOURCE${Number(es.source_count||1)===1?'':'S'} REVIEWED</small></div>
   <div class="em-score"><strong>${realScore(o)}</strong><span>PRIORITY / 10</span></div>
   <div class="em-move"><b>${esc(o.recommendation)}</b><span>${esc(move)}</span><button class="row-brief-btn" type="button" data-brief="${briefId}" aria-expanded="false">OPEN BRIEF ↓</button></div>
  </div>
  <div class="row-brief tom-quick-brief" id="${briefId}" hidden><div><b>WHAT WE KNOW</b><p>${esc(reason)}</p></div><div><b>MONEY</b><p>${esc(money.state)}${money.reason?` · ${esc(money.reason)}`:''}</p></div><div><b>YOUR MOVE</b><p>${esc(o.next_move||'Review the public record and decide whether this earns a call.')}</p></div><div><b>ASK THIS</b><p>${esc(tomQuestion(o))}</p></div><a href="detail.html?id=${encodeURIComponent(o.id)}">OPEN DECISION BRIEF →</a></div>
 </article>`;
}
function publishedRow(o){return `<a href="detail.html?id=${encodeURIComponent(o.id)}"><div class="published-owner"><b>${esc(o.buyer)}</b><span>${esc(o.location)}</span></div><div class="published-title"><b>${esc(o.title)}</b><span>${esc(o.source_type||'Published')} • ${esc(o.value_band||'Value not published')}</span></div><div class="published-score"><strong>${realScore(o)}</strong><span>PRIORITY</span></div><div class="published-action">${esc(o.recommendation)}</div></a>`;}
function sourceLink(o,label='OPEN SOURCE'){const url=o.source_url||(o.additional_sources||[]).map(s=>typeof s==='string'?s:s.url).find(Boolean);return url?`<a class="brief-source" href="${esc(url)}" target="_blank" rel="noopener">${esc(label)} ↗</a>`:'<span class="brief-source unavailable">SOURCE LISTED IN EVIDENCE</span>';}
function agendaItem(o,index){const why=o.why_now||o.need_statement||(o.signals||[])[0]||o.summary||'Verified public need.';return `<article class="agenda-item"><span class="agenda-rank">${index}</span><div><div class="agenda-top"><b>${esc(o.recommendation||'WATCH')} · ${esc(o.buyer)}</b><strong>${realScore(o)}</strong></div><h3>${esc(o.title)}</h3><p><b>Why now:</b> ${esc(why)}</p><p><b>Do this:</b> ${esc(o.next_move||'Open the decision brief and review the evidence.')}</p><div class="agenda-links"><a href="detail.html?id=${encodeURIComponent(o.id)}">VIEW OPPORTUNITY →</a>${sourceLink(o)}</div></div></article>`;}
function laneStatus(label,matcher){const stories=(currentData?.early_signals||[]).filter(matcher),wells=(currentData?.hunt_status||[]).filter(matcher);if(stories.length){const o=stories[0];return `<article class="priority-lane active"><b>${esc(label)}</b><span>${esc(stories.length)} QUALIFIED SIGNAL${stories.length===1?'':'S'}</span><a href="detail.html?id=${encodeURIComponent(o.id)}">VIEW TOP SIGNAL →</a>${sourceLink(o)}</article>`;}const reviewed=wells.filter(s=>s.state==='live').length;return `<article class="priority-lane"><b>${esc(label)}</b><span>NO QUALIFIED SIGNAL TODAY</span><small>${reviewed?`${reviewed} dedicated source well${reviewed===1?'':'s'} read`:'Dedicated sources remain monitored'}</small></article>`;}
// Priority lanes classify only the public owner/project identity. Searching the
// entire record would leak PSI capability terms (for example K-12) into an
// unrelated municipality, library, or park-district opportunity.
function laneIdentityText(o){return [o?.entity_type,o?.market,o?.level,o?.buyer,o?.title].filter(Boolean).join(' ').toLowerCase();}
function laneIdentityMatches(o,terms){const identity=laneIdentityText(o);return terms.some(term=>identity.includes(term));}
function dailyBriefHTML(){
 const early=(currentData?.early_signals||[]).slice(0,5),actionable=early.filter(o=>['MOVE EARLY','INVESTIGATE'].includes(o.recommendation)),watch=early.filter(o=>!['MOVE EARLY','INVESTIGATE'].includes(o.recommendation));
 const lanes=[laneStatus('K–12 SCHOOLS',o=>laneIdentityMatches(o,['k-12','school district','district 303'])),laneStatus('CHICAGO AVIATION · CDA',o=>laneIdentityMatches(o,['aviation','o’hare',"o'hare",'midway','department of aviation'])),laneStatus('PACE SUBURBAN BUS',o=>laneIdentityMatches(o,['pace suburban','pacebus']))].join('');
 const top=actionable.length?actionable.map((o,i)=>agendaItem(o,i+1)).join(''):'<p class="brief-empty">No opportunity currently earns immediate pursuit time.</p>';
 const watchList=watch.length?watch.map(o=>`<li><a href="detail.html?id=${encodeURIComponent(o.id)}"><b>${esc(o.buyer)}</b> — ${esc(o.title)}</a>${sourceLink(o,'SOURCE')}</li>`).join(''):'<li>No additional qualified watch items today.</li>';
 const bids=(currentData?.opportunities||[]).slice(0,3).map(o=>`<li><a href="detail.html?id=${encodeURIComponent(o.id)}">${esc(o.buyer)} — ${esc(o.title)}</a>${sourceLink(o,'SOURCE')}</li>`).join('')||'<li>Run step 2 to update published bids.</li>';
 return `<section class="brief-intro"><b>START HERE</b><p>This is the order to work the board. Open the opportunity, check the public source, then use <b>Before You Call · Bill X-Ray</b> to see which legal path and questions apply. Bill X-Ray guides the call; it does not inflate the score.</p></section><section><h3 class="agenda-heading">1 · CALL OR INVESTIGATE FIRST</h3>${top}</section><section><h3 class="agenda-heading">2 · TOM'S PERMANENT PRIORITY LANES</h3><div class="priority-lanes">${lanes}</div></section><details class="agenda-more"><summary>3 · WATCH, PUBLISHED BIDS & SUPPORTING DETAIL</summary><h4>WATCH — credible, not ready for time first</h4><ul>${watchList}</ul><h4>ALREADY OUT TO BID — usually late for early influence</h4><ul>${bids}</ul><p>Unknowns, guardrails, and the full evidence trail stay inside each opportunity so this agenda remains fast to use.</p></details>`;
}
function openDailyBrief(){if(!currentData)return;document.querySelector('#daily-brief-body').innerHTML=dailyBriefHTML();const m=document.querySelector('#daily-brief-modal');m.classList.add('open');m.setAttribute('aria-hidden','false');}
function closeDailyBrief(){const m=document.querySelector('#daily-brief-modal');m.classList.remove('open');m.setAttribute('aria-hidden','true');}
function growthMapHTML(){
 const map=currentData?.bill_growth_map||{},avenues=map.avenues||[],primary=avenues.filter(a=>!['SCHOOL_PARALLEL_PATH','SEPARATE_AUTHORITY'].includes(a.id)),school=avenues.find(a=>a.id==='SCHOOL_PARALLEL_PATH'),separate=avenues.find(a=>a.id==='SEPARATE_AUTHORITY');
 const card=a=>`<article class="growth-card"><div class="growth-card-head"><span>${esc(a.label)}</span><b>${(a.matches||[]).length} CURRENT MATCH${(a.matches||[]).length===1?'':'ES'}</b></div><p>${esc(a.meaning)}</p><div class="tom-play"><b>TOM'S PLAY</b>${esc(a.tom_play)}</div>${(a.matches||[]).length?`<div class="growth-matches">${a.matches.map(m=>`<a href="detail.html?id=${encodeURIComponent(m.id)}"><span>${esc(m.recommendation)} · ${esc(m.buyer)}</span><b>${esc(m.title)} →</b></a>`).join('')}</div>`:'<small class="growth-quiet">No current board opportunity matches this avenue.</small>'}<a class="brief-source" href="${esc(map.source_url)}" target="_blank" rel="noopener">ENACTED PUBLIC ACT ↗</a></article>`;
 const boundary=[school,separate].filter(Boolean).map(a=>`<article><b>${esc(a.label)}</b><p>${esc(a.meaning)} <strong>${esc(a.tom_play)}</strong></p>${(a.matches||[]).map(m=>`<a href="detail.html?id=${encodeURIComponent(m.id)}">${esc(m.buyer)} — ${esc(m.title)} →</a>`).join('')||'<span>No current board match.</span>'}</article>`).join('');
 return `<section class="growth-hero"><span>THE COMMERCIAL TRANSLATION</span><h3>The law created the pathway. This agent finds where to use it.</h3><p>${esc(map.thesis)}</p><div><b>BILL X-RAY</b><i>decodes the authority</i><strong>×</strong><b>PURSUIT INTELLIGENCE</b><i>finds the opening and next move</i></div></section><section><h3 class="agenda-heading">FIVE AVENUES TO HARVEST</h3><div class="growth-grid">${primary.map(card).join('')}</div></section><details class="authority-boundary"><summary>K–12, Chicago Aviation and PACE — important markets, different authority</summary>${boundary}<p class="boundary-note"><b>Chicago Department of Aviation and PACE stay permanently monitored.</b> They require their own owner and procurement authority; municipal SB 1570 is never transferred to them.</p></details><footer class="growth-rule"><b>POWERFUL, NOT AUTOMATIC:</b> The Act authorizes pathways. It does not prove that an owner selected design-build, committed execution money, or left the competitive field open. Current public evidence still controls every recommendation.</footer>`;
}
function openGrowthMap(){if(!currentData)return;document.querySelector('#growth-map-body').innerHTML=growthMapHTML();const m=document.querySelector('#growth-map-modal');m.classList.add('open');m.setAttribute('aria-hidden','false');}
function closeGrowthMap(){const m=document.querySelector('#growth-map-modal');m.classList.remove('open');m.setAttribute('aria-hidden','true');}
function configureSurface(data){
 const pp=data.product_profile||{}, product=pp.product||{}, company=pp.company||{}, jurisdiction=pp.jurisdiction||{}, operator=pp.operator||{}, limits=pp.limits||{};
 const state=jurisdiction.name||'Illinois', short=company.short_name||company.display_name||'Company', op=operator.display_name||'Operator';
 document.title=`${product.name||'Pursuit Intelligence'} — ${company.display_name||short}`;
 document.querySelector('#product-title').textContent=product.name||'Pursuit Intelligence';
 document.querySelector('#product-mission').textContent=product.mission||'Find the public need before procurement defines the game.';
 document.querySelector('#product-eyebrow').textContent=`${(company.display_name||short).toUpperCase()} • ${state.toUpperCase()} OPPORTUNITY INTELLIGENCE`;
 document.querySelector('#hunt-illinois').innerHTML='<span>1</span> Hunt early opportunities';
 document.querySelector('#board-subtitle').textContent=`Five public-sector stories. See what is real, where money is moving, and what to do next.`;
 document.querySelector('#board-test-copy').textContent=`${operator.weekly_target||5} worthwhile early opportunities / week`;
 document.querySelector('#scope-foot').textContent=`${state} only • target under ${limits.max_project_label||'$100M'} • human Go/No-Go remains authoritative.`;
 const qa=new URLSearchParams(location.search).get('qa')==='1';
 if(qa){const box=document.querySelector('#qa-tools');box.hidden=false;box.innerHTML='<button id="cold-start-trial" class="ghost-button buttonish">Cold Start Trial</button><a class="ghost-button" href="knowledge.html">System Map</a>';document.querySelector('#cold-start-trial').addEventListener('click',coldStartTrial);}
 return {state,short,op};
}
function render(data){
 currentData=data;const m=data.metrics||{}; const ui=configureSurface(data);
 document.querySelector('#data-mode').textContent=data.data_mode||'CALIBRATED OPPORTUNITY INTELLIGENCE';
 const hm=data.hunt_metrics||{}, cs=data.cold_start||{};
 const cold=cs.active?`<span class="cold-start-flag">BLIND TRIAL · 0 CURATED SEEDS</span>`:'';
 const net=data.signal_network||{}, mem=data.opportunity_memory||{}, movementCount=(mem.new||0)+(mem.changed||0); const movement=mem.has_baseline&&movementCount>0?`<span class="memory-summary">${esc(movementCount)} changed/new since last hunt</span>`:'';
 const huntState=Number(hm.sources||0)===0?'Hunt not run yet':`read ${esc(hm.live||0)}/${esc(hm.sources||0)} · ${esc(hm.candidates||0)} candidate${Number(hm.candidates||0)===1?'':'s'} · ${esc(hm.too_late||0)} too late`;
 const retained=Number(m.early||0),shown=Math.min(5,retained),storyLabel=`${shown} OPPORTUNITIES`;
 document.querySelector('#tom-status').innerHTML=`<strong>${esc(storyLabel)}</strong><span>•</span><b>${esc(m.move_early||0)} MOVE EARLY</b><span>•</span><b>${esc(m.investigate_now||0)} INVESTIGATE NOW</b>${movement}<span>•</span><em>Updated from ${esc(ui.state)} public records</em>${cold}`;
 const early=(data.early_signals||[]).slice(0,5);document.querySelector('#early-grid').innerHTML=early.length?early.map(emergingRow).join(''):`<p class="empty-state">No emerging ${esc(ui.state)} signals retained.</p>`;
 const published=(data.opportunities||[]).slice(0,3);document.querySelector('#published-list').innerHTML=published.length?published.map(publishedRow).join(''):'<p class="empty-state">Refresh procurement to populate the secondary watch lane.</p>';
 const sm=data.source_metrics||{};document.querySelector('#source-foot').textContent=(sm.total||0)?`${sm.live||0}/${sm.total||0} procurement adapters live • emerging signals remain separately evidence-backed`:'Verified emerging-signal set • refresh procurement when wanted';
}
function loadData(){return fetch(`data.json?t=${Date.now()}`,{cache:'no-store'}).then(r=>r.json()).then(render);}
function sourceStatusHTML(){const hunt=currentData?.hunt_status||[],proc=currentData?.source_status||[],net=currentData?.signal_network||{},di=currentData?.document_intelligence||{},state=currentData?.product_profile?.jurisdiction?.name||'Illinois';let out='';if(net.source_count){out+=`<section class="network-summary"><b>${esc(state.toUpperCase())} SIGNAL NETWORK</b><strong>${esc(net.source_count)} source wells → ${esc(di.documents_examined||0)} documents examined → ${esc(di.documents_retained||0)} retained</strong><small>Landing pages are doorways. Only read, relevant records can strengthen a story.</small></section>`;}if(hunt.length){out+='<h3 class="source-section-title">Source wells · Public-record hunter</h3>'+hunt.map(s=>{const y=s.document_yield||{},sl=s.source_learning||{};const active=(currentData?.early_signals||[]).find(o=>String(o.buyer||'').trim()===String(s.name||'').trim()&&o.id!==s.record_id);const reconcile=s.post_reconstruction==='HYPOTHESIS FAILED'&&active?`<p class="source-reconcile"><b>SEPARATE ACTIVE STORY:</b> This source hypothesis failed, but ${esc(active.title)} remains on the board from a different evidence chain. The failed source does not support that active story.</p>`:'';return `<section class="source-health-row"><div><strong>${esc(s.name)}</strong><small>${esc((s.source_family||'').replaceAll('_',' '))}${s.source_family?' · ':''}${esc(s.url||'')}</small>${sl.document_budget?`<small class="learning-line">READ DEPTH ${esc(sl.document_budget)} · ${esc(sl.reason||'BASELINE')}</small>`:''}</div><span class="health-state ${esc(s.state)}">${esc(s.post_reconstruction||s.decision||s.state.replace('_',' '))}</span><p>${esc(s.message||'')}</p>${reconcile}<div class="yield-line"><b>${esc(y.yield_class||'INSUFFICIENT HISTORY')} YIELD</b><span>${esc(y.documents_examined||0)} examined · ${esc(y.html_read||0)} read · ${esc(y.documents_retained||0)} retained${y.pdf_links_unread?` · ${esc(y.pdf_links_unread)} PDF links unread`:''}</span></div>${s.post_reconstruction==='HYPOTHESIS FAILED'&&s.record_id?`<a class="rejection-link" href="detail.html?id=${encodeURIComponent(s.record_id)}">VIEW REJECTION RECEIPT →</a>`:''}</section>`}).join('');}if(proc.length){out+='<h3 class="source-section-title">Published procurement adapters</h3>'+proc.map(s=>`<section class="source-health-row"><div><strong>${esc(s.name)}</strong><small>${esc(s.url||'')}</small></div><span class="health-state ${esc(s.state)}">${esc(s.state.replace('_',' '))}</span><p>${esc(s.message||'')}</p></section>`).join('');}return out||`<p>No hunt yet. Click <b>Hunt ${esc(state)}</b>.</p>`;}
function openSources(){const m=document.querySelector('#source-modal');document.querySelector('#source-modal-body').innerHTML=sourceStatusHTML();m.classList.add('open');m.setAttribute('aria-hidden','false');}
function closeSources(){const m=document.querySelector('#source-modal');m.classList.remove('open');m.setAttribute('aria-hidden','true');}
document.querySelector('#source-health').addEventListener('click',openSources);document.addEventListener('click',e=>{if(e.target.matches('[data-close-source]')||e.target.id==='source-modal')closeSources();});
async function huntIllinois(){const btn=document.querySelector('#hunt-illinois'),strip=document.querySelector('#refresh-strip'),state=currentData?.product_profile?.jurisdiction?.name||'Illinois';btn.disabled=true;btn.textContent='Hunting…';document.querySelector('#hunt-progress-title').textContent=`Hunting ${state} → reading documents → testing stories`;document.querySelector('#hunt-progress-copy').textContent='Source wells are only doorways. PSI is reading the records underneath them before anything reaches the board.';strip.hidden=false;startHuntProgress();try{const r=await fetch(`/api/hunt?t=${Date.now()}`,{cache:'no-store'});if(!r.ok)throw new Error(`Hunt failed (${r.status})`);render(await r.json());btn.textContent='Step 1 complete';setTimeout(()=>btn.innerHTML='<span>1</span> Hunt early opportunities',1800);}catch(err){btn.textContent='Hunt failed';setTimeout(()=>btn.innerHTML='<span>1</span> Hunt early opportunities',2200);console.error(err);}finally{stopHuntProgress();btn.disabled=false;setTimeout(()=>{strip.hidden=true;},250);}}

async function coldStartTrial(){
 const btn=document.querySelector('#cold-start-trial'),strip=document.querySelector('#refresh-strip');
 if(!btn)return; btn.disabled=true;btn.textContent='Running blind trial…';
 document.querySelector('#hunt-progress-title').textContent='Cold-start trial: curated opportunities excluded';
 document.querySelector('#hunt-progress-copy').textContent='Reading live Illinois public records and retaining only stories created by the hunter.';strip.hidden=false;
 try{const r=await fetch(`/api/cold-start?t=${Date.now()}`,{cache:'no-store'});if(!r.ok)throw new Error(`Cold start failed (${r.status})`);render(await r.json());btn.textContent='Blind trial complete';setTimeout(()=>btn.textContent='Cold Start Trial',2200);openSources();}
 catch(err){btn.textContent='Cold start failed';setTimeout(()=>btn.textContent='Cold Start Trial',2200);console.error(err);}
 finally{btn.disabled=false;strip.hidden=true;}
}

async function refreshLive(){const btn=document.querySelector('#refresh-live'),strip=document.querySelector('#refresh-strip');btn.disabled=true;btn.textContent='Refreshing…';strip.hidden=false;try{const r=await fetch(`/api/refresh?t=${Date.now()}`,{cache:'no-store'});if(!r.ok)throw new Error(`Refresh failed (${r.status})`);render(await r.json());btn.textContent='Step 2 complete';setTimeout(()=>btn.innerHTML='<span>2</span> Update published bids',1800);}catch(err){btn.textContent='Refresh failed';setTimeout(()=>btn.innerHTML='<span>2</span> Update published bids',2200);console.error(err);}finally{btn.disabled=false;strip.hidden=true;}}
document.querySelector('#early-grid').addEventListener('click',e=>{const b=e.target.closest('.row-brief-btn');if(!b)return;const panel=document.getElementById(b.dataset.brief);const opening=panel.hidden;panel.hidden=!opening;b.setAttribute('aria-expanded',String(opening));b.textContent=opening?'CLOSE BRIEF ↑':'OPEN BRIEF ↓';});
document.querySelector('#hunt-illinois').addEventListener('click',huntIllinois);document.querySelector('#refresh-live').addEventListener('click',refreshLive);loadData().catch(()=>document.querySelector('#early-grid').innerHTML='<p>Runtime data could not be loaded. Restart the current Pursuit Intelligence launcher.</p>');
document.querySelector('#build-brief').addEventListener('click',openDailyBrief);document.addEventListener('click',e=>{if(e.target.matches('[data-close-brief]')||e.target.id==='daily-brief-modal')closeDailyBrief();});
document.querySelector('#bill-growth-map').addEventListener('click',openGrowthMap);document.addEventListener('click',e=>{if(e.target.matches('[data-close-growth]')||e.target.id==='growth-map-modal')closeGrowthMap();});
