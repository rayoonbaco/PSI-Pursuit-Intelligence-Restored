const esc=s=>String(s??'').replace(/[&<>'"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[c]));
fetch('data.json').then(r=>r.json()).then(data=>{document.querySelector('#question-grid').innerHTML=data.questions.map(q=>`<article><span>${String(q.number).padStart(2,'0')}</span><div><strong>${esc(q.question)}</strong><p>${esc(q.placeholder)}</p></div></article>`).join('');});
