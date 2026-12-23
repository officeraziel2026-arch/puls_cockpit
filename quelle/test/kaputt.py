"""Speicher kaputt, hängt oder ist voll: Die App muss starten, eintragen und nach dem Neustart alles wieder zeigen."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
bad=[];eng=sys.argv[1] if len(sys.argv)>1 else 'chromium'
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,str(x)[:400] if not c else '');(bad.append(n) if not c else None)
FALL={'wirft':"Object.defineProperty(window,'indexedDB',{value:{open(){throw new DOMException('kaputt','UnknownError')}}});",
 'fehlt':"Object.defineProperty(window,'indexedDB',{value:undefined});",
 'hängt':"Object.defineProperty(window,'indexedDB',{value:{open(){return{}}}});",
 'hängt nur zuerst':"(()=>{const o=indexedDB.open.bind(indexedDB);let n=0;const t0=Date.now();Object.defineProperty(window,'indexedDB',{value:{open(...a){return Date.now()-t0<3000?{}:o(...a)},databases:()=>Promise.resolve([])}})})();",
 'Fehler':"Object.defineProperty(window,'indexedDB',{value:{open(){const r={error:new DOMException('x','AbortError')};setTimeout(()=>r.onerror&&r.onerror({preventDefault(){},target:r}),20);return r}}});",
 'localStorage voll':"(()=>{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(v).length>20000)throw new DOMException('voll','QuotaExceededError');return s.call(this,k,v)}})();"}
async def main():
    server()
    async with async_playwright() as p:
        for n,js in FALL.items():
            b,c,e=await ctx(p,eng);await c.add_init_script(js if n!='localStorage voll' else '');await c.add_init_script(seed_js(mkseed(20)));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(9000 if 'hängt' in n else 2500);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
            if n=='localStorage voll': await pg.evaluate("(()=>{const s=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){if(String(v).length>20000)throw new DOMException('voll','QuotaExceededError');return s.call(this,k,v)}})()")
            d=await J('Object.values(S.days).filter(d=>d.u).length');ok(f'{n}: Start mit allen Tagen',d>=20,d);n0=await J('day().food.length')
            await pg.tap('a[data-s=essen]');await pg.tap('#s-essen [data-go=search]');await pg.wait_for_timeout(300);await pg.fill('#q','magerquark');await pg.wait_for_timeout(300);await pg.locator('#results button[data-i="0"]').tap();await pg.wait_for_timeout(200);await pg.tap('#aOk');await pg.wait_for_timeout(300);ok(f'{n}: eintragen geht',await J('day().food.length')==n0+1)
            await pg.wait_for_timeout(1500);await J("saveLocal()");await pg.reload();await pg.wait_for_timeout(9000 if 'hängt' in n else 2500);d2=await J('Object.values(S.days).filter(d=>d.u).length');ok(f'{n}: nach Neustart noch da',await J('day().food.length')==n0+1 and d2>=20,(await J('day().food.length'),n0,d2))
            for s in('heute','daten','mehr','koerper'): await J(f"location.hash='#{s}'");await pg.wait_for_timeout(250)
            ok(f'{n}: keine Fehler',not [x for x in e if x.startswith('PAGE')],e[:3]);ok(f'{n}: großer Speicher wieder verbunden',n!='hängt nur zuerst' or await J('SY.ready'));t=await pg.inner_text('#toast') if await pg.is_visible('#toast') else '';print('   Hinweis:',t[:120]);await b.close()
        print(eng,'FEHLER:',bad)
asyncio.run(main())
