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
const BASE='https://generativelanguage.googleapis.com/v1beta/',GM=['gemini-3.8-flash','gemini-3.6-flash','gemini-3.5-flash-lite','gemini-3-flash-preview','gemma-4-31b-it','gemma-4-26b-a4b-it'];
/* welche Modelle es gerade gibt, fragt die App selbst nach (einmal pro Woche): so läuft sie weiter, wenn Google alte abschaltet */
function rank(names){const a=names.map(n=>{const m=/^gemini-(\d+(?:\.\d+)?)-flash(-lite)?(-preview)?$/.exec(n);return m&&{n,s:(+m[1])*100-(m[2]?1e4:0)-(m[3]?50:0)}}).filter(Boolean).sort((x,y)=>y.s-x.s).map(x=>x.n).slice(0,8);
 /* Reserve mit demselben Schlüssel: Googles offene Gemma-Modelle, ab Version 4 verstehen sie auch Bilder */
 const g=names.map(n=>{const m=/^gemma-(\d+(?:\.\d+)?)-(\d+)b(?:-a\d+b)?-it$/.exec(n);return m&&+m[1]>=4&&+m[2]>=12&&{n,s:m[1]*1e3+ +m[2]}}).filter(Boolean).sort((x,y)=>y.s-x.s).map(x=>x.n).slice(0,2);return[...a,...g]}
const isOpen=n=>/^gemma-/.test(n);
async function models(key,force){const c=lj('pc.models',null);if(!force&&c?.l?.length&&c.v===2&&Date.now()-c.t<7*864e5)return c.l;
 try{const r=await fetch(BASE+'models?pageSize=200',{headers:{'x-goog-api-key':key}});if(r.ok){const j=await r.json(),l=rank((j.models||[]).filter(m=>(m.supportedGenerationMethods||['generateContent']).includes('generateContent')).map(m=>String(m.name).replace('models/','')));if(l.length){const o={};for(const m of j.models)if(+m.outputTokenLimit>0)o[String(m.name).replace('models/','')]=+m.outputTokenLimit;lset('pc.models',JSON.stringify({v:2,t:Date.now(),l,o:Object.fromEntries(l.filter(n=>o[n]).map(n=>[n,o[n]]))}));return l}}}catch{}
 return c?.l?.length?c.l:GM}
