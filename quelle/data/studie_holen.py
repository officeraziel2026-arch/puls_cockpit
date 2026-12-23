"""Studie von PubMed in studien_db.json holen: python3 studie_holen.py kuerzel=PMID [kuerzel=PMID …], danach in studies_src.py verwenden."""
import json,urllib.request,xml.etree.ElementTree as E,sys,os
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'studien_db.json');db=json.load(open(P,encoding='utf-8'))
new=dict(a.split('=') for a in sys.argv[1:]);inv={v:k for k,v in new.items()}
x=E.fromstring(urllib.request.urlopen('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(new.values()),timeout=60).read())
for a in x.iter('PubmedArticle'):
    pm=a.find('.//PMID').text;k=inv[pm]
    ab=' '.join((('['+p.get('Label')+'] ') if p.get('Label') else '')+''.join(p.itertext()) for p in a.iter('AbstractText'))
    d=[i.text for i in a.findall('.//PubmedData/ArticleIdList/ArticleId') if i.get('IdType')=='doi']
    au=[(n.findtext('LastName') or n.findtext('CollectiveName') or '') for n in a.findall('.//AuthorList/Author')][:12]
    db[k]=dict(pmid=pm,ti=''.join(a.find('.//ArticleTitle').itertext()),jo=a.findtext('.//Journal/ISOAbbreviation'),yr=a.findtext('.//Journal/JournalIssue/PubDate/Year') or (a.findtext('.//PubDate/MedlineDate') or '')[:4],vol=a.findtext('.//Volume') or '',pg=a.findtext('.//MedlinePgn') or '',doi=(d or [''])[0],au=au,ab=ab)
    r=db[k];print(k,r['yr'],r['jo'],'|',r['ti'][:90],'|',r['doi'],'|',au[:2])
json.dump(db,open(P,'w',encoding='utf-8'),ensure_ascii=False,indent=1);print(len(db))
