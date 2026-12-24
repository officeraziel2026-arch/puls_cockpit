"""Auf ihn zugeschnitten: Notizen für den Coach, was nicht auf den Teller kommt, eigene Merkmale, Gewohnheiten, Muster mit ehrlicher Statistik, Gewicht, Morgen- und Abend-Check, Wochenrückblick."""
import asyncio,sys,json,random,datetime as dt;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:700] if not c else '');(bad.append(n) if not c else None)
def seed(now,days=60):
    S=mkseed(days,today=now,kg=80,cm=182,age=29,goal=-250,pal=1.6);R=random.Random(3);ks=sorted(S['days'])
    for i,k in enumerate(ks):
        d=S['days'][k];wd=dt.date.fromisoformat(k).weekday();d['ra']=1;d['w']=[dict(id='k'+k,t=int(dt.datetime.fromisoformat(k+'T18:05').timestamp()*1000),typ='kraft',gg=1,nm='Krafttraining',dur=65,avg=118,kc=380,net=260,tr=30,z=1,mv=[1200,300])] if wd in(0,2,4) and k!=ks[-1] else []
        if i%4==1: d['sa']=[dict(i='s'+k,s='bhs',m=15)]
        d['j']=[x for x in ['alk','scr'] if R.random()<.25];d['bt']=(1380+R.randrange(120))%1440;d['wt']=400+R.randrange(50);d['st']=5000+R.randrange(6000)
    for i,k in enumerate(ks):
        d=S['days'][k];r=62+R.gauss(0,7);r-=17 if 'alk' in d['j'] else 0;d['rec']=max(5,min(98,round(r)));d['sl']=round(7.4-((d['bt']+720)%1440-720)/60*.8+R.gauss(0,.4),2)
    return S
async def auf(pg,run):
    for _ in range(60):
        await run(200);await pg.wait_for_timeout(40)
        if await pg.evaluate("()=>{try{return __T('L.up')===1}catch{return false}}"): break
    await run(1500)
