/* ---------- model ---------- */
const P=()=>S.prof,fem=()=>P().sex==='f',today=()=>dk(Date.now());
const blank=()=>({trimp:0,z:[0,0,0,0,0],tk:0,mv:[0,0],food:[],u:0});
const day=(k=today())=>S.days[k]??=blank();
const fkey=()=>L.fd||today(),fday=()=>day(fkey());
const hrDay=()=>L.mode==='demo'?L.dd:day();
const tanaka=()=>Math.round(208-.7*(+P().age||30));
const hrMax=()=>+P().hrmax||Math.max(tanaka(),+P().obs||0);
/* Kalendertage statt "letzte Einträge": nach einer Pause zählt nicht mehr, was Monate her ist */
function past(n=30,win=45,to=today()){const a=dayKey(win,to);return Object.keys(S.days).filter(k=>k>=a&&k<to).sort().slice(-n).map(k=>S.days[k])}
/* HRV je Messmethode getrennt: Nachtwert (n), Kamera (k), Bluetooth (b) sind nicht vergleichbar */
function base(to=today(),m){const hm=m||S.days[to]?.hm||'n',p=past(30,45,to),same=p.filter(d=>(d.hm||'n')===hm),r=same.filter(d=>d.rhr).map(d=>d.rhr),h=same.filter(d=>d.hrv).map(d=>Math.log(d.hrv)),pop=Math.log(cl(62-.6*(+P().age||30),22,56));
 return{hm,nr:r.length,nh:h.length,rM:r.length>=4?mean(r):65,rS:r.length>=4?Math.max(sdv(r),2):4,hM:h.length>=4?mean(h):pop,hS:h.length>=4?Math.max(sdv(h),.06):.3}}
let BC=null,BCt=0,BCk='';const B=()=>{const t=Date.now(),k=today();if(!BC||t-BCt>60000||BCk!==k){BC=base();BCt=t;BCk=k}return BC};
function restHR(){const d=day();if(d.rhr)return d.rhr;const b=B();if(b.nr>=4)return Math.round(b.rM);const l=past(60,90).filter(x=>x.rhr).at(-1);return l?.rhr||pn(P().ba?.rhr)||65}
const strain=tr=>21*(1-Math.exp(-tr/86));
const wt=()=>fem()?[.86,1.67]:[.64,1.92],trX=x=>{const[a,b]=wt();return x*a*Math.exp(b*x)};
/* Zonenminuten vom Armband (Google/Fitbit: moderat 40–59 %, intensiv 60–84 %, Spitze ab 85 % der Herzfrequenzreserve) */
const trZ=g=>g?(+g[1]||0)*trX(.5)+(+g[2]||0)*trX(.72)+(+g[3]||0)*trX(.9):0;
const dayTr=d=>Math.max(d?.trimp||0,trZ(d?.gz))+saTr(d),dStrain=d=>strain(dayTr(d));
const hrr=hr=>{const r=restHR();return cl((hr-r)/Math.max(hrMax()-r,20),0,1)};
const trimpW=(hr,dt)=>dt/60*trX(hrr(hr));
const zoneOf=hr=>{const p=hr/hrMax();return p<.5?-1:Math.min(4,Math.floor((p-.5)/.1))};
/* moderate und intensive Minuten eines Tages (ACSM: moderat 40–59 %, intensiv ab 60 % der Herzfrequenzreserve) */
function mvpa(d){if(d.gz)return{mo:+d.gz[1]||0,vi:(+d.gz[2]||0)+(+d.gz[3]||0)};if(d.mv&&d.mv[0]+d.mv[1]>0)return{mo:d.mv[0]/60,vi:d.mv[1]/60};const z=d.z||[];return{mo:((z[1]||0)+(z[2]||0))/60,vi:((z[3]||0)+(z[4]||0))/60}}
function kcalMin(hr){const w=+P().kg||75,a=+P().age||30,v=+P().vo2;const kj=v?(fem()?-59.3954+.45*hr+.38*v+.103*w+.274*a:-95.7735+.634*hr+.404*v+.394*w+.271*a):(fem()?-20.4022+.4472*hr-.1263*w+.074*a:-55.0969+.6309*hr+.1988*w+.2017*a);return Math.max(kj/4.184,0)}
const bmr=()=>10*(+P().kg||75)+6.25*(+P().cm||175)-5*(+P().age||30)+(fem()?-161:5);
const palBase=()=>bmr()*(+P().pal||1.6);
const dailyBase=()=>{const t=TD();return t.use?t.base:palBase()};
/* Alltagswege: Spaziergänge, die das Armband von allein erkennt. Bei „Gemischt“ (PAL 1,6) und „Viel auf den Beinen“ (1,8) stecken sie schon im Alltagsverbrauch,
   der Abstand zu „Fast nur sitzend“ (1,4) ist ja genau das Gehen und Stehen (DGE). Zum Kalorienziel kommt nur, was darüber hinausgeht, zum Trinkziel nichts */
