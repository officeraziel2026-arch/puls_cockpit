"""Rechenwege gegen unabhängige Python-Rechnungen und veröffentlichte Beispiele."""
import asyncio,sys,math,random;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
import base;TURL='http://localhost:8765/test/'
bad=0
def chk(n,got,exp,tol=1e-6):
    global bad
    ok=(got==exp) if not isinstance(exp,(int,float)) or isinstance(exp,bool) else (got is not None and abs(got-exp)<=tol);bad+=not ok
    print(('ok  ' if ok else 'FEHLER'),n,'=',got if not isinstance(got,float) else round(got,4),'' if ok else f'erwartet {exp}')
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);await c.add_init_script(seed_js(mkseed(days=0)));pg=await c.new_page();await pg.goto(TURL);await pg.wait_for_timeout(900)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        P=lambda **k:J('Object.assign(P(),%s);BC=null;TDc=null;1'%json.dumps(k))
        # Energie
        await P(sex='m',age=30,kg=80,cm=180,vo2='',hrmax='',obs=0,pal=1.6,goal=0,tdee=0);await J("day().rhr=60;day().tk=0;1")
        chk('Mifflin Mann 30/80/180',await J('bmr()'),1780);await P(sex='f',kg=60,cm=165);chk('Mifflin Frau 30/60/165',await J('bmr()'),1320.25)
        await P(sex='m',age=35,kg=75,cm=178);chk('Tanaka 35',await J('tanaka()'),round(208-.7*35),.5);chk('Keytel Mann 150/75/35',await J('kcalMin(150)'),(-55.0969+.6309*150+.1988*75+.2017*35)/4.184,1e-6)
        await P(vo2=45);chk('Keytel mit VO2max',await J('kcalMin(150)'),(-95.7735+.634*150+.404*45+.394*75+.271*35)/4.184,1e-6);await P(vo2='')
        chk('Kalorienziel = PAL × Grundumsatz',await J('kcalTarget({tk:0})'),round((10*75+6.25*178-175+5)*1.6),1)
        # Körperfett
        n=lambda w,k,h:495/(1.0324-.19077*math.log10(w-k)+.15456*math.log10(h))-450;chk('Navy Mann 85/38/178',await J('navy(85,38,null,178)'),round(n(85,38,178),1),.05)
        await P(sex='f',cm=165);chk('Navy Frau 72/33/98/165',await J('navy(72,33,98,165)'),round(495/(1.29579-.35004*math.log10(72+98-33)+.221*math.log10(165))-450,1),.05);chk('RFM Frau 72/165',await J('rfm(72,165)'),round(76-20*165/72,1),.05)
        await P(sex='m',cm=178);chk('RFM Mann 85/178',await J('rfm(85,178)'),round(64-20*178/85,1),.05)
        # Belastung
        chk('TRIMP 60 Min bei 60 % HRR',await J('60*trX(.6)'),60*.6*.64*math.exp(1.92*.6),1e-6);chk('Belastung bei TRIMP 86',await J('strain(86)'),21*(1-math.exp(-1)),1e-9);chk('Belastung unter 21',await J('strain(5000)<=21'),True)
        await P(hrmax=190);w=await J("workCalc({dur:60,avg:138,typ:'lauf'})");chk('Training Ø138: TRIMP',w['tr'],60*.6*.64*math.exp(1.92*.6),1e-6);chk('intensiv ab 60 % HRR',w['mv'],[0,3600])
        z=await J("workCalc({dur:45,avg:140,zs:[600,1200,600,300]})");chk('TRIMP aus Zonensekunden',z['tr'],sum(s/60*x*.64*math.exp(1.92*x) for s,x in((600,.3),(1200,.5),(600,.72),(300,.9))),1e-6)
        # Kalorien ohne Puls: MET aus dem Compendium 2024 (Herrmann 2024), kcal/min = MET × 3,5 × kg / 200
        await P(sex='m',age=35,kg=80,cm=178,vo2='')
        for t,r,m in(('kraft',2,3.5),('kraft',5,5),('kraft',8,6),('kraft',10,6),('lauf',5,8.5),('lauf',8,11.8),('rad',5,7),('geh',5,4.8),('hiit',8,11),('schwimm',2,4.8),('ball',5,7),('yoga',3,2.3+.5/3),('sonst',5,5)): chk(f'kcal ohne Puls {t} {r}',await J("workCalc({dur:60,typ:'%s',rpe:%d}).kc"%(t,r)),round(m*3.5*80/200*60),1)
        g=6*3.5*80/200*60;bb=await J('dailyBase()');chk('Krafttraining mit hohem Puls: höchstens 6 MET',await J("workCalc({dur:60,typ:'kraft',avg:165}).kc"),round(g),1);u=await J("workCalc({dur:60,typ:'kraft',avg:130,kc:900})");chk('Uhr zeigt 900: Anzeige bleibt',u['kc'],900);chk('Uhr zeigt 900: zählt höchstens 6 MET',u['net'],g-60*bb/1440,1)
        chk('Krafttraining mit Ø 110: nach Anstrengung',await J("workCalc({dur:60,typ:'kraft',avg:110}).kc"),await J("(()=>{const x=(110-restHR())/(hrMax()-restHR()),q=(x-.27)/.036,m=q<5?3.5+1.5*(Math.max(q,2)-2)/3:5+(Math.min(q,8)-5)/3;return Math.round(m*3.5*80/200*60)})()"),1)
        chk('Laufen mit Puls bleibt bei Keytel',await J("workCalc({dur:60,typ:'lauf',avg:150}).kc"),round(await J('kcalMin(150)')*60),1)
        for w in ({'typ':'lauf','dur':30,'rpe':6,'t':5},{'typ':'kraft','dur':50,'rpe':7,'t':5,'ex':[{'n':'Kniebeuge','s':3,'r':8,'kg':80,'m':'quad'}]},{'typ':'rad','dur':40,'avg':130,'t':5,'nm':'Tour','km':14.2,'gg':1,'kc':400,'id':'g1'}): chk('Training übersteht Speichern: '+w['typ'],await J("(()=>{const a=JSON.parse(JSON.stringify(mkWork(%s))),b=JSON.parse(JSON.stringify(cleanWork(a)));return Object.keys(a).filter(k=>JSON.stringify(a[k])!==JSON.stringify(b[k]))})()"%json.dumps(w)),[])
        # HRV
        rr=[1000,1040,990,1020,1000,1060,1010,980,1030,1005]*3;d=[(b-a)**2 for a,b in zip(rr,rr[1:])];chk('RMSSD',await J('rmssd(%s)'%rr),math.sqrt(sum(d)/len(d)),1e-6);chk('RMSSD verwirft Ausreißer',await J('rmssd(%s)'%(rr[:15]+[2100]+rr[15:]))<60,True)
        # Erholung: genau im Mittel = 60
        r=await J("""(()=>{S.days={};for(let i=1;i<=20;i++)S.days[dayKey(i)]={...blank(),rhr:55+(i%3),hrv:50+(i%5),hm:'n',u:1};BC=null;const b=base();return[recov({hrv:Math.exp(b.hM),rhr:b.rM,sl:7.2},today(),'n'),recov({hrv:Math.exp(b.hM+b.hS),rhr:b.rM-b.rS,sl:8},today(),'n'),recov({hrv:Math.exp(b.hM-2*b.hS),rhr:b.rM+2*b.rS,sl:5},today(),'n'),b.nr,b.nh]})()""");chk('Erholung im Mittel',r[0],60);chk('Erholung +1 SD',r[1],80);chk('Erholung −2 SD, 5 h',r[2]<25,True);chk('Basis aus 20 Tagen',r[3:],[20,20])
        chk('Kamera-HRV nutzt eigene Basis',await J("base(today(),'k').nh"),0)
        # Schlafrhythmus
        chk('SRI bei immer gleichen Zeiten',await J("(()=>{for(let i=0;i<14;i++)S.days[dayKey(i)]={...blank(),bt:1380,wt:420,u:1};return sri()})()"),92,.6)
        s2=await J("(()=>{for(let i=0;i<14;i++)S.days[dayKey(i)]={...blank(),bt:i%2?1380:120,wt:i%2?420:600,u:1};return sri()})()");same=(24-6)/24*100;chk('SRI bei 3 h Wechsel',s2,-108+2*same,2)
        chk('SRI mit Bettzeit nach Mitternacht',await J("(()=>{for(let i=0;i<14;i++)S.days[dayKey(i)]={...blank(),bt:i%2?1430:10,wt:i%2?430:440,u:1};return Math.round(sri())})()"),await J("Math.round(-108+200*(1-(20+10)/1440))"),1)
        # Körperalter
        await J("S.days={};S.body.log=[];1");await P(sex='m',age=40,kg=72,cm=178,vo2='',ba={'reg':'2','sl':'8','steps':'8000','mod':'150','vig':'75','str':'40','rhr':'60'});vr=await J('vo2Ref()');chk('VO2-Mitte 40 J. (FRIEND, zwischen 42,4 und 37,8)',vr,40.1,.01);await P(vo2=vr);a=await J('(()=>{const a=ageModel();return[a.sum,a.have,a.ba]})()');chk('alle Werte am Ziel: ± 0 Jahre',a,[0,9,40])
        await P(vo2=vr+3.5);chk('+1 MET: Jahre',await J('ageModel().sum'),math.log(.88)/.085,1e-6);await P(vo2=vr,ba={'reg':'2','sl':'8','steps':'8000','mod':'150','vig':'75','str':'40','rhr':'80'});chk('Ruhepuls 80',await J('ageModel().sum'),math.log(1.13**2)/.085,1e-6)
        await P(ba={'reg':'2','sl':'5','steps':'8000','mod':'150','vig':'75','str':'40','rhr':'60'});chk('5 h Schlaf',await J('ageModel().sum'),math.log(1.06**2)/.085,1e-6);await P(kg=100);chk('BMI 31,6 kostet Jahre',await J('ageModel().R.at(-1).d'),5)
        # Referenzwerte (DGE, Stichproben)
        for sx,ag,k,v in(('m',30,'vC',110),('f',30,'vC',95),('m',30,'fe',11),('f',30,'fe',16),('f',55,'fe',14),('m',30,'zn',14),('f',30,'zn',8),('m',30,'mg',350),('f',30,'mg',300),('m',70,'vA',800),('m',30,'b1',1.2),('f',30,'b2',1.1),('m',60,'vK',80),('m',30,'id',150),('m',30,'b12',4),('m',30,'vD',20)): await P(sex=sx,age=ag);chk(f'DGE {k} {sx}{ag}',await J(f"refOf('{k}',2500)"),v)
        chk('Omega-3 ALA 0,5 % der Energie',await J("refOf('ala',2500)"),2500*.005/9,1e-9)
        # Echter Verbrauch
        await P(sex='m',age=30,kg=80,cm=180,tdee=1);v=await J("""(()=>{S.days={};S.body={log:[],goal:'',u:1};const f=DB.find(x=>x.n==='Haferflocken');for(let i=27;i>=1;i--){S.days[dayKey(i)]={...blank(),u:1,tk:200,food:[{id:'x'+i,n:'x',g:2300/f.v[0]*100,t:Date.now()-i*864e5,v:f.v}]};S.body.log.push({t:new Date(dayKey(i)+'T08:00').getTime(),kg:80+(i-27)*-.05*-1,bf:null,lo:null,hi:null,src:'waage'})}TDc=null;WTc=null;const t=TD();return{v:t.v,se:t.se,use:t.use,ok:t.ok,ek:kcalPerKg(),rate:t.rate,base:t.base}})()""");chk('Verbrauch: 2300 gegessen, −0,35 kg/Woche',v['v'],2300+.05*v['ek'],1);chk('wird benutzt',v['use'],True);chk('Alltag = Verbrauch − Training',v['base'],v['v']-200,40)
        # Gewichtstrend ohne Nachlauf
        t=await J("(()=>{const l=wTrend();return[l.at(-1).m-l.at(-1).kg,rateOf(l)]})()");chk('Trend hinkt nicht nach',t[0],0,.02);chk('Änderung pro Woche',t[1],-.35,.01)
        # Wasser
        await P(age=30,kg=75);chk('Wasser 75 kg',await J('waterGoal({w:[]})'),round((35*75-1190)/50)*50);chk('Wasser + 1 h Sport',await J('waterGoal({w:[{dur:60}]})'),round((35*75-1190+600)/50)*50)
        # Eiweiß
        await P(prot=1.6,kg=80,cm=180);chk('Eiweiß 1,6 × 80',await J('protTarget()'),128);await P(prot=.8,kg=110);chk('Eiweiß bei Übergewicht: Normalgewicht',await J('protTarget()'),round(.8*25*1.8**2))
        print('Seitenfehler',e,'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
