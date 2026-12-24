"""Kamera in der App: Pulsmessung, Strichcode, Aufnahme mit Hilfslinien (künstliche Kamera in Chrome)."""
import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
async def run(p,f,fn,perm=True):
    b,c,e=await ctx(p,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream' if perm else '--deny-permission-prompts',f'--use-file-for-fake-video-capture={f}'],perms=['clipboard-read','clipboard-write']+(['camera'] if perm else []));of=OFF();ai=AI();await c.route('https://*.openfoodfacts.org/**',of.route);await c.route('https://generativelanguage.googleapis.com/**',ai.route)
    S=mkseed(days=12);k=max(S['days']);S['days'][k].update(rec=None,hrv=None,rhr=None,sl=None);S['days'][k].pop('ss',None);await c.add_init_script(seed_js(S,"localStorage.setItem('pc.key','AQ.testtesttesttesttesttest')"));pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(900)
    J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);await fn(pg,J,of,ai);print('   Seitenfehler:',[x for x in e if 'Failed to load' not in x]);await b.close()
async def main():
    server()
    if not (os.path.exists('/tmp/vid/code.mjpeg') and os.path.exists('/tmp/vid/finger.mjpeg')): subprocess.run([sys.executable,HIER+'/mkvid.py'],check=True)
    async with async_playwright() as p:
        async def bar(pg,J,of,ai):
            T=lambda s:pg.inner_text(s);await pg.tap('a[data-s=essen]');await pg.tap('#s-essen [data-go=scan]')
            for _ in range(120):
                if await pg.is_visible('#addBox .addc'): break
                await pg.wait_for_timeout(100)
            else: await pg.screenshot(path=OUT+'bar-fail.png');print(await T('#sheetBox'))
            ok('Strichcode erkannt und Produkt gefunden','Nuss-Nougat-Creme · Ferrero' in await T('#addBox'),await T('#addBox'));ok('richtige Nummer abgefragt','4008400404127' in of.calls[-1]);ok('Portion 15 g',await pg.input_value('#aG')=='15');await pg.screenshot(path=OUT+'bar-ok.png');await pg.tap('#aOk');await pg.wait_for_timeout(200);ok('eingetragen',await J("day().food.at(-1).n")=='Nuss-Nougat-Creme · Ferrero')
            of.mode='offline';await pg.tap('#s-essen [data-go=scan]');await pg.fill('#bcI','4008400404127');await pg.keyboard.press('Enter');await pg.wait_for_timeout(500);ok('bekanntes Produkt geht offline','Nuss-Nougat' in await T('#addBox'));await pg.keyboard.press('Escape');await pg.wait_for_timeout(200);of.mode='ok'
            await pg.tap('#s-essen [data-go=scan]');await pg.fill('#bcI','4008400404128');await pg.keyboard.press('Enter');await pg.wait_for_timeout(100);ok('falsche Prüfziffer','stimmt nicht' in await T('#toastT'));await pg.fill('#bcI','4000417025005');await pg.keyboard.press('Enter');await pg.wait_for_timeout(600);ok('unbekanntes Produkt: selbst anlegen','steht noch nicht' in await T('#sheetBox') and await pg.is_visible('#prF'))
            await pg.fill('#nN','Mein Brot');await pg.fill('[data-nk=kcal]','245');await pg.fill('[data-nk=prot]','8,5');await pg.fill('[data-nk=carb]','45');await pg.fill('[data-nk=fat]','2');await pg.fill('[data-nk=fib]','6');await pg.fill('[data-nk=salt]','1,1');await pg.fill('#nP','50');await pg.tap('#nOk');await pg.wait_for_timeout(200);ok('eigenes Produkt',await pg.input_value('#aG')=='50');await pg.tap('#aOk');await pg.wait_for_timeout(150);v=await J("day().food.at(-1).v[IX.na]");ok('Salz in Natrium umgerechnet',abs(v-440)<.01,v)
            await pg.tap('#s-essen [data-go=scan]');await pg.fill('#bcI','4000417025005');await pg.keyboard.press('Enter');await pg.wait_for_timeout(600);ok('beim nächsten Mal bekannt','Mein Brot' in await T('#addBox'));await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);ok('Kamera ist aus',await pg.evaluate("!document.querySelector('video')?.srcObject"))
        await run(p,'/tmp/vid/code.mjpeg',bar)
        async def shot(pg,J,of,ai):
            T=lambda s:pg.inner_text(s);ai.reply='{"ok":true,"lo":16,"hi":20,"sicherheit":"mittel","merkmale":["Bauch"],"foto":""}';await pg.tap('a[data-s=koerper]');await pg.tap('.scans [data-scan=body]');await pg.wait_for_timeout(150);await pg.screenshot(path=OUT+'cam-intro.png');await pg.tap('#scCam');await pg.wait_for_timeout(1500);await pg.screenshot(path=OUT+'cam-body.png');tl=await T('#camL');ok('Lichtkontrolle',any(x in tl for x in('Licht passt','dunkel','hell','Gegenlicht')),tl);ok('Selbstauslöser 10 s beim Körper','10 s' in await T('#camTm'));await pg.tap('#camTm');await pg.tap('#camShot')
            for _ in range(80):
                if await pg.locator('#aiBox').count() and 'Geschätzt 16–20' in await T('#aiBox'): break
                await pg.wait_for_timeout(100)
            ok('Aufnahme und Auswertung','Geschätzt 16–20' in await T('#aiBox'),await T('#sheetBox'));await pg.keyboard.press('Escape')
        await run(p,'/tmp/vid/code.mjpeg',shot)
        async def nocam(pg,J,of,ai):
            T=lambda s:pg.inner_text(s);await pg.tap('a[data-s=heute]');await pg.evaluate("navigator.mediaDevices.getUserMedia=()=>Promise.reject(new DOMException('verboten','NotAllowedError'));0");await pg.evaluate("__T('ppgSheet()');0");await pg.wait_for_timeout(700);ok('Kamera verboten: Erklärung','nicht erlaubt' in await T('#ppS'),await T('#ppS'));await pg.keyboard.press('Escape');await pg.wait_for_timeout(200);await pg.tap('a[data-s=essen]');await pg.tap('#s-essen [data-go=scan]');await pg.wait_for_timeout(600);ok('Strichcode ohne Kamera: Nummer tippen geht','nicht erlaubt' in await T('#bcS') and await pg.is_visible('#bcI'),await T('#bcS'))
        await run(p,'/tmp/vid/code.mjpeg',nocam)
        async def ppg(pg,J,of,ai):
            T=lambda s:pg.inner_text(s);await pg.tap('a[data-s=erholung]');await pg.tap('#bPpg');await pg.wait_for_timeout(9000);t=await T('#ppT');ok('Finger erkannt, Messung läuft','noch' in t or 'Messe' in t,t);await pg.wait_for_timeout(9000);await pg.screenshot(path=OUT+'ppg-run.png');print('   nach 18 s:',await T('#ppR'),'|',await T('#ppT'))
            for _ in range(700):
                if await pg.locator('#sheetBox').count() and 'Deine Messung' in await T('#sheetBox') or 'unruhig' in await T('#sheetBox'): break
                await pg.wait_for_timeout(100)
            t=await T('#sheetBox');print('   ',t.replace('\n',' ')[:260]);await pg.screenshot(path=OUT+'ppg-done.png');r=await J('day().pm.at(-1)');ok('Messung gespeichert',r and abs(r['hr']-60)<=2,r)
            if await pg.locator('#ppM').count(): await pg.tap('#ppM');await pg.wait_for_timeout(600);ok('in den Morgen-Check übernommen',await pg.input_value('#fRhr')==str(r['hr']))
        await run(p,'/tmp/vid/finger.mjpeg',ppg)
        print('FEHLER:',bad)
asyncio.run(main())
