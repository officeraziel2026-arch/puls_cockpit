"""Suche ohne genauen Treffer: Hinweis, KI-Schätzung nach Namen, ohne Schlüssel kein KI-Knopf."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
async def main(eng):
    server()
    async with async_playwright() as p:
        for key in(True,False):
            b,c,e=await ctx(p,eng);ai=AI();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(3),"localStorage.setItem('pc.key','AQ.testtesttesttesttesttest')" if key else ''));pg=await c.new_page();await pg.goto('http://localhost:8765/test/#essen');await pg.wait_for_timeout(1500);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s)
            await pg.tap('#s-essen [data-go=search]');await pg.wait_for_timeout(300);await pg.fill('#q','linsencurry');await pg.wait_for_timeout(500);t=await T('#results');ok('Hinweis: nur Ähnliches','nur Ähnliches' in t and t.index('Ähnliches')<t.index('Curry'),t[:200])
            ok('KI-Knopf nur mit Schlüssel',(await pg.locator('#aiGo').count()==1)==key);
            if key: ok('KI-Knopf steht vor den Treffern',t.index('von der KI')<t.index('Hähnchen'),t[:200])
            await pg.fill('#q','magerquark');await pg.wait_for_timeout(300);t=await T('#results');ok('genauer Treffer ohne Hinweis','Ähnliches' not in t and t.startswith('Magerquark'),t[:120])
            await pg.fill('#q','xyzquatsch');await pg.wait_for_timeout(300);t=await T('#results');ok('nichts gefunden: klar gesagt','steht nichts' in t and 'Ähnliches' not in t,t[:200])
            await pg.fill('#q','rinderhak');await pg.wait_for_timeout(300);t=await T('#results');ok('Tippfehler ohne Hinweis','Ähnliches' not in t and 'ack' in t,t[:160])
            if key:
                n0=await J('day().food.length');ai.reply=FOOD;await pg.fill('#q','Linsencurry mit Reis');await pg.wait_for_timeout(400);await pg.tap('#aiGo')
                for _ in range(80):
                    if await J('day().food.length')>n0: break
                    await pg.wait_for_timeout(100)
                ok('KI schätzt nach Namen und trägt ein',await J('day().food.length')>n0);r=str(ai.calls[-1]) if not isinstance(ai.calls,int) else '';ok('Name geht an die KI','Linsencurry mit Reis' in r or isinstance(ai.calls,int),r[:300])
            ok('keine Seitenfehler',not [x for x in e if 'Failed to load' not in x],e);await b.close()
        print(eng,'FEHLER:',bad)
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
