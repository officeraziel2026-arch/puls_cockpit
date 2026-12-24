"""Einrichtung, KI-Schlüssel, Essen in allen Wegen."""
import asyncio,sys,io;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *;from mock import *;from PIL import Image
URL='http://localhost:8765/test/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
def jpg(w=900,h=1200):
    b=io.BytesIO();Image.new('RGB',(w,h),(180,120,90)).save(b,'JPEG');return b.getvalue()
async def main(engine):
    server()
    async with async_playwright() as p:
        b,c,e=await ctx(p,engine);ai=AI();of=OFF();await c.route('https://generativelanguage.googleapis.com/**',ai.route);await c.route('https://*.openfoodfacts.org/**',of.route);pg=await c.new_page();await pg.goto(URL);await pg.wait_for_timeout(700)
        J=lambda x:pg.evaluate("c=>{const r=__T(c);return r===undefined?null:r}",x);T=lambda s:pg.inner_text(s);tap=lambda s:pg.tap(s);W=pg.wait_for_timeout
        async def wt(sel,*txt,ms=9000):
            for _ in range(ms//100):
                try:
                    x=await pg.inner_text(sel,timeout=100) if await pg.locator(sel).count() else ''
                    if any(q in x for q in txt): return x
                except Exception: pass
                await W(100)
            return ''
        toast=lambda:pg.evaluate("document.getElementById('toast').hidden?'':document.getElementById('toastT').textContent")
        # --- Einrichtung
        ok('Einrichtung öffnet sich',await pg.is_visible('#obS h1'));await tap('#obNext');await tap('#obNext');ok('Alter fehlt: Hinweis','Alter' in await T('#obErr'))
        await pg.fill('#obName','Mika');await pg.fill('#obAge','29');await pg.fill('#obCm','182');await pg.fill('#obKg','81,5');await tap('[data-sex=m]');ok('Eingaben bleiben beim Umschalten',await pg.input_value('#obKg')=='81,5');await tap('#obNext')
        await tap('[data-goal=lean]');await tap('[data-pal="1.6"]');await tap('#obNext');ok('KI-Schritt','Kostenlose KI' in await T('#obS'))
        await pg.fill('#obKey','kurz');await tap('#obNext');ok('zu kurzer Schlüssel',"vollständiger" in await T('#obKErr'))
        ai.mode='badkeyAQ';await pg.fill('#obKey','AQ.Ab8RN6_test-key.1234567890abcdef');await tap('#obNext');await wt('#obKErr','abgelehnt');ok('falscher Schlüssel wird erkannt','abgelehnt' in await T('#obKErr'),await T('#obKErr'))
        ai.mode='ok';await pg.fill('#obKey',' "AQ.Ab8RN6_test-key.1234567890abcdeX" ');await tap('#obNext');await wt('#obS','Startplan');ok('neues Schlüsselformat AQ. angenommen','Startplan' in await T('#obS'),await T('#obS'));ok('Modell automatisch gewählt',await pg.evaluate("localStorage.getItem('pc.used')")=='gemini-helium')
        ok('Plan zeigt Eiweiß 1,6 × 81,5',' 130 g' in ' '+(await T('#obS')).replace('\n',' '),await T('#obS'));await tap('#obNext');await W(300);ok('Cockpit offen',not await pg.is_visible('#ob'));ok('Gewicht mit Komma gespeichert',await J('P().kg')==81.5)
        await pg.reload();await W(900);ok('Profil nach Neustart da',await J('P().name')=='Mika' and not await pg.is_visible('#ob'));ok('großer Speicher gefüllt',await pg.evaluate("PCDB.all('docs').then(a=>a.map(x=>x[0]).sort().join())")!='' )
        # --- Suche
        await tap('a[data-s=essen]');await tap('[data-go=search]');await W(900);await pg.fill('#q','haferfl');await W(150);ok('Suche findet beim Tippen','Haferflocken' in await T('#results'));await tap('#results button[data-i="0"]');await W(100);ok('Menge zeigt 50 g',await pg.input_value('#aG')=='50',await pg.input_value('#aG'))
        await pg.fill('#aG','62,5');ok('Summe rechnet mit',' 218 kcal' in ' '+await T('#aSum') or '217 kcal' in await T('#aSum') or '218' in await T('#aSum'),await T('#aSum'));await tap('#aOk');await W(200);ok('eingetragen',await J("day().food.length")==1 and await J("day().food[0].g")==62.5);ok('Rückgängig da','eingetragen' in await toast());await tap('#toastB');ok('Rückgängig wirkt',await J("day().food.length")==0)
        await tap('[data-go=search]');await W(100);ok('zuletzt benutzt',"Haferflocken" in await T('#favs'));await tap('#favs [data-r="0"]');await tap('#aOk');await W(150)
        # Marken
        await tap('[data-go=search]');await pg.fill('#q','skyr');await tap('#offGo');await wt('#results','Skyr Natur');t=await T('#results');ok('Marken gefunden','Skyr Natur' in t and 'Arla' in t,t);ok('kaputter Eintrag fehlt','Kaputt' not in t);await pg.locator('#results button',has_text='Falsche Angaben').tap();ok('unplausible Marke: Warnung','passen nicht zusammen' in await T('#addBox'))
        await pg.locator('#results button',has_text='Skyr Natur').tap();ok('Portion der Marke',await pg.input_value('#aG')=='150');await tap('#aOk');await W(200)
        # Mahlzeit wählen
        await tap('[data-add=Abendessen]');await W(80);await pg.fill('#q','linsensuppe');await tap('#results button[data-i="0"]');await tap('#aOk');await W(150);ok('landet beim Abendessen',await J("day().food.at(-1).sl")=='Abendessen')
        # Favorit, bearbeiten, löschen
        await tap('[data-fav=Abendessen]');await W(80);ok('Favorit gesichert',await J('S.favs.length')==1);await tap('[data-e]');await W(80);await pg.fill('#eG','400');await pg.select_option('#eS','Snack');await tap('#eOk');await W(150);ok('Eintrag geändert',await J("day().food.some(e=>e.g===400&&e.sl==='Snack')"))
        n=await J('day().food.length');await tap('[data-e]');await tap('#eDel');await W(150);ok('gelöscht',await J('day().food.length')==n-1);await tap('#toastB');await W(80);ok('zurückgeholt',await J('day().food.length')==n)
        await tap('[data-go=search]');await tap('#favs [data-fv="0"]');await W(150);ok('Favorit eingetragen',await J('day().food.length')==n+await J('S.favs[0].it.length'),[n,await J('day().food.length'),await J('S.favs'),await J('L.lastErr||""')])
        # eigener Eintrag
        await tap('[data-go=search]');await tap('.sheet summary');await pg.fill('#mN','Omas Kuchen');await pg.fill('#mK','410');await pg.fill('#mP','6,5');await tap('#mAdd');await W(150);ok('eigener Eintrag',await J("day().food.at(-1).v[IX.prot]")==6.5)
        # anderer Tag, wie am Vortag
        await tap('#fPrev');await W(80);ok('gestern',await T('#fDay')=='Gestern');await tap('[data-go=search]');await pg.fill('#q','apfel');await tap('#results button[data-i="0"]');await tap('#aOk');await W(150);ok('Eintrag für gestern',await J('S.days[dayKey(1)].food.length')==1);await tap('#fNext');await W(80)
        y=await J("SLOTS.find(s=>S.days[dayKey(1)].food.some(e=>slot(e)===s)&&!day().food.some(e=>slot(e)===s))||''");print('   Mahlzeit von gestern:',y)
        if y: await tap(f'[data-yes="{y}"]');await W(120);ok('Wie gestern',await J(f"day().food.some(e=>e.n==='Apfel')"))
        # Wasser
        await tap('[data-wa="250"]');ok('Wasser',await J('day().wa')==250);await tap('[data-mw=w]');await W(60);ok('7-Tage-Schnitt','Schnitt aus' in await T('#micS'));await tap('#micA');await tap('[data-nut=mg]');await W(100);t=await T('#sheetBox');ok('Nährstoff-Details','Gute Quellen' in t and 'Heute aus' in t);await pg.evaluate("document.querySelector('.sheet [data-src]').click()");ok('Quelle antippen: Menge',await pg.is_visible('#aOk'));await pg.keyboard.press('Escape');await W(200)
        # --- Foto
        ai.reply=FOOD;ai.calls.clear();await pg.set_input_files('#photoIn',{'name':'e.jpg','mimeType':'image/jpeg','buffer':jpg()});await wt('#aiBox','ist eingetragen');t=await T('#aiBox');ok('Foto erkannt','Hähnchen mit Reis' in t,t);d=await J("day().food.filter(e=>e.mn==='Hähnchen mit Reis und Brokkoli').map(e=>[e.n,e.g,Math.round(e.v[0]),e.v[IX.b6]])");print('   ',d);ok('Nährwerte aus der Datenbank ergänzt',len(d)==4 and d[0][3] and d[2][3]);ok('unbekanntes bleibt KI-Wert',d[3][2]==350);ok('verrutschter Listenplatz erkannt: Reis bleibt Reis',100<d[1][2]<135,d[1])
        im=ai.calls[0][1]['contents'][0]['parts'];ok('Bild wurde mitgeschickt','inline_data' in im[0] and len(im[0]['inline_data']['data'])>500)
        g0=sum(x[1] for x in d);await pg.fill('#rvT','500');await pg.keyboard.press('Tab');await W(200);ok('Waage-Gewicht verteilt',abs(await J("day().food.filter(e=>e.mn==='Hähnchen mit Reis und Brokkoli').reduce((a,e)=>a+e.g,0)")-500)<=3)
        await tap('#aiBox [data-del]');await W(120);ok('Bestandteil entfernt',await J("day().food.filter(e=>e.mn==='Hähnchen mit Reis und Brokkoli').length")==3)
        await pg.fill('#rvH','war Vollkornreis');await pg.keyboard.press('Enter');await W(150);await wt('#aiBox','ist eingetragen');ok('Korrektur ersetzt statt zu verdoppeln',await J("day().food.filter(e=>e.mn==='Hähnchen mit Reis und Brokkoli').length")==4);ok('Korrektur ging an die KI','war Vollkornreis' in json.dumps(ai.calls[-1][1],ensure_ascii=False));await tap('#aiBox .pri');await W(200)
        # Fehlerfälle
        n=await J('day().food.length')
        for m,w in(('quota_day','Tageslimit'),('region','Standort'),('offline','Internet'),('blocked','Sicherheitsfilter'),('garbage','unvollständig'),('badkey','abgelehnt'),('down','überlastet')):
            ai.mode=m;await pg.evaluate("localStorage.removeItem('pc.mx')");await tap('[data-go=text]');await pg.fill('#tIn','zwei Eier');await tap('#tGo');t=await wt('#aiBox',w);ok('Fehler verständlich: '+m,w in t,t);await pg.keyboard.press('Escape');await W(150)
        ai.mode='ok';ok('Fehler tragen nichts ein',await J('day().food.length')==n);await pg.evaluate("localStorage.removeItem('pc.mx')");ai.quota={'gemini-helium'};ai.calls.clear();await tap('[data-go=text]');await pg.fill('#tIn','Reis mit Huhn');await tap('#tGo');await wt('#aiBox','ist eingetragen');ok('Ausweichmodell bei Tageslimit',[x[0] for x in ai.calls]==['gemini-helium','gemini-4-hydrogen'],[x[0] for x in ai.calls]);ok('trotzdem eingetragen',await J('day().food.length')==n+4);await tap('#rvUndo');await W(150);ok('alles entfernen',await J('day().food.length')==n);ai.quota=set()
        # --- Coach
        await tap('a[data-s=coach]');await W(200);ai.reply='**Hallo Mika.** Iss heute Abend:\n- 250 g Magerquark\n- 200 g Kartoffeln\n\nDas passt zu deinem Ziel.';ai.calls.clear();await tap('#sugg button');await wt('#chat','Das passt zu deinem Ziel');t=await pg.inner_html('#chat');ok('Coach antwortet formatiert','<b>Hallo Mika.</b>' in t and '<li>250 g Magerquark</li>' in t,t[-300:]);bd=json.dumps(ai.calls[0][1],ensure_ascii=False);ok('Coach kennt die Werte','Mika' in bd and 'Magnesium' in bd and 'kcal' in bd);print('    Datenblock:',len(bd),'Zeichen')
        await pg.reload();await W(900);await tap('a[data-s=coach]');await W(200);ok('Gespräch bleibt nach Neustart','Magerquark' in await T('#chat'));await tap('#cNew');await W(80);ok('neues Gespräch','Hi Mika' in await T('#chat'));await tap('#toastB');ok('Gespräch zurück','Magerquark' in await T('#chat'))
        # Tagesplan mit KI
        await tap('a[data-s=heute]');await W(200);ok('Tagesplan ohne KI da',len(await T('#hPlan ul'))>40);ai.reply=json.dumps({"titel":"Ruhig bleiben","punkte":[{"bereich":"training","text":"Geh 30 Minuten spazieren."},{"bereich":"essen","text":"Iss 250 g Magerquark."},{"bereich":"unsinn","text":"Schlaf früh."}]});await tap('#plGo');await wt('#hPlan','Ruhig bleiben');ok('KI-Tagesplan','Ruhig bleiben' in await T('#hPlan'));await tap('#plBack');await W(80);ok('zurück zum festen Plan','Ruhig bleiben' not in await T('#hPlan'))
        # KI-Seite
        await pg.evaluate("location.hash='#ki'");await W(150);ok('Schlüssel steht verdeckt da',await pg.evaluate("document.getElementById('kKey').type==='text'&&getComputedStyle(document.getElementById('kKey')).webkitTextSecurity==='disc'") and await pg.input_value('#kKey')!='');ai.reply='OK';await tap('#kSave');await wt('#kMsg','Funktioniert');ok('Test ok','Funktioniert' in await T('#kMsg'),await T('#kMsg'));await tap('#kDel');await W(100);ok('gelöscht',await pg.evaluate("localStorage.getItem('pc.key')") is None);await tap('a[data-s=essen]');await tap('#s-essen [data-go=photo]');await W(200);ok('ohne Schlüssel führt Foto zur Einrichtung','#ki' in pg.url)
        print(engine,'Seitenfehler:',[x for x in e if 'Failed to load resource' not in x and 'due to access control' not in x],'letzter Fehler:',await J('L.lastErr||""'),'| FEHLER:',bad);await b.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else 'chromium'))