async def main(engine):
    server()
    async with async_playwright() as p:
        now=dt.datetime(2026,12,28,8,20);b,c,e=await ctx(p,engine);S=seed(now);await c.add_init_script(seed_js(S,"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=now);pg=await c.new_page();await pg.goto(URL);run=c.clock.run_for;await auf(pg,run)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s)
        async def esc(): await pg.keyboard.press('Escape');await run(300);await pg.wait_for_timeout(150)
        # ----- Notizen, ganz ohne KI-Schlüssel
        ok('kein KI-Schlüssel im Test',await J('noKey()'));await J("location.hash='#coach'");await run(400)
        for q,w in [('Merk dir, dass ich abends trainiere.','Dass ich abends trainiere'),('merke dir bitte: kein Laktose','Kein Laktose'),('Bitte merk dir ich habe ein kaputtes Knie!','Ich habe ein kaputtes Knie'),('Kannst du dir merken, dass ich Plasma spende?','Dass ich Plasma spende'),('Notiere: Urlaub ab 14. Februar','Urlaub ab 14. Februar'),('Merke: abends kein Kaffee','Abends kein Kaffee')]:
            t=await J(f"merkT({json.dumps(q)})");ok('merkt sich: '+q[:28],f'„{w}“' in t,t)
        for q in ['Was soll ich heute essen?','Merkst du, dass ich müde bin?','Warum merke ich mir nichts?','Merkwürdig, mein Puls ist hoch','Notizen sind toll']: ok('keine Notiz: '+q[:24],await J(f"merkT({json.dumps(q)})")=='')
        n=await J('P().me.length');await J("ask('Merk dir, dass ich abends trainiere')");await run(300);t=await T('#chat');ok('im Chat bestätigt, nichts doppelt','Gemerkt' in t and await J('P().me.length')==n==6 and not await J('L.ctl'),t[-300:])
        cd=await J('coachData()');ok('Notizen gehen an den Coach',all(x in cd for x in ['Das hat Mika dir über sich gesagt: Dass ich abends trainiere |','Übliche Krafttage: Montag, Mittwoch, Freitag gegen 18 Uhr','Isst oft und eiweißreich: Magerquark']),cd[-1200:])
        ok('höchstens zwölf',await J("(()=>{const l=P().me;P().me=Array.from({length:12},(_,i)=>'Notiz '+i);const r=merkT('Merk dir noch eine');P().me=l;return r})()")=='Ich habe schon 12 Notizen. Lösch unter Mehr → Profil eine, dann ist wieder Platz.')
        await J("location.hash='#profil'");await run(500);t=await T('#meK');ok('Profil zeigt Notizen und Erkanntes','Dass ich abends trainiere' in t and 'Krafttraining meist Montag, Mittwoch und Freitag, gegen 18 Uhr' in t,t)
        await pg.locator('#meL [data-mx]').nth(1).tap();await run(100);ok('Notiz löschen',await J('P().me.length')==5);await pg.tap('#toastB');await run(100);ok('und zurück',await J('P().me[1]')=='Kein Laktose')
        await pg.fill('#meI','<b>x</b> Linkshänder');await pg.tap('#meF button');await run(100);ok('Text bleibt Text',await pg.locator('#meL b').count()==0 and '<b>x</b> Linkshänder' in await T('#meL'))
        # ----- Das esse ich nicht
        N=lambda l,no:J(f"(P().no={json.dumps(no)},{json.dumps(l)}.map(n=>noFood(DB.find(f=>f.n===n)||{{n,c:''}})))")
        ok('Fisch trifft auch Lachs und Thunfisch',await N(['Lachs gebraten','Thunfisch im eigenen Saft (Dose)','Magerquark'],'Fisch')==[True,True,False])
        ok('Reis trifft nicht die Preiselbeere',(rr:=await N(['Preiselbeeren','Milchreis','Reiswaffel'],'Reis'))==[False,True,True],rr);ok('Ei, Nüsse, Käse, mehrere',await N(['Ei gekocht','Haselnüsse','Mandeln','Frischkäse','Skyr','Eisbergsalat','Reis gekocht'],'Ei, Nüsse und Käse')==[True,True,True,True,False,False,False],await N(['Ei gekocht','Haselnüsse','Mandeln','Frischkäse','Skyr','Eisbergsalat','Reis gekocht'],'Ei, Nüsse und Käse'))
        ok('leer heißt nichts',await N(['Ei gekocht','Lachs gebraten'],' , ')==[False,False])
        await pg.fill('#pNo','Magerquark, Fisch');await pg.locator('#pNo').blur();await run(100);r=await J("[P().no,protPick().map(f=>f.n),srcFor('epa',250).map(o=>o.q.c),ownProt().map(f=>f.n)]");ok('Vorschläge ohne Magerquark und Fisch',r[0]=='Magerquark, Fisch' and r[1] and not any('quark' in x or 'Lachs' in x or 'Thunfisch' in x for x in r[1]) and 'Fisch' not in r[2] and 'Skyr' in r[3],r)
        ok('eigenes Essen zuerst',await J("(P().no='',protPick()[0].own===1&&protPick().length>8)"));ok('Eiweißquelle mit üblicher Portion',await J("ownProt().find(f=>f.n==='Magerquark').pg")==250)
        # ----- Muster
        r=await J("[permP([1,2,3,4],[5,6,7,8]),permP([1,5,3,7],[2,6,4,8]),permP([1,2,3,4],[5,6,7,8])]");ok('Zufallstest stimmt (genau 2/70 = 0,029) und ist immer gleich',abs(r[0]-2/70)<.012 and r[1]>.5 and r[0]==r[2],r)
        m=await J("mstL()");t={x['n']:x for x in m['l']};ok('Alkohol als deutlich erkannt',t['Alkohol']['lv']==2 and -24<t['Alkohol']['df']<-10,m);ok('Handy im Bett bleibt offen',t['Handy im Bett']['lv']<2,m)
        m=await J("mstL('sl')");x=[y for y in m['l'] if y['id']=='b'];ok('früh einschlafen bringt Schlaf',x and x[0]['lv']==2 and 20<x[0]['df']<75,m)
        f=await J("""(()=>{let bad=0,n=0;const D=S.days,ks=Object.keys(D),z=ks.map(k=>D[k].rec);let s=99;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<60;i++){for(const k of ks)D[k].rec=40+Math.round(r()*40);const l=mstL().l;if(l.some(x=>x.lv===2))bad++;n++}ks.forEach((k,i)=>D[k].rec=z[i]);return[bad,n]})()""");ok('reiner Zufall wird fast nie „deutlich“ (Fehlerquote unter 10 %)',f[0]/f[1]<=.1,f)
        await J("location.hash='#verlauf'");await run(500);t=await T('#mstC');ok('Karte erklärt sich','Alkohol: Erholung im Schnitt' in t and 'Punkte niedriger als sonst' in t and 'kein Beweis' in t,t);await pg.tap('[data-mz=sl]');await run(100);t=await T('#mstC');ok('Schlaf in Minuten','Minuten länger als sonst' in t and 'eingeschlafen' in t,t)
        ok('neuer Nutzer: Erklärung statt leerer Fläche',await J("(()=>{const D=S.days;S.days={};drawMst();const t=document.getElementById('ins').textContent;S.days=D;drawMst();return t.includes('Ab vier Tagen mit')})()"))
        # ----- eigene Merkmale
        await J("location.hash='#erholung'");await run(500);await J("L.recM=true;fillRec()");await pg.tap('.jxb');await run(300);await pg.fill('#jxI','Mittagsschlaf');await pg.tap('#jxF button');await pg.locator('#jxV [data-jv]').first.tap();await run(100);j=await J('P().jx');ok('zwei Merkmale mit Startdatum',[x['k'] for x in j]==['x1','x2'] and j[0]=={'k':'x1','n':'Mittagsschlaf','s':'2026-12-28'},j)
        await pg.locator('#jxU [data-jx]').nth(1).tap();await pg.fill('#jxI','Kalt geduscht');await pg.tap('#jxO');await run(400);j=await J('P().jx');ok('Schlüssel wird nie neu vergeben',[(x['k'],x.get('off')) for x in j]==[('x1',None),('x2',1),('x3',None)],j);t=await T('#jr');ok('steht im Formular','Mittagsschlaf' in t and 'Kalt geduscht' in t and 'Magnesium' not in t,t)
        await pg.check('#j_x1');await pg.tap('#bRec');await run(300);ok('gespeichert',await J("day().j")==['x1'],await J('day().j'));ok('zählt erst ab dem Tag, an dem es gefragt wurde',await J("(()=>{const t=mstF('rec',Object.keys(S.days)).find(x=>x[0]==='x1')[2],k=dayKey(5);return[t(S.days[k],null,k),t(day(),null,today())]})()")==[None,True])
        # ----- Gewicht
        await J("location.hash='#heute'");await run(400);await J("S.body.log=S.body.log.filter(x=>dk(x.t)!==today());touchBody();render()");await pg.tap('#hStat [data-go=kg]');await run(400);v=float((await pg.input_value('#kgI')).replace(',','.'));await pg.tap('[data-kgs="-"]');await pg.tap('[data-kgs="-"]');w=float((await pg.input_value('#kgI')).replace(',','.'));ok('Minus geht in Zehnteln',abs(v-w-.2)<1e-6 and await J("location.hash")=='#heute',[v,w])
        await pg.tap('#kgIO');await run(200);ok('gespeichert',await J('kgToday()')==w and await J('+P().kg')==w and 'Gespeichert' in await T('#kgB'),[await J('kgToday()'),w]);t=await T('#kgB');ok('Zieltermin genannt','erreichst du' in t and ('März' in t or 'Februar' in t or 'April' in t),t)
        await pg.tap('#toastB');await run(200);ok('rückgängig',await J('kgToday()') is None)
        await pg.fill('#kgI','60');await pg.tap('#kgIO');await run(100);ok('fragt bei großem Sprung nach','Stimmen 60,0 kg?' in await T('#kgIM') and await J('kgToday()') is None);await pg.tap('#kgIO');await run(100);ok('zweites Tippen speichert',await J('kgToday()')==60);await J("S.body.log.pop();P().kg=80;touchBody();TDc=null");await pg.fill('#kgI','abc');await pg.tap('#kgIO');ok('Unsinn abgelehnt','zwischen 20 und 350' in await T('#kgIM'));await esc()
        r=await J("(()=>{const l=S.body.log,g=S.body.goal,R=[];const mk=f=>{S.body.log=Array.from({length:8},(_,i)=>({t:Date.now()-(21-3*i)*864e5,kg:+(90+f*(i*3)).toFixed(2),bf:i?null:22,lo:null,hi:null,src:'manuell'}));S.body.u=Math.random();return kgZiel()};S.body.goal=15;R.push(mk(-.06),mk(0),mk(.05));S.body.goal=25;R.push(mk(-.06));S.body.log=l;S.body.goal=g;S.body.u=Date.now();return R})()")
        ok('Termin nur bei passendem Trend',r[0]['k'] and abs(r[0]['r']+.42)<.03 and not r[1]['k'] and not r[2]['k'] and r[3]['done'],r);wk=(dt.date.fromisoformat(r[0]['k'])-dt.date(2026,12,28)).days/7;ok('Termin nachgerechnet',abs(wk-r[0]['d']/r[0]['r'])<.2 and abs(r[0]['tk']-88.74*.78/.85)<.4,[wk,r[0]])
        # ----- Morgen-Check
        await J("delete day().j;day().c=[];touch();P().me=[];render()");t=await T('#qCk');ok('Knopf heißt morgens Morgen-Check','Morgen-Check' in t,t);await pg.tap('#qCk');await run(500);t=await T('#sheetBox');ok('Morgen-Check vollständig',all(x in t for x in ['Guten Morgen','Lutherbibel 1912','Was war gestern?','Mittagsschlaf','Gewicht','Gleich abhaken','Zähne morgens','Glas Wasser','Heute']),t)
        ok('Montag: gestern keine Trainings erfunden','Schon bekannt: Krafttraining' not in t,t);wa0=await J('day().wa||0');await pg.tap('[data-tj=alk]');await run(50);await pg.tap('[data-tc=zm]');await run(50);await pg.tap('[data-tc=wa]');await run(50);await pg.tap('[data-tc=wa]');await run(100)
        r=await J('[day().j,day().c,day().wa]');ok('alles sofort gespeichert',r==[['alk'],['zm'],wa0+500],[r,wa0]);ok('Haken sichtbar',await pg.get_attribute('[data-tj=alk]','aria-pressed')=='true' and await pg.get_attribute('[data-tc=zm]','aria-pressed')=='true')
        await pg.tap('[data-tcm]') if await pg.locator('[data-tcm]').count() else None
        await pg.tap('[data-tjx]');await run(400);ok('eigene Merkmale von hier','Eigene Merkmale' in await T('#sheetBox'));await pg.tap('#jxO');await run(400);ok('und zurück zum Check','Guten Morgen' in await T('#sheetBox') and await pg.get_attribute('[data-tj=alk]','aria-pressed')=='true')
        await pg.tap('#tcOk');await run(400);ok('fertig: geschlossen und gemerkt',await pg.is_hidden('#sheet') and await J('tcDone()') and 'i-check' in await pg.inner_html('#qCk'))
        ok('nichts angekreuzt heißt nichts gewesen',await J("(delete day().j,tcSheet('am'),document.getElementById('tcOk').click(),day().j)")==[]);await run(300)
        # Werte kommen, während das Fenster offen ist
        await J("S.days[today()].rec=null;delete S.days[today()].rec;tcSheet('am')");await run(300);t=await T('#tcB');ok('ohne Nachtwerte: klarer nächster Schritt','Noch keine Werte der Nacht' in t and 'Werte eintragen' in t,t);await J("day().rec=71;render()");await run(100);ok('neue Werte erscheinen von allein','71%' in (await T('#tcB')).replace(' ',''));await esc()
        await J("delete day().rec;tcSheet('am')");await run(300);await pg.tap('[data-tcm]');await run(500);ok('führt zum Formular',await J('location.hash')=='#erholung' and await pg.is_hidden('#sheet') and await pg.is_visible('#fRhr'));await J("day().rec=70;location.hash='#heute'");await run(400)
        # Vitamine
        await J("(()=>{const v=K.map(()=>0);v[IX.vC]=80;for(let i=1;i<5;i++)S.days[dayKey(i)].food.push({id:'e'+i,n:'Vitamine Test (1 Kapsel)',g:1,t:Date.now()-i*864e5,src:'erg',u:'Kapsel',v});tcSheet('am')})()");await run(300);t=await T('[data-tc=sup]');ok('üblicher Vitamin-Stack angeboten','Vitamine Test' in t,t);await pg.tap('[data-tc=sup]');await run(200);ok('ein Tipp trägt ihn ein',await J("day().food.filter(e=>e.src==='erg').length")==1 and await pg.get_attribute('[data-tc=sup]','aria-pressed')=='true');await pg.tap('#toastB');await run(200);ok('rückgängig',await J("day().food.filter(e=>e.src==='erg').length")==0);await esc()
        # ----- Wochenrückblick am Montag
        t=await T('#hWeek');ok('Montag: Rückblick',all(x in t for x in ['Deine Woche','21. bis 27. Dezember','Erholung','Schlaf','3× Kraft','Für diese Woche:']),t);await pg.tap('[data-go=wkok]');await run(200);ok('Alles klar räumt ihn weg',await T('#hWeek')=='' and await J("LS.get('pc.wr')")=='2026-12-21')
        ok('Gewicht wie im Trend',await J("(()=>{const s=wkSum('2026-12-21');return s.kg!=null&&s.kg<.1&&s.kg>-.6&&s.ks.length===7&&s.kr===3})()"),await J("wkSum('2026-12-21')"))
        F=await J("""(()=>{const b={sl:8,kr:3,pd:7,pn:7,eq:200,ca:7},f=x=>wkFok({...b,...x})[1];return[f({sl:5.5}),f({kr:1}),f({pn:2}),f({pd:2}),f({eq:90}),f({ca:1}),f({})]})()""");ok('ein Schwerpunkt, der passt',all(x in y for x,y in zip(['größter Hebel: im Schnitt 5 h 30','nur einmal','2 von 7 Tagen geschafft','nur an 2 Tagen','90 aktive Minuten','an 1 von 7','Genau so weiter'],F)),F)
        # ----- Tagesplan
        t=await J('planRules()');ok('kennt den üblichen Krafttag',any('Heute ist dein üblicher Krafttag, meist gegen 18 Uhr' in x['x'] for x in t['p']),t)
        ok('Neuladen behält alles',True);await J("P().me=['Linkes Knie schonen'];P().no='Pilze';touchProf()");await run(500);await pg.reload();await auf(pg,run);r=await J('[P().me,P().no,P().jx.length,S.days[today()].rec]');ok('Notizen, Abneigung, Merkmale überstehen Neuladen',r==[['Linkes Knie schonen'],'Pilze',3,70],r)
        r=await J("(()=>{const o=JSON.parse(JSON.stringify(S));const c=clean(o);return[c.prof.me,c.prof.no,c.prof.jx.length,clean({prof:{me:'x',no:5,jx:[{k:'zz',n:'a'},{k:'x9',n:'  '}]}}).prof]})()");ok('Sicherung behält sie, Unsinn fliegt raus',r[0]==['Linkes Knie schonen'] and r[1]=='Pilze' and r[2]==3 and r[3].get('jx')==[],r)
        await c.close()
        # ----- Abend, spät, nach Mitternacht, Mittwoch
        for z,h in ((dt.datetime(2026,12,29,20,15),'Abend'),(dt.datetime(2026,12,29,22,40),'spät'),(dt.datetime(2026,12,30,0,40),'nachts')):
            c=await b.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block',user_agent=UA);await c.add_init_script(seed_js(seed(z),"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=z);pg=await c.new_page();er=[];pg.on('pageerror',lambda x:er.append(str(x)[:300]));await pg.goto(URL);run=c.clock.run_for;await auf(pg,run)
            await J("(()=>{const d=day();d.w=[];d.c=[];if(new Date().getHours()<4)S.days[dayKey(1)].c=['zm','fl']})()");t=await T('#qCk');ok(h+': Knopf heißt Abend-Check','Abend-Check' in t,t);await J('tcSheet()');await run(400);t=await T('#sheetBox');ok(h+': Bilanz, Pflege, Schlaf',all(x in t for x in ['Guten Abend','Kalorien','Eiweiß','Trinken','Vor dem Schlafen','Zahnseide','Zähne abends','Abendpflege','Schlaf']),t)
            q=await J('planRules()')
            if h=='Abend': ok('morgen ist Krafttag','Morgen ist meist dein Krafttag' in t,t);ok('Bettzeit genannt','Uhr ins Bett, dann schaffst du' in t,t)
            if h=='spät': ok('schickt nicht mehr ins Training','Heute kein Training mehr' in str(q) and 'üblicher' not in str(q),q);ok('sagt, wie viel Schlaf noch drin ist','sind noch rund' in t,t)
            if h=='nachts':
                await pg.tap('[data-tc=za]');await pg.tap('[data-tc=pm]');await run(200);r=await J("[S.days['2026-12-29'].c,day().c]");ok('nach Mitternacht zählt es für gestern',sorted(r[0])==['fl','pm','za','zm'] and not r[1],r)
            ok(h+': Dienstag zeigt den Rückblick noch, Mittwoch nicht',(await T('#hWeek')!='')==(h!='nachts'),await T('#hWeek'));ok(h+': keine Fehler',not er and not await J('L.lastErr'),[er,await J('L.lastErr')]);await c.close()
        # ----- Spende mit Aufwandsentschädigung
        z=dt.datetime(2026,12,29,12,15);c=await b.new_context(viewport={'width':393,'height':852},is_mobile=True,has_touch=True,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block',user_agent=UA);await c.add_init_script(seed_js(seed(z),"localStorage.setItem('pc.v',window.__V__||'x')"));await c.clock.install(time=z);pg=await c.new_page();await pg.goto(URL);run=c.clock.run_for;await auf(pg,run);await J('spendeSheet()');await run(300);await pg.tap('#spO');await run(100);ok('ohne Betrag geht auch','eu' not in await J('day().sp'))
        await pg.fill('#spE','abc');await pg.tap('#spO');await run(100);ok('Unsinn beim Betrag','zwischen 0,50 und 500' in await T('#toastT'));await pg.fill('#spE','27,50');await pg.tap('#spO');await run(200);ok('Betrag gespeichert',(await J('day().sp'))['eu']==27.5);await J("(day(dayKey(5)).sp={a:'p',ml:850,eu:25},touch(dayKey(5)),spendeSheet())");await run(200);t=await T('#sheetBox');ok('Jahressumme','2026: 2× Plasma, zusammen 1,7 Liter und 52,50 €.' in t.replace('\xa0',' '),t[-900:]);await J("saveLocal()");ok('bleibt in der Sicherung',await J("clean(JSON.parse(JSON.stringify(S))).days[today()].sp.eu")==27.5);await c.close()
        print(engine,'Seitenfehler:',e,'| FEHLER:',bad+(['Seitenfehler'] if e else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
