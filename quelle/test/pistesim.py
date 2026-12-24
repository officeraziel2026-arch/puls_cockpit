"""Erfundener Skitag mit bekannter Wahrheit: Lifte, Abfahrten mit Schwüngen, Pausen, GPS-Rauschen (1 Hz), Höhenfehler mit Drift."""
import math,random,json,sys
def tag(seed=1,plan=None,rausch=1.0,hz=1.0,aus=0,speed=True,drift=1.0):
    R=random.Random(seed);la0,lo0,h0=47.0+R.random()*.3,10.2+R.random()*2,1400+R.random()*500
    ky=111132.95-559.85*math.cos(2*math.radians(la0));kx=111412.88*math.cos(math.radians(la0))-93.5*math.cos(3*math.radians(la0))
    x=y=0.0;h=h0;t=0.0;hd=R.random()*6.28;tr=[];wahr=dict(runs=[],lifts=[],top=0)
    def pt(v): tr.append((t,x,y,h,v))
    plan=plan or [('pause',120),('lift',520,6.0,.30),('pause',90),('run',520,.24,14),('pause',60),('lift',520,5.0,.33),('pause',45),('run',500,.34,18),('pause',30),('lift',500,2.6,.45),('run',300,.45,20),('rast',1500),('run',200,.2,12),('pause',200)]
    dt=1/ max(hz,4)
    for s in plan:
        if s[0] in('pause','rast'):
            e=t+s[1]
            while t<e: t+=dt;pt(0.0)
        elif s[0] in('lift','gondel'): # Höhenmeter, Tempo m/s entlang, Steigung
            up,v,g=s[1:4];hd=R.random()*6.28;hz0=h;sgn=1 if s[0]=='lift' else -1;t0=t;vh=v/math.hypot(1,g)
            while abs(h-hz0)<up:
                t+=dt;f=min(1,(t-t0)/6,1);x+=math.cos(hd)*vh*f*dt;y+=math.sin(hd)*vh*f*dt;h+=sgn*vh*f*g*dt;pt(vh*f)
            wahr['lifts'].append(dict(up=sgn*up,dur=t-t0,k=s[0]))
        elif s[0]=='fuss':
            up=s[1];t0=t;z=h
            while h-z<up: t+=dt;v=.9;x+=v*.8*dt;y+=v*.6*dt;h+=.14*dt;pt(v)
        elif s[0]=='run':
            drop,g,vt=s[1:4];z=h;t0=t;v=0;hd0=R.random()*6.28;ph=0;mx=0;ds=0;per=5+R.random()*4;amp=.75;mvt=0;v2=[]
            flach=R.random()<.5
            while z-h<drop:
                t+=dt;ph+=dt;frac=(z-h)/drop;tgt=vt*(1+.22*math.sin(ph/17)+.12*math.sin(ph/5.3))*(.55 if flach and .45<frac<.55 else 1)
                if frac>.96: tgt=max(2,tgt*(1-frac)/.04)
                v+=max(-4,min(2.6,(tgt-v)*.6))*dt;v=max(v,.6);hh=hd0+amp*math.sin(2*math.pi*ph/per);x+=math.cos(hh)*v*dt;y+=math.sin(hh)*v*dt;gg=g*(1+.35*math.sin(ph/11));h-=v*gg*dt;ds+=v*dt;mx=max(mx,v);v2.append(v);pt(v)
            m2=0;k=int(2/dt)
            for i in range(0,len(v2)-k): m2=max(m2,sum(v2[i:i+k])/k)
            wahr['runs'].append(dict(drop=drop,dist=math.hypot(ds,drop),top=m2,peak=mx,dur=t-t0,avg=ds/(t-t0)));wahr['top']=max(wahr['top'],m2)
        elif s[0]=='auto':
            L,g,vt=s[1:4];ds=0;v=0
            while ds<L: t+=dt;v+=min(2,(vt-v)*.4)*dt;ds+=v*dt;x+=v*dt;h-=v*g*dt;pt(v)
    # abtasten mit Rauschen
    out=[];ex=ey=eh=0;last=-9;T0=1766570000000;sk=0
    for(t,x,y,h,v) in tr:
        if t-last<1/hz-1e-6: continue
        last=t;ex=ex*.97+R.gauss(0,.55)*rausch;ey=ey*.97+R.gauss(0,.55)*rausch;eh=eh*.995+R.gauss(0,.22)*rausch*drift;a=R.choice([3,4,5,5,6,8])*max(rausch,.6)
        vv=max(0,v+R.gauss(0,.35)*rausch)
        px,py,ph=x+ex+R.gauss(0,.4)*rausch,y+ey+R.gauss(0,.4)*rausch,h+eh+R.gauss(0,.8)*rausch
        if aus and R.random()<aus: # Ausreißer
            z=R.random()
            if z<.5: vv=v+R.random()*40
            else: px+=R.gauss(0,150);py+=R.gauss(0,150);a=R.choice([12,40,80])
        out.append([round(T0+t*1000),round(la0+py/ky,7),round(lo0+px/kx,7),round(ph,1),round(vv,2) if speed else None,round(a,1)])
    return out,wahr
