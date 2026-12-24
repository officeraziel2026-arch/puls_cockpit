"""Am Computer bei Google anmelden, alles per QR-Code aufs iPhone, dort ohne zweite Anmeldung. Dazu: Code mit der normalen Kamera gescannt, eingefügt, fremder Link, Trennen auf beiden Geräten."""
import asyncio,sys,io,subprocess,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from base import *;from ghmock import *;from PIL import Image,ImageFilter
bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
CID='123456789012-abcdefghijklmnopqrstuvwxyz012345.apps.googleusercontent.com';SEC='GOC'+'SPX-geheim123';URL='http://localhost:8765/test/'
UAD='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
READ="async()=>{const Z=await __T('zxLoad()'),s=document.querySelector('#sheetBox svg.qr'),i=new Image();i.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(new XMLSerializer().serializeToString(s).replace('<svg ','<svg width=\"600\" height=\"600\" '));await i.decode();const c=document.createElement('canvas');c.width=c.height=600;const x=c.getContext('2d');x.drawImage(i,0,0,600,600);return(await Z.readBarcodes(x.getImageData(0,0,600,600),{formats:['QRCode']}))[0]?.text}"
def js(pg): return lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x)
async def until(J,x,ms=15000):
    for _ in range(ms//100):
        try:
            if await J(x): return True
        except Exception: pass
        await asyncio.sleep(.1)
    return False
async def google(c,G):
    for h in('accounts.google.com','oauth2.googleapis.com','health.googleapis.com'): await c.route(f'https://{h}/**',G.route)
async def main(engine):
    server();G=GHM();cr=engine=='chromium';RT=G.rt='1//09'+'aB3_-xYz'*22+'Qw.7'  # so lang, dass der Code so dicht ist wie der echte mit allen Zugängen
    
    async with async_playwright() as p:
        # Computer: leer, nur Armband vorbereiten, anmelden
        b=await getattr(p,engine).launch();c=await b.new_context(viewport={'width':1042,'height':671},user_agent=UAD,locale='de-DE',timezone_id='Europe/Berlin',service_workers='block');await google(c,G);er=[];pg=await c.new_page();pg.on('pageerror',lambda e:er.append(str(e)));J=js(pg);T=pg.inner_text
        await pg.goto(URL);await pg.wait_for_timeout(1200);await pg.click('[data-ob=einrichtung]');await pg.wait_for_timeout(300);t=await T('#ghB');ok('Schritte klar','„JavaScript-Quellen“ bleibt leer' in t and 'Client-Secret' in t and 'Clientschlüssel' not in t);ok('Anmelden ist der Hauptknopf',await pg.evaluate("document.getElementById('ghGo').classList.contains('pri')&&!document.querySelector('#ghB [data-qr=out]').classList.contains('pri')"))
        await pg.fill('#ghCid',CID);await pg.fill('#ghSec','GOC'+'SPX-0123456789abcdefghij');ok('Eingaben sofort gemerkt',(await J('GH.cfg()'))['cid']==CID and len((await J('GH.cfg()'))['sec'])==27);await pg.reload();await pg.wait_for_timeout(900);ok('Eingaben überstehen das Neuladen',await J('GH.cfg().cid')==CID);await J("closeOb&&closeOb()");await J("location.hash='#einrichtung'");await pg.wait_for_timeout(300)
        await pg.fill('#ghSec',SEC);await pg.click('#ghGo');ok('Anmeldung und Abgleich am Computer',await until(J,"GH.info().last>0"));ok('QR-Code erscheint von allein',await until(J,"!$('sheet').hidden&&!!document.querySelector('#sheetBox svg.qr')"));await pg.wait_for_timeout(300);t=await T('#sheetBox');ok('Erklärung am Code','nicht die Kamera' in t and 'Google-Anmeldung' in t and 'kein Foto' in t,t);await pg.screenshot(path=OUT+f'qr2-{engine[:2]}-computer.png')
        r=await pg.evaluate(READ);W=URL+'#pc1='+'~'.join([CID.split('.')[0],SEC,'',RT]);ok('Inhalt des Codes',r==W,r);bx=await pg.evaluate("(()=>{const r=document.querySelector('#sheetBox svg.qr').getBoundingClientRect();return[r.width,r.top,r.bottom,innerHeight]})()");ok('Code groß und ganz im Bild',bx[0]>=330 and bx[1]>=0 and bx[2]<=bx[3],bx)
        im=await pg.locator('#sheetBox svg.qr').screenshot();await pg.keyboard.press('Escape');await pg.wait_for_timeout(300);ok('Knopf bleibt nach dem Anmelden','Per QR-Code aufs iPhone' in await T('#ghB'));await pg.screenshot(path=OUT+f'qr2-{engine[:2]}-verbunden.png')
        await J("location.hash='#heute'");await pg.wait_for_timeout(400);ok('Werte da, Profil fehlt: Hinweis, kein Körperalter',await pg.is_visible('#hSetup') and 'zuerst dein Alter' in await T('#hAge'),await T('#hAge'));await pg.reload();await pg.wait_for_timeout(1200);ok('auch nach dem Neustart',await J('+P().set')==0 and await pg.is_visible('#hSetup') and not await pg.is_visible('#ob'));await J("location.hash='#koerperalter'");await pg.wait_for_timeout(300);ok('Seite Körperalter erklärt es','Größe und dein Gewicht' in await T('#aSub') and not await pg.is_visible('#aNum'),await T('#aSub'))
        # fremder Link: nichts übernehmen
        await pg.goto('about:blank');await pg.goto(URL+'#pc1=666-boese~GOC'+'SPX-boeseboeseboese~'+'A'+'IzaBoeseboeseboeseboeseboeseboese~1//boese-boese');await pg.wait_for_timeout(1500);g=await J('GH.cfg()');ok('fremder Link ändert nichts',g['cid']==CID and not await J("LS.get('pc.key')") and 'pc1' not in pg.url and 'boese' not in pg.url,[g,pg.url]);ok('erklärt sich','Übernommen ist noch nichts' in await T('#sheetBox'));print('   Computer-Fehler:',er);ok('Computer ohne Fehler',not er)
        n0=len([x for x in G.calls if x[0]=='token' and x[1]['grant_type']=='authorization_code'])
        # iPhone in Safari: Code mit der normalen Kamera gescannt
        c2=await b.new_context(viewport={'width':393,'height':852},user_agent=UA,locale='de-DE',timezone_id='Europe/Berlin',has_touch=True,is_mobile=True,service_workers='block');await google(c2,G);e2=[];s=await c2.new_page();s.on('pageerror',lambda x:e2.append(str(x)));Js=js(s);
        if cr: await c2.grant_permissions(['clipboard-read','clipboard-write'],origin='http://localhost:8765')
        await s.goto(W);await s.wait_for_timeout(1600);t=await s.inner_text('#sheetBox');ok('Safari: erklärt den Weg','Symbol auf dem Home-Bildschirm' in t and 'QR-Code vom Computer scannen' in t,t[:200]);ok('Safari: Zugang nicht mehr in der Adresse','pc1' not in s.url,s.url);ok('Safari: nichts übernommen',not (await Js('GH.cfg()'))['cid'] and not await Js('GH.info().on'));r=await s.evaluate("(()=>{const b=document.getElementById('qrCp').getBoundingClientRect(),e=document.elementFromPoint(b.x+b.width/2,b.y+b.height/2);return!!e?.closest('#qrCp')})()");ok('Safari: liegt über der Einrichtung',r);await s.screenshot(path=OUT+f'qr2-{engine[:2]}-safari.png')
        await s.tap('#sheetBox summary');await s.wait_for_timeout(200);ok('Safari: Anleitung fürs Symbol','Zum Home-Bildschirm' in await s.inner_text('#sheetBox'));await s.screenshot(path=OUT+f'qr2-{engine[:2]}-safari2.png',full_page=True)
        if cr: await s.tap('#qrCp');await s.wait_for_timeout(200);ok('Safari: kopiert',await s.evaluate('navigator.clipboard.readText()')==W)
        await s.evaluate("document.querySelector('#sheetBox [data-close]')?.click()");await s.wait_for_timeout(400);await s.evaluate("h=>location.hash=h",'#pc1='+W.split('#pc1=')[1]);await s.wait_for_timeout(900);ok('Safari: offene Seite, zweiter Scan','Fast richtig' in await s.inner_text('#sheetBox') and 'pc1' not in s.url);ok('Safari ohne Fehler',not e2,e2);await c2.close();await b.close()
        # iPhone, App vom Home-Bildschirm: einfügen oder scannen, ohne zweite Anmeldung
        q=Image.open(io.BytesIO(im)).convert('RGB').resize((520,520)).rotate(3,expand=True,fillcolor=(235,235,235)).filter(ImageFilter.GaussianBlur(.7));f=Image.new('RGB',(1280,720),(235,235,235));f.paste(q,((1280-q.width)//2,(720-q.height)//2));os.makedirs('/tmp/vid',exist_ok=True);f.save('/tmp/vid/qr2.png');subprocess.run(['ffmpeg','-y','-loglevel','error','-loop','1','-i','/tmp/vid/qr2.png','-t','2','-r','15','-c:v','mjpeg','-pix_fmt','yuvj420p','-q:v','3','/tmp/vid/qr2.mjpeg'],check=True)
        b,c,e=await ctx(p,engine,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-video-capture=/tmp/vid/qr2.mjpeg'],perms=['clipboard-read','clipboard-write','camera'],sw='block');await google(c,G);h=await c.new_page();H=js(h);await h.goto(URL);await h.wait_for_timeout(1100)
        ok('iPhone: Einrichtung startet','Willkommen' in await h.inner_text('#ob'));await h.tap('#obNext');await h.fill('#obName','Mika');await h.fill('#obAge','30');await h.fill('#obCm','178');await h.fill('#obKg','90');await h.tap('#obNext');await h.tap('#obNext');await h.wait_for_timeout(200)
        if cr:
            await h.tap('#ob [data-qr=in]')
            for _ in range(120):
                if 'Übertragen' in await h.inner_text('#ob'): break
                await h.wait_for_timeout(100)
            ok('in der Einrichtung gescannt','Übertragen: Armband.' in await h.inner_text('#ob'),(await h.inner_text('#ob'))[-200:])
        else: await H(f"qrTake({json.dumps(W)})")
        ok('noch kein Abgleich mitten in der Einrichtung',not await H('GH.info().last') and not await H('Object.keys(S.days).filter(k=>S.days[k].rhr).length'));await h.tap('#obNext');await h.wait_for_timeout(300);ok('Startplan ohne Armband-Knopf','Startplan' in await h.inner_text('#ob') and not await h.is_visible('#obBand'));await h.tap('#obNext');ok('danach kommen die Werte von allein',await until(H,"GH.info().last>0"));ok('Profil bleibt wie eingetragen',await H('[P().name,P().age,P().cm,+P().set].join()')=='Mika,30,178,1');await h.wait_for_timeout(300);ok('Körperalter wird gezeigt',await H('ageModel().have')>=3)
        ok('ohne zweite Anmeldung',len([x for x in G.calls if x[0]=='token' and x[1]['grant_type']=='authorization_code'])==n0);await h.reload();await h.wait_for_timeout(1200);ok('Profil gilt auch nach dem Neustart',await H('+P().set')==1)
        await H("GH.forget()");await H("location.hash='#einrichtung'");await h.wait_for_timeout(300);await H("drawGh()");ok('iPhone: Text fürs Holen','Am Computer schon angemeldet' in await h.inner_text('#ghB'))
        if cr:
            # Kamera gesperrt: kopierten Code einfügen
            await h.evaluate("()=>{const m=navigator.mediaDevices;window.__gum=m.getUserMedia.bind(m);m.getUserMedia=async()=>{throw new DOMException('x','NotAllowedError')}}");await h.evaluate("t=>navigator.clipboard.writeText(t)",'irgendwas');await h.tap('#ghB [data-qr=in]');await h.wait_for_timeout(500);await h.screenshot(path=OUT+f'qr2-{engine[:2]}-scan.png');await h.tap('#qrPa');await h.wait_for_timeout(200);ok('falsche Zwischenablage','kein Code aus dem Puls-Cockpit' in await h.inner_text('#toastT') and not (await H('GH.cfg()'))['cid'],await h.inner_text('#toastT'))
            await h.evaluate("t=>navigator.clipboard.writeText(t)",W);await h.tap('#qrPa');ok('eingefügt und verbunden',await until(H,"GH.info().on&&GH.info().last>0"));await H("GH.forget()");await H("drawGh()");await h.evaluate("()=>{navigator.mediaDevices.getUserMedia=window.__gum}");await h.wait_for_timeout(300);await h.tap('#ghB [data-qr=in]')
            ok('iPhone: gescannt und verbunden',await until(H,"GH.info().on&&GH.info().last>0"));await h.wait_for_timeout(300);ok('Bericht','Verbunden' in await h.inner_text('#toastT'),await h.inner_text('#toastT'))
        else: await H(f"qrTake({json.dumps(W)})");await H('GH.sync(true)&&0');ok('iPhone: verbunden',await until(H,"GH.info().on&&GH.info().last>0"))
        await H('drawGh()');await h.screenshot(path=OUT+f'qr2-{engine[:2]}-iphone.png');ok('iPhone: verbunden angezeigt','Mit Google Health verbunden' in await h.inner_text('#ghB') and 'Jetzt aufs iPhone' not in await h.inner_text('#ghB'))
        ok('alter Code wird weiter gelesen',await H(f"qrTake('PC1\\n123-alt\\n{SEC}\\n')")==['g'] and await H('GH.cfg().cid')=='123-alt.apps.googleusercontent.com');ok('Unsinn wird abgelehnt',await H("qrTake('https://example.org/#pc1=')") is None and await H("qrTake('')") is None and await H("qrTake('#pc1=a~b')") is None and await H("qrTake('#pc1=a~b~c<img>')") is None)
        # Trennen: am Computer nur dort, auf dem iPhone überall
        ok('geteilt: Trennen widerruft nicht',await h.evaluate("(async()=>{await __T('GH.set(\"%s\",\"%s\"),GH.take(\"%s\"),GH.share()');const r=await __T('GH.off()');return r===true})()"%(CID,SEC,RT)) and not G.revoked);ok('übernommen: Trennen widerruft',await h.evaluate("(async()=>{await __T('GH.take(\"%s\")');const r=await __T('GH.off()');return r===false})()"%RT) and G.revoked)
        ok('nichts gegen die Regeln der Schnittstelle',not G.bad,G.bad);e=[x for x in e if 'Failed to load' not in x];ok('iPhone ohne Fehler',not e,e);await b.close();print('FEHLER:',bad)
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
