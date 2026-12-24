/* Offline-Start: alles liegt im Speicher des iPhones, neue Versionen laden im Hintergrund */
const VER='2026.12.24-447e47',V='pc-'+VER,CORE=['./','manifest.webmanifest','sans.woff2','serif.woff2','serif-i.woff2','icon-180.png','icon-192.png'],BIG=['bls.json','zxing.js','zxing.wasm','icon-512.png','datenschutz.html'];
/* Manche Anbieter leiten index.html auf / um. Weitergeleitete Antworten lehnt Safari beim Start aus dem Speicher ab, darum werden sie neu verpackt. */
const load=async(c,u)=>{const r=await fetch(u,{cache:'reload'});if(!r.ok)throw new Error(u+' '+r.status);
 /* Liefert der Anbieter noch die alte Seite aus seinem Zwischenspeicher, lieber später nochmal versuchen */
 if(u==='./'&&!(await r.clone().text()).includes("__V__='"+VER+"'"))throw new Error('alte Seite');
 await c.put(u==='./'?'index.html':u,r.redirected?new Response(await r.blob(),{headers:{'content-type':r.headers.get('content-type')||''}}):r)};
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(async c=>{await Promise.all(CORE.map(u=>load(c,u)));await Promise.allSettled(BIG.map(u=>load(c,u)))})));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('pc-')&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('message',e=>{if(e.data==='skip')self.skipWaiting()});
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==location.origin)return;
 /* alles öffnet die App, nur die Datenschutzseite ist eine eigene */
 if(r.mode==='navigate'&&!u.pathname.endsWith('/datenschutz.html')){e.respondWith(caches.open(V).then(c=>c.match('index.html')).then(m=>m||fetch(r)));return}
 e.respondWith(caches.open(V).then(c=>c.match(r,{ignoreSearch:true}).then(m=>m||fetch(r).then(x=>{if(x.ok&&x.status===200&&!/html/.test(x.headers.get('content-type')||''))c.put(r,x.clone());return x}))))});
