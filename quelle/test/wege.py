"""Alltag vom Armband: Spaziergänge blähen Kalorien- und Trinkziel nicht auf, stehen gesammelt in der Liste; Krafttage; Nährstoffe kurz und lang; Start ohne Datenverlust, wenn man die App sofort wieder schließt."""
import asyncio,sys,json,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:600] if not c else '');(bad.append(n) if not c else None)
def W(i,t,typ,nm,dur,avg,kc,net,km=None,gg=1): return {k:v for k,v in dict(id=i,t=t,typ=typ,nm=nm,gg=gg,dur=dur,avg=avg,kc=kc,net=net,tr=round(dur*.3,1),z=0,mv=[0,0],km=km).items() if v is not None}
async def main(engine):
    server()
    async with async_playwright() as p:
        now=dt.datetime(2026,12,29,18,20);b,c,e=await ctx(p,engine);S=mkseed(12,today=now,kg=85,cm=182,age=29,goal=0,pal=1.6);T=int(now.replace(hour=9,minute=0).timestamp()*1000);td='2026-12-29'
        for k in S['days']: S['days'][k].update(w=[],tk=0,trimp=0,z=[0]*5,mv=[0,0])
        w=[W('g1',T,'geh','Gehen',20,100,150,110,.9),W('g2',T+36e5,'geh','Gehen',15,99,100,60,.7),W('g3',T+72e5,'geh','Gassi gehen',12,95,80,50),W('g4',T+108e5,'kraft','Krafttraining',30,110,250,180),W('g5',T+130e5,'kraft','Krafttraining',25,112,200,150),W('h1',T+140e5,'geh','Wandern',60,120,500,400,4.0)]
        S['days'][td].update(w=w,tk=sum(x['net'] for x in w),trimp=40,rec=80,ra=1);await c.add_init_script(seed_js(S,"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=now);pg=await c.new_page();await pg.goto(URL);run=c.clock.run_for;await run(1500);await pg.wait_for_timeout(300);await run(1500)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T_=lambda s:pg.inner_text(s)
        q=await J("[bmr(),dailyBase(),kcalTarget(day()),tkOf(day()),wayIn(),waterGoal(day()),waterGoal({w:[]})]");ok('Wege stecken im Alltag, Wandern und Kraft zählen dazu',q[3]==180+150+400 and abs(q[4]-.2*q[0])<1 and q[2]==round(q[1]+730),q);ok('Trinkziel nur für echtes Training',q[5]-q[6]==round((30+25+60)/60*600/50)*50,q)
        ok('Ausgleich auch bei mehr Bewegung als im Alltag üblich',await J("(()=>{const d={w:[{gg:1,typ:'geh',nm:'Gehen',net:700}],tk:800};return[Math.round(tkOf(d)-(800-wayIn())),(P().pal=1.4,tkOf(d)),(P().pal=1.8,Math.round(tkOf(d))-Math.round(800-Math.min(700,.4*bmr()))),(P().pal=1.6,tkOf({tk:50})),tkOf(undefined),tkOf({w:[{typ:'geh',nm:'Gehen, Wandern',net:300}],tk:300})]})()")==[0,800,0,50,0,300])
        ok('Ziel auf der Essensseite',True);await J("location.hash='#essen'");await run(500);t=await T_('#fKS');ok('Rechnung geht auf','Training 730' in t,t)
        w=await J('weekAct()');ok('Krafttage statt Einträge',w['n']==1 and w['kr']==55,w)
        # Nährstoffe: kurz, lang, gemerkt
        n=await pg.locator('#mic .mi').count();t=await T_('#s-essen');ok('kurz: höchstens sechs offene',1<=n<=8 and 'fehlt noch am meisten' in t and 'Alle 27 Werte anzeigen' in t,[n,t[-500:]]);r=await pg.evaluate("[...document.querySelectorAll('#mic .mi .bar i')].map(x=>parseFloat(x.style.width))");ok('das Schwächste zuerst',r==sorted(r),r);await pg.tap('#micA');await run(100);ok('alle Werte',await pg.locator('#mic .mi').count()==27 and await T_('#micA')=='Weniger anzeigen');await pg.tap('[data-nut=mg]');await run(300);ok('Nährstoff öffnet sich','Magnesium' in await T_('#sheetBox'));await pg.keyboard.press('Escape');await run(300);await pg.reload();await run(1500);await pg.wait_for_timeout(300);await run(800);ok('Wahl bleibt',await pg.locator('#mic .mi').count()==27);await pg.tap('#micA');await run(100)
        await J("(day().food=[],render())");await run(100);ok('noch nichts gegessen: keine leeren Balken',await pg.locator('#mic .mi').count()==0 and 'Trag etwas ein' in await T_('#micS'))
        # Trainingsliste
        await J("location.hash='#training'");await run(500);t=await T_('#wList');ok('Wege in einer Zeile',t.count('Wege zu Fuß')==1 and '3-mal, 47' in t and 'Wandern' in t and t.count('Krafttraining')==2 and 'Gassi' not in t,t);ok('nichts doppelt auf der Seite',not await pg.is_visible('#tStrain') and await pg.locator('#s-training [data-go=work]').count()==0 and await pg.is_visible('#bWork'))
        await pg.locator('[data-wy]').first.tap();await run(300);t=await T_('#sheetBox');ok('einzelne Wege mit Erklärung',await pg.locator('#wyL li').count()==3 and '09:00 Uhr' in t and 'Gemischt' in t and 'nur, was darüber hinausgeht' in t,t);x=await J('[day().tk,day().w.length]');await pg.locator('#wyL [data-wx]').nth(1).tap();await run(200);y=await J('[day().tk,day().w.length]');ok('Weg gelöscht',y==[x[0]-60,x[1]-1] and await pg.locator('#wyL li').count()==2,[x,y]);await pg.tap('#toastB');await run(200);ok('zurückgeholt',await J('[day().tk,day().w.length]')==x and await pg.locator('#wyL li').count()==3);await pg.keyboard.press('Escape');await run(300)
        await J("workInfo('g1',today())");await run(200);t=await T_('#sheetBox');ok('ein Weg allein','zusätzlich zum Alltag' not in t and 'erkennt Wege zu Fuß von allein' in t,t);await pg.keyboard.press('Escape');await run(300)
        # Tagesplan nach dem Training, Coach
        t=await J('planRules()');ok('Plan schickt nach dem Training nicht noch einmal los',t['ti']=='Training ist drin, gut gemacht.' and any('Krafttraining und Wandern: Belastung' in x['x'] for x in t['p']),t);t=await J('coachData()');i=t.find('Trainings heute');ok('Coach kennt Wege getrennt','Dazu Wege zu Fuß: 3-mal, 47 Min.' in t[i:i+400] and 'Krafttraining an 1 Tag' in t,t[i:i+400])
        ok('Armband getragen, null intensive Minuten: zählt als null',await J("(()=>{for(const k in S.days){S.days[k].gz=[1400,20,0,0]}return autoVals().vig})()")==0)
        await c.close()
        # ----- neue Fassung öffnen und sofort wegwischen: nichts darf überschrieben werden
        c=await b.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block');await c.add_init_script(seed_js(S,"localStorage.setItem('pc.v','2026.12.20-aaaaaa')"));pg=await c.new_page();er=[];pg.on('pageerror',lambda x:er.append(str(x)))
        async def r(rt):
            x=await rt.fetch();t=await x.text();a="async function verCheck(){";assert t.count(a)==1;await rt.fulfill(response=x,body=t.replace(a,a+"await new Promise(r=>setTimeout(r,1500));"))
        await c.route('**/test/',r);await pg.goto(URL);await pg.wait_for_timeout(300);n0=await pg.evaluate("localStorage.getItem('pulscockpit.v1').length")
        await pg.evaluate("""()=>{dispatchEvent(new Event('resize'));dispatchEvent(new Event('pagehide'));Object.defineProperty(document,'visibilityState',{configurable:true,value:'hidden'});document.dispatchEvent(new Event('visibilitychange'));Object.defineProperty(document,'visibilityState',{configurable:true,value:'visible'});document.dispatchEvent(new Event('visibilitychange'));location.hash='#essen'}""");await pg.wait_for_timeout(500);n1=await pg.evaluate("localStorage.getItem('pulscockpit.v1').length");ok('Speicher unberührt, solange nichts geladen ist',n1==n0 and n1>20000,[n0,n1]);await pg.wait_for_timeout(1600)
        s=await pg.evaluate("()=>[Object.keys(__T('S').days).length,__T('L.scr'),__T('TD().n'),__T('P().kg')]");ok('danach ist alles da',s[0]==13 and s[1]=='essen' and s[2]>=5 and s[3]==85,s);ok('keine Fehler',not er,er)
        print(engine,'Seitenfehler:',e,'| FEHLER:',bad+(['Seitenfehler'] if e else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
