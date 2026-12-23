"""Künstliche Kamerabilder: Finger mit Puls und Strichcode."""
import numpy as np,io,math,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
R=np.random.default_rng(4)
def pulse():
    t=[.2]
    while t[-1]<80: t.append(t[-1]+(1000+38*math.sin(2*math.pi*.22*t[-1])+R.normal(0,12))/1000)
    t=np.array(t);fps=30;out=open('/tmp/vid/finger.mjpeg','wb');yy,xx=np.mgrid[0:240,0:320];base=np.stack([205-.03*((xx-160)**2+(yy-120)**2)**.5,48+0*xx,30+0*xx],-1)
    for i in range(75*fps):
        x=i/fps;s=0
        for b in t[(t>x-1.5)&(t<x+.3)]:
            d=x-b;s+=math.exp(-((d-.15)/.085)**2)+.35*math.exp(-((d-.42)/.12)**2)
        f=base-np.array([2.4,1.5,.6])*s+R.normal(0,3,base.shape[:2]+(1,));b=io.BytesIO();Image.fromarray(np.clip(f,0,255).astype('uint8')).save(b,'JPEG',quality=93,subsampling=0);out.write(b.getvalue())
    out.close();u=t[(t>4.5)&(t<64)];d=np.diff(u)*1000;print('wahr: Puls %.2f HRV %.1f'%(60000/d.mean(),math.sqrt(np.mean(np.diff(d)**2))))
L=['0001101','0011001','0010011','0111101','0100011','0110001','0101111','0111011','0110111','0001011'];G=['0100111','0110011','0011011','0100001','0011101','0111001','0000101','0010001','0001001','0010111'];P=['LLLLLL','LLGLGG','LLGGLG','LLGGGL','LGLLGG','LGGLLG','LGGGLL','LGLGLG','LGLGGL','LGGLGL']
def code(c,w=1280,h=720,ang=6,blur=1.1,scale=5):
    a=[int(x) for x in c];b='101'+''.join((L if k=='L' else G)[d] for k,d in zip(P[a[0]],a[1:7]))+'01010'+''.join(''.join('1' if q=='0' else '0' for q in L[d]) for d in a[7:])+'101'
    im=Image.new('RGB',(w,h),(120,95,80));lab=Image.new('RGB',(95*scale+90,260),(245,243,238));dr=ImageDraw.Draw(lab)
    for i,x in enumerate(b):
        if x=='1': dr.rectangle((45+i*scale,25,45+(i+1)*scale-1,215),fill=(25,22,22))
    lab=lab.rotate(ang,expand=True,fillcolor=(120,95,80),resample=Image.BICUBIC);im.paste(lab,((w-lab.width)//2,(h-lab.height)//2));return im.filter(ImageFilter.GaussianBlur(blur))
def bar():
    im=code('4008400404127');out=open('/tmp/vid/code.mjpeg','wb')
    for i in range(60):
        f=np.asarray(im).astype(float)*(.8+.2*math.sin(i/9))+R.normal(0,6,(720,1280,1));b=io.BytesIO();Image.fromarray(np.clip(f,0,255).astype('uint8')).save(b,'JPEG',quality=85);out.write(b.getvalue())
    out.close();im.save('/tmp/vid/code.png')
__import__('os').makedirs('/tmp/vid',exist_ok=True);pulse();bar()
