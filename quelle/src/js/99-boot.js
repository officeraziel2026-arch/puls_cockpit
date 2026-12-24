/* ---------- Start ---------- */
setInterval(()=>{if(L.meas||L.mode!=='off')sched()},1000);
/* neuer Tag oder Rückkehr in die App: Formulare leeren, neu zeichnen, abgleichen */
function newDay(){if(L.day===today())return false;L.day=today();L.fd='';L.recM=false;BC=null;TDc=null;if(!document.documentElement.classList.contains('kb')){fillForms();if($('sheet').hidden)render()}return true}
function resume(){if(!L.up)return;if(UPD.hid&&Date.now()-UPD.hid>6e4&&updAuto())return;if(!newDay()&&$('sheet').hidden&&!document.documentElement.classList.contains('kb')&&L.scr==='heute')drawHeute();GH.sync(false)}
setInterval(()=>{if(document.visibilityState!=='visible')return;if(!newDay()&&L.scr==='heute'&&L.mode==='off')drawRings()},60000);
addEventListener('online',()=>{GH.sync(false);aiAvail()});
/* Fehler nicht verschlucken: für die Fehlersuche merken */
addEventListener('error',e=>{L.lastErr=String(e.message||e.error)});addEventListener('unhandledrejection',e=>{L.lastErr=String(e.reason?.message||e.reason)});
window.claude?.hot?.snapshot?.(()=>({S}));
async function start(d){if(APP)await verCheck();S=loadLocal()||(d?.S?clean(d.S):S);L.up=1;/* Fassung in Claude: Daten von vor der Einrichtung gelten als eingerichtet. In der App zählt nur, was du selbst eingetragen hast, denn Werte vom Armband ersetzen kein Profil */
 if(!APP){if(Object.values(S.days).some(d=>d.u)||S.pu)P().set=P().set||1}
 else if(!LS.get('pc.sm')){/* einmalig: Bis 24.12.2026 galt das Profil schon mit den ersten Werten als ausgefüllt */LS.set('pc.sm','1');const p=P();if(p.set&&!p.name&&+p.age===30&&+p.cm===178&&!S.body.log.some(e=>e.src!=='google')){p.set=0;saveLocal()}}
 /* Bis 24.12.2026 konnte beim Übertragen das Client-Secret als KI-Schlüssel auf dem iPhone landen: entfernen und Bescheid sagen */
 if(APP){const k=LS.get('pc.key');if(k&&keyNot(k)){for(const x of['pc.key','pc.kx','pc.mx'])LS.set(x,'');LS.set('pc.klost','1')}}
 L.day=today();if(!LS.get('pc.t0'))LS.set('pc.t0',String(Date.now()));chatLoad();fillForms();const fromG=await GH.back();route();pill();if(APP)pstAuto();if(!APP)DLS().then(d=>{if(!d)$('bFile').hidden=true});
 await initSync();if(!P().set&&!S.pu&&!Object.values(S.days).some(d=>d.u)&&!fromG)openOb();SMP().then(()=>{if($('sheet').hidden&&!document.documentElement.classList.contains('kb'))render()});if(APP){snapWeekly();{const n=newsOf();if(n&&!n.length){LS.set('pc.new','');toast(`Aktualisiert auf Version ${(window.__V__||'').slice(0,10)}.`)}}try{if(P().set)navigator.storage?.persist?.()}catch{}setTimeout(()=>{if(!fromG)GH.sync(false)},300);setTimeout(()=>blsLoad().catch(()=>{}),2500)}}
window.claude?.hot?.ready?window.claude.hot.ready(start):start(window.claude?.hot?.data??{});
