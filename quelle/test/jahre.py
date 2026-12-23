"""Drei Jahre Daten: Startzeit, Seitenwechsel, Speicher, Sicherung. python3 test/jahre.py chromium 1095"""
import asyncio,sys,json,time;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
eng=sys.argv[1] if len(sys.argv)>1 else 'chromium';ND=int(sys.argv[2]) if len(sys.argv)>2 else 1095;bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x);(bad.append(n) if not c else None)
async def main():
    server();S=mkseed(days=ND);js=json.dumps(S,ensure_ascii=False);print('Daten:',len(S['days']),'Tage,',round(len(js)/1e6,1),'MB als Text')
    open('/tmp/srv/jahre.json','w',encoding='utf-8').write(js)
    async with async_playwright() as p:
        b,c,e=await ctx(p,eng);pg=await c.new_page();U='http://localhost:8765/test/';await pg.goto(U);await pg.wait_for_timeout(900);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        t=await J("""(async()=>{const o=await(await fetch('/jahre.json')).json(),t0=performance.now();const n=clean(o);for(const k in o.days)n.days[k].u=o.days[k].u;Object.assign(S,n);S.body.u=5;S.pu=5;for(const k in S.days)SY.dirty.add('d-'+k);SY.dirty.add('profile');SY.dirty.add('body');const t1=performance.now();await flush();return[Math.round(t1-t0),Math.round(performance.now()-t1),SY.dirty.size]})()""");print('   prüfen/schreiben ms:',t);ok('alles geschrieben',t[2]==0,t)
        await pg.wait_for_timeout(700)
        T=[]
        for i in range(4):
            await pg.goto('about:blank');t0=time.time();await pg.goto(U);await pg.wait_for_selector('#hRings svg',timeout=20000);
            for _ in range(400):
                if await J('SY.ready') : break
                await pg.wait_for_timeout(10)
            T.append(round((time.time()-t0)*1000))
        n=await J('Object.keys(S.days).length');ok('alle Tage wieder da',n>=ND+1,n);print('   Start bis alles geladen, ms:',T);ok('Start unter 2,5 s',sorted(T)[1]<2500,T)
        ls=await pg.evaluate("Object.keys(localStorage).reduce((a,k)=>a+(k+localStorage[k]).length,0)");ok('schneller Speicher klein genug (Safari: 5 MB)',ls*2<4.5e6,f'{round(ls*2/1e6,2)} MB')
        for s in('heute','training','erholung','essen','koerper','koerperalter','verlauf','coach','mehr','profil','daten','methoden'):
            t=await J(f"(()=>{{const t=performance.now();location.hash='#{s}';route();return Math.round(performance.now()-t)}})()");await pg.wait_for_timeout(250);t2=await J("(()=>{const t=performance.now();render();return Math.round(performance.now()-t)})()");ok('Seite '+s,t2<250,f'{t} ms, neu zeichnen {t2} ms')
        await J("location.hash='#verlauf'");await pg.wait_for_timeout(400)
        for r in await pg.evaluate("[...document.querySelectorAll('#s-verlauf button')].map(b=>b.textContent.trim()).slice(0,12)"): pass
        z=await J("(async()=>{const t=performance.now();const s=await SNAP.make('hand');const l=await SNAP.list();return[Math.round(performance.now()-t),l.length,l[0]&&(l[0].z?.byteLength||l[0].z?.size||l[0].n||0)]})()");print('   automatische Sicherung (ms, Anzahl, Größe):',z);ok('Sicherung klappt',z[1]>=1 and z[0]<6000,z)
        q=await pg.evaluate("navigator.storage?.estimate?.().then(e=>[e.usage,e.quota])");print('   Speicher belegt:',q and round(q[0]/1e6,1),'MB')
        # ein Tag eintragen: bleibt es flott?
        t=await J("(()=>{const t=performance.now();const d=day();d.wa=(d.wa||0)+250;touch();render();return Math.round(performance.now()-t)})()");ok('Eintragen flott',t<250,f'{t} ms')
        t=await J("(async()=>{const t=performance.now();const x=await aiCtx?.()||'';return[Math.round(performance.now()-t),String(x).length]})()") if await J("typeof aiCtx")=='function' else None;print('   KI-Datenblock:',t)
        ok('keine Fehler',not [x for x in e if 'Failed to load' not in x],e[:4]);print(eng,'FEHLER:',bad);await b.close()
asyncio.run(main())
