"""Macht aus der Excel-Datei des BLS 4.0 (blsdb.de, CC BY 4.0) den kleinen Auszug bls.json.gz für build_data.py.
python3 auszug.py BLS_4_0_Daten_2025_DE.xlsx
Der BLS kennzeichnet zu jedem Wert die Herkunft. Manche Nullen bedeuten dort nur „unbekannt“:
 - Folat, Vitamin A, D, K und Niacin werden aus Bestandteilen berechnet; fehlt der Bestandteil, steht trotzdem 0 da.
 - übernommene oder aus Rezepten berechnete Nullen bei B-Vitaminen und Mineralstoffen in Lebensmitteln, die ohne sie nicht vorkommen.
Solche Werte landen in „unbekannt“ und zählen in der App als fehlend, nicht als 0. Echte Messwerte 0 („Analyse“) und logische Nullen bleiben."""
import sys,os,json,gzip,openpyxl
SP=['ENERCC','PROT625','FAT','FASAT','CHO','SUGAR','FIBT','ALC','NA','VITAA','VITD','VITE','VITK','THIA','RIBF','NIAEQ','PANTAC','VITB6','BIOT','FOL','VITB12','VITC','CA','MG','P','K','FE','ZN','ID','CU','MN','F18:3CN3','WATER','F20:5CN3','F22:6CN3']
ws=openpyxl.load_workbook(sys.argv[1],read_only=True).worksheets[0];it=ws.iter_rows(values_only=True);h=next(it);IX={str(x).split(' ')[0]:i for i,x in enumerate(h) if x and '[' in str(x)}
z=lambda x:isinstance(x,(int,float));rows=[];un={}
for r in it:
    g=lambda k:r[IX[k]];q=lambda k:r[IX[k]+1];c,n=r[0],r[1];rows.append([c,n]+[g(k) if z(g(k)) else None for k in SP]);u=[]
    pr=g('PROT625') if z(g('PROT625')) else 0;leb=pr>=2 or c[0] in 'FG';tier=c[0] in 'MTUVW' or n.startswith('Eierteigwaren');null=lambda k:g(k)==0 and q(k) not in('Analyse','Logische Null')
    if g('FOL')==0 and not z(g('FOLFD')) and leb: u.append('fol')
    for k,s in(('THIA','b1'),('RIBF','b2'),('PANTAC','b5'),('VITB6','b6'),('BIOT','b7')):
        if leb and null(k): u.append(s)
    if tier and g('VITB12')==0 and q('VITB12')!='Logische Null' and 'Gemüse' not in n: u.append('b12')
    if pr>=2:
        for k,s in(('CA','ca'),('MG','mg'),('P','ph'),('K','ka'),('FE','fe'),('ZN','zn'),('CU','cu'),('ID','id')):
            if null(k): u.append(s)
        if not z(g('NIA')) and z(g('NIAEQ')): u.append('b3')
    if 'Eiklar' not in n:
        if g('VITAA')==0 and not z(g('CARTB')) and c[0] in 'FGMTUVW': u.append('vA')
        if g('VITD')==0 and not z(g('CHOCAL')) and c[0] in 'MTUVW': u.append('vD')
    if g('VITK')==0 and not z(g('VITK1')) and (leb or c[0]=='Q'): u.append('vK')
    if null('VITE') and (leb or c[0]=='Q'): u.append('vE')
    if c[0] in 'FG' and null('VITC'): u.append('vC')
    if u: un[c]=' '.join(u)
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'bls.json.gz')
gzip.open(p,'wt',encoding='utf-8').write(json.dumps({'spalten':['code','de']+SP,'zeilen':rows,'unbekannt':un},ensure_ascii=False,separators=(',',':')))
import collections
print(len(rows),'Lebensmittel,',sum(len(x.split()) for x in un.values()),'Nullen sind in Wahrheit unbekannt, bei',len(un),'Lebensmitteln:',dict(collections.Counter(k for x in un.values() for k in x.split())),os.path.getsize(p)//1024,'KB')
