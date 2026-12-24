"""Baut aus src/ die App (Ordner app/, flach) und die Claude-Fassung (claude/index.html)."""
import json,re,os,glob,shutil,hashlib,sys,time
R=os.path.dirname(os.path.abspath(__file__))+'/';S=R+'src/';A=R+'app/';C=R+'claude/'
rd=lambda p:open(p,encoding='utf-8').read()
os.makedirs(A,exist_ok=True);os.makedirs(C,exist_ok=True)
js='\n'.join(rd(p) for p in sorted(glob.glob(S+'js/*.js')))
def put(t,a,b):
    assert t.count(a)==1,(t.count(a),a);return t.replace(a,b)
js=put(js,'/*FOODS*/',rd(R+'data/foods.json').strip());js=put(js,'/*VERSES*/',rd(R+'assets/verses.js').strip().rstrip(';'));js=put(js,'/*STUDIES*/',rd(R+'data/studies.json').strip());js=put(js,'/*NEWS*/[]',json.dumps(json.load(open(R+'data/news.json',encoding='utf-8')),ensure_ascii=False,separators=(',',':')))
for d,l in json.load(open(R+'data/news.json',encoding='utf-8')): assert re.fullmatch(r'20\d\d\.\d\d\.\d\d[b-z]?',d) and len(l)<=8 and all(len(x)<140 for x in l),('news.json: Datum wie 2026.12.24 oder 2026.12.24b, höchstens 8 kurze Sätze',d,len(l))
FJ=json.loads(rd(R+'data/foods.json'));de=lambda n:f'{n:,}'.replace(',','.');nz=lambda t:t.replace('§FIX§',de(FJ['fix'])).replace('§NUL§',de(FJ['nul']));js=nz(js)
page=rd(S+'page.html').rstrip()
FF=lambda sans,ser,seri:f'''@font-face{{font-family:"Instrument Sans";src:url({sans}) format("woff2");font-weight:400 700;font-stretch:75% 100%;font-display:swap}}
@font-face{{font-family:"Instrument Serif";src:url({ser}) format("woff2");font-weight:400;font-style:normal;font-display:swap}}
@font-face{{font-family:"Instrument Serif";src:url({seri}) format("woff2");font-weight:400;font-style:italic;font-display:swap}}'''
F=R+'assets/';sans=F+'sans.woff2';ser=F+'serif.woff2';seri=F+'serif-i.woff2'
DESC='Private Fitness-App: Erholung, Training, Schlaf, Essen mit allen Nährstoffen, Körper, Haut und Zähne.'
spl=[(393,852,'16'),(402,874,'16p')]
splash=''.join(f'<link rel="apple-touch-startup-image" media="screen and (device-width:{w}px) and (device-height:{h}px) and (-webkit-device-pixel-ratio:3) and (orientation:portrait) and (prefers-color-scheme:{m})" href="start-{n}-{m}.png">\n' for w,h,n in spl for m in('light','dark'))
CSP="default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; media-src 'self' blob:; connect-src 'self' https://generativelanguage.googleapis.com https://health.googleapis.com https://oauth2.googleapis.com https://world.openfoodfacts.org https://search.openfoodfacts.org https://api.open-meteo.com; object-src 'none'; base-uri 'none'; form-action 'self'"
head_app=f'''<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="description" content="{DESC}">
<meta name="robots" content="noindex,nofollow">
<meta name="format-detection" content="telephone=no">
<meta name="mobile-web-app-capable" content="yes">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" type="image/png" href="icon-192.png">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#ffffff">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0f0a0b">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
{splash}<link rel="preload" as="font" type="font/woff2" href="sans.woff2" crossorigin><link rel="preload" as="font" type="font/woff2" href="serif.woff2" crossorigin>'''
NST=len(json.loads(rd(R+'data/studies.json'))['r'])
head_cl='''<meta name="claude:search" content="Fitness- und Ernährungs-App im Stil einer Handy-App: Erholung aus HRV, Ruhepuls und Schlaf, Tagesbelastung 0 bis 21, Körperalter, Stress und Atemübungen. Essen per Foto, Text oder Suche in der deutschen Nährwertdatenbank BLS mit allen Vitaminen und Mineralstoffen, dazu Körper-, Gesichts- und Zahn-Scan, Pflegeroutinen, Tagesplan, Coach, Verlauf, §NST§ Studien und ein Bibelvers. Schwebende Tab-Leiste, tiefrote Tageskarte mit Ringen, Serifen-Überschriften.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wdth,wght@75..100,400..700&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">'''.replace('§NST§',str(NST))
body='<script>\n{\n'+js+'\n}\n</script>\n'
# Syntaxprüfung: doppelte Namen und Tippfehler sofort melden
import subprocess,tempfile
for nm,t in(('App','{\n'+js+'\n}'),('Shim',rd(S+'shim.js'))):
    f=tempfile.mktemp('.js');open(f,'w',encoding='utf-8').write(t);r=subprocess.run(['node','--check',f],capture_output=True,text=True);os.remove(f)
    if r.returncode: sys.exit(nm+': '+r.stderr[:600])   # node --check
