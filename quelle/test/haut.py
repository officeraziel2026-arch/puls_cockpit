"""Hautplan: Wirkstoffe erkennen, Abende verteilen, Pausen, Ziele aus Scan oder Auswahl, Anzeige auf Heute und im Abend-Check, Leons Tipps im Studien-Check."""
import asyncio,sys,json,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:700] if not c else '');(bad.append(n) if not c else None)
P=lambda i,n,typ,act=(),zeit='beide',area='haut':dict(id=i,area=area,n=n,brand='',typ=typ,act=[dict(n=a,k=k) for a,k in act],zeit=zeit)
async def auf(pg,run):
    for _ in range(60):
        await run(200);await pg.wait_for_timeout(40)
        if await pg.evaluate("()=>{try{return __T('L.up')===1}catch{return false}}"): break
    await run(1500)
async def main(engine):
    server()
    async with async_playwright() as p:
        async def neu(now,care=None,**prof):
            c=await b.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block',user_agent=UA);S=mkseed(20,today=now,**{**dict(kg=80,cm=182,age=30),**prof})
            if care: S['care']=dict(dict(u=int(now.timestamp()*1000),prods=[],fh=[],th=[]),**care)
            else: S.pop('care',None)
            await c.add_init_script(seed_js(S,"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=now);pg=await c.new_page();pg.er=[];pg.on('pageerror',lambda x:pg.er.append(str(x)[:300]));await pg.goto(URL);await auf(pg,c.clock.run_for);return c,pg
        b=(await ctx(p,engine))[0];now=dt.datetime(2026,12,29,20,20);c,pg=await neu(now);run=c.clock.run_for
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s)
        # ----- Erkennung
        fam=lambda pr:J(f"(()=>{{const w=S.care.prods;S.care.prods=cleanCare({{prods:[{json.dumps(pr)}]}}).prods;const o=hOwn();S.care.prods=w;return Object.keys(o).filter(k=>o[k])}})()")
        for pr,w in [(P('1','Retinal Creme','retinoid',[('Retinal','0,05 %')]),['ret']),(P('1','Nachtserum','serum',[('Retinol','0,3 %')]),['ret']),(P('1','BHA Liquid','saeure',[('Salicylsäure','2 %')]),['bha']),(P('1','Glycolic Toner','toner',[('Glykolsäure','7 %')]),['aha']),
            (P('1','Azelain','saeure',[('Azelainsäure','10 %')]),['aze']),(P('1','Waschgel mit Salicylsäure','reiniger',[('Salicylsäure','0,5 %')]),['rei']),(P('1','Tagescreme','feuchtigkeit',[('Milchsäure','')]),['cre']),(P('1','Peelingcreme','feuchtigkeit',[('Glykolsäure','8 %')]),['aha','cre']),
            (P('1','Augencreme Retinol','augen',[('Retinol','')]),[]),(P('1','Gesichtsöl Mandelöl','sonstiges',[('Mandelöl','')]),[]),(P('1','Hyaluron Serum','serum',[('Hyaluronsäure','')]),[]),(P('1','Vitamin C Serum','serum',[('Ascorbinsäure','15 %')]),['vc']),
            (P('1','Zahnpasta Vitamin C','zahnpasta',[('Ascorbinsäure','')],area='zahn'),[]),(P('1','Niacinamide 10%','serum',[('Niacinamid','10 %')]),['nia']),(P('1','Sonnencreme Niacinamid','sonnenschutz',[('Niacinamid','')]),['spf']),(P('1','Gel 5','bpo'),['bpo'])]:
            r=await fam(pr);ok(f"erkannt: {pr['n']} → {w}",sorted(r)==sorted(w),r)
        # ----- Start ohne Scan
        await J("location.hash='#koerper'");await run(600);t=await T('#hpB');ok('ohne Ziele: erklärt und wartet','Tipp an, was dich stört' in t and await pg.is_disabled('[data-hp=start]'),t)
        for q in ('mitesser','textur'): await pg.tap(f'[data-hg={q}]');await run(50)
        ok('Ziele gewählt',await J('S.care.hz.k')==['mitesser','textur'] and await pg.is_enabled('[data-hp=start]'));await pg.tap('[data-hp=start]');await run(200);t=await T('#hpB');ok('gestartet: ohne Wirkstoff nur Basis und Vorschläge','Noch kein Wirkstoff' in t and 'Pausen-Abend' in t and 'Salicylsäure 1–2 % (BHA)' in t and 'Sonnenschutz LSF 50' in t,t)
        for f in ('ret','bha'):
            for _ in range(4):
                if await pg.locator(f'[data-hh={f}]').count(): break
                await pg.locator('[data-hh]').first.tap();await run(100)
            await pg.tap(f'[data-hh={f}]');await run(150)
        r=await J('hPlan()');ok('„Hab ich“ füllt den Plan',r['ty']==['ret','bha'] and r['w']==['','','ret','','','bha',''],r);t=await T('#hpB');ok('heute Dienstag: Retinoid-Abend','Heute Abend: Retinoid-Abend' in t and 'erbsengroße Menge' in t and 'Heute keine Säure' in t,t)
        n=await J('S.care.prods.length');await pg.tap('#toastB');await run(100);ok('rückgängig',await J('S.care.prods.length')==n-1);await J("S.care.prods.push({id:'z',area:'haut',n:'BHA <img src=x onerror=alert(1)>',brand:'',typ:'saeure',act:[{n:'Salicylsäure',k:'2 %'}],zeit:'abends'});touchCare();render()");ok('Namen bleiben Text',await pg.locator('#s-koerper img[src=x]').count()==0)
        ok('Routinen nennen die Tage','Retinoid, Di' in await T('#routines') and ', Fr' in await T('#routines'),await T('#routines'));ok('keine doppelte Warnung','teilt sie für dich auf' not in await T('#prods'))
        # ----- Regeln für alle Fälle
        r=await J("""(()=>{const w=S.care,P={ret:{id:'r',area:'haut',n:'R',typ:'retinoid',act:[]},bha:{id:'b',area:'haut',n:'B',typ:'saeure',act:[{n:'Salicylsäure',k:''}]},aha:{id:'a',area:'haut',n:'A',typ:'saeure',act:[{n:'Glykolsäure',k:''}]}},o=[];for(const ps of[[],['ret'],['bha'],['aha'],['ret','bha'],['ret','aha'],['bha','aha'],['ret','bha','aha']])for(const hs of[2,3])for(const g of[[],['trocken'],['akne'],['glanz'],['textur','flecken'],['mitesser','linien']]){S.care=cleanCare({prods:ps.map(x=>P[x]),h0:dayKey(40),hs,hz:{t:1,k:g}});const H=hPlan();o.push([ps.join('+'),hs,H.n,H.w])}S.care=w;return o})()""")
        def gut(ps,hs,n,w):
            on=[i for i in range(7) if w[i]];nach=any(w[i] and w[(i+1)%7] for i in range(7));fam=set(w)-{''}
            return not nach and len(on)==(hs if ps else 0) and all(x in ps.split('+') for x in fam) and not {'bha','aha'}<=fam and ('ret' not in ps or 'ret' in fam)
        x=[q for q in r if not gut(*q)];ok(f'nie zwei Abende nacheinander, nur Eigenes, nie zwei Säuren ({len(r)} Fälle)',not x,x[:4])
        # ----- steigern, Pause, Ende
        ok('drei Abende erst nach vier Wochen',await pg.locator('[data-hp="3"]').count()==0);await J("S.care.h0=dayKey(29);touchCare();render()");await pg.tap('[data-hp="3"]');await run(100);ok('drei Abende: Di, Do, So',[i for i,x in enumerate(await J('hPlan().w')) if x]==[0,2,4]);await pg.tap('[data-hp="2"]');await run(100);ok('zurück auf zwei',await J('hPlan().n')==2)
        await pg.tap('[data-hp=pause]');await run(150);t=await T('#hpB');ok('Pause bis in einer Woche','Pause bis Di., 5. Jan.' in t and 'Pausen-Abend' in t and not any(await J('hPlan().w')),t);ok('danach läuft es von allein weiter',await J("[hPlan('2027-01-05').n,hPlan('2027-01-06').n]")==[0,2]);await pg.tap('[data-hp=go]');await run(100);ok('Weitermachen geht früher',await J('hPlan().n')==2)
        # ----- Heute, Abend-Check, Coach, Neuladen
        await J("location.hash='#heute'");await run(500);ok('Heute zeigt den Abend','heute Retinoid' in await T('#hCare'),await T('#hCare'));await J("tcSheet()");await run(400);t=await T('#tcB');ok('Abend-Check nennt die Schritte','Retinoid-Abend: Reinigen, dann' in t,t);await pg.tap('[data-tc=pm]');await run(100);await pg.keyboard.press('Escape');await run(400)
        ok('Coach kennt den Plan','Wirkstoff-Abende pro Woche (Dienstag Retinoid, Freitag Salicylsäure)' in await J('coachData()'));await J("day().c=['fl'];touch()")
        await run(500);await pg.reload();await auf(pg,run);r=await J('[S.care.h0,S.care.hs,S.care.hz.k,hPlan().n]');ok('übersteht Neuladen',r[0]=='2026-11-30' and r[1]==2 and r[2]==['mitesser','textur'] and r[3]==2,r);ok('Unsinn in der Sicherung fliegt raus',await J("(()=>{const c=cleanCare({h0:'x',hs:9,hp:5,hz:{t:3,k:['akne','boese',7]}});return[c.h0??null,c.hs??null,c.hp??null,c.hz.k]})()")==[None,None,None,['akne']])
        # ----- Leon
        await J("location.hash='#koerper'");await run(500);await pg.tap('[data-hp=leon]');await run(400);t=await T('#sheetBox');L=await pg.eval_on_selector_all('#sheetBox .fd',"a=>a.map(x=>[x.querySelector('b').textContent,x.children[1].textContent,[...x.querySelectorAll('a')].map(y=>y.href)])");ok('17 Tipps, jeder mit Urteil und Studie',len(L)==17 and all(q[1] and q[2] and all(u.startswith(('https://doi.org/10.','https://pubmed.ncbi.nlm.nih.gov/')) for u in q[2]) for q in L),L)
        n=sum(q[1].startswith('Bestätigt') for q in L);ok('Zahl der bestätigten stimmt',f'17 Tipps von Leon (@xskincare), geprüft mit Studien: {n} bestätigt' in t,t[:300]);ok('Eigeninteresse und Grenzen genannt','verkauft mit Nø Cosmetics eigene Produkte' in t and 'nicht aus allen seinen Videos' in t);await pg.keyboard.press('Escape');await run(400);er=list(pg.er);le=await J('L.lastErr');await c.close()
        # ----- Scan: Ziele, starke Rötung, neuere Auswahl geht vor
        z=dt.datetime(2026,12,25,20,0);ts=lambda d:int((z-dt.timedelta(days=d)).timestamp()*1000);F=dict(akne=1,mitesser=2,roetung=1,flecken=1,textur=1,linien=0,trocken=1,glanz=2);pr=[P('r','Retinal','retinoid'),P('b','BHA','saeure',[('Salicylsäure','2 %')])]
        c,pg=await neu(z,dict(prods=pr,fh=[dict(t=ts(3),f=F,n={},sum='ok')],h0='2026-12-01',hs=2));run=c.clock.run_for;ok('Ziele aus dem Scan: nur das Deutliche',await J('Object.keys(hPlan().g)')==['mitesser','glanz'],await J('hPlan().g'));ok('Freitag: Säure-Abend',await J("hTile(today())")=='heute Säure (BHA)')
        await J(f"S.care.fh.push({{t:{ts(1)},f:{json.dumps({**F,'roetung':3})},n:{{}},sum:'rot'}});touchCare();location.hash='#koerper'");await run(500);t=await T('#hpB');ok('starke Rötung: Plan macht Pause','Der Plan macht Pause' in t and not any(await J('hPlan().w')),t)
        await J("S.care.hz={t:Date.now(),k:['mitesser']};touchCare()");ok('eigene Auswahl danach gilt',await J('hPlan().n')==2 and await J('hPlan().G.own')==True);ok('alter Scan zählt nicht mehr',await J(f"(()=>{{const w=S.care.fh,h=S.care.hz;delete S.care.hz;S.care.fh=[{{...w[0],t:Date.now()-91*864e5}}];const r=Object.keys(hGoal().v).length;S.care.fh=w;S.care.hz=h;return r}})()")==0);er+=pg.er;await c.close()
        # ----- unter 18, nach Mitternacht, Skitage im Winter
        c,pg=await neu(z,dict(prods=pr,h0='2026-12-01',hz=dict(t=1,k=['akne','mitesser'])),age=16);run=c.clock.run_for;await J("location.hash='#koerper'");await run(500);t=await T('#hpB');ok('unter 18: keine Wirkstoffe, Hinweis','Unter 18' in t and not any(await J('hPlan().w')) and 'Retinal 0,05' not in t,t);er+=pg.er;await c.close()
        c,pg=await neu(dt.datetime(2026,12,26,0,40),dict(prods=pr,h0='2026-12-01',hz=dict(t=1,k=['mitesser'])));run=c.clock.run_for;await J("location.hash='#koerper'");await run(500);t=await T('#hpB');ok('nach Mitternacht gilt noch der Freitag','Heute Nacht: Säure-Abend' in t,t);m=await J("hMor(today()).map(x=>x.join(': '))");ok('Winter: mit Retinoid täglich Sonnenschutz',any('Fingerlänge' in x for x in m),m);er+=pg.er;await c.close()
        c,pg=await neu(dt.datetime(2027,1,14,21,0),dict(prods=[],h0='2027-01-01',hz=dict(t=1,k=['trocken'])));run=c.clock.run_for;await J("(day(dayKey(2)).w=[{id:'s',t:Date.now()-2*864e5,typ:'snow',dur:180,kc:0,tr:0,z:-1,net:0,mv:[0,0]}],location.hash='#koerper')");await run(500);t=await T('#hpB');ok('nach einem Skitag: Hinweis für die Piste',('Piste: LSF 50+' in t)==await J('hSki()') and await J('hSki()'),t);er+=pg.er;await c.close()
        print(engine,'Seitenfehler:',er,le,'| FEHLER:',bad+(['Seitenfehler'] if er or le else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
