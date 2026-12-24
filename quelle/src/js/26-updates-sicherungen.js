/* ---------- Updates und automatische Sicherungen ---------- */
/* Neu in dieser Version, neueste zuerst: Datum der Fassung und Stichpunkte */
const NEWS=/*NEWS*/[];
const UPD={w:false,t0:Date.now(),hid:0,used:false,go:false,ask:false};
addEventListener('pointerdown',()=>{UPD.used=true},{capture:true,passive:true});
const idle=()=>$('sheet').hidden&&$('ob').hidden&&!L.sess&&!R&&!LS.get('pc.gym')&&!L.meas&&!L.br&&!L.ctl&&!L.ai&&!L.plan&&!L.sy.busy&&!document.documentElement.classList.contains('kb');
/* wartet, bis wirklich alles im großen Speicher steht */
async function flushAll(ms=15000){const t=Date.now();while((SY.dirty.size||SY.busy)&&SY.ready&&Date.now()-t<ms){if(!SY.busy)try{await flush()}catch{}await new Promise(r=>setTimeout(r,40))}}
/* Alles sichern, neue Fassung einschalten, neu laden */
async function applyUpdate(){if(UPD.go||!window.__NEWSW__)return;UPD.go=true;LS.set('pc.ut',String(Date.now()));toast('Update wird geladen …','',null,15000);saveLocal();await flushAll(4000);if(R)await pstFlush();window.__RELOAD__=1;window.__NEWSW__.postMessage('skip');setTimeout(()=>location.reload(),6000)}
/* beim Öffnen sofort, nach einer Pause beim Zurückkommen, sonst per Tipp. Klappt es nicht, wird nicht in Schleife neu geladen */
const updAuto=fresh=>{if(UPD.w&&!UPD.go&&(fresh||idle())&&Date.now()-(+LS.get('pc.ut')||0)>6e5){applyUpdate();return true}return false};
addEventListener('pc-update',()=>{UPD.w=true;if(UPD.ask){applyUpdate();return}if(Date.now()-UPD.t0<9000&&!UPD.used&&updAuto(true))return;if(L.scr==='heute')drawHints();toast('Neue Version ist da.','Laden',applyUpdate,12000)});
async function updCheck(){if(UPD.w){applyUpdate();return}const r=window.__REG__;if(!r){toast('Updates kommen, sobald die App über ihre Internet-Adresse läuft.');return}toast('Suche nach Updates …','',null,10000);UPD.ask=true;try{await r.update();await new Promise(q=>setTimeout(q,900));if(UPD.go)return;if(r.installing||r.waiting)toast('Neue Version gefunden, sie wird geladen …','',null,20000);else{UPD.ask=false;toast('Du hast die neueste Version.')}}catch{UPD.ask=false;toast(navigator.onLine===false?'Dafür brauchst du Internet.':'Gerade nicht erreichbar. Bitte später nochmal.')}}
/* Sicherungen liegen gepackt im großen Speicher: vor jedem Update, einmal pro Woche und vor jedem Zurückholen, je Art die zwei neuesten */
const pack=async s=>{const b=new Blob([s]);if(typeof CompressionStream==='undefined')return{z:0,b:await b.arrayBuffer()};return{z:1,b:await new Response(b.stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()}};
const unpack=async o=>o.z?new Response(new Blob([o.b]).stream().pipeThrough(new DecompressionStream('gzip'))).text():new Blob([o.b]).text();
const SNT={update:'vor dem Update',auto:'wöchentlich',vor:'vor dem Zurückholen',del:'vor dem Löschen'};
const SNAP={
 async list(){return(await PCDB.range('kv','snap-').catch(()=>[])).map(([id,x])=>({id,...x})).sort((a,b)=>b.t-a.t)},
 async make(why,v=''){const docs=await PCDB.all('docs').catch(()=>[]),ls=LS.get(KEY);let n=docs.filter(d=>/^d-/.test(d[0])).length;try{n=Math.max(n,Object.values(JSON.parse(ls||'{}').days||{}).filter(d=>d?.u).length)}catch{}if(!docs.length&&!ls)return null;
  const t=Date.now(),x={t,why,v,n,...await pack(JSON.stringify({docs,ls}))};await PCDB.set('kv','snap-'+t,x);const c={};for(const s of await SNAP.list()){c[s.why]=(c[s.why]||0)+1;if(c[s.why]>2)await PCDB.del('kv',s.id).catch(()=>{})}return x},
 /* einen früheren Stand genau so wiederherstellen, der jetzige wird vorher gesichert */
 async restore(id){const x=await PCDB.get('kv',id);if(!x)throw new Error('fehlt');const o=JSON.parse(await unpack(x));let m={};try{m=JSON.parse(o.ls||'{}')||{}}catch{}m={prof:m.prof,days:m.days||{},recent:m.recent,favs:m.favs,ages:m.ages||{},pu:+m.pu||0,body:m.body,care:m.care};
  for(const[k,d]of o.docs||[]){if(!d)continue;if(k==='profile'){if((+d.u||0)>=m.pu)Object.assign(m,{prof:d.prof,recent:d.recent,favs:d.favs,ages:{...m.ages,...d.ages},pu:+d.u||0})}else if(k==='body'||k==='care'){if((+d.u||0)>=(+m[k]?.u||0))m[k]=d}else if(/^d-/.test(k)){const q=k.slice(2);if((+d.u||0)>=(+m.days[q]?.u||0))m.days[q]=d}}
  saveLocal();await flushAll();await SNAP.make('vor');S.prof=PROF0();S=clean(m);SY.dirty.clear();await PCDB.clear('docs');for(const k in S.days)if(S.days[k].u)SY.dirty.add('d-'+k);for(const k of['profile','body','care'])SY.dirty.add(k);BC=null;TDc=null;WTc=null;saveLocal();await flushAll();fillForms();render();return Object.keys(S.days).length}};
/* erste Ausführung einer neuen Fassung: Rohdaten sichern, bevor irgendetwas sie anfasst */
async function verCheck(){const v=window.__V__||'',old=LS.get('pc.v');if(!v||old===v)return;const had=!!LS.get(KEY);try{await Promise.race([SNAP.make('update',old),new Promise(r=>setTimeout(r,6000))])}catch(e){console.warn('Sicherung',e)}LS.set('pc.v',v);
 /* pc.nk: neuester schon gezeigter Eintrag. So klappen auch mehrere Fassungen am selben Tag (Einträge 2026.12.24, 2026.12.24b …), und Ungelesenes bleibt stehen */
 if((had||old)&&!LS.get('pc.new'))LS.set('pc.new',LS.get('pc.nk')||old.slice(0,10)||'0');LS.set('pc.nk',NEWS[0]?.[0]||'')}
const newsOf=()=>{const o=LS.get('pc.new');if(!o)return null;return NEWS.filter(([d],i)=>o==='0'?i===0:d>o).flatMap(x=>x[1]).slice(0,8)};
function snapWeekly(){setTimeout(()=>trkTidy().catch(()=>{}),20000);setTimeout(async()=>{try{if(!Object.values(S.days).some(d=>d.u))return;const l=await SNAP.list();if(!l.length||Date.now()-l[0].t>7*864e5)await SNAP.make('auto',window.__V__)}catch{}},9000)}
async function drawSnaps(){const e=$('snL');if(!e)return;const l=await SNAP.list();e.innerHTML=l.length?`<ul class="kv">${l.map(x=>`<li><span>${new Date(x.t).toLocaleString('de-DE',{weekday:'short',day:'numeric',month:'short',hour:'2-digit',minute:'2-digit'})}<small>${SNT[x.why]||''}, ${x.n} ${x.n===1?'Tag':'Tage'}</small></span><button type="button" class="tiny" data-sn="${esc(x.id)}">Zurückholen</button></li>`).join('')}</ul>`:'<p class="sm mut" style="margin:0">Noch keine. Die erste kommt vor dem nächsten Update.</p>'}
if(APP){$('snL').onclick=async e=>{const b=e.target.closest('[data-sn]');if(!b||b.disabled)return;if(!b.dataset.ok){b.dataset.ok='1';b.textContent='Wirklich?';setTimeout(()=>{if(b.isConnected){delete b.dataset.ok;b.textContent='Zurückholen'}},4000);return}for(const x of $('snL').querySelectorAll('button'))x.disabled=true;toast('Stelle den Stand wieder her …','',null,30000);try{const n=await SNAP.restore(b.dataset.sn);toast(`Wiederhergestellt: ${n} ${n===1?'Tag':'Tage'}. Der Stand von eben ist auch gesichert.`,'',null,7000)}catch{toast('Das hat nicht geklappt. Deine jetzigen Daten sind unverändert.')}drawSnaps()};
 $('mUpd').onclick=updCheck;$('mVer').textContent='Version '+(window.__V__||'').replace('-',' · ')}
