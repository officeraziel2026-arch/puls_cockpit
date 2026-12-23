"""Backup-Rundlauf: alles sichern, in eine leere App laden, vergleichen; dann über vorhandene Daten mischen."""
import asyncio,sys,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:700] if not c else '');(bad.append(n) if not c else None)
def diff(a,b,p=''):
    if type(a)!=type(b) and not(isinstance(a,(int,float)) and isinstance(b,(int,float))): return [f'{p}: {str(a)[:60]} != {str(b)[:60]}']
    if isinstance(a,dict):
        o=[]
        for k in set(a)|set(b):
            if k=='u' and p.count('.')<=2 and not isinstance(a.get(k),str): continue
            if k not in a: o.append(f'{p}.{k} neu: {str(b[k])[:60]}')
            elif k not in b: o.append(f'{p}.{k} fehlt: {str(a[k])[:60]}')
            else: o+=diff(a[k],b[k],p+'.'+k)
        return o
    if isinstance(a,list):
        if len(a)!=len(b): return [f'{p}: {len(a)} statt {len(b)} Einträge']
        return [x for i,(m,n) in enumerate(zip(a,b)) for x in diff(m,n,f'{p}[{i}]')]
    if isinstance(a,(int,float)) and not isinstance(a,bool): return [] if abs(a-b)<1e-6 else [f'{p}: {a} != {b}']
    return [] if a==b else [f'{p}: {str(a)[:60]} != {str(b)[:60]}']
async def main(eng):
    server();U='http://localhost:8765/test/'
    async with async_playwright() as p:
        b,c,e=await ctx(p,eng);await c.add_init_script(seed_js(mkseed(40)));pg=await c.new_page();await pg.goto(U);await pg.wait_for_timeout(1200);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        await J("""(()=>{const d=day();addSup(SUPS[0]);addSup(SUPS[2]);d.w.push({id:'wm1',t:Date.now(),typ:'kraft',dur:50,avg:null,rpe:7,kc:320,net:250,tr:40,z:2,mv:[3000,0],ex:[{n:'Kabelzug über Kreuz',s:3,r:12,kg:17.5,m:'brust'},{n:'Klimmzüge',s:4,r:8,kg:0}]});d.pm=[{t:Date.now(),hr:58,hv:44}];P().tel=27;P().cal=[1.1,1.2];S.body.log.push({t:Date.now(),kg:79.4,bf:17.8,w:85,n:38.5,h:null,lo:null,hi:null,src:'navy'});S.favs.push({id:'fav1',n:'Mein Frühstück',it:d.food.slice(0,2)});touch();touchProf();touchBody()})()""");await pg.wait_for_timeout(1500);await J('flush()')
        a=await J('JSON.parse(JSON.stringify(S))');txt=json.dumps(a,ensure_ascii=False);ok('Backup enthält keine Schlüssel','AQ.' not in txt and 'GOCSPX' not in txt and '"rt"' not in txt);await b.close()
        b,c,e2=await ctx(p,eng);pg=await c.new_page();await pg.goto(U);await pg.wait_for_timeout(1000);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);await pg.evaluate("t=>{window.__B=t;0}",txt);await J("(mergeBackup(JSON.parse(window.__B)),closeOb(),render(),flush())");await pg.wait_for_timeout(1500);await pg.reload();await pg.wait_for_timeout(1500)
        z=await J('JSON.parse(JSON.stringify(S))');leer=lambda s:{k:v for k,v in s['days'].items() if v.get('u')};d=diff(leer(a),leer(z),'days');ok('alle Tage gleich',not d,d[:12]);d=diff(a['prof'],z['prof'],'prof');ok('Profil gleich',not d,d[:12]);d=diff(a['body'],z['body'],'body');ok('Körperwerte gleich',not d,d[:12]);ok('Favoriten gleich',not diff(a.get('favs'),z.get('favs'),'favs'),diff(a.get('favs'),z.get('favs'),'favs')[:8])
        ok('Nahrungsergänzung mit Menge da',await J("day().food.filter(f=>f.src==='erg').length")==2);ok('Muskel der eigenen Übung da',await J("day().w.find(w=>w.id==='wm1')?.ex[0].m")=='brust',await J("day().w.map(w=>w.ex)"))
        # noch einmal laden: nichts doppelt
        n0=await J("[Object.keys(S.days).length,day().food.length,day().w.length,S.body.log.length,S.favs.length]");await pg.evaluate("t=>{window.__B=t;0}",txt);await J("(mergeBackup(JSON.parse(window.__B)),flush())");n1=await J("[Object.keys(S.days).length,day().food.length,day().w.length,S.body.log.length,S.favs.length]");ok('zweimal laden verdoppelt nichts',n0==n1,(n0,n1))
        # mischen: am neuen Gerät schon etwas eingetragen
        await J("(addFood([{...DB[5],g:100}]),flush())");n2=await J("day().food.length");await pg.evaluate("t=>{window.__B=t;0}",txt);await J("(mergeBackup(JSON.parse(window.__B)),flush())");ok('eigener neuer Eintrag bleibt beim Mischen',await J("day().food.length")==n2==n1[1]+1,(await J("day().food.length"),n2,n1))
        # Unsinn wird abgelehnt
        for t in('[]','{}','null','"x"','{"days":5}','{"prof":[]}'):
            r=await J(f"(()=>{{try{{mergeBackup(JSON.parse('{t}'));return'ok'}}catch(e){{return'nein'}}}})()");n=await J("Object.keys(S.days).length");ok(f'Unsinn {t} schadet nicht',n>=n1[0],(r,n))
        # Neuigkeiten: mehrere Fassungen am selben Tag, Ungelesenes bleibt, nichts doppelt
        r=await J("""(async()=>{const o=[],v0=window.__V__,N=NEWS.slice(),k=NEWS[0][0],neu=async(v,e)=>{window.__V__=v;if(e)NEWS.unshift(e);await verCheck();o.push(newsOf())};LS.set('pc.new','');LS.set('pc.v','x-1');LS.set('pc.nk',k);
          await neu('x-2');LS.set('pc.new','');await neu('x-3',[k+'b',['B']]);LS.set('pc.new','');await neu('x-4',[k+'c',['C']]);await neu('x-5',[k+'d',['D']]);LS.set('pc.new','');await neu('x-6');
          LS.set('pc.new','');LS.set('pc.nk','');LS.set('pc.v','2026.12.22-abc');NEWS.splice(0,99,...N);await neu(v0);LS.set('pc.new','');return o})()""")
        ok('Neuigkeiten bei mehreren Updates am Tag',r[:5]==[[],['B'],['C'],['D','C'],[]] and len(r[5])>=3,r)
        ok('keine Seitenfehler',not [x for x in e+e2 if 'Failed to load' not in x],e+e2);print(eng,'FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
