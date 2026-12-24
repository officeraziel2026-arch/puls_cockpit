"""Alle Tests nacheinander, am Ende eine kurze Liste. python3 test/alle.py [chromium|webkit|beide] [schnell]
Vorher: python3 build.py --test"""
import subprocess,sys,os,time
H=os.path.dirname(os.path.abspath(__file__));A=sys.argv[1] if len(sys.argv)>1 else 'chromium';S='schnell' in sys.argv
E=['chromium','webkit'] if A=='beide' else [A]
MIT=['flow1','flow2','flow3','qr2','schluessel','etikett','vitamin','spende','sauna','wege','persoenlich','haut','piste','pistegh','claude','calib','gemma','gym','vorschlag','sup','aehnlich','rund','schutz','zeiten']+([] if S else ['update','jahre','kaputt','leben'])
OHNE=['daten','formulas','qr','hosts','pistesim']+([] if S else ['migrate','offline','cam','ppg','search'])
bad=[]
def lauf(n,*a):
    if n=='update' and not os.path.isdir(os.environ.get('ALT','/tmp/old_app/app/')): print('übersprungen: update (ALT= auf die veröffentlichte Fassung setzen)');return
    t=time.time()
    try: r=subprocess.run([sys.executable,f'{H}/{n}.py',*a],capture_output=True,text=True,timeout=900);o=r.stdout+r.stderr;f=[x for x in o.split('\n') if x.startswith('FEHLER ') or 'Traceback' in x or 'Error:' in x];gut=r.returncode==0 and not f
    except subprocess.TimeoutExpired: f=['Zeit abgelaufen'];gut=False
    print(('gut   ' if gut else 'FEHLER'),n,*a,f'{time.time()-t:.0f} s',*(['']+f[:6] if not gut else []),sep=' ' if gut else '\n   ',flush=True)
    if not gut: bad.append(' '.join((n,)+a))
for e in E:
    for n in MIT: lauf(n,e)
for n in OHNE: lauf(n,*(['schnell'] if S and n=='pistesim' else []))
print('\nErgebnis:','alles gut' if not bad else 'Fehler in: '+', '.join(bad));sys.exit(1 if bad else 0)
