"""Baut foods.json (Alltagsliste, steckt in der App) und bls.json (ganzer Bundeslebensmittelschluessel).
Quelle: Max Rubner-Institut (2025), BLS 4.0, CC BY 4.0, DOI 10.25826/Data20251217-134202-0. Ergaenzung: USDA SR Legacy (gemeinfrei)."""
import json,csv,glob,os,gzip
K=[('kcal','ENERCC',0,1),('prot','PROT625',1,1),('fat','FAT',1,1),('sfa','FASAT',1,1),('carb','CHO',1,1),('sug','SUGAR',1,1),('fib','FIBT',1,1),('alc','ALC',1,1),('na','NA',0,1),
 ('vA','VITAA',0,1),('vD','VITD',2,1),('vE','VITE',2,1),('vK','VITK',1,1),('b1','THIA',3,1),('b2','RIBF',3,1),('b3','NIAEQ',2,1),('b5','PANTAC',2,1),('b6','VITB6',3,.001),('b7','BIOT',1,1),('fol','FOL',0,1),('b12','VITB12',2,1),('vC','VITC',1,1),
 ('ca','CA',0,1),('mg','MG',0,1),('ph','P',0,1),('ka','K',0,1),('fe','FE',2,1),('zn','ZN',2,1),('id','ID',1,1),('cu','CU',3,.001),('mn','MN',2,.001),('ala','F18:3CN3',2,1),('epa',None,0,1),('wat','WATER',0,1)]
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_b=json.load(gzip.open('data/roh/bls.json.gz','rt',encoding='utf-8'));R=[dict(zip(_b['spalten'],z)) for z in _b['zeilen']]
num=lambda x:x if isinstance(x,(int,float)) else None
def vec(r):
    o=[]
    for k,c,d,f in K:
        if k=='epa':
            a,b=num(r['F20:5CN3']),num(r['F22:6CN3']);v=None if a is None and b is None else 1000*((a or 0)+(b or 0))
        else: v=num(r[c]);v=None if v is None else v*f
        o.append(None if v is None else (round(v,d) if d else int(round(v))))
    return o
V={r['code']:vec(r) for r in R};NAME={r['code']:r['de'] for r in R}
# Nullen, die im BLS nur 'unbekannt' bedeuten (siehe roh/auszug.py), zaehlen als fehlend
_ix={k[0]:i for i,k in enumerate(K)};NUL=0
for c,ks in _b['unbekannt'].items():
    for k in ks.split(): V[c][_ix[k]]=None;NUL+=1
# ---- offensichtliche Fehlwerte im BLS 4.0, gefunden durch Vergleich mit den eigenen Zubereitungsformen und Schwesterprodukten
IK={k[0]:i for i,k in enumerate(K)}
FIX={}
for c,n in NAME.items():
    # Retinol 414 ug in entrahmter Milch (Umrechnungsfehler); laktosefreie entrahmte Milch im BLS: 3 ug
    if c[0]=='M' and ('höchstens 0,1 % Fett, pasteurisiert' in n and 'laktosefrei' not in n or n.startswith('Milchmischgetränk < 1 % Fett')) and (V[c][IK['vA']] or 0)>200: FIX[c]={'vA':3}
    # Phosphor der tiefgefrorenen Scholle um den Faktor 1000 zu klein: Werte der frischen Scholle
    if c.startswith('T3052') and (V[c][IK['ph']] or 0)<2: FIX[c]={'ph':V['T3051'+c[5:]][IK['ph']]}
FIX['G760132']={'fol':44}            # 1,5 ug; tiefgefroren gekocht behalten Erbsen 55 % des Folats, roh sind es 80 ug
FIX['F306100']={'mn':0.6}            # 600 mg statt 0,6 mg
FIX['T105702']={'b12':8.9,'ca':382}  # B12 0,16 ug, roh 8,3; Calcium mit Graeten (USDA 15088)
# Schaf Filet (U711, U733) traegt in BLS 4.0 Zeile fuer Zeile die Werte vom Schweinefilet (U611100: B1 0,95 mg, B12 0,25 ug). Vitamine und Mineralstoffe
# darum vom Schaf-Ruecken (U821100, gleich mager), Verluste beim Garen wie im Eintrag selbst
for c in NAME:
    if c[:4] in('U711','U733'):
        for k in('vA','vD','vE','vK','b1','b2','b3','b5','b6','b7','fol','b12','ca','mg','ph','ka','fe','zn','id','cu','mn'):
            g,w,x=V['U821100'][IK[k]],V['U711100'][IK[k]],V[c][IK[k]];d=next(q[2] for q in K if q[0]==k)
            FIX.setdefault(c,{})[k]=g if g is None or not w or x is None else (round(x*g/w,d) if d else int(round(x*g/w)))
