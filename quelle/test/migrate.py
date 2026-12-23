"""Echtes Backup der bisherigen App (alte Fassung) in die neue laden."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
async def main():
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,sw='block');pg=await c.new_page();await pg.goto('http://localhost:8765/old/');await pg.wait_for_timeout(1200);W=pg.wait_for_timeout
        # alte App bedienen
        if await pg.is_visible('#ob'):
            await pg.tap('#obNext');await pg.fill('#obName','Mika');await pg.fill('#obAge','29');await pg.fill('#obCm','182');await pg.fill('#obKg','81');await pg.tap('#obNext');await pg.tap('#obNext');await pg.tap('#obNext');await pg.tap('#obNext');await W(300)
        await pg.evaluate("location.hash='#essen'");await W(200);await pg.tap('[data-go=search]');await W(200);await pg.fill('#q','Haferflocken');await W(200);await pg.locator('#results button').first.tap();await W(100);await pg.fill('#aG','80');await pg.tap('#aOk');await W(300);await pg.keyboard.press('Escape');await W(200)
        await pg.evaluate("location.hash='#erholung'");await W(200);await pg.fill('#fRhr','55');await pg.fill('#fHrv','61');await pg.fill('#fSl','7.5');await pg.tap('#bRec');await W(300)
        await pg.evaluate("location.hash='#training'");await W(200);await pg.tap('#bWork');await W(100);await pg.fill('#wDur','40');await pg.fill('#wAvg','142');await pg.tap('#wOk');await W(300)
        old=await pg.evaluate("localStorage.getItem('pulscockpit.v1')");o=json.loads(old);k=max(o['days']);d=o['days'][k];print('alt:',{x:d.get(x) for x in('rec','rhr','hrv','sl','trimp','tk')},'Essen',[(f['n'],f['g'],len(f['v'])) for f in d['food']],'Training',len(d.get('w') or []));await b.close()
        b,c,e=await ctx(p,sw='block');pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(700);W=pg.wait_for_timeout;J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);await pg.tap('#obSkip');await pg.evaluate("location.hash='#daten'");await W(200);await pg.set_input_files('#bLoadIn',{'name':'alt.json','mimeType':'application/json','buffer':old.encode()});await W(500);n=await J(f"S.days['{k}']")
        ok('Profil übernommen',await J('P().name')=='Mika' and await J('P().kg')==81);ok('Erholung übernommen',n['rec']==d['rec'] and n['hrv']==61 and n['rhr']==55);ok('Training übernommen',len(n['w'])==1 and abs(n['trimp']-d['trimp'])<.01);f=n['food'][0];ok('Essen mit allen Nährwerten',len(f['v'])==34 and abs(f['v'][0]-d['food'][0]['v'][0])<1e-6,f);print('   Haferflocken 80 g neu:',{x:await J(f"S.days['{k}'].food[0].v[IX.{x}]") for x in('kcal','prot','mg','fe','b1','na')},'| alt',d['food'][0]['v'][:8]);ok('zählt in Summen',round(await J(f"totals(S.days['{k}']).t.kcal"))==round(d['food'][0]['v'][0]*.8));await pg.evaluate("location.hash='#heute'");await W(300);ok('Startseite zeigt alte Werte',str(d['rec']) in await pg.inner_text('#hRings'));print('Fehler:',bad,e);await b.close()
        # gleicher Speicherort: neue App über die alte Adresse geladen
        b,c,e=await ctx(p,sw='block');await c.add_init_script("if(!sessionStorage.x){sessionStorage.x=1;localStorage.setItem('pulscockpit.v1',%s)}"%json.dumps(old));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(1000);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);ok('alte Daten an gleicher Adresse gehen direkt',await J(f"S.days['{k}'].rec")==d['rec'] and not await pg.is_visible('#ob'));print('Fehler:',bad,e);await b.close()
asyncio.run(main())
