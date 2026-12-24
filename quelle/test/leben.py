"""45 Tage im Alltag, bedient wie von einem Menschen: Morgen-Check, Essen, Wasser, Training, Pflege, Gewicht.
Die App bleibt oft über Nacht offen, dazwischen Neustarts, Zeitumstellung und Ostern."""
import asyncio,sys,json,random,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
from zoneinfo import ZoneInfo
bad=[];eng=sys.argv[1] if len(sys.argv)>1 else 'chromium';N=int(sys.argv[2]) if len(sys.argv)>2 else 45
def ok(n,c,x=''):
    if not c: print('FEHLER',n,str(x)[:500]);bad.append(n)
TZ=ZoneInfo('Europe/Berlin');BAD=r"""()=>{const o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,[hidden],template'))continue;if(/\bNaN\b|undefined|\bnull\b|Infinity|\[object/.test(n.textContent))o.push(n.textContent.trim().slice(0,80))}if(document.scrollingElement.scrollWidth>innerWidth+1)o.push('zu breit');return o}"""
async def main():
    server();R=random.Random(3)
    async with async_playwright() as p:
        t=dt.datetime(2027,3,5,7,5,tzinfo=TZ);b,c,e=await ctx(p,eng);await c.clock.install(time=t);pg=await c.new_page();pg.set_default_timeout(8000);await pg.goto('http://localhost:8765/test/');run=lambda ms:c.clock.run_for(ms);await run(1500)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);tap=lambda s:pg.tap(s)
        async def bis(z,wach=True):
            """Zeit bis z vergehen lassen, dann kommt die App wieder nach vorn"""
            nonlocal t
            ms=int((z.timestamp()-t.timestamp())*1000);t=z
            if ms>0: await c.clock.fast_forward(ms)
            if wach: await pg.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
            await run(1500);await pg.wait_for_timeout(30)
        # Einrichtung
        for _ in range(9):
            if await pg.locator('#obAge').count(): await pg.fill('#obName','Mika');await pg.fill('#obAge','29');await pg.fill('#obCm','182');await pg.fill('#obKg','82')
            if 'Cockpit öffnen' in await T('#ob'): break
            await tap('#obNext');await run(300)
        await tap('#obNext');await run(500);ok('eingerichtet',not await pg.is_visible('#ob'));kraft=0
        for i in range(N):
            tag=(dt.datetime(2027,3,5)+dt.timedelta(days=i));z=lambda h,m=0:dt.datetime(tag.year,tag.month,tag.day,h,m,tzinfo=TZ);k=tag.strftime('%Y-%m-%d')
            if i: await bis(z(7,5),wach=i%4!=1)
            if i%6==5: await pg.reload();await run(1800);await pg.wait_for_timeout(60)
            ok(f'{k} richtiger Tag',await J('today()')==k,await J('today()'));await J("location.hash='#heute'");await run(400)
            h=await T('#hHi');ok(f'{k} Gruß',('Frohe Ostern' if k in('2027-03-28','2027-03-29') else 'Guten Morgen') in h,h);d=await T('#hDate');ok(f'{k} Datum',str(tag.day)+'.' in d,d)
            ok(f'{k} neuer Tag ist leer',await J('day().food.length')==0 and not await J('day().rec') and await J('drunk(day())')==0,await J('day()'))
            # Morgen-Check
            await tap('[data-go=check]');await run(500);await tap('[data-tcm]');await run(500);await pg.fill('#fRhr',str(54+R.randrange(6)));await pg.fill('#fHrv',str(48+R.randrange(16)));await pg.fill('#fBt',f'22:{30+R.randrange(29)}');await pg.fill('#fWt',f'06:{20+R.randrange(30)}');await pg.fill('#fSl',f'7,{R.randrange(1,9)}')
            await pg.evaluate("a=>{for(const[i,v]of a){const e=document.getElementById(i);if(e)e.checked=v}}",[['j_alk',i%5==0],['j_spaet',i%7==0]]);await tap('#bRec');await run(400);r=await J('day().rec');ok(f'{k} Erholung',r and 1<=r<=99,(r,await T('#recMsg')))
            # Frühstück: am ersten Tag suchen, danach „wie gestern“
            await J("location.hash='#essen'");await run(300)
            if i==0 or not await pg.locator('[data-yes="Frühstück"]').count():
                ok(f'{k} „Wie gestern“ fehlt',i==0)
                for q,g in(('haferflocken','60'),('magerquark','250'),('banane','120')):
                    await tap('[data-go=search]');await run(900);await pg.fill('#q',q);await run(250);await tap('#results button[data-i="0"]');await run(100);await pg.fill('#aG',g);await tap('#aOk');await run(250)
            else: await tap('[data-yes="Frühstück"]');await run(300)
            ok(f'{k} Frühstück',await J("day().food.filter(f=>slot(f)==='Frühstück').length")==3,await J("day().food.map(f=>[f.n,slot(f)])"))
            for _ in range(3): await tap('[data-wa="250"]');await run(60)
            await bis(z(12,40));await J("addFood([{n:'Mittagsteller',g:100,src:'x',v:DB[0].v.map((x,j)=>j===0?1150:j===IX.prot?70:j===IX.fat?35:j===IX.carb?130:x)}],{quiet:true})");await run(100)
            # Training
            await bis(z(18,10));tr0=await J('day().trimp')
            if i%2==0:
                await J("location.hash='#training'");await run(200);await tap('#bWork');await run(200);typ=('lauf','kraft','yoga')[i//2%3];await pg.select_option('#wTyp',typ);await pg.fill('#wDur','45')
                if typ=='kraft': await pg.fill('#xN','Bankdrücken');await pg.fill('#xS','4');await pg.fill('#xR','8');await pg.fill('#xK',str(60+kraft*2.5).replace('.',','));kraft+=1
                await tap('#wOk');await run(300);w=await J('day().w');ok(f'{k} Training {typ}',len(w)==1 and w[0]['typ']==typ and w[0]['kc']>80 and await J('day().trimp')>tr0,w)
            await J("addFood([{n:'Abendteller',g:100,src:'x',v:DB[0].v.map((x,j)=>j===0?640:j===IX.prot?45:j===IX.fat?20:j===IX.carb?70:x)}],{quiet:true})");await run(100)
            # Pflege: alles antippen, was offen ist
            await J("location.hash='#heute'");await run(200)
            for x in await J("careNeed().map(q=>q[0])"):
                if x not in (await J('day().c||[]')): await tap(f'#hCare [data-c={x}]');await run(40)
            s=await J('careStreak()');ok(f'{k} Pflege-Serie',s==i+1,s)
            if i%2==0:
                await J("location.hash='#koerper'");await run(200);await pg.fill('#mKg',f'{82-i*.05+R.random()*.6-.3:.1f}'.replace('.',','));await tap('#mSave');await run(200);ok(f'{k} Gewicht',await J("S.body.log.at(-1).src")=='waage' or await J("S.body.log.at(-1).kg>70"),await J("S.body.log.at(-1)"))
            await bis(z(22,20));f=await J("[day().food.length,Math.round(totals(day()).t.kcal),drunk(day())]");ok(f'{k} Tagessumme',f[0]==5 and 2150<f[1]<2450 and f[2]>=750,f)
            if i%7==6 or i==N-1:
                for s in('heute','training','erholung','essen','koerper','koerperalter','verlauf','coach','mehr','daten','profil'):
                    await J(f"location.hash='#{s}'");await run(350);r=await pg.evaluate(BAD);ok(f'{k} {s}',not r,r)
            if i in(3,4,6): ok(f'{k} Lernphase',('Lernphase' in await J("(()=>{location.hash='#erholung';route();return document.getElementById('s-erholung').textContent})()"))==(i<4),i)
        # Bilanz
        n=await J("Object.values(S.days).filter(d=>d.food.length).length");ok('alle Tage da, keiner doppelt',n==N,n);td=await J("(()=>{const t=TD();return{v:t.v,use:t.use,ok:t.ok,se:t.se}})()");print('   echter Verbrauch:',td);ok('echter Verbrauch wird benutzt',N<30 or td['use'] and 2300<td['v']<3000,td)
        sn=await J("SNAP.list().then(l=>l.map(x=>[x.why,x.n]))");ok('wöchentliche Sicherung',N<9 or len(sn)>=1 and len([x for x in sn if x[0]=='auto'])<=2,sn);await J("location.hash='#heute'");await run(300);h=await T('#hHints');ok('Erinnerung an die Datensicherung',N<32 or 'Sichere deine Daten' in h,h)
        a=await J("(()=>{const a=ageModel();return[a.ba,a.have,a.sum]})()");print('   Körperalter:',a);ok('Körperalter',18<=a[0]<=40 and a[1]>=5,a);l=await J("lifts().map(o=>[o.n,o.l.length])");ok('Bankdrücken gesammelt',l==[['Bankdrücken',kraft]],(l,kraft))
        KAN="(()=>{const s=o=>Array.isArray(o)?o.map(s):o&&typeof o==='object'?Object.fromEntries(Object.keys(o).sort().map(k=>[k,s(o[k])])):o;return JSON.stringify(s([S.days,S.prof,S.body,S.recent,S.favs,S.care]))})()";v=await J(KAN);await pg.reload();await run(2500);await pg.wait_for_timeout(200);v2=await J(KAN);i=next((i for i in range(min(len(v),len(v2))) if v[i]!=v2[i]),-1);ok('nach Neustart unverändert',v==v2,(len(v),len(v2),v[max(i-120,0):i+80],v2[max(i-120,0):i+80]));docs=await pg.evaluate("PCDB.all('docs').then(a=>a.filter(x=>/^d-/.test(x[0])).length)");ok('großer Speicher vollständig',docs>=N,docs)
        ok('keine Seitenfehler',not [x for x in e if 'Failed to load' not in x],e[:4]);print(eng,N,'Tage | FEHLER:',bad);await b.close()
asyncio.run(main())
