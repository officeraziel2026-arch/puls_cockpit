"""Erholung, Training, Körper, Scans, Pflege, Verlauf, Backup, Tageswechsel, alte Daten."""
import asyncio,sys,io;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg(col=(180,120,90),w=900,h=1200):
    b=io.BytesIO();Image.new('RGB',(w,h),col).save(b,'JPEG');return b.getvalue()
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);ai=AI();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.route('https://*.openfoodfacts.org/**',OFF().route)
        S=mkseed(days=40);k0=max(S['days']);S['days'][k0].update(rec=None,hrv=None,rhr=None,sl=None,bt=None,wt=None,ss=None,w=[],trimp=0,tk=0,z=[0]*5,mv=[0,0],food=[],c=[],wa=0);await c.add_init_script(seed_js(S,"localStorage.setItem('pc.key','AQ.testtesttesttesttesttest')"));pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(1000)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);tap=lambda s:pg.tap(s);W=pg.wait_for_timeout;go=lambda s:pg.evaluate(f"location.hash='#{s}'")
        toast=lambda:pg.evaluate("document.getElementById('toast').hidden?'':document.getElementById('toastT').textContent")
        async def wt(sel,*txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if any(q in x for q in txt): return x
                except Exception: pass
                await W(100)
            return ''
        # --- Morgen-Check
        await tap('[data-go=check]');await W(400);ok('Check öffnet sich im Fenster',await pg.is_visible('#tcOk'));await J("goTo('erholung','recForm')");await W(500);ok('Morgen-Check öffnet','#erholung' in pg.url and await pg.is_hidden('#sheet'));await pg.fill('#fRhr','999');await tap('#bRec');ok('Ruhepuls-Grenze','zwischen 30 und 120' in await T('#recMsg'));await pg.fill('#fRhr','54');await pg.fill('#fHrv','abc');await tap('#bRec');ok('HRV unlesbar','HRV bitte' in await T('#recMsg'));await pg.fill('#fHrv','58');await pg.fill('#fBt','23:10');await pg.fill('#fWt','06:50');await pg.keyboard.press('Tab');ok('Schlaf aus Zeiten vorgeschlagen (90 % von 7:40)',await pg.input_value('#fSl')=='6,9',await pg.input_value('#fSl'))
        await pg.fill('#fSl','7,25');await pg.check('#j_alk');await tap('#bRec');await W(200);d=await J('day()');ok('gespeichert',d['rhr']==54 and d['hrv']==58 and d['sl']==7.25 and d['bt']==1390 and d['wt']==410 and d['j']==['alk'],d);ok('Erholung berechnet',1<=d['rec']<=99,d.get('rec'));r=await T('#recRes');ok('Anzeige',f"{d['rec']}%" in r and '58 ms' in r);ok('Schlafkarte',await pg.is_visible('#slpCard') and 'Letzter Kaffee' in await T('#slpB'))
        # Atmung
        await tap('[data-bt=sig]');ok('Seufzen gewählt','Balban' in await T('#brT'));await tap('#bBr');await W(3400);t=await T('#orbT');ok('Atemtakt läuft',t=='Nochmal kurz ein',t);await tap('#bBr');ok('beendet','beendet' in await T('#brRes'))
        # Diagramm antippen
        bb=await pg.locator('#trend .plt').bounding_box();await pg.locator('#trend .plt').scroll_into_view_if_needed();bb=await pg.locator('#trend .plt').bounding_box();await pg.touchscreen.tap(bb['x']+bb['width']*.5,bb['y']+bb['height']*.5);t=await T('#trend .cho');ok('HRV-Diagramm zeigt Wert','ms' in t,t)
        # --- Training
        await tap('a[data-s=training]');await W(150);await tap('#bWork');await W(100);await tap('#wOk');ok('Dauer fehlt','Dauer' in await T('#wPrev'));await pg.fill('#wDur','50');await pg.fill('#wAvg','150');t=await T('#wPrev');ok('Vorschau','kcal' in t and 'Belastung heute' in t,t);tr0=await J('day().trimp');await tap('#wOk');await W(200);w=await J('day().w[0]');ok('Training gespeichert',w['dur']==50 and w['avg']==150 and w['kc']>500,w);ok('Belastung stieg',await J('day().trimp')>tr0+30);tk=await J('day().tk');ok('Kalorien nur über dem Alltag',0<tk<w['kc'])
        await tap('#wList [data-wx]');await W(120);ok('gelöscht: alles zurück',abs(await J('day().trimp')-tr0)<.01 and await J('day().tk')==0);await tap('#toastB');await W(100);ok('zurückgeholt',await J('day().w.length')==1)
        await tap('#bWork');await pg.select_option('#wTyp','kraft');await pg.fill('#wDur','60');await pg.fill('#xN','Bankdrücken');await pg.locator('#xN').blur();await W(50);ok('letzte Werte vorgeschlagen',await pg.input_value('#xK')!='' ,await pg.input_value('#xK'));await pg.fill('#xS','4');await pg.fill('#xR','8');await pg.fill('#xK','92,5');await tap('#xAdd');await pg.fill('#xN','Klimmzug');await pg.fill('#xR','10');await tap('#wOk');await W(200);x=await J('day().w.at(-1).ex');ok('Übungen gespeichert',len(x)==2 and x[0]['kg']==92.5,x);t=await T('#liftB');ok('Bestwert erkannt','Bestwert' in t,t);await tap('.wn');await W(100);ok('Trainingsdetails','Kalorien' in await T('#sheetBox'));await pg.keyboard.press('Escape');await W(150)
        await tap('#bWork');await tap(f"[data-wd='{await J('dayKey(1)')}']");await pg.fill('#wDur','30');n=await J('(S.days[dayKey(1)].w||[]).length');await tap('#wOk');await W(120);ok('Training für gestern',await J('S.days[dayKey(1)].w.length')==n+1)
        # Screenshot-Training
        ai.reply='{"ok":true,"sportart":"rad","dauer_min":72,"puls_avg":131,"kcal":640,"datum":null}';await tap('#bWork');await tap('[data-scan=work]');await W(150);await tap('#scGo');await pg.set_input_files('#scanIn',{'name':'s.png','mimeType':'image/png','buffer':jpg()});await wt('#sheetBox','Aus dem Screenshot gelesen');ok('Training aus Screenshot',await pg.input_value('#wDur')=='72' and await pg.input_value('#wTyp')=='rad');await tap('#wOk');await W(150)
        # --- Körper
        await tap('a[data-s=koerper]');await W(200);await pg.fill('#mKg','9');await tap('#mSave');ok('Gewicht unplausibel','zwischen 20 und 350' in await T('#mMsg'));await pg.fill('#mKg','80,2');await pg.fill('#mW','85');await tap('#mSave');await W(100);t=await T('#mMsg');ok('nur Taille: RFM','Mit Halsumfang' in t and '21,2' in t,t);await pg.fill('#mW','85');await pg.fill('#mN2','38,5');await tap('#mSave');await W(100);t=await T('#mMsg');ok('Taille und Hals: Navy mit Gegenprobe','Gegenprobe' in t,t);ok('Profilgewicht folgt',await J('P().kg')==80.2)
        n=await J('S.body.log.length');await tap('#bHist [data-bx]');await W(100);ok('Messung gelöscht',await J('S.body.log.length')==n-1);await tap('#toastB');await W(80);ok('Messung zurück',await J('S.body.log.length')==n);await pg.fill('#mGoal','8');await pg.keyboard.press('Tab');await W(80);ok('ungesundes Ziel: Hinweis','ungesund' in await T('#mMsg') and 'ich rechne mit 10 %' in await T('#bGoal'));await pg.fill('#mGoal','12');await pg.keyboard.press('Tab')
        # Scans
        async def scan(k,reply,want,sel='.scans '):
            ai.reply=reply;await tap(f'{sel}[data-scan={k}]');await W(150);await tap('#scGo');await pg.set_input_files('#scanIn',[{'name':'a.jpg','mimeType':'image/jpeg','buffer':jpg()}]);t=await wt('#aiBox',*want);ok('Scan '+k,bool(t),await pg.inner_text('#sheetBox') if await pg.is_visible('#sheetBox') else 'zu');await pg.evaluate("document.querySelector('#aiBox [data-close]')?.click()");await W(200)
        bf=await J('bodyNow().bf');await scan('body','{"ok":true,"lo":20,"hi":25,"sicherheit":"mittel","merkmale":["wenig Definition am Bauch"],"foto":"Licht von vorn"}',['Geschätzt 20–25 %']);ok('Foto überschreibt Maßband nicht',await J('bodyNow().bf')==bf)
        await scan('face','{"ok":true,"werte":{"akne":1,"mitesser":2,"roetung":0,"flecken":1,"textur":0,"linien":0,"trocken":1,"glanz":2},"notizen":{"mitesser":"Nase"},"zusammenfassung":"Leichte Mischhaut.","arzt":false,"arzt_grund":"","foto":""}',['Haut-Index']);ok('Haut-Index 71',await J('faceIdx(S.care.fh.at(-1).f)')==71,await J('faceIdx(S.care.fh.at(-1).f)'))
        await scan('teeth','{"ok":true,"vita":"A2","sicherheit":"mittel","verfaerbung":1,"belag":1,"zahnfleisch":0,"notiz":"ok","arzt":true,"arzt_grund":"dunkle Stelle oben links"}',['Zahnfarbe etwa A2']);ok('Arzt-Hinweis sichtbar','dunkle Stelle' in await T('#teethRes'))
        await scan('product','{"ok":true,"name":"Retinol Serum","marke":"Test","bereich":"haut","typ":"retinoid","wirkstoffe":[{"n":"Retinol","k":"0,3 %"}],"fluorid_ppm":null,"lsf":null,"h2o2_prozent":null,"zeit":"abends","notiz":"abends"}',['Retinol Serum'],'');t=await T('#prods');ok('Warnung ohne Sonnenschutz','Sonnenschutz Pflicht' in t,t);await tap('#prods [data-px]');await W(80);ok('Produkt entfernt',await J('S.care.prods.length')==0)
        await scan('scale','{"ok":true,"kg":79.9,"bf":17.1}',['79,9 kg'],'');ok('Waage übernommen',await J('P().kg')==79.9);ai.reply='{"ok":false,"grund":"Kein Gesicht zu sehen."}';await tap('.scans [data-scan=face]');await tap('#scGo');await pg.set_input_files('#scanIn',{'name':'a.jpg','mimeType':'image/jpeg','buffer':jpg()});ok('Scan nicht möglich: Grund',bool(await wt('#aiBox','Kein Gesicht')));await pg.keyboard.press('Escape');await W(200)
        # Vergleichsfotos
        for col in((200,80,80),(80,200,80)):
            ai.reply='{"ok":true,"vita":"A1","sicherheit":"mittel","verfaerbung":0,"belag":0,"zahnfleisch":0,"notiz":"","arzt":false}';await tap('.scans [data-scan=teeth]');await W(120);await pg.check('#scKeep');await tap('#scGo');await pg.set_input_files('#scanIn',{'name':'a.jpg','mimeType':'image/jpeg','buffer':jpg(col)});await wt('#aiBox','Zahnfarbe');await pg.evaluate("document.querySelector('#aiBox [data-close]').click()");await W(300)
        ok('Vorher/Nachher',await pg.is_visible('#cmp') and await pg.evaluate("PCDB.all('photos').then(a=>a.length)")==2);await tap('#phDel');await W(200);ok('Foto gelöscht',await pg.evaluate("PCDB.all('photos').then(a=>a.length)")==1)
        # --- Heute: Pflege
        await tap('a[data-s=heute]');await W(200);await tap('[data-c=zm]');await tap('[data-c=za]');await tap('[data-c=fl]');await tap('[data-c=pm]');await W(80);ok('Pflege komplett ohne Sonnenschutz im Winter','komplett' in await toast() and '4 von 4' in await T('#hCareS'),await T('#hCareS'));ok('Vers da',len(await T('#hVerse q'))>20)
        # Zurück-Geste schließt Fenster
        await tap('[data-go=work]');await W(100);await pg.go_back();await W(200);ok('Zurück schließt nur das Fenster',not await pg.is_visible('#sheetBox') and '#heute' in pg.url,pg.url)
        await go('verlauf');await W(200);ok('Wochenbericht','Erholung' in await T('#wkRep'));await tap('[data-hr=w]');await W(100);ok('12 Wochen',await pg.locator('#cRec .bc1').count()==12);await pg.locator('#cRec .plt').tap();t=await T('#cRec .cho');ok('Säule antippen','Woche ab' in t,t);await tap('#navBack');await W(150);ok('zurück zu Mehr','#mehr' in pg.url)
        # Studien
        await go('methoden');await W(150);ok('Studienzahl','Studien und Leitlinien' in await T('#stN'));await tap('#stB details summary');ok('Studie mit Link',await pg.locator('#stB details[open] a').first.get_attribute('href')=='https://doi.org/10.1016/s0735-1097(00)01054-8')
        # Körperalter
        await go('koerperalter');await W(150);await pg.fill('#bVo2','48,5');await W(60);ok('VO2max mit Komma',await J('P().vo2')==48.5);await pg.fill('#bSteps','12000');await W(60);ok('eigener Wert zählt',await J("ageModel().R.find(r=>r.n==='Schritte').txt")=='12.000 pro Tag');await pg.fill('#bSteps','');await W(50);ok('leer: wieder automatisch',await J("P().ba.steps")=='' and '12.000' not in await J("ageModel().R.find(r=>r.n==='Schritte').txt"))
        # Profil
        await go('profil');await W(120);await pg.fill('#pAge','7');await pg.keyboard.press('Tab');await W(60);ok('Alter-Grenze',await pg.input_value('#pAge')=='29');await pg.select_option('#pProt','2');await W(60);ok('Eiweißziel 2,0',await J('protTarget()')==round(2*79.9))
        # --- Backup, Tabelle, Löschen, Laden
        await go('daten');await W(200);await pg.evaluate("navigator.canShare=()=>false")
        async with pg.expect_download() as dl: await tap('#bFile')
        f=await (await dl.value).path();bk=open(f,encoding='utf-8').read();o=json.loads(bk);ok('Backup-Datei',len(o['days'])>=40 and o['prof']['name']=='Mika');await tap('#s-daten .sum')
        async with pg.expect_download() as dl: await tap('#bCsv')
        cs=open(await (await dl.value).path(),encoding='utf-8-sig',newline='').read().split('\r\n');ok('Tabelle',len(cs)>=41 and cs[0].startswith('"Datum"'),cs[:2]);print('    ',cs[-1])
        before=await J("JSON.stringify([Object.keys(S.days).length,Object.values(S.days).reduce((a,d)=>a+d.food.length,0),Math.round(Object.values(S.days).reduce((a,d)=>a+d.trimp,0)),Object.values(S.days).reduce((a,d)=>a+(d.w||[]).length,0)])")
        await tap('#bWipe');await tap('#wipeNo');ok('Abbrechen löscht nichts',await J('Object.keys(S.days).length')>30);await tap('#bWipe');await tap('#wipeYes');await W(600);ok('Tagesdaten weg',await J("Object.values(S.days).filter(d=>d.u).length")==0);await pg.set_input_files('#bLoadIn',{'name':'b.json','mimeType':'application/json','buffer':bk.encode()});await W(500);J2="JSON.stringify([Object.keys(S.days).length,Object.values(S.days).reduce((a,d)=>a+d.food.length,0),Math.round(Object.values(S.days).reduce((a,d)=>a+d.trimp,0)),Object.values(S.days).reduce((a,d)=>a+(d.w||[]).length,0)])";ok('Backup geladen',await J(J2)==before,[before,await J(J2)])
        await pg.set_input_files('#bLoadIn',{'name':'b.json','mimeType':'application/json','buffer':bk.encode()});await W(400);ok('zweimal laden verdoppelt nichts',await J(J2)==before,[before,await J(J2)]);await pg.set_input_files('#bLoadIn',{'name':'x.json','mimeType':'application/json','buffer':b'kaputt'});await W(150);ok('kaputte Datei','nicht wie ein Backup' in await T('#bkMsg'))
        await W(500);await pg.reload();await W(900);ok('nach Neustart alles da (großer Speicher)',await J(J2)==before,[before,await J(J2)])
        # Kaputter Startspeicher: Rettung aus dem großen Speicher
        await pg.evaluate("localStorage.setItem('pulscockpit.v1','{kaputt')");await pg.evaluate("__T('L.gone=1')");await pg.reload();await W(1000);ok('Startspeicher kaputt: Daten gerettet',await J(J2)==before and await J('P().name')=='Mika' and not await pg.is_visible('#ob'),[await J(J2)])
        # Zurücksetzen
        await go('daten');await W(200);await tap('#bReset');await tap('#wipeYes');await W(1500);ok('App zurückgesetzt: Einrichtung startet',await pg.is_visible('#ob') and await pg.evaluate("localStorage.getItem('pc.key')") is None)
        print(engine,'Seitenfehler:',[x for x in e if 'Failed to load resource' not in x and 'access control' not in x],'letzter:',await J('L.lastErr||""'),'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
