"""Präparat auf dem Foto ohne lesbare Tabelle: ehrlicher Hinweis, Tabelle nachreichen, danach zählen die Vitamine."""
import asyncio,sys,io,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg():
    b=io.BytesIO();Image.new('RGB',(900,1200),(180,120,90)).save(b,'JPEG');return b.getvalue()
# so antwortete Gemini am 24.12.2026 auf ein echtes Foto
ECHT=json.dumps({"gericht":"Protein-Eiskaffee, Orange und Vitaminpräparat","komponenten":[{"name":"Orange (essbarer Anteil)","db":2,"ml":150,"gramm":150,"kcal100":47,"sicherheit":"hoch","etikett":False,"pro100":None},{"name":"Mandeldrink im Shaker","db":145,"ml":300,"gramm":300,"kcal100":24,"sicherheit":"niedrig","etikett":False,"pro100":None},{"name":"Protein Iced Coffee (Pulver)","db":None,"ml":40,"gramm":25,"kcal100":350,"sicherheit":"mittel","etikett":False,"pro100":{"kcal":350,"prot":62,"fat":5,"sfa":2,"carb":10,"sug":5,"fib":3}},{"name":"Vitamin Stack (Kapseln)","db":None,"ml":0,"gramm":1,"kcal100":0,"sicherheit":"niedrig","etikett":False,"pro100":None,"praeparat":True,"prodosis":{}}],"hinweis":"Die Tabelle des Präparats ist nicht zu sehen."},ensure_ascii=False)
TAB=json.dumps({"art":"praeparat","name":"Vitamin Stack","dosis":"2 Kapseln","werte":[["Vitamin C",160,"mg",200],["Vitamin D3",2000,"I.E.",1000],["Vitamin B12",5,"µg",200],["Vitamin E",24,"mg",200],["Xylo",3,"mg",None]]})
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);ai=AI();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(3),"localStorage.setItem('pc.key','A'+'Q.Ab8RN6test-key-1234567890abcdef');"));pg=await c.new_page();await pg.goto(URL+'#essen');await pg.wait_for_timeout(1000);T=pg.inner_text;W=pg.wait_for_timeout;J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        async def wt(sel,*txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if any(q in x for q in txt): return x
                except Exception: pass
                await W(100)
            return ''
        n=await J('day().food.length');ai.reply=ECHT;await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});t=await wt('#aiBox','ist eingetragen');ok('echte Antwort wird verstanden','ist eingetragen' in t and await J('day().food.length')==n+4,t[:200]);f=await J(f'day().food.slice({n}).map(e=>[e.n,e.g,Math.round(e.v[0]*e.g/100),e.src])');ok('Orange, Drink und Pulver plausibel',70<=f[0][2]<=75 and 35<=f[1][2]<=75 and 85<=f[2][2]<=90,f);ok('ehrlich: Vitamine fehlen','Vitamine fehlen noch' in t and 'Tabelle fotografieren' in t,t);await pg.screenshot(path=OUT+f'etikett-{engine[:2]}-1.png',full_page=True)
        # unleserlich
        async def foto():
            async with pg.expect_file_chooser() as fc: await pg.tap('#supTab' if await pg.locator('#supTab').count() else '#lbN')
            await (await fc.value).set_files({'name':'t.jpg','mimeType':'image/jpeg','buffer':jpg()})
        ai.reply=json.dumps({"art":None});await foto();t=await wt('#aiBox','nicht lesen');ok('unleserlich: Hinweis und neuer Versuch','nicht lesen' in t and 'Neues Foto' in t,t)
        ai.reply=TAB;await foto();t=await wt('#sheetBox','gelesen');ok('erst prüfen','4 Werte gelesen' in t and await pg.input_value('#skN')=='Vitamin Stack (Kapseln)' and await pg.input_value('#skD')=='2 Kapseln',[t,await pg.input_value('#skN')]);await pg.screenshot(path=OUT+f'etikett-{engine[:2]}-2.png',full_page=True);await pg.fill('#skN','Vitamin Stack');await pg.keyboard.press('Tab');await pg.tap('#skO');await W(300);t=await T('#toastT');v=await J("(()=>{const e=day().food.at(-1);return[e.n,e.u,e.src,e.v[IX.vC]*e.g/100,e.v[IX.vD]*e.g/100,e.v[IX.b12]*e.g/100,P().sup[0].n]})()");ok('Mengen im selben Eintrag, I.E. umgerechnet',v==['Vitamin Stack','Dosis','erg',160,50,5,'Vitamin Stack'] and await J('day().food.length')==n+4,v);ok('Rückmeldung','4 Nährstoffe zählen jetzt mit' in t,t)
        await J("supSheet()&&0");await W(200);ok('beim nächsten Mal ein Tipp','Vitamin Stack' in await T('#supL'));await pg.keyboard.press('Escape');await W(300);await pg.reload();await pg.wait_for_timeout(900);v=await J("[day().food.at(-1).v[IX.vC],P().sup[0].n].join()");ok('übersteht den Neustart',v=='16000,Vitamin Stack',v)
        e=[x for x in e if 'Failed to load' not in x];print(engine,'Seitenfehler:',e,'| FEHLER:',bad+(['Seitenfehler'] if e else []));await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