def basis():
    """54 Tage mit bekannter Wahrheit"""
    klein=[('pause',60)]+[z for _ in range(6) for z in(('lift',55,2.4,.28),('pause',20),('run',52,.2,9),('pause',15))]
    gondel=[('pause',100),('lift',900,6.5,.42),('run',850,.27,17),('pause',60),('lift',900,6.5,.42),('rast',2400),('gondel',900,6.5,.42),('pause',60),('auto',9000,.02,24)]
    tour=[('pause',60),('fuss',300),('rast',600),('run',300,.3,13),('pause',60)];D=[]
    for name,k in(('normal',{}),('schwacher Empfang',dict(rausch=2.2)),('mit Ausreißern',dict(aus=.03)),('alle 3 Sekunden',dict(hz=1/3)),('ohne Tempo (Datei)',dict(speed=False)),('kleiner Hügel',dict(plan=klein)),('Gondel und Auto',dict(plan=gondel)),('Skitour',dict(plan=tour)),('Drift der Höhe',dict(drift=2.5))):
        for s in range(1,7): o,w=tag(s,**k);D.append(dict(name=name,seed=s,p=o,w=w))
    for s in range(1,7):
        # Datei mit wenigen Punkten: alle 5 Sekunden, bergauf alle 20, mit und ohne Tempo
        o,w=tag(s);q=[];l=-1e9
        for i,x in enumerate(o):
            auf=o[min(i+15,len(o)-1)][3]-o[max(i-15,0)][3]>8
            if (x[0]-l)/1000>=(19.9 if auf else 4.9): q.append(x if s%2 else x[:4]+[None]+x[5:]);l=x[0]
        D.append(dict(name='wenige Punkte',seed=s,p=q,w=w))
    return D
