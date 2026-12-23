"""Zufallstest: tippt und schreibt wild in der ganzen App herum und prüft nach jedem Schritt auf Fehler.
python3 test/monkey.py chromium 1 1500"""
import asyncio,sys,random,io,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
eng=sys.argv[1] if len(sys.argv)>1 else 'chromium';seed=int(sys.argv[2]) if len(sys.argv)>2 else 1;N=int(sys.argv[3]) if len(sys.argv)>3 else 1200;cl=len(sys.argv)>4 and sys.argv[4]=='cl'
R=random.Random(seed);URL='http://localhost:8765/'+('testcl' if cl else 'test')+'/'
STEP=r'''([sd,wild])=>{
 let x=sd>>>0;const rnd=()=>{x=(x*1664525+1013904223)>>>0;return x/4294967296},pick=a=>a[Math.floor(rnd()*a.length)];
 const vis=e=>{if(!e.isConnected||e.closest('[hidden]'))return false;const r=e.getBoundingClientRect();if(r.width<1||r.height<1)return false;const s=getComputedStyle(e);return s.visibility!=='hidden'&&s.display!=='none'&&s.pointerEvents!=='none'};
 const ob=document.getElementById('ob'),sh=document.getElementById('sheet'),root=!ob.hidden?ob:!sh.hidden?sh:document.body;
 let els=[...root.querySelectorAll('button,a[href],label.chk,summary,select,input,textarea,[data-go],.bpl,.plt')].filter(vis).filter(e=>!(e.tagName==='A'&&!/^#/.test(e.getAttribute('href')))&&!e.disabled&&e.type!=='file');
 if(!rnd||!els.length)return'nichts';let e=pick(els);const nm=e.tagName+(e.id?'#'+e.id:'')+' '+(e.getAttribute('aria-label')||e.textContent||'').trim().slice(0,40).replace(/\s+/g,' ');
 if(e.id==='wipeYes'&&rnd()<.7)return'(Löschen übersprungen)';
 if(e.matches('input:not([type=checkbox]):not([type=range]),textarea')){const v=pick(wild);e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));if(rnd()<.8)e.dispatchEvent(new Event('change',{bubbles:true}));if(rnd()<.3&&e.form)e.form.requestSubmit();if(rnd()<.7)e.blur();return nm+' = '+JSON.stringify(v).slice(0,40)}
 if(e.matches('input[type=range]')){e.value=Math.floor(rnd()*(+e.max||100));e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return nm+' = '+e.value}
 if(e.tagName==='SELECT'){e.selectedIndex=Math.floor(rnd()*e.options.length);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));return nm+' -> '+e.value}
 if(e.matches('.bpl,.plt')){const r=e.getBoundingClientRect(),o={bubbles:true,clientX:r.left+rnd()*r.width,clientY:r.top+rnd()*r.height,pointerType:'touch',buttons:1};e.dispatchEvent(new PointerEvent('pointerdown',o));e.dispatchEvent(new PointerEvent('pointermove',{...o,clientX:r.left+rnd()*r.width}));return'Diagramm'}
 e.click();return nm}'''
CHECK=r'''()=>{const o=[],ob=document.getElementById('ob'),sh=document.getElementById('sheet'),root=document.querySelector('.scr:not([hidden])'),lay=!ob.hidden?ob:!sh.hidden?sh:root;
 const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,[hidden],textarea,template,#aiGo'))continue;const t=n.textContent;if(/\bNaN\b|\bundefined\b|\bnull\b|Infinity|\[object|∞/.test(t)&&!/PWN|<|>/.test(t))o.push('Text: '+t.trim().slice(0,80)+' @'+(p.id||p.className||p.tagName))}
 if(document.scrollingElement.scrollWidth>innerWidth+1)o.push('Überbreite '+document.scrollingElement.scrollWidth);
 for(const e of [ob,sh.querySelector('.box')||document.getElementById('sheetBox')])if(e&&!e.closest('[hidden]')&&e.scrollWidth>e.clientWidth+1)o.push('Überbreite in '+(e.id||e.className)+' '+e.scrollWidth+'>'+e.clientWidth);
 const lock=document.documentElement.classList.contains('lock');if(lock!==(!ob.hidden||!sh.hidden))o.push('Sperre hängt '+lock);
 if([...document.querySelectorAll('.scr')].filter(x=>!x.hidden).length!==1)o.push('Bereiche sichtbar: '+[...document.querySelectorAll('.scr')].filter(x=>!x.hidden).map(x=>x.id));
 if(window.PWN)o.push('Fremder Code lief!');if(document.querySelector('img[src="x"]'))o.push('HTML eingeschleust: '+document.querySelector('img[src="x"]').parentElement.outerHTML.slice(0,120));
 const f=__T(`(()=>{const o=[];const bad=(p,x)=>{if(typeof x==='number'&&!isFinite(x))o.push('Zahl kaputt: '+p);else if(x&&typeof x==='object')for(const k in x)bad(p+'.'+k,x[k])};for(const k in S.days){const d=S.days[k];if(!/^\\d{4}-\\d\\d-\\d\\d$/.test(k))o.push('Tag '+k);bad(k,d);if(d.trimp<0||d.tk<0)o.push('negativ '+k);if(d.rec!=null&&(d.rec<1||d.rec>99))o.push('rec '+d.rec);if(k>dayKey(-1))o.push('Zukunft '+k)}bad('prof',S.prof);bad('body',S.body);if(!(kcalTarget(day())>=0&&kcalTarget(day())<20000))o.push('Ziel '+kcalTarget(day()));if(L.lastErr)o.push('lastErr '+L.lastErr);L.lastErr='';return o})()`);return o.concat(f).slice(0,6)}'''
