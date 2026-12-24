"""Trainingsvorschlag: passt zu Verlauf und Muskelsätzen, übernimmt Gewicht und Wiederholungen, zählt mit, bietet anderes an, lässt sich abschalten."""
import asyncio,sys,json,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:700] if not c else '');(bad.append(n) if not c else None)
async def auf(pg,run):
    for _ in range(60):
        await run(200);await pg.wait_for_timeout(40)
        if await pg.evaluate("()=>{try{return __T('L.up')===1}catch{return false}}"): break
    await run(1500)
async def main(engine):
    server()
    async with async_playwright() as p:
        now=dt.datetime(2026,12,30,18,20);b,c,e=await ctx(p,engine);S=mkseed(30,today=now,kg=80,cm=182,age=30);ks=sorted(S['days'])
        def tr(tage,ex): S['days'][ks[-1-tage]]['w']=[dict(id=f't{tage}',t=int((now-dt.timedelta(days=tage)).timestamp()*1000),typ='kraft',dur=60,avg=None,kc=300,net=200,tr=30,z=1,mv=[1200,0],ex=[dict(n=n,s=s,r=r,kg=kg) for n,s,r,kg in ex])]
        for k in ks: S['days'][k]['w']=[]
        S['days'][ks[-1]]['rec']=72
        tr(9,[('Bankdrücken',3,8,80),('Klimmzüge',3,7,0),('Kniebeuge',3,8,100)]);tr(4,[('Bankdrücken',3,8,82.5),('Latzug',3,12,60),('Bizepscurls',3,10,14)]);tr(1,[('Kniebeuge',4,8,102.5),('Rumänisches Kreuzheben',3,10,80)])
        await c.add_init_script(seed_js(S,"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=now);pg=await c.new_page();await pg.goto(URL);run=c.clock.run_for;await auf(pg,run)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s)
        l=await J('gymPlan()');d={x['n']:x for x in l};ok('drei bis fünf Übungen',3<=len(l)<=5,l);ok('Beine von gestern bekommen Pause','Kniebeuge' not in d and 'Rumänisches Kreuzheben' not in d,l);ok('Bankdrücken: eine Wiederholung mehr',d.get('Bankdrücken')=={'n':'Bankdrücken','s':3,'r':9,'kg':82.5},l);ok('Latzug: nach zwölf mehr Gewicht',('Latzug' not in d) or (d['Latzug']['r'],d['Latzug']['kg'])==(8,62.5),l);ok('Rücken ist dabei',any(x in d for x in('Latzug','Klimmzüge')),l)
        ok('mehrgelenkige Übungen zuerst',(lambda m:m==sorted(m,reverse=True))(await J("gymPlan().map(x=>(musOf(x.n)||[]).length>1?1:0)")))
        r=await J("(()=>{const w=day().rec;day().rec=22;const l=gymPlan(),t=gpLine();day().rec=w;return[l,t]})()");ok('schlechte Erholung: zwei Sätze, altes Gewicht',all(x['s']==2 for x in r[0]) and [x for x in r[0] if x['n']=='Bankdrücken'][0]=={'n':'Bankdrücken','s':2,'r':8,'kg':82.5} and 'Pause mehr' in r[1] and 'je zwei Sätzen' in r[1],r)
        ok('ohne Verlauf: einfacher Ganzkörper-Vorschlag',await J("(()=>{const D=S.days;S.days={};const l=gymPlan();S.days=D;return l.length===5&&l.every(x=>x.neu)&&['Kniebeuge','Bankdrücken','Latzug','Rumänisches Kreuzheben','Schulterdrücken'].every(n=>l.some(x=>x.n===n))})()"),await J("(()=>{const D=S.days;S.days={};const l=gymPlan();S.days=D;return l})()"))
        ok('heute schon alles trainiert: kein Zwang',await J("(()=>{const D=day().w;day().w=[{id:'x',typ:'kraft',dur:90,ex:MUS.map(([k])=>({n:MUX[k][0],s:10,r:10,kg:20,m:k}))}];const r=[gymPlan().length,gpLine()];day().w=D;return r[0]===0&&r[1].startsWith('Alle Muskeln')})()"))
        await J("location.hash='#training'");await run(500);t=await T('#gymV');ok('Zeile unter dem Knopf','Vorschlag:' in t and 'Bankdrücken' in t and 'Minuten' in t,t)
        await pg.tap('#bGym');await run(400);t=await T('#gP');ok('Vorschlag im Training','Vorschlag für heute' in t and '3 × 9 mit 82,5 kg' in t,t);n1=l[0]['n'];ok('erste Übung vorbereitet',await pg.input_value('#gN')==n1)
        await pg.tap('[data-gp="Bankdrücken"]');await run(200);ok('Antippen füllt Gewicht und Wiederholungen',[await pg.input_value('#gN'),await pg.input_value('#g_kg'),await pg.input_value('#g_r')]==['Bankdrücken','82,5','9'])
        for i in range(3): await pg.tap('#gOk');await run(300)
        ok('Punkte zählen mit',await pg.locator('[data-gp="Bankdrücken"] u.on').count()==3);ok('danach kommt die nächste Übung',await pg.input_value('#gN')!='Bankdrücken' and 'Bankdrücken fertig. Weiter mit' in await T('#toastT'),await T('#toastT'));ok('nach dem ersten Satz kein Umwerfen mehr',await pg.locator('[data-gpx]').count()==0)
        g=await J('GYM.get()');await pg.keyboard.press('Escape');await run(400);await pg.reload();await auf(pg,run);await J("location.hash='#training'");await run(400);await pg.tap('#bGym');await run(400);h=await J('GYM.get()');ok('Vorschlag übersteht Neuladen',h['pl']==g['pl'] and len(h['sets'])==3 and await pg.locator('[data-gp="Bankdrücken"] u.on').count()==3)
        await J("GYM.set(null)");await pg.keyboard.press('Escape');await run(400);await J("GYM.set(null);drawLift()");await pg.tap('#bGym');await run(400);a=await J('GYM.get().pl.map(x=>x.n)');await pg.tap('[data-gpx=neu]');await run(200);z=await J('GYM.get().pl.map(x=>x.n)');ok('andere Übungen',z and not set(a)&set(z),[a,z])
        await pg.tap('[data-gpx=aus]');await run(200);ok('ohne Vorschlag',await T('#gP')=='' and await J("LS.get('pc.gpv')")=='0');await J("GYM.set(null)");await pg.keyboard.press('Escape');await run(400);await J("GYM.set(null)");await pg.tap('#bGym');await run(400);ok('bleibt aus, lässt sich zurückholen',await T('#gP')=='' and await pg.is_visible('#gPn'));await pg.tap('#gPn');await run(200);ok('wieder da','Vorschlag für heute' in await T('#gP'))
        await J("(()=>{const g=GYM.get();g.pl=[{n:'<img src=x>',s:3,r:8,kg:0}];GYM.set(g)})()");await pg.keyboard.press('Escape');await run(300);await pg.tap('#bGym');await run(300);ok('Namen bleiben Text',await pg.locator('#gP img').count()==0)
        print(engine,'Seitenfehler:',e,await J('L.lastErr'),'| FEHLER:',bad+(['Seitenfehler'] if e else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