def zufall(n=160):
    """zufällige Tage: verschiedene Lifte, Pausen, Rasten, Rauschen"""
    D=[]
    for s in range(1,n+1):
        R=random.Random(1000+s);plan=[('pause',R.uniform(30,300))];h=0;soll_r=[];soll_l=0
        for c in range(R.randint(3,9)):
            k=R.choice(['gondel','sessel','sessel','schlepp','schlepp'])
            if k=='gondel': up,v,g=R.uniform(500,1000),R.uniform(5.5,7),R.uniform(.33,.5)
            elif k=='sessel': up,v,g=R.uniform(180,520),R.uniform(3.8,5),R.uniform(.28,.45)
            else: up,v,g=R.uniform(50,240),R.uniform(2.5,3.6),R.uniform(.16,.34)
            plan.append(('lift',up,v,g));soll_l+=1;h+=up;plan.append(('pause',R.uniform(8,150)));rest=min(h,up*R.choice([1,1,1,.6,1.3]));h-=rest;teile=[];r=rest;g=R.uniform(.13,.5);vt=R.uniform(7,14)+(g*18)
            while r>1: q=r if r<60 or R.random()<.35 else r*R.uniform(.3,.7);teile.append(q);r-=q
            cur=0
            for i,q in enumerate(teile):
                plan.append(('run',q,g*R.uniform(.8,1.2),vt*R.uniform(.8,1.15)));cur+=q
                if i<len(teile)-1:
                    lang=R.random()<.12;rest_t=R.uniform(400,2400) if lang else R.uniform(8,170);plan.append(('pause',rest_t));nach=sum(teile[i+1:])
                    if lang and cur>=26 and nach>=26: soll_r.append(cur);cur=0
                    elif lang and (cur>=10 and nach>=10) and (cur<26 or nach<26): soll_r.append(None)
            soll_r.append(cur);plan.append(('pause',R.uniform(5,400)))
        o,w=tag(s,plan=plan,rausch=R.choice([.7,1,1,1.5,2]),aus=R.choice([0,0,.01]),drift=R.choice([1,1,2]))
        if R.random()<.3: a=R.randint(len(o)//5,len(o)-900);R.randint(60,700);continue
        D.append(dict(name='zufall',seed=s,p=o,w=w,r=soll_r,l=soll_l))
    return D
if __name__=='__main__':
    import os,subprocess,tempfile,statistics
    H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bad=[];n=60 if 'schnell' in sys.argv else 160
    def ok(t,c,x=''): print(('ok  ' if c else 'FEHLER'),t,str(x)[:600] if not c else '');(bad.append(t) if not c else None)
    A,B=basis(),zufall(n);f=tempfile.mktemp('.json');json.dump([x['p'] for x in A+B],open(f,'w'))
    js="const fs=require('fs'),f=new Function(fs.readFileSync(process.argv[1],'utf8')+';return pisteCalc')();const D=JSON.parse(fs.readFileSync(process.argv[2]));console.log(JSON.stringify(D.map(p=>{const t=performance.now(),r=f(p);return{n:r.runs.length,l:r.lifts.length,top:r.top*3.6,drop:r.drop,dist:r.dist,ms:performance.now()-t}})))"
    r=json.loads(subprocess.run(['node','-e',js,H+'/src/js/35-piste.js',f],capture_output=True,text=True,check=True).stdout);os.remove(f);a,b=r[:len(A)],r[len(A):]
    d=[(x['name'],x['seed'],y['n'],len(x['w']['runs']),y['l'],len(x['w']['lifts'])) for x,y in zip(A,a) if y['n']!=len(x['w']['runs']) or y['l']!=len(x['w']['lifts'])];ok(f'{len(A)} Tage: Abfahrten und Lifte richtig gezählt',not d,d)
    e=[(x['name'],x['seed'],round(y['top']-x['w']['top']*3.6,1)) for x,y in zip(A,a)];ok('Spitze auf 4 km/h genau, bei wenigen Punkten auf 16',all(abs(z[2])<=(16 if z[0]=='wenige Punkte' else 4) for z in e),[z for z in e if abs(z[2])>4]);e=[(x['name'],x['seed'],round((y['drop']/sum(q['drop'] for q in x['w']['runs'])-1)*100,1)) for x,y in zip(A,a)];ok('Höhenmeter auf 3 % genau',all(abs(z[2])<=3 for z in e),[z for z in e if abs(z[2])>3])
    e=[(x['name'],x['seed'],round((y['dist']/sum(q['dist'] for q in x['w']['runs'])-1)*100,1)) for x,y in zip(A,a)];ok('Strecke auf 5 % genau, bei wenigen Punkten auf 25 %',all(abs(z[2])<=(25 if z[0]=='wenige Punkte' else 5) for z in e),[z for z in e if abs(z[2])>5])
    w=[(x['seed'],y['n'],x['r']) for x,y in zip(B,b) if None not in x['r'] and y['n']!=sum(1 for q in x['r'] if q>=22)];ok(f'{len(B)} zufällige Tage: höchstens 3 % mit falscher Zahl Abfahrten',len(w)<=max(1,len(B)*.03),w);w=[x['seed'] for x,y in zip(B,b) if y['l']!=x['l']];ok('Lifte richtig gezählt',len(w)<=len(B)*.01,w)
    t=sorted(y['top']-x['w']['top']*3.6 for x,y in zip(B,b));ok('Spitze: Mitte unter 1 km/h daneben, 95 % unter 4',abs(statistics.median(t))<1 and sum(abs(z)<=4 for z in t)>=len(t)*.95,t[:5]+t[-5:]);ok('schnell genug',max(y['ms'] for y in r)<400,max(y['ms'] for y in r))
    print('Spitze km/h daneben:',[round(t[int(q*(len(t)-1))],1) for q in(0,.05,.5,.95,1)],'| FEHLER:',bad)
