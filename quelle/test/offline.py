"""Offline-Start, Update auf eine neue Version, Tageswechsel."""
import asyncio,sys,shutil,re;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
D='/tmp/srv/up/'
def put(v):
    shutil.rmtree(D,ignore_errors=True);shutil.copytree('/tmp/srv/test/',D)
    for f in('index.html','sw.js'):
        t=open(D+f,encoding='utf-8').read();t=re.sub(r'(2026\.\d\d\.\d\d-)[0-9a-f]{6}',lambda m:m[1]+v,t);t=t.replace('Guten Morgen',f'Guten Morgen');open(D+f,'w',encoding='utf-8').write(t)
async def main():
    server();put('aaaaaa')
    async with async_playwright() as p:
        b,c,e=await ctx(p);await c.add_init_script(seed_js(mkseed(days=6)));pg=await c.new_page();U='http://localhost:8765/up/';await pg.goto(U);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);W=pg.wait_for_timeout
        for _ in range(100):
            n=await pg.evaluate("caches.keys().then(async k=>k.length?(await(await caches.open(k[0])).keys()).length:0)")
            if n>=12: break
            await W(100)
        ok('alles im Offline-Speicher',n>=12,n);print('   ',await pg.evaluate("caches.keys()"));await c.set_offline(True);await pg.reload();await W(900);ok('startet ohne Internet',await pg.is_visible('#hRings') and 'Mika' in await pg.inner_text('#hHi'),await pg.inner_text('body'));f=await pg.evaluate("document.fonts.check('20px \"Instrument Serif\"')&&document.fonts.check('16px \"Instrument Sans\"')");ok('Schriften offline',f)
        await pg.tap('a[data-s=essen]');await pg.tap('[data-go=search]');await W(900);await pg.fill('#q','karpfen');await W(400);ok('große Lebensmittelsuche offline',len(await pg.inner_text('#results'))>30,await pg.inner_text('#results'));await pg.keyboard.press('Escape');await W(200);z=await pg.evaluate("__T('zxLoad()').then(()=>true,e=>String(e))");ok('Strichcode-Leser offline',z is True,z);await pg.fill('body #q','x') if False else None
        await pg.goto(U+'datenschutz.html');ok('Datenschutzseite, auch offline',await pg.inner_text('h1')=='Datenschutz' and await pg.evaluate("document.fonts.check('46px \"Instrument Serif\"')"),await pg.inner_text('body'));await pg.tap('a.z');await W(900);ok('und zurück zur App',await pg.is_visible('#hRings'))
        await c.set_offline(False)
        # neue Version
        put('bbbbbb');await pg.reload();k=[]
        for _ in range(60):
            try: k=await pg.evaluate("caches.keys()");v=await pg.evaluate("window.__V__||''")
            except Exception: v=''
            if 'bbbbbb' in v and len(k)==1: break
            await W(150)
        ok('neue Version lädt von allein, alter Speicher weg','bbbbbb' in v and len(k)==1 and 'bbbbbb' in k[0],(v,k));await W(900);ok('Daten noch da',await J('P().name')=='Mika' and await J('Object.keys(S.days).length')>=7);ok('keine Fehler',not [x for x in e if 'Failed to load' not in x and 'ERR_INTERNET' not in x],e)
        await b.close()
        # Tageswechsel um Mitternacht mit offener App
        b,c,e=await ctx(p);import datetime as dt;now=dt.datetime(2026,12,22,23,58,30);await c.clock.install(time=now);await c.add_init_script(seed_js(mkseed(days=6,today=now)));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await c.clock.run_for(1500);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        ok('vor Mitternacht',await J('today()')=='2026-12-22');
        # Die Uhr ist künstlich, der Speicher nicht: kurz echt warten, bis die App gestartet ist
        for _ in range(60):
            h=await pg.input_value('#fHrv')
            if h: break
            await pg.wait_for_timeout(25)
        ok('Morgenwerte von heute im Formular',h!='',h);await pg.tap('a[data-s=essen]');await pg.tap('#fPrev');await c.clock.run_for(180000);ok('nach Mitternacht neuer Tag',await J('today()')=='2026-12-23' and await J('L.day')=='2026-12-23');ok('Formular leer',await pg.input_value('#fHrv')=='');ok('Essen zeigt wieder heute',await pg.inner_text('#fDay')=='Heute');n=await J("S.days['2026-12-22'].hrv");await pg.tap('[data-wa="250"]');ok('Wasser zählt für den neuen Tag',await J("S.days['2026-12-23'].wa")==250);await pg.tap('a[data-s=heute]');await pg.wait_for_timeout(300);ok('Begrüßung und Datum neu','Mittwoch, 23. Dezember' in await pg.inner_text('#hDate'),await pg.inner_text('#hDate'));ok('gestern unverändert',await J("S.days['2026-12-22'].hrv")==n);print('   Fehler:',e);await b.close()
        # Jahreswechsel mit offener App
        b,c,e=await ctx(p);now=dt.datetime(2026,12,31,23,58,30);await c.clock.install(time=now);await c.add_init_script(seed_js(mkseed(days=40,today=now)));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await c.clock.run_for(1500);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        r0=await J('recStreak?.()') if await J("typeof recStreak")=='function' else None;await c.clock.run_for(180000);ok('Neujahr: neuer Tag',await J('today()')=='2027-01-01' and await J('L.day')=='2027-01-01');await pg.wait_for_timeout(300);ok('Neujahr: Datum oben','Freitag, 1. Januar' in await pg.inner_text('#hDate'),await pg.inner_text('#hDate'));ok('Neujahr: gestern ist Silvester',await J('dayKey(1)')=='2026-12-31' and await J("dDiff('2027-01-01','2026-12-25')")==7)
        for sc in('training','erholung','essen','verlauf','alter','koerper','coach','mehr'): await J(f"location.hash='#{sc}'");await c.clock.run_for(900)
        ok('Neujahr: alle Seiten ohne Fehler',not e,e);await b.close()
        # Zeitumstellung: Tage zählen richtig
        b,c,e=await ctx(p);await c.clock.install(time=dt.datetime(2027,3,29,0,20));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await c.clock.run_for(800);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);ok('Sommerzeit: gestern stimmt',await J('[dayKey(0),dayKey(1),dayKey(2)].join()')=='2027-03-29,2027-03-28,2027-03-27',await J('[dayKey(0),dayKey(1),dayKey(2)].join()'));ok('Abstand über die Umstellung',await J("dDiff('2027-03-29','2027-03-22')")==7);await b.close()
        print('FEHLER:',bad)
asyncio.run(main())
