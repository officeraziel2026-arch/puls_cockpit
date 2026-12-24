"""KI-Schlüssel: Verwechslungen, vom Browser ausgefüllte Felder, Übertragen ohne Überschreiben, gesperrte und überlastete Modelle, Nochmal-Knopf."""
import asyncio,sys,io,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *;from mock import *;from ghmock import GHM;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg():
    b=io.BytesIO();Image.new('RGB',(900,1200),(180,120,90)).save(b,'JPEG');return b.getvalue()
SEC='GOC'+'SPX-0123456789abcdefghijklmnopq';CID='123456789012-abcdefghijklmnopqrstuvwxyz012345.apps.googleusercontent.com';GUT='A'+'Q.Ab8RN6guter-Schluessel_0123456789abcdefghijklmnop';NEU='A'+'Q.Ab8RN6neuer-Schluessel_0123456789abcdefghijklmnop';ALT='A'+'Q.Ab8RN6alter-Schluessel_0123456789abcdefghijklmnop'
UAD='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
async def main(engine):
    server()
    async with async_playwright() as p:
        # iPhone: falscher Schlüssel aus der alten Übertragung wird beim Start entfernt
        b,c,e=await ctx(p,engine);ai=AI();ai.keys={GUT,NEU,ALT};await c.route('https://generativelanguage.googleapis.com/**',ai.route);G=GHM()
        for h in('accounts.google.com','oauth2.googleapis.com','health.googleapis.com'): await c.route(f'https://{h}/**',G.route)
        await c.add_init_script(seed_js(mkseed(5),f"localStorage.setItem('pc.key','{SEC}');"));pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(1000);T=pg.inner_text;W=pg.wait_for_timeout;J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
        async def wt(sel,*txt,ms=12000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if any(q in x for q in txt): return x
                except Exception: pass
                await W(100)
            return await pg.inner_text(sel) if await pg.locator(sel).count() else '(fehlt)'
        ok('Client-Secret wird als KI-Schlüssel entfernt',not await J("LS.get('pc.key')") and await J("LS.get('pc.klost')")=='1');t=await T('#hHints');ok('Hinweis mit beiden Wegen','KI-Schlüssel fehlt' in t and 'QR-Code scannen' in t and 'Selbst einfügen' in t,t);await pg.screenshot(path=OUT+f'ki-{engine[:2]}-hinweis.png')
        await pg.tap('#hHints [data-go=ki]');await W(300);ok('führt zur KI-Seite','#ki' in pg.url and 'Noch nicht eingerichtet' in await T('#kState'))
        # Verwechslungen
        for v,w in((SEC,'Client-Secret fürs Armband'),(CID,'Client-ID fürs Armband'),('1/'+'/0gabcdefghijklmnopqrstuvwxyz','Google-Anmeldung'),('AQ.kurz','kein vollständiger')): await pg.fill('#kKey',v);await pg.tap('#kSave');await W(80);ok('erkannt: '+w,w in await T('#kMsg') and not await J("LS.get('pc.key')"),await T('#kMsg'))
        ok('Feld ist kein Passwortfeld, aber verdeckt',await pg.evaluate("(()=>{const i=document.getElementById('kKey');return i.type==='text'&&getComputedStyle(i).webkitTextSecurity==='disc'})()"));await pg.fill('#kKey','');ok('Beispieltext bleibt lesbar',await pg.evaluate("getComputedStyle(document.getElementById('kKey')).webkitTextSecurity")=='none');ok('nirgends ein Passwortfeld',await pg.evaluate("document.querySelectorAll('input[type=password]').length")==0)
        # unbekannter Schlüssel: Stand zeigt es
        await pg.fill('#kKey','A'+'Q.Ab8RN6unbekannt_0123456789abcdefghijklmnopqrstu');await pg.tap('#kSave');t=await wt('#kMsg','abgelehnt');ok('unbekannter Schlüssel: abgelehnt','abgelehnt' in t and 'Schlüssel abgelehnt' in await T('#kState'),[t,await T('#kState')]);await J("location.hash='#mehr'");await W(300);ok('Mehr zeigt es auch','abgelehnt' in await T('#mKi'),await T('#mKi'));await J("location.hash='#essen'");await W(300)
        await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});t=await wt('#aiBox','abgelehnt');ok('Foto: Knopf zum Schlüssel','abgelehnt' in t and 'Zum KI-Schlüssel' in t and 'Nochmal' not in t,t);await pg.screenshot(path=OUT+f'ki-{engine[:2]}-abgelehnt.png');await pg.tap('#aiKi');await W(500);ok('führt zur KI-Seite, Fenster zu','#ki' in pg.url and not await pg.is_visible('#sheet'),pg.url)
        await pg.fill('#kKey',GUT);await pg.tap('#kSave');t=await wt('#kMsg','Funktioniert');ok('richtiger Schlüssel','Funktioniert' in t and 'Eingerichtet' in await T('#kState') and not await J("LS.get('pc.kx')||LS.get('pc.klost')"),t);ok('neueste Modelle zuerst, bezahlte fehlen',(await J("JSON.parse(LS.get('pc.models')).l"))[:3]==['gemini-helium','gemini-4-hydrogen','gemini-3.8-flash'] and not {'gemini-4-carbon','gemini-2.5-flash','gemini-4-helium'}&set(await J("JSON.parse(LS.get('pc.models')).l")),await J("JSON.parse(LS.get('pc.models')).l"))
        # gesperrtes Modell: nächstes nehmen, Schlüssel bleibt gültig
        photo=lambda:pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});await J("location.hash='#essen'");await W(300);ai.reply=FOOD;ai.denied={'gemini-helium'};ai.calls.clear();await photo();t=await wt('#aiBox','ist eingetragen','abgelehnt','überlastet');ok('gesperrtes Modell wird übersprungen','ist eingetragen' in t and [x[0] for x in ai.calls]==['gemini-helium','gemini-4-hydrogen'],[t[:120],[x[0] for x in ai.calls]]);ok('Schlüssel gilt weiter',not await J("LS.get('pc.kx')"));await pg.tap('#rvUndo');await W(200);ai.calls.clear();await photo();t=await wt('#aiBox','ist eingetragen');ok('beim nächsten Mal gleich das richtige',[x[0] for x in ai.calls]==['gemini-4-hydrogen'],[x[0] for x in ai.calls]);await pg.tap('#rvUndo');await W(200);await J("LS.set('pc.md','')");await J("LS.set('pc.mb','')")
        # genau der Fall vom 24.12.: Gemini überlastet, Reserve gesperrt
        ai.denied={'gemma-4-31b-it','gemma-4-26b-a4b-it'};ai.mode='down';ai.calls.clear();n=await J('day().food.length');await photo();t=await wt('#aiBox','überlastet','abgelehnt',ms=20000);ok('überlastet statt „Schlüssel abgelehnt“','überlastet' in t and 'abgelehnt' not in t and 'Nochmal versuchen' in t,t);cnt=[x[0] for x in ai.calls];ok('jedes Gemini-Modell höchstens zweimal',all(cnt.count(m)<=2 for m in cnt),cnt);await pg.screenshot(path=OUT+f'ki-{engine[:2]}-ueberlastet.png')
        ai.mode='ok';ai.calls.clear();await pg.tap('#aiRe');t=await wt('#aiBox','ist eingetragen');ok('Nochmal mit demselben Foto','ist eingetragen' in t and await J('day().food.length')>n and any('inline_data' in json.dumps(x[1])[:400] or 'inline_data' in json.dumps(x[1]) for x in ai.calls),t[:150]);await pg.tap('#rvUndo');await W(200)
        # kurz überlastet: klappt von allein beim zweiten Anlauf
        ai.denied=set();ai.voll=4;ai.calls.clear();await photo();t=await wt('#aiBox','ist eingetragen','überlastet');ok('kurze Überlastung merkt man nicht','ist eingetragen' in t,t);await pg.tap('#rvUndo');await W(200);ai.voll=0
        # ein Modell trödelt: nach 18 Sekunden fragt die App zusätzlich das nächste, die erste Antwort zählt
        await J("LS.set('pc.mb','')");ai.lahm={'gemini-helium':40};ai.calls.clear();import time;t0=time.time();await photo();t=await wt('#aiBox','ist eingetragen','überlastet',ms=30000);dt=time.time()-t0;ok('trödelndes Modell hält nicht auf','ist eingetragen' in t and [x[0] for x in ai.calls]==['gemini-helium','gemini-4-hydrogen'] and 17<dt<24,[t[:80],[x[0] for x in ai.calls],dt]);await pg.tap('#rvUndo');await W(200)
        ai.calls.clear();t0=time.time();await photo();t=await wt('#aiBox','ist eingetragen');ok('danach gleich das flotte',[x[0] for x in ai.calls]==['gemini-4-hydrogen'] and time.time()-t0<6,[[x[0] for x in ai.calls],time.time()-t0]);await pg.tap('#rvUndo');await W(200)
        # Coach: kurz nachdenken, bei Trödeln nach 11 Sekunden das nächste, Texte nie vermischt
        await J("LS.set('pc.mb','')");ai.calls.clear();ai.reply=lambda b:'Antwort vom Coach: alles gut.';await J("location.hash='#coach'");await W(300);await pg.fill('#cIn','Wie geht es weiter?');await pg.evaluate("document.getElementById('cForm').requestSubmit()");t=await wt('#chat','alles gut',ms=20000);ok('Coach: nach 11 Sekunden das nächste Modell','Antwort vom Coach: alles gut.' in t and t.count('Antwort vom Coach')==1 and [x[0] for x in ai.calls]==['gemini-helium','gemini-4-hydrogen'],[t[-200:],[x[0] for x in ai.calls]]);ok('Coach denkt kurz nach',ai.calls[-1][1]['generationConfig'].get('thinkingConfig',{}).get('thinkingLevel')=='low',ai.calls[-1][1]['generationConfig']);ai.lahm={};ai.reply=FOOD;await J("location.hash='#essen'");await W(300);ai.calls.clear();await photo();await wt('#aiBox','ist eingetragen');ok('Foto denkt gründlich nach','thinkingConfig' not in ai.calls[-1][1]['generationConfig'],ai.calls[-1][1]['generationConfig']);await pg.tap('#rvUndo');await W(200)
        # nur ein kleines Modell frei: Warnhinweis
        ai.denied={'gemini-helium','gemini-flash-latest','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash'};await photo();t=await wt('#aiBox','ist eingetragen','lässt');ok('kleines Modell: Warnung','kleineres Modell' in t,t[:200]);await pg.tap('#rvUndo');await W(200);await J("LS.set('pc.md','')")
        # ganzes Projekt gesperrt
        ai.denied={'gemini-helium','gemini-flash-latest','gemini-4-hydrogen','gemini-3.8-flash','gemini-3.6-flash','gemini-3.5-flash-lite','gemma-4-31b-it','gemma-4-26b-a4b-it'};await photo();t=await wt('#aiBox','lässt die kostenlose KI');ok('gesperrtes Projekt: ehrliche Erklärung','Am Schlüssel liegt es nicht' in t and 'Geburtsdatum' in t and 'Zum KI-Schlüssel' in t,t);await pg.keyboard.press('Escape');await W(300);ai.denied=set()
        # Test des Schlüssels, während alles überlastet ist
        await J("location.hash='#ki'");await W(200);ai.mode='down';await pg.tap('#kSave');t=await wt('#kMsg','stimmt','Funktioniert','überlastet',ms=15000);ok('Schlüssel stimmt, nur überlastet','Der Schlüssel stimmt' in t and 'Eingerichtet' in await T('#kState'),t);ai.mode='ok'
        # Scans mit Nochmal-Knopf
        await J("location.hash='#koerper'");await W(200);ai.mode='down';await J("runScan('body',new File([new Uint8Array(9)],'x.jpg',{type:'image/jpeg'}))&&0");t=await wt('#aiBox','überlastet',ms=20000);ok('Körper-Scan: Nochmal-Knopf','Nochmal versuchen' in t,t);ai.mode='ok';await pg.keyboard.press('Escape');await W(300)
        # Übertragen: bisheriger Schlüssel bleibt, wenn der neue nicht geht
        code=lambda k:URL+'#pc1='+'~'.join([CID.split('.')[0],SEC,k,'1//rt-test'])
        await J(f"LS.set('pc.key','{ALT}')");ok('Client-Secret im Code wird nicht als KI-Schlüssel genommen',await J(f"qrTake({json.dumps(code(SEC))})")==['g','a'] and await J("LS.get('pc.key')")==ALT,await J("LS.get('pc.key').slice(0,9)"))
        async def scan(k):
            await J("location.hash='#einrichtung'");await W(200);await pg.evaluate("t=>{Object.defineProperty(navigator,'clipboard',{configurable:true,value:{readText:async()=>t,writeText:async()=>{}}})}",code(k));await J("qrIn()&&0");await W(250);await pg.tap('#qrPa');await W(1500)
        FAL='A'+'Q.Ab8RN6falscher_0123456789abcdefghijklmnopqrstuv';await scan(FAL)
        for _ in range(40):
            if await J("LS.get('pc.key')")==ALT: break
            await W(100)
        ok('neuer geht nicht: bisheriger bleibt',await J("LS.get('pc.key')")==ALT and not await J("LS.get('pc.kx')"),[await J("LS.get('pc.key').slice(0,14)"),await T('#toastT')]);ok('sagt es','bisheriger bleibt' in await T('#toastT'),await T('#toastT'))
        await scan(NEU);await wt('#kMsg','Funktioniert',ms=3000);ok('neuer geht: übernommen',await J("LS.get('pc.key')")==NEU,await J("LS.get('pc.key').slice(0,14)"));e=[x for x in e if 'Failed to load' not in x and 'access control' not in x];ok('iPhone ohne Fehler',not e,e);await b.close()
        # Computer: ein vom Browser ausgefülltes Feld im Hintergrund kommt nie in den QR-Code
        b=await getattr(p,engine).launch();c=await b.new_context(viewport={'width':1042,'height':671},user_agent=UAD,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block');ai=AI();ai.keys={GUT};await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.add_init_script(seed_js(mkseed(3)));pg=await c.new_page();er=[];pg.on('pageerror',lambda x:er.append(str(x)));await pg.goto(URL+'#einrichtung');await pg.wait_for_timeout(1000);J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=pg.inner_text
        await pg.evaluate("s=>{document.getElementById('kKey').value=s}",SEC);await pg.fill('#ghCid',CID);await pg.fill('#ghSec',SEC);await pg.click('#ghB [data-qr=out]');await pg.wait_for_timeout(400);ok('Computer: ausgefülltes Feld wird nicht übernommen',not await J("LS.get('pc.key')") and 'KI-Schlüssel' not in await T('#sheetBox'),await T('#sheetBox'));await pg.keyboard.press('Escape');await pg.wait_for_timeout(300)
        await pg.fill('#ghSec',GUT);await pg.click('#ghGo');await pg.wait_for_timeout(150);ok('KI-Schlüssel im falschen Feld erkannt','Das ist der KI-Schlüssel' in await T('#toastT'),await T('#toastT'));await pg.fill('#ghSec',SEC)
        await J("location.hash='#ki'");await pg.wait_for_timeout(300);await pg.fill('#kKey',SEC);await pg.click('#kQr [data-qr=out]');await pg.wait_for_timeout(200);ok('KI-Seite: Verwechslung vor dem Übertragen erkannt','Client-Secret fürs Armband' in await T('#toastT') and not await pg.is_visible('#sheet'),await T('#toastT'))
        await pg.fill('#kKey',GUT);await pg.click('#kQr [data-qr=out]');await pg.wait_for_timeout(300);ok('richtiger Schlüssel kommt mit','KI-Schlüssel' in await T('#sheetBox'));ok('Computer ohne Fehler',not er,er);await b.close();print(engine,'FEHLER:',bad)
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
