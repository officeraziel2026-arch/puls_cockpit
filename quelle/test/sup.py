"""Nahrungsergänzung: eintragen, suchen, Obergrenzen, eigene Präparate, Foto vom Etikett, Zählung."""
import asyncio,sys,io,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:500] if not c else '');(bad.append(n) if not c else None)
def jpg():
    b=io.BytesIO();Image.new('RGB',(900,1200),(180,120,90)).save(b,'JPEG');return b.getvalue()
async def main(eng):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,eng);ai=AI();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(30),"localStorage.setItem('pc.key','AQ.test-key-1234567890abcdef');"));pg=await c.new_page();await pg.goto(URL+'#essen');await pg.wait_for_timeout(900)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);W=pg.wait_for_timeout;toast=lambda:pg.evaluate("document.getElementById('toastT').textContent")
        async def wt(sel,txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if txt in x: return x
                except Exception: pass
                await W(100)
            return ''
        fa=await J("Object.keys(S.days).map(k=>overUL(S.days[k].food).map(o=>o.k)).flat()");ok('normales Essen löst keine Warnung aus',not fa,fa);v0=await J("totals(day()).t.vD");k0=await J("totals(day()).t.kcal")
        await pg.tap('[data-sup]');await W(200);await pg.tap('#supL button:has-text("Vitamin D 1.000")');await W(150);ok('Vitamin D zählt',abs(await J("totals(day()).t.vD")-v0-25)<1e-6 and await J("totals(day()).t.kcal")==k0);ok('Haken in der Liste','true'==await pg.get_attribute('#supL button:has-text("Vitamin D 1.000")','aria-pressed'));ok('Meldung','Vitamin D 1.000 I.E. eingetragen'==await toast(),await toast())
        await pg.tap('#supL button:has-text("Magnesium 400")');await W(150);ok('Magnesium: Warnung nur für Präparate','Magnesium: 400 mg heute. Mehr als 250 mg aus Präparaten' in await toast(),await toast());ok('Warnung im Fenster','Sicher sind auf Dauer höchstens 250 mg' in await T('#supW'),await T('#supW'));await pg.tap('#toastB');await W(200);ok('Rückgängig aktualisiert die Liste',await T('#supW')=='' and 'false'==await pg.get_attribute('#supL button:has-text("Magnesium 400")','aria-pressed'));await pg.keyboard.press('Escape');await W(250)
        t=await T('#meals');ok('eigener Abschnitt','Nahrungsergänzung' in t and 'Vitamin D 1.000 I.E. (25 µg)' in t and '1 Stück' in t and '25 µg' in t,t[-300:]);en=await J("day().food.at(-1)");ok('gespeichert',en['src']=='erg' and en['u']=='Stück' and en['g']==1 and 'sl' not in en,en)
        # Suche
        for q,w in(('vitamin d','Vitamin D 1.000'),('d3','Vitamin D3 + K2'),('kreatin','Kreatin 5 g'),('omega 3','Omega-3-Kapsel'),('omega3','Omega-3-Kapsel'),('magnesium','Magnesium 200'),('b12','Vitamin B12 100'),('vitamin c','Vitamin C 500'),('zink','Zink 10'),('eisen','Eisen 14')):
            g=await J(f"supFind('{q}').map(x=>x.n)");ok('Suche: '+q,any(w in x for x in g),g)
        g=await J("['apfel','zinkfleisch','reis','eis','e','vi','brot mit käse','cola','c'].map(q=>supFind(q).map(x=>x.n)).flat()");ok('Essen findet keine Präparate',not g,g)
        await pg.tap('[data-go=search]');await pg.fill('#q','kreatin');await W(200);await pg.tap('#results button[data-i="0"]');await W(250);ok('aus der Suche eingetragen',await J("day().food.at(-1).n")=='Kreatin 5 g' and await J("day().food.at(-1).g")==5 and await J("day().food.at(-1).u")=='g' and not await J("S.recent.some(r=>r.n.includes('Kreatin'))"))
        # Anzahl ändern
        await pg.tap('#meals [data-e]:has-text("Vitamin D")');await W(200);await pg.tap('[data-q="1"]');await pg.tap('[data-q="1"]');await W(80);ok('2 Stück = 50 µg',await pg.input_value('#seN')=='2' and '50 µg' in await T('#seL'),[await pg.input_value('#seN'),await T('#seL')]);await pg.keyboard.press('Escape');await W(200);ok('zählt doppelt',abs(await J("totals(day()).t.vD")-v0-50)<1e-6)
        await pg.tap('#meals [data-e]:has-text("Kreatin")');await W(150);await pg.tap('#seD');await W(150);n=await J("day().food.filter(e=>e.src==='erg').length");await pg.tap('#toastB');await W(150);ok('löschen und zurück',n==1 and await J("day().food.filter(e=>e.src==='erg').length")==2)
        # eigenes Präparat
        await pg.tap('[data-sup]');await W(150);await pg.tap('#supN');await W(150);await pg.tap('#skO');ok('Name fehlt','Namen' in await toast());await pg.fill('#skN','Mein Multi <b>x</b>');await pg.keyboard.press('Tab');await pg.tap('#skO');ok('Nährstoff fehlt','Nährstoff' in await toast(),await toast());await pg.select_option('[data-lk="0"]','zn');await pg.fill('[data-lx="0"]','7,5');await pg.tap('#skA');await pg.select_option('[data-lk="1"]','vC');await pg.fill('[data-lx="1"]','80');await pg.tap('#skO');await W(250);await pg.tap('[data-sup]');await W(200);t=await T('#supL');ok('eigenes steht oben',t.startswith('Mein Multi <b>x</b> eigenes'),t[:80]);z=await J("(e=>[e.v[IX.zn]*e.g/100,e.v[IX.vC]*e.g/100,e.u])(day().food.at(-1))");ok('Mengen stimmen',z==[7.5,80,'Dosis'],z);await pg.keyboard.press('Escape');await W(200)
        # übliche Präparate: gestern genommen, heute noch nicht
        await J("(()=>{for(const i of[1,2,3]){const d=day(dayKey(i));for(const s of[SUPS[0],SUPS[3]])d.food.push({id:uid(),n:s.n,g:s.pg,t:Date.now()-i*864e5,src:'erg',u:s.u,v:s.v});touch(dayKey(i))}day().food=day().food.filter(e=>e.src!=='erg');touch();render()})()");await W(200);t=await T('#meals');ok('Vorschläge von gestern','Alle 2' in t and 'Kreatin 5 g' in t,t[-200:]);await pg.tap('[data-suq^="Kreatin"]');await W(200);ok('ein Tipp genügt',await J("day().food.filter(e=>e.src==='erg').length")==1);t=await T('#meals');ok('nur noch das Fehlende','Alle' not in t.split('Nahrungsergänzung')[1] and 'Vitamin D 1.000 I.E.' in t.split('Nahrungsergänzung')[1]);await pg.tap('[data-suq]');await W(200);ok('beide da',await J("day().food.filter(e=>e.src==='erg').map(e=>e.g).sort().join()")=='1,5')
        # Tag nur mit Präparaten zählt nicht als gegessen
        r=await J("(()=>{const k=dayKey(5),d=S.days[k],f=d.food;d.food=[{id:'x',n:'Zink',g:1,t:1,src:'erg',u:'Stück',v:SUPS[11].v}];const a=[ate(d),cover(d),weekAvg(k).n];d.food=f;return[...a,weekAvg(k).n]})()");ok('nur Präparate: kein Essenstag',r[0] is False and r[1]==0 and r[2]==r[3]-1,r)
        # Foto vom Etikett
        ai.reply=json.dumps({"gericht":"Vitamin D3 Tropfen","komponenten":[{"name":"D3 Tropfen","db":None,"praeparat":True,"gramm":1,"sicherheit":"hoch","prodosis":{"vD":1000,"vK":"75","kcal":0,"unsinn":5}}],"hinweis":""});await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});t=await wt('#aiBox','ist eingetragen');e0=await J("day().food.at(-1)");v=await J("[day().food.at(-1).v[IX.vD]/100,day().food.at(-1).v[IX.vK]/100]");ok('Etikett gelesen, I.E. in µg umgerechnet',e0['src']=='erg' and e0['u']=='Dosis' and v==[25,75],[e0['src'],v]);ok('kein Öl, keine Waage bei Präparaten',not await pg.is_visible('#rvT') and '1 EL Öl' not in t,t);await pg.tap('#aiBox [data-f="1.25"]');await W(120);ok('Plus macht 2 Dosen',await J("day().food.at(-1).g")==2);await pg.tap('#aiBox .pri');await W(200);ok('Anweisung an die KI','Nahrungsergänzungsmittel' in json.dumps(ai.calls[-1][1],ensure_ascii=False))
        o=await J("(()=>{const c=clean(JSON.parse(JSON.stringify(S)));return[c.prof.sup.length,c.prof.sup[0].u,c.days[today()].food.filter(e=>e.src==='erg').map(e=>e.u)]})()");ok('Backup behält alles, Foto gemerkt',o[0]==2 and o[1]=='Dosis' and set(o[2])=={'Stück','g','Dosis'},o);await pg.reload();await W(900);ok('nach Neustart',await J("P().sup.length")==2 and await J("day().food.filter(e=>e.src==='erg').length")==3)
        await J("(LS.set('pc.mic','1'),render())");await pg.tap('[data-nut=zn]');await W(150);ok('Obergrenze in den Details','höchstens 25 mg am Tag' in await T('#sheetBox'));await pg.keyboard.press('Escape');await W(150);await pg.tap('[data-mw=w]');await W(100);ok('Wochenansicht läuft','Schnitt aus' in await T('#micS'))
        print(eng,'Seitenfehler:',[x for x in e if 'Failed to load' not in x and 'access control' not in x],await J('L.lastErr||""'),'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
