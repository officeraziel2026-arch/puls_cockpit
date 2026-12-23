"""Foto-Genauigkeit: Tellergröße, gelernte Korrektur aus gewogenen Mahlzeiten, unsichtbares Fett."""
import asyncio,sys,io,math;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg():
    b=io.BytesIO();Image.new('RGB',(900,1200),(180,120,90)).save(b,'JPEG');return b.getvalue()
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);ai=AI();ai.reply=FOOD;await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(5),"localStorage.setItem('pc.key','AQ.test-key-1234567890abcdef');"));pg=await c.new_page();await pg.goto(URL+'#essen');await pg.wait_for_timeout(900)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);W=pg.wait_for_timeout
        async def wt(sel,txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if txt in x: return x
                except Exception: pass
                await W(100)
            return ''
        async def photo():
            await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});return await wt('#aiBox','ist eingetragen')
        SUM="day().food.filter(e=>e.m===L.rev.m).reduce((a,e)=>a+e.g,0)"
        t=await photo();ok('Genauigkeit steht dabei','30–40 %' in t and 'bisher 0' in t,t);ok('erste Schätzung unverändert',await J(SUM)==460,await J(SUM));ok('Teller-Feld sichtbar',await pg.is_visible('#rvD'))
        await pg.fill('#rvT','600');await pg.keyboard.press('Tab');await W(200);ok('Verhältnis gemerkt',await J('P().cal')==[round(600/460,3)],await J('P().cal'))
        await pg.fill('#rvT','500');await pg.keyboard.press('Tab');await W(200);ok('zweite Eingabe ersetzt die erste',await J('P().cal')==[round(500/460,3)],await J('P().cal'))
        # Fett dazu
        k0=await J("day().food.filter(e=>e.m===L.rev.m).reduce((a,e)=>a+eatK(e),0)");await pg.tap('[data-rp="0"]');await W(200);k1=await J("day().food.filter(e=>e.m===L.rev.m).reduce((a,e)=>a+eatK(e),0)");ok('1 EL Öl: rund 88 kcal mehr',80<k1-k0<95,k1-k0);ok('Öl gehört zur Mahlzeit','Olivenöl' in await T('#aiBox'))
        await pg.fill('#rvT','610');await pg.keyboard.press('Tab');await W(200);ok('ergänztes Öl zählt nicht zur Schätzung',await J('P().cal')==[round(600/460,3)],await J('P().cal'))
        await pg.fill('#rvT','3');await pg.keyboard.press('Tab');await W(150);ok('unsinniges Gewicht: Hinweis','zwischen 5 und 5000' in await pg.evaluate("document.getElementById('toastT').textContent"))
        await pg.fill('#rvD','90');await pg.keyboard.press('Tab');await W(150);ok('unsinniger Teller abgelehnt',await J('P().tel??null') is None)
        await pg.fill('#rvD','27');await pg.keyboard.press('Tab');await W(200);ok('Teller gemerkt',await J('P().tel')==27 and not await pg.is_visible('#rvD'));await pg.tap('#aiBox .pri');await W(250)
        for i in range(2):
            await photo();await pg.fill('#rvT','600');await pg.keyboard.press('Tab');await W(150);await pg.tap('#aiBox .pri');await W(250)
        ok('drei Mahlzeiten',await J('P().cal.length')==3);pr=json.dumps(ai.calls[-1][1],ensure_ascii=False);ok('Tellergröße geht an die KI','dieses Nutzers hat 27 cm' in pr)
        f=math.exp(math.log(600/460)*3/5);ok('Faktor',abs(await J('calF()')-f)<.002,[await J('calF()'),f]);t=await photo();s=await J(SUM);ok('neue Schätzung wird korrigiert',abs(s-460*f)<=3,[s,460*f]);ok('Hinweis nennt es',"3 gewogenen Mahlzeiten sind eingerechnet: 17 % mehr" in t,t)
        await pg.fill('#rvT','600');await pg.keyboard.press('Tab');await W(150);ok('Lernwert bezieht sich auf die Rohschätzung',await J('P().cal.at(-1)')==round(600/460,3),await J('P().cal'));await pg.tap('#aiBox .pri');await W(250)
        ai.reply=json.dumps({"gericht":"Riegel","komponenten":[{"name":"Proteinriegel Marke","db":None,"gramm":50,"kcal100":360,"sicherheit":"hoch","etikett":True,"pro100":{"kcal":360,"prot":33,"fat":12,"carb":35}}],"hinweis":""});await photo();ok('Packung wird nicht verändert',await J(SUM)==50,await J(SUM));await pg.tap('#aiBox .pri');await W(250)
        ai.reply=FOOD;await pg.tap('[data-go=text]');await pg.fill('#tIn','Reis mit Huhn');await pg.tap('#tGo');t=await wt('#aiBox','ist eingetragen');ok('Text: keine Korrektur, kein Foto-Hinweis',await J(SUM)==460 and '30–40' not in t and not await pg.is_visible('#rvD'),[await J(SUM)]);n=await J('P().cal.length');await pg.fill('#rvT','700');await pg.keyboard.press('Tab');await W(150);ok('Text lernt nicht',await J('P().cal.length')==n);await pg.tap('#aiBox .pri');await W(250)
        # Neustart, Profil
        await pg.reload();await W(900);ok('bleibt nach Neustart',await J('P().tel')==27 and await J('P().cal.length')==4);await pg.evaluate("location.hash='#profil'");await W(200);t=await T('#pCalT');ok('Profil erklärt die Korrektur','Aus 4 gewogenen' in t and '% mehr als geschätzt' in t,t);ok('Teller im Profil',await pg.input_value('#pTel')=='27')
        await pg.fill('#pTel','');await pg.keyboard.press('Tab');await W(150);ok('Teller lässt sich leeren',await J('P().tel')=='' );await pg.fill('#pTel','25,5');await pg.keyboard.press('Tab');await W(150);ok('Teller mit Komma',await J('P().tel')==25.5)
        await pg.tap('#pCalX');await W(100);ok('Korrektur zurückgesetzt',await J('calF()')==1 and not await pg.is_visible('#pCalX'));await pg.tap('#toastB');await W(100);ok('Rückgängig',await J('P().cal.length')==4)
        o=await J("clean(JSON.parse(JSON.stringify(S))).prof");ok('Backup behält beides',o['tel']==25.5 and len(o['cal'])==4,o)
        print(engine,'Seitenfehler:',e,'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