const isWay=e=>!!e?.gg&&e.typ==='geh'&&/^(Gehen|Gassi gehen)$/.test(e.nm||''),wayIn=()=>Math.max(0,((+P().pal||1.6)-1.4)*bmr());
const tkOf=d=>{const w=(d?.w||[]).reduce((a,e)=>a+(isWay(e)?e.net||0:0),0);return Math.max(0,(d?.tk||0)-Math.min(w,wayIn()))};
const kcalTarget=d=>Math.round(Math.max(bmr(),dailyBase()+tkOf(d)+(+P().goal||0)));
/* DGE: bei Übergewicht zählt das Normalgewicht; mit Krafttraining rechne ich bis BMI 30 mit dem echten Gewicht */
function protKg(){const kg=+P().kg||75,h=(+P().cm||175)/100,lim=(+P().prot>=1.2?30:25)*h*h;return Math.min(kg,lim)}
const protTarget=k=>Math.round((+P().prot||.8)*protKg()+(k?spProt(k):0));
/* DGE: 35 ml je kg am Tag (ab 51: 30 ml), davon kommen rund 1,2 l aus Essen und Stoffwechsel. Dazu 0,6 l je Stunde Training (ACSM: 0,4–0,8 l) */
function waterGoal(d=day()){const kg=+P().kg||75,old=(+P().age||30)>=51,b=cl(old?30*kg-1020:35*kg-1190,1000,2600),ex=(d.w||[]).reduce((a,e)=>a+(isWay(e)?0:e.dur||0),0);return Math.round((b+Math.min(ex/60*600,1800)+(d.sp?.ml||0)+saMl(d))/50)*50}
function rmssd(a){const c=[];for(let i=1;i<a.length;i++){const p=a[i-1],q=a[i];if(p>300&&p<2000&&q>300&&q<2000&&Math.abs(q-p)<.2*p)c.push((q-p)**2)}return c.length>=20?Math.sqrt(mean(c)):null}
function recov(e,to=today(),m){const b=base(to,m||e.hm),zs=[];if(e.hrv)zs.push([.5,cl((Math.log(e.hrv)-b.hM)/b.hS,-3,3)]);if(e.rhr)zs.push([.25,cl((b.rM-e.rhr)/b.rS,-3,3)]);if(e.sl!=null)zs.push([.25,cl((e.sl/(+P().sleep||8)-.9)/.1,-3,2)]);
 if(!zs.length)return null;const w=zs.reduce((s,x)=>s+x[0],0);return cl(Math.round(60+20*zs.reduce((s,x)=>s+x[0]*x[1],0)/w),1,99)}
const recCol=s=>s>=67?'var(--g)':s>=34?'var(--y)':'var(--r)';
const recWord=s=>s>=67?'Bereit für Vollgas':s>=34?'Solide, dosiert trainieren':'Erholung hat Vorrang';
const target=s=>s>=67?[14,18]:s>=34?[10,14]:[4,10];
function stressOf(hr,rm,m){const r=restHR(),mx=hrMax();let s=cl((hr-r)/(.3*Math.max(mx-r,20))*3,0,3);if(rm)s=(s+cl(.8+(base(today(),m).hM-Math.log(rm))/.3,0,3))/2;return s}
function stress(){if(L.sess)return null;const now=Date.now(),h=L.hist.filter(x=>now-x.t<60000);if(L.mode!=='off'&&h.length>=20)return stressOf(mean(h.map(x=>x.hr)),rmssd(L.rr.filter(x=>now-x.t<60000).map(x=>x.v)),'b');
 const p=(day().pm||[]).at(-1);return p&&now-p.t<30*60000?stressOf(p.hr,p.hv,'k'):null}
