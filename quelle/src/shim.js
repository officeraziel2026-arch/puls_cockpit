window.__APP__=true;window.__V__='/*VERSION*/';
/* Cloudflare und Netlify geben jedem Hochladen eine eigene Adresse. Die feste Adresse nehmen, sonst lägen die Daten nach jedem Update woanders. */
{const h=/^(?:[0-9a-f]{8}\.|[0-9a-f]{24}--)([\w-]+\.(?:pages\.dev|netlify\.app))$/.exec(location.hostname);if(h)location.replace('https://'+h[1]+location.pathname+location.search+location.hash)}
(()=>{
/* ===== kostenlose KI: Google Gemini mit eigenem Schlüssel ===== */
const ls=k=>{try{return localStorage.getItem(k)||''}catch{return''}},lset=(k,v)=>{try{v===''?localStorage.removeItem(k):localStorage.setItem(k,v)}catch{}};
const lj=(k,d)=>{try{return JSON.parse(ls(k))||d}catch{return d}};
const err=(code,x)=>Object.assign(new Error(code),{code},x);
const b64=blob=>new Promise((res,rej)=>{const r=new FileReader();r.onload=()=>res(String(r.result).split(',')[1]);r.onerror=()=>rej(err('image_rejected'));r.readAsDataURL(blob)});
const wait=(ms,signal)=>new Promise((res,rej)=>{const t=setTimeout(res,ms);signal?.addEventListener('abort',()=>{clearTimeout(t);rej(err('cancelled'))},{once:true})});
const BASE='https://generativelanguage.googleapis.com/v1beta/',GM=['gemini-helium','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash','gemini-flash-latest','gemini-3.5-flash-lite','gemini-3.1-flash-lite','gemma-4-31b-it','gemma-4-26b-a4b-it'];
/* welche Modelle es gerade gibt, fragt die App selbst nach (einmal pro Woche): so läuft sie weiter, wenn Google alte abschaltet */
/* nur Reihen mit kostenlosem Kontingent. „Flash“ heißt seit Gemini 4 „Hydrogen“, der Nachfolger vom Dezember 2026 „Helium“. „latest“ zeigt immer auf das neueste und hält die App am Laufen, falls Google einmal alle bekannten Namen ersetzt */
const RK={'gemini-helium':450,'gemini-4-hydrogen':400,'gemini-flash-latest':1,'gemini-flash-lite-latest':-1e4};
function rank(names){const a=names.map(n=>{const m=/^gemini-(\d+(?:\.\d+)?)-flash(-lite)?(-preview)?$/.exec(n);return RK[n]?{n,s:RK[n]}:m&&+m[1]>=3&&{n,s:(+m[1])*100-(m[2]?1e4:0)-(m[3]?50:0)}}).filter(Boolean).sort((x,y)=>y.s-x.s).map(x=>x.n);
 /* Reserve mit demselben Schlüssel: Googles offene Gemma-Modelle, ab Version 4 verstehen sie auch Bilder */
 const g=names.map(n=>{const m=/^gemma-(\d+(?:\.\d+)?)-(\d+)b(?:-a\d+b)?-it$/.exec(n);return m&&+m[1]>=4&&+m[2]>=12&&{n,s:m[1]*1e3+ +m[2]}}).filter(Boolean).sort((x,y)=>y.s-x.s).map(x=>x.n).slice(0,2);return[...a,...g]}
/* offene Reserve und kleine Modelle: schätzen Mengen auf Fotos deutlich schlechter */
const isOpen=n=>/^gemma-/.test(n),weak=n=>isOpen(n)||/-lite/.test(n);
async function models(key,force,strict){const c=lj('pc.models',null);if(!force&&c?.l?.length&&c.v===4&&Date.now()-c.t<7*864e5)return c.l;
 try{let r;try{r=await fetch(BASE+'models?pageSize=200',{headers:{'x-goog-api-key':key}})}catch{if(strict)throw err('offline')}
  /* beim Prüfen eines Schlüssels: Schon diese Liste gibt es nur mit einem gültigen */
  if(strict&&!r.ok){const x=classify(r.status,await r.text().catch(()=>''));if(x.code!=='server')throw err(x.code)}
  if(r?.ok){const j=await r.json(),l=rank((j.models||[]).filter(m=>(m.supportedGenerationMethods||['generateContent']).includes('generateContent')).map(m=>String(m.name).replace('models/','')));if(l.length){const o={};for(const m of j.models)if(+m.outputTokenLimit>0)o[String(m.name).replace('models/','')]=+m.outputTokenLimit;lset('pc.models',JSON.stringify({v:4,t:Date.now(),l,o:Object.fromEntries(l.filter(n=>o[n]).map(n=>[n,o[n]]))}));return l}}}catch(e){if(strict&&e?.code)throw e}
 return c?.l?.length?c.l:GM}
const nextDay=()=>{const d=new Date();const p=new Date(d.toLocaleString('en-US',{timeZone:'America/Los_Angeles'}));const s=86400-(p.getHours()*3600+p.getMinutes()*60+p.getSeconds());return Date.now()+s*1000};
function classify(st,t){let j={};try{j=JSON.parse(t).error||{}}catch{}const msg=String(j.message||t),det=j.details||[],reason=det.map(d=>d.reason).filter(Boolean).join(' ');
 if(st===401||/API_KEY_INVALID|API_KEY_EXPIRED/.test(reason)||/API key (not valid|expired|not found)|reported as leaked/i.test(msg))return{code:'bad_key'};
 /* 403 heißt nicht „falscher Schlüssel“: Google sperrt einzelne Modelle oder ganze kostenlose Projekte */
 if(st===403)return{code:/SERVICE_DISABLED|has not been used|disabled/i.test(reason+' '+msg)?'api_off':'denied'};
 if(st===429){const day=/PerDay/i.test(t),rd=/"retryDelay"\s*:\s*"(\d+)/.exec(t);return{code:'quota',until:day?nextDay():Date.now()+Math.max(5,+(rd?.[1]||30))*1000,day}}
 if(/location is not supported/i.test(msg))return{code:'region'};
 if(st===404)return{code:'gone'};if(st===413||st===400)return{code:'bad_request'};return{code:'server'}}
async function post(key,model,body,signal,stream){const c=new AbortController(),to=setTimeout(()=>c.abort('timeout'),stream?120000:90000),ab=()=>c.abort('user');signal?.addEventListener('abort',ab,{once:true});if(signal?.aborted)throw err('cancelled');
 try{return await fetch(`${BASE}models/${model}:${stream?'streamGenerateContent?alt=sse':'generateContent'}`,{method:'POST',signal:c.signal,headers:{'content-type':'application/json','x-goog-api-key':key},body:JSON.stringify(body)})}
 catch(e){throw err(signal?.aborted?'cancelled':c.signal.aborted?'server':'offline')}finally{clearTimeout(to);if(!stream)signal?.removeEventListener('abort',ab)}}
const SAFE=/SAFETY|PROHIBITED|BLOCKLIST|SPII/;
const textOf=c=>(c?.content?.parts||[]).filter(p=>p.text&&!p.thought).map(p=>p.text).join('');
/* Eine Frage an die KI. Reihenfolge: bestes Modell zuerst. Antwortet es nicht bald, wird zusätzlich das nächste gefragt, die erste brauchbare Antwort gewinnt.
   Bei Fotos bekommen die guten Modelle einen zweiten Anlauf, bevor ein kleines einspringt */
const HEDGE=[18000,11000],GEDULD=95000;
async function gem(messages,{system,json,signal,onText,max=16384,kurz=!!onText}={}){const key=ls('pc.key');if(!key)throw err('no_key');if(navigator.onLine===false)throw err('offline');if(signal?.aborted)throw err('cancelled');
 const parts=c=>typeof c==='string'?[{text:c}]:c,contents=[];for(const m of messages){const role=m.role==='assistant'?'model':'user',ps=parts(m.content),last=contents[contents.length-1];if(last&&last.role===role)last.parts.push(...ps);else contents.push({role,parts:[...ps]})}
 const stream=!!onText,vis=contents.some(c=>c.parts.some(p=>p.inline_data));
 /* Gemma: JSON-Modus ist dort nicht zugesichert, dafür gründlich nachdenken; im Gespräch genügt kurzes Nachdenken, dann kommt die Antwort in 2 bis 3 Sekunden; lean = nur das Nötigste, falls ein Feld abgelehnt wird */
 const make=(model,lean)=>{const g=isOpen(model),mt=Math.min(max,lj('pc.models',{}).o?.[model]||(g?8192:max)),th=g?json&&'high':kurz&&'low';if(lean)return{contents:system?[{...contents[0],parts:[{text:system},...contents[0].parts]},...contents.slice(1)]:contents,generationConfig:{maxOutputTokens:Math.min(mt,8192)}};
  return{contents,generationConfig:{maxOutputTokens:mt,...(json&&!g?{responseMimeType:'application/json'}:{}),...(th?{thinkingConfig:{thinkingLevel:th}}:{})},...(system?{systemInstruction:{parts:[{text:system}]}}:{})}};
 /* ein Modell fragen; say meldet Text, sobald er kommt */
 const ask=async(model,sig,say)=>{let r=await post(key,model,make(model),sig,stream);if(r.status===400&&(isOpen(model)||kurz)){const t=await r.text().catch(()=>'');if(classify(400,t).code!=='bad_request')throw err(classify(400,t).code);r=await post(key,model,make(model,true),sig,stream)}
  if(!r.ok){const c=classify(r.status,await r.text().catch(()=>''));throw err(c.code,{until:c.until})}
  if(!stream){const j=await r.json().catch(()=>{throw err(sig.aborted?'cancelled':'offline')}),c=j.candidates?.[0];if(j.promptFeedback?.blockReason||SAFE.test(c?.finishReason||''))throw err('blocked');const t=textOf(c);if(!t)throw err(c?.finishReason==='MAX_TOKENS'?'invalid_json':'empty');return t}
  const rd=r.body.getReader(),td=new TextDecoder();let buf='',full='';
  try{for(;;){const{done,value}=await rd.read();if(done)break;buf+=td.decode(value,{stream:true});let i;while((i=buf.search(/\r?\n/))>=0){const ln=buf.slice(0,i);buf=buf.slice(i+(buf[i]==='\r'?2:1));if(!ln.startsWith('data:'))continue;let j;try{j=JSON.parse(ln.slice(5))}catch{continue}
     const c=j.candidates?.[0];if(j.promptFeedback?.blockReason||SAFE.test(c?.finishReason||''))throw err('blocked',{text:full});const d=textOf(c);if(d){full+=d;say(full,d)}}}}
  catch(e){if(e?.code)throw e;throw err(sig.aborted?'cancelled':'offline',{text:full})}
  if(!full)throw err('empty');return full};
 const list=await models(key),pref=ls('pc.model'),order=[...new Set([...(list.includes(pref)?[pref]:[]),...list])],F={},md=lj('pc.md',{}),skip=new Set(order.filter(m=>md[m]>Date.now()));if(skip.size===order.length)skip.clear();
 const lock=m=>(lj('pc.mx',{})[m]||0)-Date.now(),T0=Date.now(),left=()=>T0+GEDULD-Date.now();
 /* was eben überlastet war oder trödelte, kommt acht Minuten lang erst nach den anderen dran */
 const mb=lj('pc.mb',{}),bz=m=>+(mb[m]>Date.now()),slow=m=>{mb[m]=Date.now()+48e4;lset('pc.mb',JSON.stringify(mb))};
 /* gilt für die ganze Anfrage, ein anderes Modell hilft nicht */
 const zwei=c=>Object.keys(F).filter(x=>F[x]===c&&!isOpen(x)).length>=2,fatal=(m,c)=>['bad_key','api_off','region','blocked','cancelled'].includes(c)||c==='offline'&&(navigator.onLine===false||zwei(c))||c==='bad_request'&&!isOpen(m)&&zwei(c);
 const note=(m,e)=>{const c=e.code;F[m]=c==='empty'?'server':c;if(c==='quota'){const mx=lj('pc.mx',{});mx[m]=e.until;lset('pc.mx',JSON.stringify(mx))}else if(F[m]==='server')slow(m);else skip.add(m)};
 const good=m=>{lset('pc.used',m);lset('pc.kx','');lset('pc.klost','');/* ein anderes Modell geht: gesperrte einen Tag lang gar nicht erst fragen */const d=Object.keys(F).filter(x=>F[x]==='denied');if(d.length){for(const x of d)md[x]=Date.now()+864e5;lset('pc.md',JSON.stringify(md))}};
 /* eine Runde: liefert den Text oder null, wenn kein Modell geantwortet hat */
 const round=ms=>left()<6000?Promise.resolve(null):new Promise((res,rej)=>{const q=ms.filter(m=>{if(skip.has(m))return false;if(lock(m)>0){F[m]??='quota';return false}return true}),live=new Map();let end=false,win='',tm=0;
  const dl=setTimeout(()=>{if(win)return;for(const m of live.keys()){F[m]='server';slow(m)}fin(res,null)},left());
  const fin=(f,x)=>{if(end)return;end=true;clearTimeout(tm);clearTimeout(dl);signal?.removeEventListener('abort',stop);for(const c of live.values())c.abort();f(x)},stop=()=>fin(rej,err('cancelled'));
  const next=()=>{clearTimeout(tm);if(end||win)return;const m=live.size<3&&q.shift();if(!m){if(!live.size)fin(res,null);return}
   const c=new AbortController();live.set(m,c);
   ask(m,c.signal,(t,d)=>{if(end||win&&win!==m)return;if(!win){win=m;clearTimeout(tm);good(m);for(const[k,x]of live)if(k!==m){slow(k);x.abort()}}onText({text:t,delta:d})}).then(t=>{live.delete(m);if(end||win&&win!==m)return;if(!win){good(m);for(const k of live.keys())slow(k)}fin(res,t)},e=>{live.delete(m);if(end||win&&win!==m)return;if(win===m)return fin(rej,e);note(m,e);if(fatal(m,F[m]))return fin(rej,e);next()});
   if(q.length)tm=setTimeout(next,HEDGE[+stream])};
  signal?.addEventListener('abort',stop,{once:true});next()});
 const again=()=>order.filter(m=>F[m]==='server'&&!skip.has(m)),S=order.filter(m=>!weak(m)||m===pref).sort((a,b)=>bz(a)-bz(b)),W=order.filter(m=>!S.includes(m)).sort((a,b)=>bz(a)-bz(b));let t=null;
 try{
  t=await round(vis?S:[...S,...W]);
  if(t==null&&vis){if(again().length){await wait(2500,signal);t=await round(again())}t??=await round(W)}
  /* überlastet oder nur das Minutenlimit: kurz warten und einmal nachfassen */
  if(t==null){const soon=Math.min(...order.filter(m=>!skip.has(m)&&lock(m)>0).map(lock)),r=again().filter(m=>!vis||W.includes(m)),w=Math.max(soon<25000?soon+500:0,r.length?2500:0);if(w>0){await wait(w,signal);t=await round(order.filter(m=>r.includes(m)||F[m]==='quota'))}}
 }catch(e){if(e.code==='bad_key')lset('pc.kx','1');throw e}
 if(t!=null)return t;
 /* Was melden? Es zählen die Gemini-Modelle, die Reserve nur, wenn es sonst nichts gibt */
 const G=order.filter(m=>F[m]&&!isOpen(m)),P=(G.length?G:order).map(m=>F[m]);for(const c of['server','quota','invalid_json','bad_request','offline','denied'])if(P.includes(c))throw err(c);throw err('server')}
/* das JSON-Objekt aus der Antwort holen, auch wenn davor noch Gedanken oder ein Codeblock stehen; abgeschnittene Antworten gelten nicht */
const pick=t=>{const b=t.lastIndexOf('}');for(let i=0,d=0,n=0;i<b&&n<60;i++){if(t[i]==='{'){if(!d){n++;try{const o=JSON.parse(t.slice(i,b+1));if(o&&typeof o==='object')return o}catch{}}d++}else if(t[i]==='}')d=Math.max(0,d-1)}return null};
async function msgs(input,images){const m=typeof input==='string'?[{role:'user',content:input}]:input.map(x=>({role:x.role,content:x.content}));
 if(images?.length){const l=m[m.length-1],p=[];for(const im of images)p.push({inline_data:{mime_type:/png|webp|heic|heif/.test(im.type)?im.type:'image/jpeg',data:await b64(im)}});p.push({text:String(l.content)});l.content=p}return m}
const smp=async(input,o={})=>({text:await gem(await msgs(input,o.images),{signal:o.signal,onText:o.onText,system:o.system}),truncated:false});
smp.json=async(input,o={})=>{const m=await msgs(input,o.images);for(let i=0;;i++){const t=await gem(m,{signal:o.signal,json:true,system:'Antworte ausschließlich mit einem gültigen JSON-Objekt, ohne Text davor oder danach und ohne Codeblock.'});const res=pick(t);if(res)return res;if(i)throw err('invalid_json')}};
smp.limits=async()=>({images:{maxCount:5}});
/* gibt das benutzte Modell zurück; leer heißt: Schlüssel stimmt, aber gerade ist alles überlastet */
smp.test=async()=>{const k=ls('pc.key');if(!k)throw err('no_key');lset('pc.mx','');lset('pc.md','');lset('pc.mb','');lset('pc.models','');try{await models(k,true,true)}catch(e){if(e.code==='bad_key')lset('pc.kx','1');throw e}lset('pc.kx','');try{await gem([{role:'user',content:'Antworte nur mit dem Wort OK.'}],{max:2048,kurz:true})}catch(e){if(e.code==='server'||e.code==='quota')return'';throw e}return ls('pc.used')};

/* ===== Speicher auf dem Gerät: IndexedDB, praktisch ohne Größengrenze ===== */
/* Safari lässt die Datenbank beim Start in seltenen Fällen hängen: anstupsen, nach 4 Sekunden aufgeben, der nächste Zugriff versucht es neu */
let DBP=null;const open=()=>DBP??=new Promise((res0,rej0)=>{let zu=false;const iv=setInterval(()=>{try{indexedDB.databases?.().catch(()=>{})}catch{}},300),ende=f=>x=>{if(zu)return;zu=true;clearInterval(iv);clearTimeout(to);f(x)},res=ende(res0),rej=ende(x=>{DBP=null;rej0(x)}),to=setTimeout(()=>rej(new Error('timeout')),4000);let r;try{r=indexedDB.open('pulscockpit',1)}catch(e){rej(e);return}r.onupgradeneeded=()=>{for(const s of['docs','kv','photos','prods'])if(!r.result.objectStoreNames.contains(s))r.result.createObjectStore(s)};r.onsuccess=()=>{const d=r.result;if(zu){d.close();return}d.onclose=()=>{DBP=null};d.onversionchange=()=>{d.close();DBP=null};res(d)};r.onerror=()=>{DBP=null;rej(r.error)};r.onblocked=()=>{DBP=null;rej(new Error('blocked'))}});
const tx=async(s,mode,fn,again=true)=>{try{const d=await open();return await new Promise((res,rej)=>{const t=d.transaction(s,mode),q=fn(t.objectStore(s));t.oncomplete=()=>res(q?.result);t.onerror=t.onabort=()=>rej(t.error||new Error('abort'))})}catch(e){DBP=null;if(again&&e?.message!=='timeout')return tx(s,mode,fn,false);throw e}};
window.PCDB={get:(s,k)=>tx(s,'readonly',o=>o.get(k)),set:(s,k,v)=>tx(s,'readwrite',o=>o.put(v,k)),del:(s,k)=>tx(s,'readwrite',o=>o.delete(k)),clear:s=>tx(s,'readwrite',o=>o.clear()),keys:s=>tx(s,'readonly',o=>o.getAllKeys()),
 range:async(s,p)=>{const r=IDBKeyRange.bound(p,p+'\uffff'),k=await tx(s,'readonly',o=>o.getAllKeys(r)),v=await tx(s,'readonly',o=>o.getAll(r));return k.map((x,i)=>[x,v[i]])},
 all:async s=>{const k=await tx(s,'readonly',o=>o.getAllKeys()),v=await tx(s,'readonly',o=>o.getAll());return k.map((x,i)=>[x,v[i]])}};
const col={get:async()=>{const a=await PCDB.all('docs');return{empty:!a.length,metadata:{fromCache:false},docs:a.map(([id,v])=>({id,exists:true,data:()=>v}))}},doc:id=>({set:v=>PCDB.set('docs',id,v),delete:()=>PCDB.del('docs',id)})};
window.claude={use:async n=>n==='sample'?smp:n==='db'?{collection:()=>col}:n==='user'?{id:async()=>'me',isOwner:async()=>false}:null};

/* ===== Offline-Start und Updates ===== */
if('serviceWorker'in navigator&&(location.protocol==='https:'||location.hostname==='localhost'))addEventListener('load',async()=>{
 let re=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(window.__RELOAD__&&!re){re=true;location.reload()}});
 try{const reg=window.__REG__=await navigator.serviceWorker.register('sw.js'),/* das allererste Einrichten ist kein Update */first=reg.active?null:reg.installing||reg.waiting,tell=w=>{if(w===first||window.__NEWSW__===w)return;window.__NEWSW__=w;dispatchEvent(new Event('pc-update'))};
  const watch=w=>w?.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)tell(w)});
  if(reg.waiting&&navigator.serviceWorker.controller)tell(reg.waiting);watch(reg.installing);reg.addEventListener('updatefound',()=>watch(reg.installing));
  const look=()=>reg.update().catch(()=>{});document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible')look()});setInterval(look,6*36e5)}catch{}});
})();
