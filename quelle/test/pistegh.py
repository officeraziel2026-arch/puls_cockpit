"""Piste und Armband: dasselbe Training vom Fitbit zählt nicht doppelt, der Puls je Abfahrt kommt nach dem Abgleich dazu."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from ghmock import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:600] if not c else '');(bad.append(n) if not c else None)
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);G=GHM();t=G.now.date()-dt.timedelta(days=1);T0=int(dt.datetime.combine(t,dt.time(9,0)).timestamp()*1000);ds=str(t)
        for h in('accounts.google.com','oauth2.googleapis.com','health.googleapis.com'): await c.route(f'https://{h}/**',G.route)
        # eigene Aufzeichnung: 9:00 bis 12:00, drei Abfahrten zu je 10 Minuten; das Armband meldet dasselbe als Snowboarden von 8:55 bis 12:05 und mittags einen Spaziergang
        ps=dict(v=1,t0=T0,t1=T0+3*3600000,top=61.2,tt=1900,dr=1500,up=1500,km=7.2,ri=1800,li=3600,hi=2100,lo=1600,gp=0,j=0,ja=0,sw=0,g=0,mo=0,src='live',r=[[1800+i*3600,600,600,500,2400,60,40,21,30,0,0,0] for i in range(3)],l=[[i*3600,900,500,0] for i in range(3)])
        G.ex=[x for x in G.ex if x['d']!=t]+[dict(name='board1',d=t,h=(8,55),dur=190*60,type='SNOWBOARDING',dn='Snowboarden',hr=121,kcal=1650,mm=None,z=[3000,3000,1500,60]),dict(name='geh1',d=t,h=(13,10),dur=1500,type='WALKING',dn='Gehen',hr=98,kcal=120,mm=1800000,z=[1500,0,0,0]),dict(name='board2',d=t-dt.timedelta(days=2),h=(10,0),dur=120*60,type='SNOWBOARDING',dn='Snowboarden',hr=118,kcal=900,mm=None,z=[3000,2000,500,0])]
        S=mkseed(days=6);S['days'][ds].update(w=[dict(id='pi1',t=T0,typ='snow',dur=30,avg=None,rpe=6,kc=260,tr=34,z=2,net=200,mv=[1800,0],ps=ps)],trimp=34,tk=200);await c.add_init_script(seed_js(S,"localStorage.setItem('pc.gh',JSON.stringify({cid:'123-abc.apps.googleusercontent.com',sec:'GOCSPX-geheim123',rt:'1//rt-test',id:'123'}))"))
        pg=await c.new_page();await pg.goto(URL);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);W=pg.wait_for_timeout
        async def until(js,ms=15000):
            for _ in range(ms//100):
                try:
                    if await J(js): return True
                except Exception: pass
                await W(100)
            return False
        ok('erster Abgleich',await until("GH.info().last>0"),await J('GH.info()'));await W(300);w=await J(f"day('{ds}').w");ok('Snowboarden vom Armband zählt nicht doppelt, der Spaziergang schon',sorted((x['typ'],bool(x.get('ps')),bool(x.get('gg'))) for x in w)==[('geh',False,True),('snow',True,False)],w);z=str(t-dt.timedelta(days=2));w=await J(f"day('{z}').w");ok('ohne eigene Aufzeichnung kommt es vom Armband',any(x['typ']=='snow' and x.get('gg') and x['dur']==120 for x in w),w)
        q=await J(f"day('{ds}').w.find(x=>x.ps).ps");ok('noch kein Puls: gemerkt, aber nichts erfunden','h' not in q and q['hn']==1 and G.min==1,[q.get('h'),q.get('hn')])
        # Armband hat abgeglichen
        G.puls=lambda x:140+x.minute%10 if 30<=x.minute<40 else 95;await J("GH.sync(true)");await until("!L.sy.busy&&day('%s').w.find(x=>x.ps).ps.h"%ds);await W(200);q=await J(f"day('{ds}').w.find(x=>x.ps).ps");ok('Puls je Abfahrt und beim Fahren',q.get('h') and 138<=q['h'][0]<=146 and q['h'][1]==158 and all(138<=r[12]<=146 and r[13]==158 for r in q['r']),[q.get('h'),q['r']])
        await J(f"pisteInfo('pi1','{ds}')");await W(400);x=await pg.inner_text('#sheetBox');ok('steht in der Ansicht','Puls beim Fahren' in x and 'höchstens 158' in x and 'keine Spur mehr' in x,x[:900]);await pg.tap('[data-rn="1"]');await W(80);ok('auch je Abfahrt','Puls Ø 14' in await pg.inner_text('#piX'),await pg.inner_text('#piX'))
        n=G.min;await J("GH.sync(true)");await until("!L.sy.busy&&Date.now()-GH.info().last<2500");await W(200);ok('danach keine unnötigen Abfragen',G.min==n,[n,G.min]);ok('immer noch nichts doppelt',len(await J(f"day('{ds}').w"))==2);ok('nichts gegen die Regeln der Schnittstelle',not G.bad,G.bad)
        # umgekehrt: erst kam das Training vom Armband, dann wird die Datei übernommen
        r=await J("(async()=>{const k=dayKey(3),d=day(k);const t=new Date(k+'T09:00').getTime();wAdd(d,{tr:1,z:1,dur:0,net:0,mv:[0,0]});const g=mkWork({id:'gX',t,typ:'snow',nm:'Snowboarden',gg:1,dur:120,avg:120,kc:900,rpe:4});(d.w??=[]).push(g);wAdd(d,g);const raw=[];let h=2000;for(let i=0;i<900;i++){h=i<300?2000:i<600?2000-(i-300):1700;raw.push([t+6e5+i*1000,47+i*(i>=300&&i<600?1e-4:0),10,h,i>=300&&i<600?11:0,5])}const n=d.w.length,id=await pisteKeep(pisteCalc(raw),{typ:'snow',rpe:5,src:'datei'});return[n,d.w.length,d.w.some(x=>x.id==='gX'),d.w.some(x=>x.ps),id[1]===k]})()");ok('Datei übernommen: der Eintrag vom Armband geht',r[1]==r[0] and not r[2] and r[3] and r[4],r)
        e=[x for x in e if 'Failed to load' not in x and 'access control' not in x];print(engine,'Seitenfehler:',e,'| FEHLER:',bad+(['Seitenfehler'] if e else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