# Claude-Fassung
cl=put(put(page,'<!--HEAD-->',head_cl),'/*FONTS*/\n','')+'\n'+body+'</body>\n</html>\n'
open(C+'index.html','w',encoding='utf-8').write(cl);shutil.copy(R+'data/bls.json',C+'bls.json')
# App
shim=rd(S+'shim.js');ver=time.strftime('%Y.%m.%d')+'-'+hashlib.sha1((page+js+shim+rd(S+'datenschutz.html')+rd(R+'data/bls.json')+rd(R+'build.py')).encode()).hexdigest()[:6]
app=put(put(page,'<!--HEAD-->',head_app),'/*FONTS*/',FF('sans.woff2','serif.woff2','serif-i.woff2'))+'\n<script>\n'+put(shim,'/*VERSION*/',ver)+'\n</script>\n'+body+'</body>\n</html>\n'
for f in glob.glob(A+'*'): os.remove(f)
open(A+'index.html','w',encoding='utf-8').write(app)
for a,b in((sans,'sans.woff2'),(ser,'serif.woff2'),(seri,'serif-i.woff2'),(R+'data/bls.json','bls.json'),(F+'zxing.js','zxing.js'),(F+'zxing.wasm','zxing.wasm')): shutil.copy(a,A+b)
for n in('icon-180.png','icon-192.png','icon-512.png'): shutil.copy(F+n,A+n)
for _,_,n in spl:
    for m in('light','dark'): shutil.copy(R+f'assets/start-{n}-{m}.png',A)
man={"id":"./","name":"Puls-Cockpit","short_name":"Cockpit","description":DESC,"lang":"de","start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#ffffff","theme_color":"#8e1029","categories":["health","fitness"],"icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"maskable"}],
 "shortcuts":[{"name":"Essen eintragen","url":"./#essen"},{"name":"Erholung","url":"./#erholung"},{"name":"Training","url":"./#training"}]}
shutil.copy(S+'datenschutz.html',A)
open(A+'manifest.webmanifest','w',encoding='utf-8').write(json.dumps(man,ensure_ascii=False,indent=1))
open(A+'sw.js','w',encoding='utf-8').write(r'''/* Offline-Start: alles liegt im Speicher des iPhones, neue Versionen laden im Hintergrund */
const VER='%s',V='pc-'+VER,CORE=['./','manifest.webmanifest','sans.woff2','serif.woff2','serif-i.woff2','icon-180.png','icon-192.png'],BIG=['bls.json','zxing.js','zxing.wasm','icon-512.png','datenschutz.html'];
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
'''%ver)
open(A+'.nojekyll','w').write('')
open(A+'README.md','w',encoding='utf-8').write(nz(rd(S+'README.md')).replace('§USDA§',str(sum(1 for f in json.loads(rd(R+'data/foods.json'))['foods'] if f[2].startswith('USDA')))))
if '--test' in sys.argv:
    os.makedirs('/tmp/srv',exist_ok=True)
    T='/tmp/srv/test/';shutil.rmtree(T,ignore_errors=True);shutil.copytree(A,T);t=rd(A+'index.html').replace("'wasm-unsafe-eval'","'wasm-unsafe-eval' 'unsafe-eval'");k='\n}\n</script>\n</body>';assert t.count(k)==1;open(T+'index.html','w',encoding='utf-8').write(t.replace(k,'\nwindow.__T=c=>eval(c);'+k))
    T='/tmp/srv/testcl/';shutil.rmtree(T,ignore_errors=True);shutil.copytree(C,T);t=cl;assert t.count(k)==1;open(T+'index.html','w',encoding='utf-8').write(t.replace(k,'\nwindow.__T=c=>eval(c);'+k))
print('Version',ver,'| index.html',len(app)//1024,'KB | Ordner',sum(os.path.getsize(A+f) for f in os.listdir(A))//1024,'KB,',len(os.listdir(A)),'Dateien')