WILD=['','0','-5','1','7,5','7.5','12','55','80,4','180','999999','1e9','abc','<img src=x onerror=window.PWN=1>','"><script>window.PWN=1</script>','🍎🍎','  ','apfel','skyr','bratwurst mit pommes','zzzzqqq','%%%','\\u0000','Ä Ö Ü ß','23:59','AQ.test-key-1234567890abcdef','4008400404127','1,2,3','٣','NaN','Infinity','null','a'*400]
HOST=json.dumps({"gericht":"<img src=x onerror=window.PWN=1>","komponenten":[{"name":"<b>Reis</b><img src=x onerror=window.PWN=1>","db":0,"gramm":"viel","sicherheit":"niedrig"},{"name":"Suppe","db":None,"gramm":99999,"kcal100":-3,"pro100":{"kcal":"NaN","prot":-4}},{"name":None,"db":"x","gramm":100,"kcal100":120}],"hinweis":"<script>window.PWN=1</script>","ok":True,"lo":"<b>","hi":40,"vita":"A2","verfaerbung":9,"belag":-1,"zahnfleisch":"x","sicherheit":"<img src=x onerror=window.PWN=1>","notiz":"<img src=x onerror=window.PWN=1>","werte":{"akne":7,"mitesser":"x"},"notizen":{"akne":"<img src=x onerror=window.PWN=1>"},"zusammenfassung":"<img src=x onerror=window.PWN=1>","arzt":True,"arzt_grund":"<img src=x onerror=window.PWN=1>","name":"<img src=x onerror=window.PWN=1>","marke":"<svg onload=window.PWN=1>","bereich":"haut","typ":"retinoid","wirkstoffe":[{"n":"<img src=x onerror=window.PWN=1>","k":"5 %"}],"kg":80,"bf":18,"ruhepuls":55,"hrv":40,"schlaf":7.2,"datum":"2026-13-45","dauer_min":45,"sportart":"boxen","titel":"<img src=x onerror=window.PWN=1>","punkte":[{"bereich":"x","text":"<img src=x onerror=window.PWN=1>"}]})
def jpg():
    b=io.BytesIO();Image.new('RGB',(600,800),(180,120,90)).save(b,'JPEG');return b.getvalue()
async def main():
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,eng);ai=AI();of=OFF();ai.reply=lambda body:R.choice([FOOD,HOST,HOST,'kein json','{}','[]','null','**fett** <img src=x onerror=window.PWN=1>'])
        if not cl:
            await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.route('https://*.openfoodfacts.org/**',of.route)
        await c.add_init_script(seed_js(mkseed(25) if seed%3 else dict(prof={},days={},pu=0),"localStorage.setItem('pc.key','AQ.test-key-1234567890abcdef');" if seed%4 else ''));pg=await c.new_page();pg.set_default_timeout(6000);await pg.goto(URL);await pg.wait_for_timeout(900);log=[];found={}
        PICS=['#photoIn','#scanIn'];J=jpg()
        for i in range(N):
            r=R.random()
            try:
                if r<.02: await pg.go_back(wait_until='commit',timeout=2500);w='zurück'
                elif r<.025: await pg.go_forward(wait_until='commit',timeout=2500);w='vor'
                elif r<.03: await pg.reload();await pg.wait_for_timeout(500);w='neu geladen'
                elif r<.045: await pg.keyboard.press(R.choice(['Escape','Enter','Tab','ArrowDown']));w='Taste'
                elif r<.055: await pg.set_viewport_size(R.choice([dict(width=393,height=852),dict(width=320,height=568),dict(width=852,height=393),dict(width=430,height=932)]));w='Größe'
                elif r<.065 and not cl: ai.mode=R.choice(['ok','ok','quota_min','down','offline','garbage','blocked','badkey']);await c.set_offline(R.random()<.3);w='Netz '+ai.mode
                elif r<.075: s=R.choice(PICS);await pg.set_input_files(s,[{'name':'x.jpg','mimeType':'image/jpeg','buffer':J}]);w='Foto '+s
                elif r<.09: await pg.evaluate("h=>location.hash=h",R.choice(['#heute','#training','#erholung','#essen','#koerper','#coach','#mehr','#ki','#koerperalter','#verlauf','#profil','#daten','#einrichtung','#methoden','#quatsch']));w='Bereich'
                else: w=await pg.evaluate(STEP,[R.getrandbits(31),WILD])
            except Exception as ex:
                w='!! '+str(ex).split('\n')[0][:120]
                if 'Target' in w or 'closed' in w: print('abgebrochen',w);break
            log.append(w);await pg.wait_for_timeout(R.choice([0,0,10,40]))
            try: o=await pg.evaluate(CHECK)
            except Exception as ex:
                await pg.wait_for_timeout(300)
                try: o=await pg.evaluate(CHECK)
                except Exception as ex2: o=['Prüfung: '+str(ex2)[:120]]
            o+=['Konsole '+x for x in e if 'Failed to load resource' not in x and 'access control' not in x and 'ERR_INTERNET' not in x];e.clear()
            for x in o:
                key=x[:60]
                if key not in found: found[key]=(i,x,log[-7:]);print(f'[{i}]',x,'\n      ',' | '.join(log[-6:]))
        await c.set_offline(False);print(eng,'Saat',seed,'Schritte',len(log),'verschiedene Funde',len(found),'| KI-Anfragen',len(ai.calls));await b.close()
asyncio.run(main())
