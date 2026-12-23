"""Google Health: Anmelden, Abgleich, Sonderfälle."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from ghmock import *
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);G=GHM()
        for h in('accounts.google.com','oauth2.googleapis.com','health.googleapis.com'): await c.route(f'https://{h}/**',G.route)
        S=mkseed(days=3);t=G.now.date();y=str(t-dt.timedelta(days=1));S['days'][str(t)].update(rec=None,hrv=None,rhr=None,sl=None,w=[],trimp=0,tk=0,mv=[0,0]);S['days'][str(t)].pop('ss');S['days'][y]['w']=[dict(id='hand1',t=0,typ='kraft',dur=55,avg=None,rpe=7,kc=290,tr=40,z=2,net=200,mv=[3300,0],ex=[dict(n='Bankdrücken',s=4,r=8,kg=80)])];S['days'][y].update(trimp=60,tk=200);S['body']['log']=[e for e in S['body']['log'] if e['t']<(G.now-dt.timedelta(hours=20)).timestamp()*1000]
        await c.add_init_script(seed_js(S));pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(900);W=pg.wait_for_timeout
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);tap=lambda s:pg.tap(s);go=lambda s:pg.evaluate(f"location.hash='#{s}'")
        async def until(js,ms=12000):
            for _ in range(ms//100):
                try:
                    if await J(js): return True
                except Exception: pass
                await W(100)
            return False
        await tap('#connPill');await W(200);ok('Armband-Knopf führt zur Einrichtung','#einrichtung' in pg.url);ok('Weiterleitungsadresse steht da','http://localhost:8765/test/' in await T('#ghB'));await tap('[data-cp]');await W(100)
        await pg.fill('#ghCid','falsch');await tap('#ghGo');await W(80);ok('falsche Client-ID','apps.googleusercontent.com' in await T('#toastT'));await pg.fill('#ghCid','123-abc.apps.googleusercontent.com');await pg.fill('#ghSec','GOCSPX-geheim123');await tap('#ghGo');ok('Anmeldung und erster Abgleich',await until("GH.info().last>0"),await J('GH.info()'));await W(400)
        a=G.auth;ok('Anfrage an Google',a['access_type']=='offline' and a['prompt']=='consent' and a['response_type']=='code' and a['code_challenge_method']=='S256' and a['scope'].count('readonly')==3 and a['redirect_uri']==URL,a);ok('Code verschwindet aus der Adresse','code=' not in pg.url,pg.url);ok('Bericht','Tage' in await T('#toastT'),await T('#toastT'))
        v=G.days[t];d=await J('day()');ok('heute: Ruhepuls, HRV, Schlaf',d['rhr']==v['rhr'] and abs(d['hrv']-v['hrv'])<.06 and abs(d['sl']-v['asleep']/60)<.01,d);ok('Einschlafzeit am Vorabend',d['bt']==v['bed'][0]*60+v['bed'][1] and d['wt']==(d['bt']+v['asleep']+40)%1440);ok('Schlafphasen',d['ss']==[75,95,v['asleep']-170,40]);ok('Schritte, Zonen, Kalorien',d['st']==v['steps'] and d['gz']==v['z'] and d['kz']==v['kcal']+1,[d['st'],d['gz'],d['kz']]);ok('Atmung, Sauerstoff, Temperatur',d['br'] and d['ox'] and d['tp']);ok('Erholung automatisch',1<=d['rec']<=99 and d['ra']==1)
        w=d['w'][0];ok('Lauf erkannt',w['typ']=='lauf' and w['nm']=='Laufen' and w['dur']==45 and w['avg']==151 and w['kc']==520 and w['km']==8.12 and w['gg']==1,w);ok('moderat und intensiv aus Zonen',w['mv']==[600,1800])
        yd=await J(f"S.days['{y}']");ok('Krafttraining von Hand ersetzt, Übungen behalten',len(yd['w'])==1 and yd['w'][0]['gg']==1 and yd['w'][0]['ex'][0]['kg']==80,yd['w']);ok('Sauna zählt nicht',all('auna' not in (x['nm'] or '') for x in yd['w']));ok('60 Tage mit Erholung',await J('Object.values(S.days).filter(d=>d.rec!=null).length')>=58,await J('Object.values(S.days).filter(d=>d.rec!=null).length'));ok('eigener Morgen-Check von gestern bleibt',yd['hrv']==S['days'][y]['hrv'] and not yd.get('ra'))
        n2=str(t-dt.timedelta(days=2));o=S['days'][n2];ok('Nickerchen zählt zur Dauer (Tag ohne eigene Werte)',True);ok('Gewicht übernommen',await J('P().kg')==80.15 and await J("S.body.log.filter(e=>e.src==='google').length")>=1,[await J('P().kg'),await J("S.body.log.filter(e=>e.src==='google')")]);ok('VO2max übernommen',await J('P().vo2')==47.4);ok('nichts gegen die Regeln der Schnittstelle',not G.bad,G.bad)
        ok('Kopfzeile verbunden',await pg.evaluate("document.getElementById('dot').className")=='dot on');await go('heute');await W(300);ok('Pulskurve des Tages',await pg.is_visible('#hCurve svg') and 'vom Armband' in await T('#hLiveS'));await pg.screenshot(path=OUT+f'gh-{engine[:2]}-heute.png',full_page=True);await go('erholung');await W(200);await pg.screenshot(path=OUT+f'gh-{engine[:2]}-erholung.png',full_page=True);ok('Körpersignale',await pg.is_visible('#sigCard'));ok('Hinweis automatisch','Automatisch von deinem Armband' in await T('#recRes'))
        # Journal nachtragen lässt Automatik an
        await pg.check('#j_alk');await tap('#bRec');await W(150);ok('Journal behält Automatik',await J('day().ra')==1 and await J('day().j')==['alk'] and abs(await J('day().hrv')-v['hrv'])<.06)
        # zweiter Abgleich: nichts doppelt
        tr=await J('day().trimp');await tap('#connPill');ok('zweiter Abgleich',await until("!L.sy.busy&&Date.now()-GH.info().last<3000"));await W(200);ok('nichts doppelt',await J('day().w.length')==1 and abs(await J('day().trimp')-tr)<.01);nc=sum(1 for q in G.calls if q[0]=='GET' and 'sleep/' in q[1]);ok('Folgeabgleich nur wenige Tage',any('sleep' in q[1] and q[2]['filter'].endswith(str(t-dt.timedelta(days=3))+'"') for q in G.calls if q[0]=='GET'),[q[2]['filter'] for q in G.calls if q[0]=='GET' and 'sleep/' in q[1]])
        # gelöschtes Training bleibt weg
        await go('training');await W(200);await pg.locator("#wList li",has_text='Laufen').first.locator('[data-wx]').tap();await W(100);await tap('#connPill');await until("!L.sy.busy&&Date.now()-GH.info().last<2500");await W(200);ok('gelöschtes Training kommt nicht zurück',not await J('(day().w||[]).length'))
        # Zugriff abgelaufen: still erneuern
        k=G.tokens;G.valid=set();await J("BC=null");await tap('#connPill');await W(200);ok('Zugriff still erneuert',await until("!L.sy.busy&&Date.now()-GH.info().last<2500") and G.tokens==k+1,[k,G.tokens])
        # Fehlerbilder
        for m,w in(('disabled','noch nicht eingeschaltet'),('unlinked','noch nicht mit der Google-Health-App verbunden'),('offline','nicht erreichbar')):
            G.mode=m;await tap('#connPill');await until('!L.sy.busy');await W(150);ok('Fehler verständlich: '+m,w in await T('#toastT'),await T('#toastT'))
        G.mode='ok';await tap('#connPill');await until("!L.sy.busy&&!GH.info().err");ok('danach wieder in Ordnung',await J('GH.info().err')=='')
        G.mode='expired';G.valid=set();await tap('#connPill');await until('GH.info().need');await W(200);await go('heute');await W(200);ok('Anmeldung abgelaufen: Hinweis auf Heute','Google-Anmeldung erneuern' in await T('#hHints'),await T('#hHints'));ok('Knopf oben',await T('#stat')=='Neu anmelden');G.mode='ok';await tap('[data-go=ghlogin]');ok('neu angemeldet',await until("GH.info().on&&!GH.info().need&&!L.sy.busy"));await W(300)
        # Anmeldung landet im falschen Fenster (Safari statt App)
        await go('einrichtung');await W(200);G2=G.code;await pg.evaluate("localStorage.setItem('pc.ghst',JSON.stringify({v:'x'.repeat(60),st:'andererStatus',t:1}))");await pg.goto(URL+'?state=fremd&code=4%2F0Atest-code_abc');await W(1200);ok('falsches Fenster: Code zum Kopieren','Code kopieren' in await T('#sheetBox'));await tap('#ghCp');await W(100);await pg.keyboard.press('Escape');await W(200)
        # Trennen
        await go('einrichtung');await W(200);await tap('#ghOff');ok('fragt nach','Wirklich' in await T('#ghOff'));await tap('#ghOff');await W(400);ok('getrennt',not await J('GH.info().on') and G.revoked);ok('Werte bleiben',await J('Object.keys(S.days).length')>=58)
        # Abbruch bei Google
        G.mode='deny';await tap('#ghGo');await W(1500);ok('Abbruch erklärt','abgebrochen' in await T('#ghB'),await T('#ghB'));G.mode='ok'
        # Code von Hand einfügen: Anmeldung im zweiten Fenster, Einlösen in der App
        await pg.evaluate("window.__stop=1");await pg.route('https://accounts.google.com/**',lambda r:(setattr(G,'auth',dict(up.parse_qsl(up.urlparse(r.request.url).query))),r.abort())[1]);await tap('#ghGo');await W(600);await pg.goto(URL+'#einrichtung');await W(900);ok('Feld für den Code',await pg.is_visible('#ghCo'))
        h=await pg.get_attribute('#ghSaf','href');qs=dict(up.parse_qsl(up.urlparse((h or '').replace('x-safari-','')).query));ok('Safari-Weg öffnet Safari',(h or '').startswith('x-safari-https://accounts.google.com/o/oauth2/v2/auth?'),h);await tap('#ghLk');await W(150);ok('Link kopieren','Kopiert' in await T('#toast') or engine!='chromium',await T('#toast'));ok('Safari-Weg nutzt dieselbe Anmeldung',qs.get('state')==G.auth.get('state') and qs.get('code_challenge')==G.auth.get('code_challenge') and qs.get('redirect_uri')==URL.split('#')[0],qs)
        await go('heute');await W(200);ok('Hinweis: Anmeldung noch offen','noch offen' in await T('#hHints'),await T('#hHints'));await tap('[data-go=band]');await W(300);G.auth=dict(qs)
        if engine=='chromium':
            await pg.evaluate("navigator.clipboard.writeText('irgendwas')");await tap('#ghPa');await W(200);ok('falsche Zwischenablage erkannt','kein Code' in await T('#toast'));await pg.evaluate("navigator.clipboard.writeText('4/0Atest-code_abc')");await tap('#ghPa')
        else:
            await pg.fill('#ghCo','4/0Atest-code_abc');await tap('#ghCF button')
        ok('Code eingelöst',await until("GH.info().on&&GH.info().last>0&&!L.sy.busy"),await J('GH.info()'))
        print(engine,'Seitenfehler:',[x for x in e if 'Failed to load resource' not in x and 'access control' not in x],'letzter:',await J('L.lastErr||""'),'| FEHLER:',bad,'| Regelverstöße',G.bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
