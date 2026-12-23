"""Fremde Texte (Backup, KI, Produktdatenbank, Google) dürfen nie als HTML in der Seite landen."""
import asyncio,sys,json,re;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from ghmock import *
bad=[];eng=sys.argv[1] if len(sys.argv)>1 else 'chromium'
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:400] if not c else '');(bad.append(n) if not c else None)
X='"\'><i class=inj>x';H='<i class=inj>'
def gift(o,k=''):
    """jeden freien Text im Datenbestand durch HTML ersetzen"""
    if isinstance(o,dict): return {a:gift(v,a) for a,v in o.items()}
    if isinstance(o,list): return [gift(v,k) for v in o]
    if isinstance(o,str) and k not in('typ','sex','hm','src','area','sl','vita','sic','j','c','k','m','b','goal'): return X+(o[:20] if k!='id' else o)
    return o
SEHEN="()=>[...document.querySelectorAll('.inj')].slice(0,4).map(e=>{let p=e.parentElement,s=[];for(let i=0;i<4&&p;i++,p=p.parentElement)s.push(p.tagName+(p.id?'#'+p.id:'')+(p.className&&typeof p.className==='string'?'.'+p.className:''));return s.join(' < ')})"
async def main():
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,eng);ai=AI();of=OFF();await c.route('https://generativelanguage.googleapis.com/**',ai.route)
        async def off(r):
            J=lambda o:r.fulfill(status=200,headers=CORS,content_type='application/json',body=json.dumps(o));h=dict(code='4002334113032',product_name=X+'Skyr',product_name_de=X+'Skyr',brands=[X+'arla'],nutriments={'energy-kcal_100g':63,'fat_100g':.2,'carbohydrates_100g':4,'proteins_100g':10.6},serving_quantity='150',serving_size=X)
            await J({'hits':[h]} if 'search.' in r.request.url else {'status':1,'code':'4008400404127','product':{**h,'brands':X+'arla'}})
        await c.route('https://*.openfoodfacts.org/**',off)
        S=mkseed(days=16);t=max(S['days']);d=S['days'][t];d['w']=[dict(id='w9',t=d['food'][0]['t'],typ='kraft',dur=45,rpe=7,kc=300,tr=38,z=2,net=200,mv=[2700,0],nm='Tour',gg=1,km=3,ex=[dict(n='Bankdrücken',s=4,r=8,kg=80)])]
        for f in d['food']: f.update(m='mahl1',mn='Mittag',u='Stück')
        d['brief']=dict(t=d['food'][0]['t'],ti='Titel',p=[dict(b='training',x='Text'),dict(b='essen',x='Text')]);d['pm']=[dict(t=d['food'][0]['t'],hr=60,hv=50)]
        now=d['food'][0]['t'];S['care']=dict(prods=[dict(id='p1',n='Creme',brand='Marke',area='haut',typ='spf',act=[dict(n='Niacinamid',k='niacin')],f=None,lsf=50,zeit='morgens',note='Hinweis'),dict(id='p2',n='Zahnpasta',brand='Marke',area='zahn',typ='zahnpasta',act=[dict(n='Fluorid',k='fluorid')],f=1450,zeit='beides',note='Hinweis')],fh=[dict(t=now,f=dict(akne=2,mitesser=1),n=dict(akne='Notiz',mitesser='Notiz'),sum='Fazit',arzt=True,ag='Grund')],th=[dict(t=now,vita='A2',sic='mittel',v=1,b=1,z=1,n='Notiz',arzt=True,ag='Grund')],u=5)
        S['prof'].update(sup=[dict(n='Vitamin D',v=[0]*34,pl='1 Kapsel',pg=1,u='Kapsel')]);S['recent']=[dict(d['food'][0],c='Kategorie',pl='1 Portion',pg=60,code='4008400404127',warn=1)];S['favs']=[dict(id='f1',n='Frühstück',it=[d['food'][0],d['food'][1]])]
        G=gift(S);G['days']={k:v for k,v in zip(S['days'],[gift(v) for v in S['days'].values()])}
        await c.add_init_script(seed_js(G,"localStorage.setItem('pc.key','AQ.test-key-1234567890abcdef')"));pg=await c.new_page();pg.set_default_timeout(5000);await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(1200);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        n=await J("Object.values(S.days).reduce((a,d)=>a+d.food.length,0)");ok('Bestand geladen, Texte unverändert als Text',n>20 and 'class=inj' in await J("Object.values(S.days).at(-1).food[0].n") and 'class=inj' in await J('P().name'),n)
        ok('Startseite',not await pg.evaluate(SEHEN),await pg.evaluate(SEHEN));wo=set();kl=0
        for s in('heute','training','erholung','essen','koerper','koerperalter','verlauf','coach','mehr','profil','daten','ki','einrichtung','methoden'):
            await J(f"location.hash='#{s}'");await pg.wait_for_timeout(250);r=await pg.evaluate(SEHEN);wo|={(s,x) for x in r}
            N=await pg.evaluate("s=>[...document.querySelectorAll('#s-'+s+' button,#s-'+s+' summary,#s-'+s+' [data-go]')].length",s)
            for i in range(min(N,70)):
                nm=await pg.evaluate("""([s,i])=>{const e=[...document.querySelectorAll('#s-'+s+' button,#s-'+s+' summary,#s-'+s+' [data-go]')][i];if(!e||e.disabled||e.closest('[hidden]')||!e.getClientRects().length||/wipe|Reset|Kamera|bPuls|bCam|zurücksetzen/i.test(e.id+' '+e.textContent))return'';e.click();return(e.id||e.textContent.trim()).slice(0,30)}""",[s,i])
                if not nm: continue
                kl+=1;await pg.wait_for_timeout(45);r=await pg.evaluate(SEHEN);wo|={(s+' → '+nm,x) for x in r}
                if await pg.evaluate("!document.getElementById('sheet').hidden"): await J('closeSheet()');await pg.wait_for_timeout(30)
                if await J("location.hash.slice(1)")!=s: await J(f"location.hash='#{s}'");await pg.wait_for_timeout(60)
        ok(f'alle Seiten und {kl} Knöpfe',not wo,sorted(wo)[:8])
        # Einträge öffnen, Suche, Marken, KI
        async def zu():
            await J('closeSheet()');await pg.wait_for_timeout(80)
        await J("LS.set('pc.key','AQ.test-key-1234567890abcdef')");await J("location.hash='#essen'");await pg.wait_for_timeout(200)
        ai.reply=json.dumps({"gericht":H+"Suppe","komponenten":[{"name":H+"Reis","db":0,"ml":100,"gramm":120,"sicherheit":H,"pro100":None},{"name":X,"db":None,"ml":100,"gramm":90,"sicherheit":"mittel","pro100":{"kcal":120,"prot":3,"fat":2,"carb":20}}],"hinweis":H+"Hinweis"})
        await J("recognize({text:'Suppe',sl:'mittag'})");await pg.wait_for_timeout(900);r=await pg.evaluate(SEHEN);ok('KI-Antwort beim Essen','inj' in await pg.inner_text('#sheetBox') and not r,r or (await pg.inner_text('#sheetBox'))[:200]);await zu()
        await J("location.hash='#coach'");await pg.wait_for_timeout(200);ai.reply='**fett** '+H+' [Link](javascript:alert(1)) <a href="javascript:alert(1)" class=inj>x</a>\n- Punkt '+X;await pg.fill('#cIn','Hallo '+X);await pg.click('#cSend');await pg.wait_for_timeout(1200);r=await pg.evaluate(SEHEN);ok('Coach-Antwort','Punkt' in await pg.inner_text('#s-coach') and not r and not await pg.evaluate("[...document.querySelectorAll('#s-coach a')].some(a=>/^javascript/i.test(a.getAttribute('href')))"),r)
        await J("location.hash='#essen'");await pg.wait_for_timeout(200);await pg.evaluate("[...document.querySelectorAll('#s-essen button')].find(x=>/Suchen/.test(x.textContent)).click()");await pg.wait_for_timeout(200);await pg.fill('#q','skyr '+H);await pg.wait_for_timeout(300);r=await pg.evaluate(SEHEN);ok('Suche',not r,r);await pg.keyboard.press('Enter');await pg.wait_for_timeout(700);t=await pg.inner_text('#sheetBox');r=await pg.evaluate(SEHEN);ok('Marken aus der Datenbank',not r and 'inj' in t,r or t[:300]);await zu()
        ok('keine Seitenfehler',not [x for x in e if 'Failed to load' not in x and 'Content Security' not in x],e[:4]);print(eng,'FEHLER:',bad);await b.close()
asyncio.run(main())