const nextDay=()=>{const d=new Date();const p=new Date(d.toLocaleString('en-US',{timeZone:'America/Los_Angeles'}));const s=86400-(p.getHours()*3600+p.getMinutes()*60+p.getSeconds());return Date.now()+s*1000};
function classify(st,t){let j={};try{j=JSON.parse(t).error||{}}catch{}const msg=String(j.message||t),det=j.details||[],reason=det.map(d=>d.reason).filter(Boolean).join(' ');
 if(st===401||/API_KEY_INVALID/.test(reason)||/API key not valid/i.test(msg))return{code:'bad_key'};
 if(st===403)return{code:/SERVICE_DISABLED|has not been used|disabled/i.test(reason+' '+msg)?'api_off':'bad_key'};
 if(st===429){const day=/PerDay/i.test(t),rd=/"retryDelay"\s*:\s*"(\d+)/.exec(t);return{code:'quota',until:day?nextDay():Date.now()+Math.max(5,+(rd?.[1]||30))*1000,day}}
 if(/location is not supported/i.test(msg))return{code:'region'};
 if(st===404)return{code:'gone'};if(st===413||st===400)return{code:'bad_request'};return{code:'server'}}
async function post(key,model,body,signal,stream){const c=new AbortController(),to=setTimeout(()=>c.abort('timeout'),stream?120000:90000),ab=()=>c.abort('user');signal?.addEventListener('abort',ab,{once:true});if(signal?.aborted)throw err('cancelled');
 try{return await fetch(`${BASE}models/${model}:${stream?'streamGenerateContent?alt=sse':'generateContent'}`,{method:'POST',signal:c.signal,headers:{'content-type':'application/json','x-goog-api-key':key},body:JSON.stringify(body)})}
 catch(e){throw err(signal?.aborted?'cancelled':c.signal.aborted?'server':'offline')}finally{clearTimeout(to);if(!stream)signal?.removeEventListener('abort',ab)}}
const SAFE=/SAFETY|PROHIBITED|BLOCKLIST|SPII/;
const textOf=c=>(c?.content?.parts||[]).filter(p=>p.text&&!p.thought).map(p=>p.text).join('');
async function gem(messages,{system,json,signal,onText,max=16384}={}){const key=ls('pc.key');if(!key)throw err('no_key');if(navigator.onLine===false)throw err('offline');
 const parts=c=>typeof c==='string'?[{text:c}]:c,contents=[];for(const m of messages){const role=m.role==='assistant'?'model':'user',ps=parts(m.content),last=contents[contents.length-1];if(last&&last.role===role)last.parts.push(...ps);else contents.push({role,parts:[...ps]})}
 /* Gemma: JSON-Modus ist dort nicht zugesichert, dafür gründlich nachdenken; lean = nur das Nötigste, falls ein Feld abgelehnt wird */
 const make=(model,lean)=>{const g=isOpen(model),mt=Math.min(max,lj('pc.models',{}).o?.[model]||(g?8192:max));if(lean)return{contents:system?[{...contents[0],parts:[{text:system},...contents[0].parts]},...contents.slice(1)]:contents,generationConfig:{maxOutputTokens:Math.min(mt,8192)}};
  return{contents,generationConfig:{maxOutputTokens:mt,...(json&&!g?{responseMimeType:'application/json'}:{}),...(json&&g?{thinkingConfig:{thinkingLevel:'high'}}:{})},...(system?{systemInstruction:{parts:[{text:system}]}}:{})}};
 const list=await models(key),pref=ls('pc.model'),order=[...new Set([...(list.includes(pref)?[pref]:[]),...list])];let last=null;
 for(let round=0;round<2;round++){const mx=lj('pc.mx',{});let soon=Infinity;
  for(const model of order){if((mx[model]||0)>Date.now()){soon=Math.min(soon,mx[model]);last=last||{code:'quota'};continue}
   const stream=!!onText,op=isOpen(model);let r=await post(key,model,make(model),signal,stream);if(op&&r.status===400)r=await post(key,model,make(model,true),signal,stream);
   if(!r.ok){const c=classify(r.status,await r.text().catch(()=>''));if(c.code==='quota'){mx[model]=c.until;lset('pc.mx',JSON.stringify(mx));soon=Math.min(soon,c.until);last=op?last||c:c;continue}if(c.code==='gone'||c.code==='server'||op&&c.code==='bad_request'){last=op?last||c:c;continue}throw err(c.code)}
   lset('pc.used',model);
   if(!stream){const j=await r.json(),c=j.candidates?.[0];if(j.promptFeedback?.blockReason||SAFE.test(c?.finishReason||''))throw err('blocked');const t=textOf(c);if(!t){last={code:c?.finishReason==='MAX_TOKENS'?'invalid_json':'server'};continue}return t}
   const rd=r.body.getReader(),td=new TextDecoder();let buf='',full='';
   try{for(;;){const{done,value}=await rd.read();if(done)break;buf+=td.decode(value,{stream:true});let i;while((i=buf.search(/\r?\n/))>=0){const ln=buf.slice(0,i);buf=buf.slice(i+(buf[i]==='\r'?2:1));if(!ln.startsWith('data:'))continue;let j;try{j=JSON.parse(ln.slice(5))}catch{continue}
      const c=j.candidates?.[0];if(j.promptFeedback?.blockReason||SAFE.test(c?.finishReason||''))throw err('blocked',{text:full});const d=textOf(c);if(d){full+=d;onText({text:full,delta:d})}}}}
   catch(e){if(e?.code)throw e;throw err(signal?.aborted?'cancelled':'offline',{text:full})}
   if(full)return full;last={code:'server'}}
  if(round===0&&soon<Date.now()+25000){await wait(soon-Date.now()+500,signal);continue}break}
 throw err(last?.code==='gone'?'server':last?.code||'server')}
/* das JSON-Objekt aus der Antwort holen, auch wenn davor noch Gedanken oder ein Codeblock stehen; abgeschnittene Antworten gelten nicht */
const pick=t=>{const b=t.lastIndexOf('}');for(let i=0,d=0,n=0;i<b&&n<60;i++){if(t[i]==='{'){if(!d){n++;try{const o=JSON.parse(t.slice(i,b+1));if(o&&typeof o==='object')return o}catch{}}d++}else if(t[i]==='}')d=Math.max(0,d-1)}return null};
async function msgs(input,images){const m=typeof input==='string'?[{role:'user',content:input}]:input.map(x=>({role:x.role,content:x.content}));
 if(images?.length){const l=m[m.length-1],p=[];for(const im of images)p.push({inline_data:{mime_type:/png|webp|heic|heif/.test(im.type)?im.type:'image/jpeg',data:await b64(im)}});p.push({text:String(l.content)});l.content=p}return m}
const smp=async(input,o={})=>({text:await gem(await msgs(input,o.images),{signal:o.signal,onText:o.onText,system:o.system}),truncated:false});
smp.json=async(input,o={})=>{const m=await msgs(input,o.images);for(let i=0;;i++){const t=await gem(m,{signal:o.signal,json:true,system:'Antworte ausschließlich mit einem gültigen JSON-Objekt, ohne Text davor oder danach und ohne Codeblock.'});const res=pick(t);if(res)return res;if(i)throw err('invalid_json')}};
smp.limits=async()=>({images:{maxCount:5}});
smp.test=async()=>{const k=ls('pc.key');if(!k)throw err('no_key');lset('pc.mx','');lset('pc.models','');await models(k,true);await gem([{role:'user',content:'Antworte nur mit dem Wort OK.'}],{max:2048});return ls('pc.used')};

/* ===== Speicher auf dem Gerät: IndexedDB, praktisch ohne Größengrenze ===== */
/* Safari lässt die Datenbank beim Start in seltenen Fällen hängen: anstupsen, nach 4 Sekunden aufgeben, der nächste Zugriff versucht es neu */
let DBP=null;const open=()=>DBP??=new Promise((res0,rej0)=>{let zu=false;const iv=setInterval(()=>{try{indexedDB.databases?.().catch(()=>{})}catch{}},300),ende=f=>x=>{if(zu)return;zu=true;clearInterval(iv);clearTimeout(to);f(x)},res=ende(res0),rej=ende(x=>{DBP=null;rej0(x)}),to=setTimeout(()=>rej(new Error('timeout')),4000);let r;try{r=indexedDB.open('pulscockpit',1)}catch(e){rej(e);return}r.onupgradeneeded=()=>{for(const s of['docs','kv','photos','prods'])if(!r.result.objectStoreNames.contains(s))r.result.createObjectStore(s)};r.onsuccess=()=>{const d=r.result;if(zu){d.close();return}d.onclose=()=>{DBP=null};d.onversionchange=()=>{d.close();DBP=null};res(d)};r.onerror=()=>{DBP=null;rej(r.error)};r.onblocked=()=>{DBP=null;rej(new Error('blocked'))}});
const tx=async(s,mode,fn,again=true)=>{try{const d=await open();return await new Promise((res,rej)=>{const t=d.transaction(s,mode),q=fn(t.objectStore(s));t.oncomplete=()=>res(q?.result);t.onerror=t.onabort=()=>rej(t.error||new Error('abort'))})}catch(e){DBP=null;if(again&&e?.message!=='timeout')return tx(s,mode,fn,false);throw e}};
window.PCDB={get:(s,k)=>tx(s,'readonly',o=>o.get(k)),set:(s,k,v)=>tx(s,'readwrite',o=>o.put(v,k)),del:(s,k)=>tx(s,'readwrite',o=>o.delete(k)),clear:s=>tx(s,'readwrite',o=>o.clear()),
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
