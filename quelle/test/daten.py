"""Nährwerte prüfen: Energie gegen Nährstoffe, Massenbilanz, Vergleich mit der US-Datenbank, keine falschen Nullen. Ohne Browser."""
import json,gzip,os,statistics as st
H=os.path.dirname(os.path.abspath(__file__));D=os.path.dirname(H)+'/data/';bad=[]
def ok(n,c,x=''): print(('ok  ' if c else 'FEHLER'),n,x if not c else '');(bad.append(n) if not c else None)
F=json.load(open(D+'foods.json',encoding='utf-8'));K=F['keys'];ix={k:i for i,k in enumerate(K)};A=F['foods'];DB={f[0]:f for f in A}
B=json.load(open(D+'bls.json',encoding='utf-8'));n=len(B['n']);bv=lambda k,i:(None if B['x'][ix[k]][i]<0 else B['x'][ix[k]][i]/10**B['d'][ix[k]])
ok('über 470 Alltags-Lebensmittel, 7140 im BLS',len(A)>=470 and n==7140,(len(A),n));ok('keine doppelten Namen',len({f[0] for f in A})==len(A),[f[0] for f in A if sum(g[0]==f[0] for g in A)>1])
v=lambda f,k:f[6+ix[k]];z=lambda x:x or 0
at=[(f[0],v(f,'kcal'),round(4*z(v(f,'prot'))+4*z(v(f,'carb'))+9*z(v(f,'fat'))+2*z(v(f,'fib'))+7*z(v(f,'alc')))) for f in A];sch=[x for x in at if abs(x[1]-x[2])>max(25,.15*x[1])];print('   Energie weicht ab bei',len(sch),sch[:9]);ok('Energie passt zu den Nährstoffen (höchstens 2 % Ausnahmen)',len(sch)<=.02*len(A),sch)
ok('Portionen zwischen 1 und 600 g',all(1<=f[4]<=600 for f in A),[f[0] for f in A if not 1<=f[4]<=600]);ok('kcal 0–900, Nährstoffe nie über 100 g',all(0<=v(f,'kcal')<=900 and all(0<=z(v(f,k))<=100 for k in('prot','fat','carb','sug','fib','sfa','alc')) for f in A))
s=[i for i in range(n) if sum(z(bv(k,i)) for k in('prot','fat','carb','fib','alc','wat'))>108];print('   Massenbilanz über 108 g:',len(s),[B['n'][i][:40] for i in s[:5]]);ok('Massenbilanz im BLS',len(s)<=30,len(s))
ok('Zucker nie über Kohlenhydraten',all(z(v(f,'sug'))<=z(v(f,'carb'))+.6 for f in A if v(f,'carb') is not None),[f[0] for f in A if z(v(f,'sug'))>z(v(f,'carb'))+.6]);ok('gesättigt nie über Fett',all(z(v(f,'sfa'))<=z(v(f,'fat'))+.6 for f in A if v(f,'fat') is not None),[f[0] for f in A if z(v(f,'sfa'))>z(v(f,'fat'))+.6 and v(f,'fat') is not None])
U=json.load(gzip.open(D+'roh/usda.json.gz','rt',encoding='utf-8'));NB=dict(kcal='208',prot='203',fat='204',sfa='606',fib='291',na='307',vA='320',vE='323',vK='430',b1='404',b2='405',b5='410',b6='415',fol='435',b12='418',vC='401',ca='301',mg='304',ph='305',ka='306',fe='303',zn='309',cu='312',mn='315')
REF=dict(kcal=2500,prot=80,fat=80,sfa=28,fib=30,na=2400,vA=850,vE=8,vK=70,b1=1.2,b2=1.4,b5=5,b6=1.6,fol=300,b12=4,vC=110,ca=1000,mg=350,ph=550,ka=4000,fe=11,zn=14,cu=1,mn=2);t=a=0;dv=[];fl=[]
for l in open(D+'roh/usda_paare.txt',encoding='utf-8'):
    if not l.strip(): continue
    nm,nb=l.strip().rsplit(' ',1);ok('Paar vorhanden: '+nm,nm in DB and nb in U) if not(nm in DB and nb in U) else None
    if nm not in DB or nb not in U: continue
    f=DB[nm]
    for k,c in NB.items():
        x,y=v(f,k),U[nb].get(c)
        if x is None or y is None: continue
        t+=1
        if k=='kcal': dv.append((x-y)/max(y,10))
        if (x>3*y or y>3*x) and abs(x-y)*f[4]/100/REF[k]>.12: a+=1;fl.append(f'{nm} {k} {x}/{y}')
print(f'   USDA-Vergleich: {len(dv)} Lebensmittel, {t} Werte, {a} deutlich anders ({100*a/t:.1f} %), Kalorien im Mittel {100*st.mean(dv):+.1f} %');ok('höchstens 2,5 % der Werte deutlich anders als in den USA',a/t<=.025,fl);ok('Kalorien im Mittel auf 4 % gleich',abs(st.mean(dv))<=.04)
r=[i for i in range(n) if B['c'][i*7] in 'TUVW' and bv('fol',i)==0 and z(bv('prot',i))>=5];print('   Folat 0 in Fisch und Fleisch:',len(r));i=B['c'].index('U711100')//7;ok('Lammfilet nicht mehr mit Schweine-Werten',bv('b1',i)<.2 and bv('b12',i)>1);i=B['c'].index('F506100')//7;ok('Granatapfel: Folat unbekannt statt 0',bv('fol',i) is None)
print('FEHLER:',bad)
