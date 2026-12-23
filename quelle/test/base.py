"""Gemeinsame Testhilfen: lokaler Server, iPhone-Größe, Fehlersammler."""
import asyncio,json,os,sys,subprocess,socket,time
from playwright.async_api import async_playwright
URL='http://localhost:8765/puls-cockpit/'
HIER=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(HIER);OUT=HIER+'/shots/';os.makedirs(OUT,exist_ok=True)
def server():
    os.makedirs('/tmp/srv',exist_ok=True)
    if not os.path.lexists('/tmp/srv/puls-cockpit'): os.symlink(ROOT+'/app','/tmp/srv/puls-cockpit')
    if not os.path.lexists('/tmp/srv/old'): os.symlink(HIER+'/fixtures/erste-fassung','/tmp/srv/old')
    s=socket.socket()
    if s.connect_ex(('127.0.0.1',8765)): 
        subprocess.Popen([sys.executable,'-m','http.server','8765','--directory','/tmp/srv','--bind','127.0.0.1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True);time.sleep(1)
    s.close()
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1'
async def ctx(p,engine='chromium',dark=False,stand=True,args=[],perms=['clipboard-read','clipboard-write'],w=393,h=852,sw=None,**k):
    if sw is None: sw='block' if engine=='webkit' else 'allow'
    b=await getattr(p,engine).launch(args=args if engine=='chromium' else [])
    c=await b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,is_mobile=True,has_touch=True,user_agent=UA,color_scheme='dark' if dark else 'light',locale='de-DE',timezone_id='Europe/Berlin',service_workers=sw,**k)
    if engine=='chromium' and perms: await c.grant_permissions(perms,origin='http://localhost:8765')
    if stand: await c.add_init_script("Object.defineProperty(navigator,'standalone',{value:true})")
    errs=[]
    def hook(pg):
        pg.on('pageerror',lambda e:errs.append('PAGE '+str(e)[:400]));pg.on('console',lambda m:errs.append('CONSOLE '+m.text[:300]) if m.type=='error' else None)
    c.on('page',hook)
    return b,c,errs
FOODS=json.load(open(ROOT+'/data/foods.json',encoding='utf-8'));NM={f[0]:f for f in FOODS['foods']}
def food(id,n,g,t,**k):
    f=NM[n];return dict(id=id,n=n,g=g,t=t,src='bls',v=f[6:],**k)
def mkseed(days=30,today=None,**prof):
    import random,datetime as dt
    R=random.Random(7);D={};log=[];now=today or dt.datetime.now()
    for n in range(days,-1,-1):
        d=now-dt.timedelta(days=n);k=d.strftime('%Y-%m-%d');t=int(d.replace(hour=8,minute=10,second=0,microsecond=0).timestamp()*1000);sl=6.3+R.random()*2
        F=[] if n%9==4 else [food('a%d'%n,'Haferflocken',60,t),food('b%d'%n,'Magerquark',250,t+300000),food('m%d'%n,'Milch 1,5 %',200,t+300001) if 'Milch 1,5 %' in NM else food('m%d'%n,'Skyr',200,t+300001)]
        if n%9!=4 and (n or now.hour>13): F+=[food('c%d'%n,'Hähnchenbrust gebraten',170,t+4*3600000),food('d%d'%n,'Lachs gebraten',150,t+4*3600000+1) if n%4==0 else food('d%d'%n,'Linsen gekocht',200,t+4*3600000+1)]
        if n and n%9!=4: F+=[food('f%d'%n,'Haferflocken',40,t+11*3600000),food('g%d'%n,'Skyr',300,t+11*3600000+1),food('h%d'%n,'Tofu',150,t+11*3600000+2)]
        w=[dict(id='w%d'%n,t=t+9*3600000,typ=['lauf','kraft','rad'][n%3],dur=45,avg=[148,None,135][n%3],rpe=[None,7,None][n%3],kc=[510,300,420][n%3],tr=[70,38,48][n%3],z=[3,2,2][n%3],net=[430,220,340][n%3],mv=[[600,2100],[2700,0],[2700,0]][n%3],**({'ex':[dict(n='Bankdrücken',s=4,r=8,kg=70+(days-n)*.4),dict(n='Kniebeuge',s=4,r=6,kg=95+(days-n)*.5)]} if n%3==1 else {}))] if n%2==0 and n else []
        D[k]=dict(u=1+n,trimp=8+R.random()*20+sum(x['tr'] for x in w),z=[600,1500*R.random(),900*R.random(),300*R.random(),60],tk=sum(x['net'] for x in w),mv=[900*R.random()+sum(x['mv'][0] for x in w),sum(x['mv'][1] for x in w)],rhr=round(54+R.random()*6),hrv=round(44+R.random()*22),hm='n',sl=round(sl,2),rec=round(35+R.random()*55),st=round(4500+R.random()*7500),bt=(1380+round(R.random()*70))%1440,wt=400+round(R.random()*50),br=round(14+R.random(),1),ox=round(96+R.random()*2,1),tp=round(34+R.random()*.5,2),ss=[70,95,round(sl*60-165),35],j=['alk'] if R.random()>.7 else [],c=[x for x in('zm','za','fl','pm','spf') if R.random()>.3],wa=round(R.random()*6)*250,food=F,w=w)
        if n%3==0: log.append(dict(t=t,kg=round(82-(days-n)*.05+R.random()*.8-.4,1),bf=None,src='waage'))
    ms=int(now.timestamp()*1000);log+=[dict(t=ms-5*86400000,kg=80.6,bf=18.4,w=86,n=38.5,src='navy'),dict(t=ms-20*86400000,kg=81.4,bf=19.3,w=87.5,n=38.5,src='navy')];log.sort(key=lambda e:e['t'])
    return dict(prof=dict(dict(name='Mika',age=29,kg=80.6,cm=182,sex='m',sleep=8,pal=1.6,goal=-250,prot=1.6,set=1,tdee=1,ba={}),**prof),pu=5,days=D,body=dict(log=log,goal=15,u=5),care=dict(prods=[],fh=[],th=[],u=0),ages={})
def seed_js(S,extra=''): return "try{if(!sessionStorage.getItem('seeded')&&location.hostname==='localhost'){sessionStorage.setItem('seeded','1');localStorage.setItem('pulscockpit.v1',%s);%s}}catch{}"%(json.dumps(json.dumps(S,ensure_ascii=False)),extra)
