"""Alle Bereiche öffnen, Fehler sammeln, Überbreite prüfen, Bilder machen."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
SC=['heute','training','erholung','essen','koerper','coach','mehr','ki','koerperalter','verlauf','profil','daten','einrichtung','methoden']
async def main(engine,dark,shots):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine,dark);await c.add_init_script(seed_js(mkseed()));pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(1800)
        for s in SC:
            await pg.evaluate(f"location.hash='#{s}'");await pg.wait_for_timeout(450)
            o=await pg.evaluate("""()=>{const W=document.documentElement.clientWidth,o=[];for(const x of document.querySelectorAll('main *, header *')){const r=x.getBoundingClientRect();if(r.width&&r.right>W+1.5&&!x.closest('svg')&&!x.closest('.bax')&&getComputedStyle(x).position!=='fixed')o.push(x.tagName+'.'+x.className+'#'+x.id+' '+Math.round(r.right)+' '+(x.textContent||'').slice(0,40))}return{sw:document.documentElement.scrollWidth,o:o.slice(0,6)}}""")
            if o['sw']>393 or o['o']: print(engine,dark,s,'ÜBERBREITE',o)
            if shots: await pg.screenshot(path=OUT+f"{engine[:2]}-{'d' if dark else 'l'}-{s}.png",full_page=True)
        print(engine,'dunkel' if dark else 'hell','Fehler:',e,'lastErr:',await pg.evaluate("window.__x=1"));await b.close()
if __name__=='__main__':
    en=sys.argv[1] if len(sys.argv)>1 else 'chromium';asyncio.run(main(en,len(sys.argv)>2 and sys.argv[2]=='d',True))
