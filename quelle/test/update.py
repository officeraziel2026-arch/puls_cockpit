"""Update wie im App Store: von der gestern ausgelieferten Fassung auf die neue, dann auf eine noch neuere. Kein Wert darf verloren gehen."""
import asyncio,sys,os,shutil,json,re;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;import hosts as H
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:600] if not c else '');(bad.append(n) if not c else None)
OLD=__import__('os').environ.get('ALT','/tmp/old_app/app/').rstrip('/')+'/';NEW=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))+'/app/';N2='/tmp/new2/';N3='/tmp/new3/'
ver=lambda d:re.search(r"__V__='([^']*)'",open(d+'index.html',encoding='utf-8').read()).group(1)
def mk(dst,v,stale=False):
    shutil.rmtree(dst,ignore_errors=True);shutil.copytree(NEW,dst);a=ver(NEW)
    if not stale:
        s=open(dst+'index.html',encoding='utf-8').read().replace(a,v);open(dst+'index.html','w',encoding='utf-8').write(s)
    s=open(dst+'sw.js',encoding='utf-8').read();assert a in s;open(dst+'sw.js','w',encoding='utf-8').write(s.replace(a,v))
DUMP="""async()=>{const open=()=>new Promise((r,j)=>{const q=indexedDB.open('pulscockpit');q.onsuccess=()=>r(q.result);q.onerror=()=>j(q.error)});const d=await open();const all=s=>new Promise(r=>{const o=d.transaction(s).objectStore(s),k=o.getAllKeys(),v=o.getAll();o.transaction.oncomplete=()=>r(k.result.map((x,i)=>[x,v.result[i]]))});const o={};for(const[k,v]of await all('docs'))o[k]=v;const ph=(await all('photos')).map(([k,v])=>[k,v.k,v.a.byteLength]),pr=await all('prods');d.close();const ls={};for(const k in localStorage)if(k.startsWith('pc.'))ls[k]=localStorage[k];return{docs:o,ph,pr,ls,v:window.__V__}}"""
def same(a,b,ign=()):
    d=[]
    for k in a:
        if k in ign: continue
        if json.dumps(a[k],sort_keys=True)!=json.dumps(b.get(k),sort_keys=True): d.append(k)
    return d
