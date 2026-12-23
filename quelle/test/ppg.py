"""Kamera-Puls: künstliche Pulswellen mit bekannten Abständen, Rauschen, Bewegung, Bildrate mit Zittern."""
import asyncio,sys,math,random;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from base import *
import numpy as np
def wave(hr,sdnn,rsa,dur=61,fps=30,noise=.25,drift=3,jit=.0,seed=1,amp=2.2,ectopic=0,resp=.25):
    R=np.random.default_rng(seed);t=[.3];i=0
    while t[-1]<dur+2:
        b=60/hr*1000;rr=b+rsa*math.sin(2*math.pi*resp*t[-1])+R.normal(0,sdnn)
        if ectopic and i and i%ectopic==0: rr*=.7
        t.append(t[-1]+rr/1000);i+=1
    t=np.array(t);rr=np.diff(t)*1000
    ts=np.arange(0,dur,1/fps)+(R.normal(0,jit,int(math.ceil(dur*fps))) if jit else 0);ts=np.sort(ts);y=np.zeros_like(ts)
    for k,b in enumerate(t[:-1]):
        d=ts-b;P=(t[k+1]-b);m=(d>=-.15)&(d<1.6);x=d[m]
        # systolische Welle, dikrote Welle
        y[m]+=np.exp(-((x-.13)/.075)**2)+.38*np.exp(-((x-.38)/.11)**2)
    y=200-amp*y+drift*np.sin(2*np.pi*.05*ts)+R.normal(0,noise,len(ts))
    use=(t[:-1]>=0)&(t[1:]<=dur-.2);r2=rr[use] if not ectopic else None
    if ectopic:
        i=np.arange(len(rr));nrm=(i%ectopic!=0)|(i==0);dd=[(b-a)**2 for a,b,x,y in zip(rr,rr[1:],nrm,nrm[1:]) if x and y];return ts.tolist(),y.tolist(),dict(hr=60000/rr[nrm].mean(),rmssd=math.sqrt(np.mean(dd)))
    true=dict(hr=60000/r2.mean(),rmssd=math.sqrt(np.mean(np.diff(r2)**2)))
    return ts.tolist(),y.tolist(),true
async def main():
    server();bad=0
    async with async_playwright() as p:
        b,c,e=await ctx(p);pg=await c.new_page();await pg.goto('http://localhost:8765/test/');await pg.wait_for_timeout(600);A=[]
        cases=[('ruhig, 30 Bilder/s',dict(hr=58,sdnn=12,rsa=35)),('realistisch, 30 Bilder/s',dict(hr=58,sdnn=12,rsa=35,noise=.08)),('ruhig, 60 Bilder/s',dict(hr=58,sdnn=12,rsa=35,fps=60)),('hohe HRV',dict(hr=52,sdnn=25,rsa=70)),('niedrige HRV',dict(hr=72,sdnn=5,rsa=8)),('schneller Puls',dict(hr=105,sdnn=5,rsa=6)),('sehr langsam',dict(hr=42,sdnn=25,rsa=50)),('stark verrauscht',dict(hr=62,sdnn=12,rsa=30,noise=.7)),('Bildrate zittert',dict(hr=62,sdnn=12,rsa=30,jit=.003)),('starke Atembewegung',dict(hr=60,sdnn=12,rsa=30,drift=14)),('schwaches Signal',dict(hr=64,sdnn=12,rsa=28,amp=.9,noise=.2)),('Belastung 150',dict(hr=150,sdnn=2,rsa=2)),('einzelne Extraschläge',dict(hr=62,sdnn=10,rsa=25,ectopic=17))]
        for n,k in cases:
            E=[]
            for sd in range(1,6):
                t,y,tr=wave(seed=sd,**k);r=await pg.evaluate("([t,v])=>{const r=__T('PPG').analyse(t,v);return r&&{hr:r.hr,hrv:r.hrv,q:r.q,sim:r.sim,n:r.n,err:r.err}}",[t,y]);E.append((r,tr))
            hrE=[abs(r['hr']-tr['hr']) for r,tr in E if r and r['hr']];hvE=[(r['hrv']-tr['rmssd'])/tr['rmssd']*100 for r,tr in E if r and r['hrv']];hvA=[r['hrv']-tr['rmssd'] for r,tr in E if r and r['hrv']]
            okq=all(r and r['q']>=.75 and r['sim']>=.8 for r,_ in E);print(f"{n:24s} Puls ±{max(hrE) if hrE else 99:.2f}  HRV wahr {E[0][1]['rmssd']:.0f} ms, Fehler Ø {np.mean(np.abs(hvE)) if hvE else 0:.1f} % ({np.mean(hvA) if hvA else 0:+.1f} ms, {len(hvE)}/5, Zeitfehler {np.mean([r['err'] for r,_ in E]):.1f} ms)  Güte {min(r['q'] for r,_ in E):.2f}/{min(r['sim'] for r,_ in E):.2f} {'gültig' if okq else 'abgelehnt'}")
            A.append((max(hrE),np.mean(np.abs(hvE)) if hvE else 0,n))
        # reines Rauschen und kein Puls müssen abgelehnt werden
        R=np.random.default_rng(5);ts=np.arange(0,61,1/30);
        for n,y in(('nur Rauschen',200+R.normal(0,.5,len(ts))),('Handzittern',200+3*np.sin(2*np.pi*.9*ts+np.cumsum(R.normal(0,.35,len(ts))))+R.normal(0,1,len(ts))),('Finger weggezogen',np.where(ts<30,200-2*np.maximum(0,np.sin(2*np.pi*1.1*ts))**4,120+R.normal(0,8,len(ts))))):
            r=await pg.evaluate("([t,v])=>{const r=__T('PPG').analyse(t,v);return r&&{hr:r.hr,hrv:r.hrv,q:r.q,sim:r.sim,n:r.n}}",[ts.tolist(),list(map(float,y))]);g=bool(r and r['q']>=.75 and r['sim']>=.8);print(f"{n:24s} {'ANGENOMMEN' if g else 'abgelehnt'}",r and {k:round(v,2) if v else v for k,v in r.items()});bad+=g
        print('Gesamt: Puls höchstens ±%.2f, HRV im Mittel %.1f %%'%(max(a[0] for a in A),np.mean([a[1] for a in A if 'niedrig' not in a[2] and '150' not in a[2] and 'schneller' not in a[2]])),'| falsch angenommen:',bad,e);await b.close()
asyncio.run(main())
