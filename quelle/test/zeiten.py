"""Uhrzeiten, Datumswechsel und Profile quer durch: überall Seiten zeichnen und nach Unsinn suchen."""
import asyncio,sys,json,random,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
bad=[];eng=sys.argv[1] if len(sys.argv)>1 else 'chromium'
def ok(n,c,x=''): 
    if not c: print('FEHLER',n,str(x)[:500]);bad.append(n)
SC=['heute','training','erholung','essen','koerper','koerperalter','verlauf','coach','mehr','profil','daten','methoden']
BAD="""()=>{const o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,[hidden],template'))continue;const t=n.textContent;if(/\\bNaN\\b|undefined|\\bnull\\b|Infinity|\\[object|∞|Invalid Date/.test(t))o.push(t.trim().slice(0,90))}for(const e of document.querySelectorAll('[style*=NaN],[d*=NaN],[points*=NaN],[width*=NaN],[cx*=NaN],[style*=undefined]'))o.push('Attribut '+e.outerHTML.slice(0,90));return o}"""
T=[dt.datetime(2026,12,31,23,59),dt.datetime(2027,1,1,0,1),dt.datetime(2027,1,1,4,30),dt.datetime(2027,2,28,12,0),dt.datetime(2028,2,29,9,0),dt.datetime(2027,3,28,1,59),dt.datetime(2027,3,28,3,1),dt.datetime(2027,5,1,6,0),dt.datetime(2027,7,15,14,0),dt.datetime(2027,10,31,1,30),dt.datetime(2027,10,31,22,0),dt.datetime(2027,11,11,11,11),dt.datetime(2030,6,1,18,30)]
async def main():
    server();v0=set()
    async with async_playwright() as p:
        for t in T:
            b,c,e=await ctx(p,eng);await c.clock.install(time=t);await c.add_init_script(seed_js(mkseed(days=35,today=t)));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await c.clock.run_for(1500);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);k=t.strftime('%Y-%m-%d')
            ok(f'{t} Tag',await J('today()')==k,await J('today()'));ok(f'{t} Vortag',await J('dayKey(1)')==(t-dt.timedelta(days=1)).strftime('%Y-%m-%d'),await J('dayKey(1)'))
            for s in SC:
                await J(f"location.hash='#{s}'");await c.clock.run_for(500);r=await pg.evaluate(BAD);ok(f'{t} {s}',not r,r)
            h=await pg.inner_text('#hDate') if False else await J("(()=>{location.hash='#heute';route();return document.querySelector('#hDate').textContent+'|'+document.querySelector('#s-heute h1').textContent})()");g=h.split('|')[1];H=t.hour;fr={(1,1):'Frohes neues Jahr',(3,28):'Frohe Ostern' if t.year==2027 else ''}.get((t.month,t.day));ok(f'{t} Gruß',(fr if fr else 'Gute Nacht' if H<5 else 'Guten Morgen' if H<11 else 'Guten Tag' if H<18 else 'Guten Abend') in g,g)
            pl=await J('planRules()');ok(f'{t} Plan',len(pl['p'])>=1 and all(len(x['x'])>8 for x in pl['p']),pl);ok(f'{t} ohne Fehler',not [x for x in e if 'Failed to load' not in x],e);await b.close()
        # Vers: 366 Tage, jeden Tag einer, keine leeren
        b,c,e=await ctx(p,eng);await c.add_init_script(seed_js(mkseed(5)));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(900);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        V=await J("(()=>{const o=[];for(let i=0;i<1500;i++){const t=new Date(2026,11,20+i,12);o.push([t.getFullYear()+'-'+(t.getMonth()+1)+'-'+t.getDate(),...verseOf(t),fest(t)??-1])}return o})()")
        F={k:n for k,n,*_ in V if n!='Vers des Tages'};soll={'2026-12-24':'Heiligabend','2026-12-25':'1. Weihnachtstag','2026-12-26':'2. Weihnachtstag','2026-12-31':'Silvester','2027-1-1':'Neujahr','2027-3-26':'Karfreitag','2027-3-28':'Ostersonntag','2027-3-29':'Ostermontag','2027-5-16':'Pfingstsonntag','2027-11-28':'1. Advent','2028-4-16':'Ostersonntag','2028-6-4':'Pfingstsonntag','2028-12-3':'1. Advent','2029-4-1':'Ostersonntag','2030-4-21':'Ostersonntag'}
        for k,n in soll.items(): ok('Festtag '+k,F.get(k)==n,F.get(k))
        ok('10 Festtage im Jahr',sum(k.startswith('2027-') for k in F)==10,[k for k in F if k.startswith('2027-')]);r=[x[2] for x in V if x[4]<0];ok('ein Jahr ohne Wiederholung',all(len(set(r[i:i+365]))==365 for i in range(0,len(r)-365,30)));ok('jeder Tag hat einen Vers',all(len(x[3])>20 and x[3][-1] in '.!?“' and x[2] for x in V))
        await J("location.hash='#heute'");await pg.wait_for_timeout(300);await pg.evaluate("Object.defineProperty(navigator,'share',{value:o=>{window.__sh=o.text;return Promise.resolve()},configurable:true})");await pg.tap('.vsh');await pg.wait_for_timeout(100);t=await pg.evaluate('window.__sh');v=await J('verseOf()');ok('Vers teilen',t==v[2]+'\n'+v[1]+', Lutherbibel 1912',t)
        # Profile
        R=random.Random(5);n=0
        for i in range(160):
            a=R.choice([14,15,17,18,19,24,25,30,50,51,64,65,70,80,99]);cm=R.choice([120,140,150,165,178,190,210,230]);kg=R.choice([30,40,52,65,80,100,140,200,250]);sx=R.choice('mf');go=R.choice([-250,-500,0,300]);pal=R.choice([1.4,1.6,1.8]);pr=R.choice([.8,1.6,2.2])
            q=await J(f"(()=>{{Object.assign(P(),{{age:{a},cm:{cm},kg:{kg},sex:'{sx}',goal:{go},pal:{pal},prot:{pr},set:1,tdee:0}});BC=null;TDc=null;render();const am=ageModel();return{{t:kcalTarget({{tk:0}}),b:bmr(),p:protTarget(),w:waterGoal({{w:[]}}),h:hrMax(),ba:am.ba,refs:REFS.map(r=>refOf(r[0],kcalTarget({{tk:0}}))),v2:vo2Ref()}}}})()")
            zf=lambda x:isinstance(x,(int,float)) and x==x and abs(x)<1e6
            ok(f'Profil {a}/{cm}/{kg}/{sx}',all(zf(q[k]) for k in('t','b','p','w','h','ba','v2')) and all(zf(x) and x>0 for x in q['refs']),q);ok(f'nie unter Grundumsatz {a}/{cm}/{kg}/{sx}/{go}',q['t']>=q['b']-1 or q['b']<0,(q['t'],q['b']));ok(f'Eiweiß sinnvoll {kg}/{cm}',20<=q['p']<=320,q['p']);ok('Wasser sinnvoll',800<=q['w']<=4500,q['w'])
            if i%8==0:
                for s in('heute','training','essen','koerper','koerperalter','profil'):
                    await J(f"location.hash='#{s}'");await pg.wait_for_timeout(40);r=await pg.evaluate(BAD);ok(f'Profil {a}/{cm}/{kg}/{sx} {s}',not r,r)
            n+=1
        ok('Profile ohne Fehler',not [x for x in e if 'Failed to load' not in x],e[:3]);print(eng,'geprüft:',len(T),'Zeitpunkte,',n,'Profile | FEHLER:',bad);await b.close()
asyncio.run(main())
