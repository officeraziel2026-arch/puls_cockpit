"""Neue Version in den Hauptordner des Repositorys legen (GitHub Pages liefert ihn aus).
Prüft vorher, dass beim Update von der jetzt veröffentlichten Fassung keine Daten verloren gehen.
python3 quelle/veroeffentlichen.py [--ohne-test]     danach: git add -A && git commit -m "…" && git push"""
import os,re,shutil,subprocess,sys,json,time
Q=os.path.dirname(os.path.abspath(__file__));Z=os.path.dirname(Q)
def ver(d):
    try: return re.search(r"__V__='([^']*)'",open(d+'/index.html',encoding='utf-8').read()).group(1)
    except Exception: return None
if not os.path.exists(Z+'/index.html') and '--neu' not in sys.argv: sys.exit('Über quelle/ liegt keine veröffentlichte App. Beim ersten Mal: --neu')
alt=ver(Z);subprocess.run([sys.executable,Q+'/build.py','--test'],check=True);neu=ver(Q+'/app')
if alt==neu: sys.exit(f'Nichts zu tun: {neu} ist schon veröffentlicht.')
n=json.load(open(Q+'/data/news.json',encoding='utf-8'))[0][0]
if n[:10]!=neu[:10]: print(f'Hinweis: news.json endet bei {n}. Für „Neu in dieser Version“ einen Eintrag "{neu[:10]}" ganz oben ergänzen.')
if alt and '--ohne-test' not in sys.argv:
    for e in('chromium','webkit'):
        r=subprocess.run([sys.executable,Q+'/test/update.py',e],env={**os.environ,'ALT':Z},capture_output=True,text=True);o=r.stdout+r.stderr
        if r.returncode or 'FEHLER: []' not in o: print(o[-3000:]);sys.exit(f'ABBRUCH: Beim Update {alt} -> {neu} ging in {e} etwas schief. Nichts verändert.')
        print(f'Update {alt} -> {neu} in {e}: alle Daten bleiben erhalten.')
for f in os.listdir(Z):
    if os.path.isfile(Z+'/'+f) and f not in('.gitignore','LICENSE') and not os.path.exists(Q+'/app/'+f): os.remove(Z+'/'+f);print('entfernt:',f)
for f in os.listdir(Q+'/app'): shutil.copy(Q+'/app/'+f,Z+'/'+f)
print(f'Bereit: {alt or "neu"} -> {neu}. Jetzt committen und pushen. GitHub Pages braucht ein bis zwei Minuten, der Zwischenspeicher dort bis zu zehn.')
