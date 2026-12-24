"""Bildertour: Einrichtung und alle Fenster, zum Anschauen."""
import asyncio,sys,io;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image,ImageDraw
URL='http://localhost:8765/test/'
def jpg(w=900,h=1200):
    im=Image.new('RGB',(w,h),(120,84,60));d=ImageDraw.Draw(im);d.ellipse((120,260,780,920),fill=(238,234,226));d.ellipse((190,330,710,850),fill=(248,246,240));d.pieslice((220,360,680,820),200,330,fill=(196,140,84));d.pieslice((220,360,680,820),330,90,fill=(244,238,214));d.pieslice((220,360,680,820),90,200,fill=(84,140,70));b=io.BytesIO();im.save(b,'JPEG');return b.getvalue()
async def main(engine,dark):
    server();tag=('t-d-' if dark else 't-l-')
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine,dark=dark);ai=AI();of=OFF();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.route('https://*.openfoodfacts.org/**',of.route)
        pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(900);W=pg.wait_for_timeout;shot=lambda n:pg.screenshot(path=OUT+tag+n+'.png')
        await shot('ob1');await pg.tap('#obNext');await W(300);await pg.fill('#obName','Mika');await pg.fill('#obAge','29');await pg.fill('#obCm','182');await pg.fill('#obKg','81,5');await pg.tap('[data-sex=m]');await shot('ob2');await pg.tap('#obNext');await W(300);await pg.tap('[data-goal=lean]');await pg.tap('[data-pal="1.6"]');await shot('ob3');await pg.tap('#obNext');await W(300);await shot('ob4');await pg.tap('#obNext');await W(300);await shot('ob5');await pg.tap('#obNext');await W(700);await shot('leer-heute')
        for s in('training','erholung','essen','koerper','coach','verlauf','koerperalter'): await pg.evaluate(f"location.hash='#{s}'");await W(450);await shot('leer-'+s)
        await b.close()
        b,c,e2=await ctx(p,engine,dark=dark);ai=AI();of=OFF();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.route('https://*.openfoodfacts.org/**',of.route)
        await c.add_init_script(seed_js(mkseed(),"localStorage.setItem('pc.key','AQ.testtesttesttesttesttest')"));pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(900);W=pg.wait_for_timeout;shot=lambda n:pg.screenshot(path=OUT+tag+n+'.png');esc=lambda:pg.keyboard.press('Escape')
        async def go(s): await pg.evaluate(f"location.hash='#{s}'");await W(450)
        await go('coach');await shot('coach');ai.reply='Gute Frage! Dir fehlen heute vor allem **Vitamin C** und **Magnesium**.\n\n- 1 Orange oder Paprika (150 g): über 100 mg Vitamin C\n- 30 g Kürbiskerne: rund 90 mg Magnesium\n- 200 g Brokkoli dazu\n\nDamit kommst du auf etwa 350 kcal und bleibst im Ziel.';await pg.locator('#sugg button').nth(1).tap();await W(900);await shot('coach2')
        await go('essen');await pg.tap('[data-go=search]');await W(700);await shot('suche0');await pg.fill('#q','lachs');await W(300);await shot('suche');await pg.tap('#results button[data-i="0"]');await W(300);await shot('menge');await esc();await W(300)
        ai.reply=FOOD;await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});await W(60);await shot('foto1');await W(1500);await shot('foto2');await pg.evaluate("document.querySelector('#sheetBox').scrollTo(0,9999)");await W(150);await shot('foto3');await esc();await W(300)
        await pg.tap('#micA');await W(100);await pg.tap('[data-nut=mg]');await W(400);await shot('naehrstoff');await esc();await W(300)
        await pg.locator('[data-e]').first.tap();await W(350);await shot('bearbeiten');await esc();await W(300)
        await go('training');await pg.tap('#bWork');await W(350);await shot('training');await pg.select_option('#wTyp','kraft');await W(150);await shot('kraft');await esc();await W(300);await pg.locator('.wn').first.tap();await W(350);await shot('training-detail');await esc();await W(300)
        await go('koerper')
        for k in('body','face','teeth'): await pg.tap(f'.scans [data-scan={k}]');await W(400);await shot('scan-'+k);await esc();await W(300)
        ai.reply='{"ok":true,"werte":{"akne":1,"mitesser":2,"roetung":0,"flecken":1,"textur":0,"linien":0,"trocken":1,"glanz":2},"notizen":{"mitesser":"Nase"},"zusammenfassung":"Leichte Mischhaut.","arzt":false,"arzt_grund":"","foto":""}';await pg.tap('.scans [data-scan=face]');await W(200);await pg.tap('#scGo');await pg.set_input_files('#scanIn',[{'name':'a.jpg','mimeType':'image/jpeg','buffer':jpg()}]);await W(1800);await shot('gesicht');await esc();await W(400)
        await pg.evaluate("document.querySelector('#faceRes')?.scrollIntoView()");await W(200);await shot('gesicht2')
        await go('erholung');await pg.evaluate("document.querySelector('#bBr').scrollIntoView({block:'center'})");await W(200);await shot('atmen');await pg.tap('#bBr');await W(2500);await shot('atmen2');await pg.tap('#bBr');await W(200)
        await go('methoden');await pg.locator('#stB details summary').first.tap();await W(300);await shot('studie');await go('daten');await pg.tap('#bWipe');await W(350);await shot('loeschen');await esc()
        print(engine,'Fehler',[x for x in e+e2 if 'Failed to load' not in x]);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium',len(sys.argv)>2 and sys.argv[2]=='d'))
