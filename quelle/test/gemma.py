"""Reserve-KI: Googles offenes Modell Gemma springt ein, wenn die Tageslimits von Gemini erreicht sind."""
import asyncio,sys,io;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg():
    b=io.BytesIO();Image.new('RGB',(900,1200),(180,120,90)).save(b,'JPEG');return b.getvalue()
FL={'gemini-helium','gemini-flash-latest','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash','gemini-3.5-flash-lite'}
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);ai=AI();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(5),"localStorage.setItem('pc.key','AQ.test-key-1234567890abcdef');localStorage.setItem('pc.models',JSON.stringify({t:Date.now(),l:['gemini-3-flash-preview']}));"));pg=await c.new_page();await pg.goto(URL+'#essen');await pg.wait_for_timeout(900)
        T=lambda s:pg.inner_text(s);W=pg.wait_for_timeout
        async def wt(sel,*txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if any(q in x for q in txt): return x
                except Exception: pass
                await W(100)
            return ''
        photo=lambda:pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()})
        ai.quota=set(FL);ai.reply='Ich denke {kurz} nach.\n```json\n'+FOOD+'\n```\nFertig.';await photo();t=await wt('#aiBox','ist eingetragen','Tageslimit','unvollständig');ok('Gemma übernimmt nach den Tageslimits','ist eingetragen' in t,t);ok('Reihenfolge',[x[0] for x in ai.calls]==['gemini-helium','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash','gemini-flash-latest','gemini-3.5-flash-lite','gemma-4-31b-it'],[x[0] for x in ai.calls]);ok('alte Modell-Liste wurde erneuert, Gemma 3 fehlt',await pg.evaluate("JSON.parse(localStorage.getItem('pc.models')).l.join()")=='gemini-helium,gemini-4-hydrogen,gemini-3.8-flash,gemini-3.6-flash,gemini-flash-latest,gemini-3.5-flash-lite,gemma-4-31b-it,gemma-4-26b-a4b-it',await pg.evaluate("localStorage.getItem('pc.models')"))
        g=ai.calls[-1][1]['generationConfig'];ok('Gemma: kein JSON-Modus, gründlich denken','responseMimeType' not in g and g['thinkingConfig']['thinkingLevel']=='high' and g['maxOutputTokens']==16384,g);ok('Hinweis auf Gemma','offene Modell Gemma' in t,t);await pg.tap('#aiBox .pri');await W(200)
        ai.gemma='nothink';ai.calls.clear();ai.reply=FOOD;await photo();t=await wt('#aiBox','ist eingetragen','Tageslimit','abgelehnt');ok('abgelehnte Felder: zweiter Versuch schlank','ist eingetragen' in t and [x[0] for x in ai.calls]==['gemma-4-31b-it']*2 and 'thinkingConfig' not in ai.calls[-1][1]['generationConfig'],[t,[x[0] for x in ai.calls]]);await pg.tap('#aiBox .pri');await W(200)
        ai.gemma='bad';ai.calls.clear();await photo();t=await wt('#aiBox','ist eingetragen','Tageslimit','abgelehnt');ok('auch Gemma nicht möglich: Meldung nennt das Tageslimit','Tageslimit' in t,t);ok('beide Gemma-Modelle versucht',[x[0] for x in ai.calls]==['gemma-4-31b-it','gemma-4-31b-it','gemma-4-26b-a4b-it','gemma-4-26b-a4b-it'],[x[0] for x in ai.calls]);await pg.keyboard.press('Escape');await W(200)
        ai.gemma='ok';ai.reply='**Gut gemacht.** Trink noch etwas.';await pg.tap('a[data-s=coach]');await W(200);await pg.tap('#sugg button');t=await wt('#chat','Trink noch etwas');ok('Coach läuft mit Gemma','Trink noch etwas' in t)
        await pg.evaluate("location.hash='#ki'");await W(200);t=await T('#kUsed');ok('KI-Seite nennt Gemma','Gemma 4 31b (offenes Modell)' in t,t);o=await pg.evaluate("[...document.querySelectorAll('#kModel option')].map(x=>x.textContent).join('|')");ok('Auswahl lesbar',o=='Automatisch (empfohlen)|Gemini helium|Gemini 4 hydrogen|Gemini 3.8 flash|Gemini 3.6 flash|Gemini flash latest|Gemini 3.5 flash lite|Gemma 4 31b (offenes Modell)|Gemma 4 26b (offenes Modell)',o)
        ai.quota=set();await pg.evaluate("localStorage.removeItem('pc.mx')");await pg.evaluate("location.hash='#essen'");await W(150);ai.reply=FOOD;ai.calls.clear();await photo();t=await wt('#aiBox','ist eingetragen');ok('Limit vorbei: wieder Gemini, kein Hinweis',ai.calls[0][0]=='gemini-helium' and 'Gemma' not in t,t)
        print(engine,'Seitenfehler:',[x for x in e if 'Failed to load resource' not in x and 'access control' not in x],'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