for c,f in FIX.items():
    for k,x in f.items(): print('  korrigiert',c,NAME[c][:60],k,V[c][IK[k]],'->',x);V[c][IK[k]]=x
# ---- USDA fuer Lebensmittel, die im BLS fehlen
USDA=json.load(gzip.open('data/roh/usda.json.gz','rt',encoding='utf-8'))   # alle SR-Legacy-Lebensmittel: NDB-Nummer -> {'n': Name, Naehrstoffnummer: Menge pro 100 g}
U={'kcal':'208','prot':'203','fat':'204','sfa':'606','carb':'205','sug':'269','fib':'291','alc':'221','na':'307','vA':'320','vD':'328','vE':'323','vK':'430','b1':'404','b2':'405','b3':'406','b5':'410','b6':'415','fol':'435','b12':'418','vC':'401','ca':'301','mg':'304','ph':'305','ka':'306','fe':'303','zn':'309','cu':'312','mn':'315','ala':'619','wat':'255'}
cur=[l.rstrip('\n').split('|') for l in open('data/curated.txt',encoding='utf-8') if l.count('|')>=5]
raw={c[2]:{k:v for k,v in USDA[c[2][5:]].items() if k!='n'} for c in cur if c[2].startswith('USDA:')}
for c,x in raw.items():
    o=[]
    for k,_,d,f in K:
        v=x.get(U.get(k)) if k!='epa' else (1000*((x.get('629') or 0)+(x.get('621') or 0)) if '629' in x or '621' in x else None)
        if k=='carb' and v is not None: v=max(0,v-(x.get('291') or 0))   # USDA: Kohlenhydrate inkl. Ballaststoffe -> verfuegbare
        if k=='b3' and v is not None and x.get('501'): v+=x['501']*1000/60 # Niacin-Aequivalente aus Tryptophan
        o.append(None if v is None else (round(v,d) if d else int(round(v))))
    V[c]=o
# in den USA angereichertes Mehl: diese Werte gelten fuer deutsche Ware nicht, darum unbekannt
for c,ks in {'USDA:6583':['b1','b2','b3','fol','fe'],'USDA:18274':['fol'],'USDA:18019':['fol']}.items():
    for k in ks: V[c][IK[k]]=None
foods=[]
for n,cat,code,pl,pg,al in (c[:6] for c in cur):
    assert code in V,(n,code);foods.append([n,cat,code,pl,float(pg) if '.' in pg else int(pg),al]+V[code])
json.dump({'keys':[k[0] for k in K],'dec':[k[2] for k in K],'fix':len(FIX),'nul':NUL,'foods':foods},open('data/foods.json','w'),ensure_ascii=False,separators=(',',':'))
cols=[]
for i,(k,c,d,f) in enumerate(K): cols.append([-1 if V[r['code']][i] is None else int(round(V[r['code']][i]*10**d)) for r in R])
b={'v':'4.0','k':[k[0] for k in K],'d':[k[2] for k in K],'c':''.join(r['code'] for r in R),'n':[r['de'] for r in R],'x':cols}
s=json.dumps(b,ensure_ascii=False,separators=(',',':'));open('data/bls.json','w').write(s)
print(len(foods),'Alltag',os.path.getsize('data/foods.json')//1024,'KB |',len(R),'BLS',len(s.encode())//1024,'KB, gzip',len(gzip.compress(s.encode()))//1024,'KB')
f={x[0]:dict(zip([k[0] for k in K],x[6:])) for x in foods}
for n in ['Haferflocken','Vollmilch 3,5 %','Lachs gebraten','Whey-Protein (Pulver)','Energydrink','Chiasamen']: print(n,f[n])