async def until(f,ms=15000,st=150):
    for _ in range(ms//st):
        try:
            if await f(): return True
        except Exception: pass
        await asyncio.sleep(st/1000)
    return False
async def main(eng,port):
    v2='2099.01.01-aaaaaa';v3='2099.02.02-bbbbbb'
    async with async_playwright() as p:
        s=H.serve('cf',port,OLD);U=f'http://localhost:{port}/';print('==',eng,ver(OLD),'->',ver(NEW))
        b,c,e=await ctx(p,eng,sw='allow',perms=[]);S=mkseed(400);S['care']=dict(prods=[dict(id='p1',n='Sonnencreme',area='haut',typ='sonnenschutz',lsf=50,act=[])],fh=[dict(t=1,f=dict(akne=1),sum='ok')],th=[],u=7);S['favs']=[dict(id='f1',n='Frühstück',it=S['days'][sorted(S['days'])[3]]['food'][:3])]
        S['ages']={k:33.1+i*.01 for i,k in enumerate(sorted(S['days'])[-60:])};pg=await c.new_page()
        await pg.route('**/seed',lambda r:r.fulfill(status=200,content_type='text/html',body='<p>x'));await pg.goto(U+'seed')
        await pg.evaluate("([s,k])=>{localStorage.setItem('pulscockpit.v1',s);for(const x in k)localStorage.setItem(x,k[x])}",[json.dumps(S,ensure_ascii=False),{'pc.key':'AQ.test-key-1234567890abcdef','pc.gh':json.dumps({'cid':'x.apps.googleusercontent.com','sec':'GOCSPX-abc','rt':'r1','at':'a1','ex':9e15,'last':4e12,'full':1}),'pc.chat':json.dumps([{'role':'user','content':'Hi'},{'role':'assistant','content':'Hallo'}]),'pc.keep':'1','pc.t0':'1','pc.bk':'99'}])
        await pg.goto(U);await until(lambda:pg.evaluate("caches.keys().then(async k=>k.length&&(await (await caches.open(k[0])).keys()).length>=11)"));await pg.wait_for_timeout(1500);await pg.reload();await pg.wait_for_timeout(900)
        await pg.evaluate("(async()=>{const a=new Uint8Array(200000).map((_,i)=>i%251).buffer;await PCDB.set('photos','body-1',{k:'body',t:1,a,y:'image/jpeg'});await PCDB.set('photos','body-2',{k:'body',t:2,a,y:'image/jpeg'});await PCDB.set('prods','4008400404127',{n:'Test',v:[1]})})()")
        n=await until(lambda:pg.evaluate("PCDB.all('docs').then(a=>a.length>=404)"),20000);A=await pg.evaluate(DUMP);ok('alte Fassung: 401 Tage im großen Speicher',n and len(A['docs'])==404,len(A['docs']));ok('alte Fassung läuft',A['v']==ver(OLD))
        # --- neue Fassung wird hochgeladen; die App ist offen
        s.RequestHandlerClass.root=NEW;await pg.reload();W=[]
        async def kommt():
            # neuere Fassungen laden das Update beim Öffnen von allein, die erste zeigt einen Hinweis zum Antippen
            w=await pg.evaluate(f"window.__V__==='{ver(NEW)}'?'von allein':!document.getElementById('toast').hidden&&/Neue Version/.test(document.getElementById('toastT').textContent)?'mit Hinweis':''")
            if w: W.append(w)
            return w
        got=await until(kommt,30000);ok('das Update kommt an',got);print('   Update',*W)
        if W==['mit Hinweis']: await pg.tap('#toastB')
        ok('neue Fassung läuft',await until(lambda:pg.evaluate(f"window.__V__==='{ver(NEW)}'"),20000),await pg.evaluate("window.__V__"));await pg.wait_for_timeout(2500);B=await pg.evaluate(DUMP);td=sorted(A['docs'])[-1] if 0 else max(k for k in A['docs'] if k.startswith('d-'))
        d=same(A['docs'],B['docs'],('profile',));ok('alle Tage, Körper und Pflege unverändert',not d,d[:5]);pa,pb=A['docs']['profile'],B['docs']['profile'];d=same(pa['prof'],pb['prof']);ok('Profil unverändert',not d,[d,pb['prof']]);ok('Favoriten, Verlauf Körperalter',pa['favs']==pb['favs'] and all(pb['ages'].get(k)==v for k,v in pa['ages'].items()));ok('Fotos und Produkte',A['ph']==B['ph'] and A['pr']==B['pr'],[A['ph'],B['ph']])
        d=[k for k in A['ls'] if k not in('pc.used','pc.v','pc.nk','pc.new','pc.ut') and A['ls'][k]!=B['ls'].get(k)];ok('Schlüssel, Google-Zugang, Gespräch, Einstellungen',not d,d);ok('Version gemerkt',B['ls'].get('pc.v')==ver(NEW))
        t=await pg.inner_text('#hHints');ok('„Neu in dieser Version“','Neu in dieser Version' in t,t);await pg.tap('[data-go=newok]');await pg.wait_for_timeout(200);ok('verschwindet nach Alles klar','Neu in dieser' not in await pg.inner_text('#hHints'))
        await pg.goto(U+'#daten');await pg.wait_for_timeout(700);t=await pg.inner_text('#snL');ok('Sicherung vor dem Update liegt bereit','vor dem Update, 401 Tage' in t,t)
        # --- Unglück: alles gelöscht, dann zurückgeholt
        await pg.tap('#bWipe');await pg.tap('#wipeYes');await pg.wait_for_timeout(200);await until(lambda:pg.evaluate("PCDB.all('docs').then(a=>a.length<10)"),20000);C=await pg.evaluate(DUMP);ok('Tagesdaten gelöscht',len([k for k in C['docs'] if k.startswith('d-')])<=1,len(C['docs']));await pg.wait_for_timeout(500);t=await pg.inner_text('#snL');ok('Sicherung vor dem Löschen','vor dem Löschen, 401 Tage' in t,t)
        b1=pg.locator('#snL li',has_text='vor dem Update').locator('button').first;await b1.tap();ok('fragt nach','Wirklich' in await b1.inner_text());await b1.tap();await until(lambda:pg.evaluate("/Wiederhergestellt/.test(document.getElementById('toastT').textContent)"),30000);D=await pg.evaluate(DUMP);d=same(A['docs'],D['docs'],('profile',));ok('Stand vollständig wiederhergestellt',not d and len([k for k in D['docs'] if k.startswith('d-')])==401,[len(D['docs']),d[:5]]);ok('Profil auch',not same(pa['prof'],D['docs']['profile']['prof']) and D['docs']['profile']['favs']==pa['favs'])
        await pg.reload();await pg.wait_for_timeout(1500);D2=await pg.evaluate(DUMP);ok('nach Neustart noch da',not same(A['docs'],D2['docs'],('profile',)))
        # --- nächstes Update: Anbieter liefert zuerst noch die alte Seite, dann die richtige; App lädt es beim Öffnen von allein
        mk(N2,v2,stale=True);s.RequestHandlerClass.root=N2;await pg.goto(U);await pg.wait_for_timeout(4000);ok('halb fertiges Hochladen wird nicht übernommen',await pg.evaluate("window.__V__")==ver(NEW) and not await pg.evaluate("!!window.__NEWSW__"))
        mk(N2,v2);await pg.evaluate("localStorage.removeItem('pc.ut')");await pg.close();pg=await c.new_page();await pg.goto(U);g=await until(lambda:pg.evaluate(f"window.__V__==='{v2}'"),25000);ok('Update beim Öffnen ganz von allein',g,await pg.evaluate("window.__V__"));await pg.wait_for_timeout(2000);F=await pg.evaluate(DUMP);ok('wieder alles da',not same(A['docs'],F['docs'],('profile',)) and F['ls'].get('pc.key')==A['ls']['pc.key'] and F['ph']==A['ph'])
        # --- mitten in der Benutzung: kein Neuladen, sondern ein Hinweis
        await pg.wait_for_timeout(800);await pg.tap('a[data-s=essen]');await pg.tap('#s-essen [data-go=search]');await pg.fill('#q','apf');mk(N3,v3);s.RequestHandlerClass.root=N3;await pg.evaluate("window.__REG__.update()");await until(lambda:pg.evaluate("!!window.__NEWSW__"),20000);await pg.wait_for_timeout(700);ok('beim Tippen wird nicht neu geladen',await pg.evaluate("window.__V__")==v2 and await pg.input_value('#q')=='apf');await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);await pg.tap('a[data-s=heute]');await pg.wait_for_timeout(300);t=await pg.inner_text('#hHints');ok('Hinweis bleibt auf Heute stehen','Neue Version ist da' in t,t);await pg.tap('[data-go=upd]');ok('per Tipp aktualisiert',await until(lambda:pg.evaluate(f"window.__V__==='{v3}'"),20000));await pg.wait_for_timeout(1500)
        G=await pg.evaluate(DUMP);ok('auch danach alles da',not same(A['docs'],G['docs'],('profile',)));await pg.goto(U+'#mehr');await pg.wait_for_timeout(400);await pg.tap('#mUpd');ok('Nach Update suchen: neueste Version',await until(lambda:pg.evaluate("/neueste Version/.test(document.getElementById('toastT').textContent)"),8000),await pg.evaluate("document.getElementById('toastT').textContent"))
        L=await pg.evaluate("PCDB.all('kv').then(a=>a.filter(x=>x[0].startsWith('snap-')).map(x=>[x[1].why,x[1].n,x[1].b.byteLength]))");print('   Sicherungen:',L);ok('je Art höchstens zwei Sicherungen',max([sum(1 for y in L if y[0]==x[0]) for x in L])<=2)
        print('   Seitenfehler:',[x for x in e if 'Failed to load' not in x and 'Could not connect' not in x and 'access control' not in x and 'Content Security' not in x][:5]);await b.close();s.shutdown()
if __name__=='__main__':
    a=sys.argv[1:] or ['chromium','webkit']
    for i,g in enumerate(a): asyncio.run(main(g,8840+i))
    print('FEHLER:',bad)