const md=s=>{s=Math.round(s);const h=Math.floor(s/3600),m=Math.floor(s%3600/60),x=s%60;return(h?h+':'+String(m).padStart(2,'0'):m)+':'+String(x).padStart(2,'0')};
const hm=h=>{const m=Math.round(h*60);return`${Math.floor(m/60)} h ${String(m%60).padStart(2,'0')}`};
function totals(d){const t=Object.fromEntries(K.map(k=>[k,0])),miss={};for(const e of d?.food||[])for(let i=0;i<NK;i++){const v=e.v[i];if(v==null)miss[K[i]]=(miss[K[i]]||0)+1;else t[K[i]]+=v*e.g/100}t.salt=t.na*2.5/1000;if(miss.na)miss.salt=miss.na;return{t,miss}}
const eatK=e=>(e.v[0]||0)*e.g/100;

/* ---------- echter Verbrauch aus Essen und Gewicht ---------- */
/* Gewichtstrend: gewichtete Gerade durch die Tage ringsum (Glättung etwa eine Woche). Anders als ein gleitender Schnitt hinkt sie beim Ab- oder Zunehmen nicht hinterher */
let WTc=null,WTn='';function wTrend(){const by={};for(const e of S.body.log)if(e.kg!=null)(by[dk(e.t)]??=[]).push(e.kg);const ks=Object.keys(by).sort(),id=ks.length+'|'+S.body.u+'|'+S.body.log.length+'|'+(S.body.log.at(-1)?.t||0);if(WTc&&WTn===id)return WTc;WTn=id;const x0=ks[0],X=ks.map(k=>dDiff(k,x0)),Y=ks.map(k=>med(by[k]));
 return WTc=ks.map((k,j)=>{let w=0,sx=0,sy=0,sxx=0,sxy=0,n=0;for(let i=0;i<X.length;i++){const d=X[i]-X[j];if(Math.abs(d)>28)continue;const q=Math.exp(-.5*(d/7)**2);w+=q;sx+=q*d;sy+=q*Y[i];sxx+=q*d*d;sxy+=q*d*Y[i];if(Math.abs(d)<=14)n++}const D=w*sxx-sx*sx,b=n>=4&&D>1e-6?(w*sxy-sx*sy)/D:0;return{k,kg:Y[j],m:n>=4&&D>1e-6?(sy-b*sx)/w:sy/w}})}
/* Energie je kg Gewichtsänderung nach Forbes/Hall 2008: hängt von der Fettmasse ab */
function kcalPerKg(){const b=bodyNow(),fm=b.kg&&b.bf!=null?b.kg*b.bf/100:null;if(!fm)return 7000;const f=1/(1+10.4/Math.max(fm,4));return cl(9440*f+1820*(1-f),4500,8500)}
let TDc=null,TDt=0;
function TD(){if(TDc&&Date.now()-TDt<60000)return TDc;TDt=Date.now();TDc={use:false};const from=dayKey(28),ks=Object.keys(S.days).filter(k=>k>=from&&k<today()).sort(),lo=.55*bmr();
 const eat=ks.map(k=>({k,v:S.days[k].food.reduce((a,e)=>a+eatK(e),0)})).filter(x=>x.v>=lo),wl=wTrend().filter(x=>x.k>=from),o={use:false,n:eat.length,w:wl.length,days:wl.length?dDiff(wl.at(-1).k,wl[0].k):0};
 if(eat.length>=10&&wl.length>=5&&o.days>=12){const x=wl.map(p=>dDiff(p.k,wl[0].k)),y=wl.map(p=>p.kg),mx=mean(x),my=mean(y),sxx=x.reduce((s,v)=>s+(v-mx)**2,0),b=x.reduce((s,v,i)=>s+(v-mx)*(y[i]-my),0)/sxx,rs=Math.sqrt(x.reduce((s,v,i)=>s+(y[i]-my-b*(v-mx))**2,0)/Math.max(1,x.length-2)),ek=kcalPerKg(),mi=mean(eat.map(e=>e.v)),se=Math.sqrt((rs/Math.sqrt(sxx)*ek)**2+(sdv(eat.map(e=>e.v))/Math.sqrt(eat.length))**2);
  o.v=mi-b*ek;o.se=se;o.rate=b*7;o.eat=mi;const tk=mean(eat.map(e=>tkOf(S.days[e.k])));o.base=o.v-tk;const p=palBase();o.low=se<=350&&o.v<=bmr()*1.05;o.ok=se<=350&&!o.low&&o.v<bmr()*3;o.use=o.ok&&+P().tdee!==0;if(o.use){const w=cl(1-se/700,.5,1);o.base=w*o.base+(1-w)*p}}
 return TDc=o}
