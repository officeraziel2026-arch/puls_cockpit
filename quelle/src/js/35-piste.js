/* ---------- Piste: Auswertung einer Aufzeichnung (Snowboard, Ski) ---------- */
/* p = [[t ms, Breite, Länge, Höhe m|null, Tempo m/s|null, Genauigkeit m], …]. Reine Rechnung ohne Anzeige, damit sie sich prüfen lässt.
   Höhe und Tempo werden geglättet, dann trennt die App Abfahrt, Lift und Pause an den Wendepunkten der Höhe.
   Smartphones treffen das Tempo beim Skifahren im Mittel auf 1,9 km/h genau (Petrella 2025). Spitzen zählen nur, wenn sie 2 Sekunden halten. */
const PSH=18; /* so viele Höhenmeter muss es drehen, damit eine Abfahrt oder ein Lift beginnt */
function pisteCalc(raw,{jumps=[],turns=[]}={}){
 /* 1. unbrauchbare Punkte weglassen, in Meter umrechnen */
 const p=[];let la0=null,kx=0,ky=0,skip=0;for(const q of raw){const[t,la,lo,h,v,a]=q;if(!(t>0)||!isFinite(la)||!isFinite(lo)||a>50)continue;if(la0==null){la0=[la,lo];const r=la*Math.PI/180;ky=111132.95-559.85*Math.cos(2*r)+1.17*Math.cos(4*r);kx=111412.88*Math.cos(r)-93.5*Math.cos(3*r)}
  const x=(lo-la0[1])*kx,y=(la-la0[0])*ky,l=p.at(-1);if(l){const dt=(t-l.t)/1000;if(dt<.4)continue;/* Sprung im Ort: nur glauben, wenn er bleibt */if(Math.hypot(x-l.x,y-l.y)/dt>60&&skip<4){skip++;continue}}skip=0;p.push({t,x,y,la,lo,h:h==null||!isFinite(h)?null:+h,v:v!=null&&isFinite(v)&&v>=0&&v<70?+v:null,a:a||0})}
 const n=p.length,out={runs:[],lifts:[],p,n,top:0,topT:0,drop:0,up:0,foot:0,dist:0,ride:0,lift:0,dur:0,hi:null,lo:null};if(n<2)return out;out.dur=(p[n-1].t-p[0].t)/1000;
 /* 2. Tempo: vom GPS (Doppler), sonst aus der Strecke über rund 3 Sekunden; einzelne Ausreißer fallen heraus */
 const T=i=>p[i].t/1000,V=new Float64Array(n);{const chord=(i,w)=>{let a=i,b=i;while(a>0&&T(i)-T(a-1)<=w)a--;while(b<n-1&&T(b+1)-T(i)<=w)b++;/* seltene Punkte (Dateien): bis 45 Sekunden zum Nachbarn */if(a===i&&i&&T(i)-T(i-1)<=45)a--;if(b===i&&i<n-1&&T(i+1)-T(i)<=45)b++;const dt=T(b)-T(a);return dt>0?Math.hypot(p[b].x-p[a].x,p[b].y-p[a].y)/dt:0};for(let i=0;i<n;i++){const q=p[i];if(q.v==null){V[i]=chord(i,1.6);continue}V[i]=q.v;if(q.v>6){const c=chord(i,2.6);if(q.v>c*1.7+5)V[i]=c}}}
 const v=Float64Array.from(V,(x,i)=>{if(!i||i===n-1||T(i)-T(i-1)>6||T(i+1)-T(i)>6)return x;const a=V[i-1],b=V[i+1],hi=Math.max(a,b),lo=Math.min(a,b);/* mehr als 3 m/s Sprung in einer Sekunde schafft niemand */return x>hi+3?hi:x<lo-3?lo:x});
 /* 3. Höhe: Median gegen Sprünge, dann Mittel über ± 7 Sekunden */
 const hs=[];{let last=null;for(let i=0;i<n;i++){last=p[i].h??last;hs.push(last)}for(let i=n-2;i>=0;i--)hs[i]??=hs[i+1]}if(hs[0]==null)hs.fill(0);const hasH=p.some(q=>q.h!=null);
 const md3=(a,b,c)=>Math.max(Math.min(a,b),Math.min(Math.max(a,b),c)),hm3=hs.map((x,i)=>i&&i<n-1?md3(hs[i-1],x,hs[i+1]):x),H=new Float64Array(n);{let a=0,b=0,s=0;for(let i=0;i<n;i++){while(b<n&&T(b)-T(i)<=7)s+=hm3[b++];while(T(i)-T(a)>7)s-=hm3[a++];H[i]=s/(b-a)}}
 /* 4. zurückgelegter Weg; über Lücken zählt die Luftlinie */
 const D=new Float64Array(n);for(let i=1;i<n;i++){const dt=T(i)-T(i-1),m=(v[i]+v[i-1])/2;D[i]=D[i-1]+(dt>10?Math.hypot(p[i].x-p[i-1].x,p[i].y-p[i-1].y):m>.7?m*dt:0)}
 /* 5. Wendepunkte der Höhe */
 const piv=[];if(hasH){let hi=0,lo=0,dir=0;for(let i=1;i<n;i++){if(H[i]>H[hi])hi=i;if(H[i]<H[lo])lo=i;if(dir>=0&&H[hi]-H[i]>=PSH){piv.push([hi,'o']);dir=-1;lo=i;hi=i}else if(dir<=0&&H[i]-H[lo]>=PSH){piv.push([lo,'u']);dir=1;hi=i;lo=i}else if(dir<0&&H[i]<H[lo])lo=i;if(dir>0)lo=i;if(dir<0)hi=i}
  if(piv.length){const[,k]=piv.at(-1),e=k==='o'?argEx(H,piv.at(-1)[0],n,-1):argEx(H,piv.at(-1)[0],n,1);piv.push([e,k==='o'?'u':'o'])}}
 /* Bewegung im Abschnitt: Anfang und Ende auf echte Fahrt kürzen */
 const mv=(a,b,min)=>{let s=a,e=b;while(s<b&&!(v[s]>min&&v[Math.min(s+1,b)]>min&&v[Math.min(s+2,b)]>min))s++;while(e>s&&!(v[e]>min&&v[Math.max(e-1,s)]>min))e--;return[s,e]};
 const moving=(a,b,min=1)=>{let s=0;for(let i=a+1;i<=b;i++){const dt=T(i)-T(i-1);if(dt<=45&&(v[i]+v[i-1])/2>min)s+=dt}return s};
 const peak=(a,b)=>{let m=0,at=a;for(let i=a;i<b;i++){if(p[i].a>25)continue;let j=i,s=0,w=0;while(j<b&&T(j)-T(i)<2){const dt=T(j+1)-T(j);if(dt>4)break;s+=(v[j]+v[j+1])/2*dt;w+=dt;j++}if(w>=1.9){const x=s/w;if(x>m){m=x;at=i}}}
  /* Datei mit weniger als einem Punkt je 4 Sekunden: Schnitt zweier Nachbarn */if(!m)for(let i=a;i<b;i++){const x=(v[i]+v[i+1])/2;if(T(i+1)-T(i)<=45&&x>m){m=x;at=i}}return[m,p[at].t]};
 /* steilstes Stück auf mindestens 100 m Weg */
 const steep=(a,b)=>{let m=0,j=a;for(let i=a;i<=b;i++){while(j<b&&D[j]-D[i]<100)j++;const d=D[j]-D[i];if(d>=100){const s=(H[i]-H[j])/d;if(s>m)m=s}}return m};
 /* steht still: mittlerer Ort 3 bis 10 Sekunden vorher und nachher liegt keine 9 m auseinander (GPS wandert auch im Stehen) */
 const still=new Uint8Array(n);{const sx=new Float64Array(n+1),sy=new Float64Array(n+1);for(let i=0;i<n;i++){sx[i+1]=sx[i]+p[i].x;sy[i+1]=sy[i]+p[i].y}let a=0,b=0,c=0,d=0;for(let i=0;i<n;i++){while(T(i)-T(a)>10)a++;while(b<n&&T(i)-T(b)>=3)b++;while(c<n&&T(c)-T(i)<3)c++;while(d<n&&T(d)-T(i)<=10)d++;if(b>a&&d>c){const e=b-a,f=d-c;still[i]=Math.hypot((sx[d]-sx[c])/f-(sx[b]-sx[a])/e,(sy[d]-sy[c])/f-(sy[b]-sy[a])/e)<9?1:0}else still[i]=v[i]<1?1:0}}
 /* Pausen ab 20 Sekunden und Lücken in der Aufzeichnung */
 const stops=(a,b)=>{const o=[];let s=-1,l=-1;for(let i=a;i<=b;i++){const gap=i>a&&T(i)-T(i-1)>45;if(gap){if(s>=0&&s<i-1)o.push([s,i-1]);o.push([i-1,i]);s=-1}if(still[i]){if(s<0)s=i;l=i}else if(s>=0&&(T(i)-T(l)>8||i===b)){if(T(l)-T(s)>=20)o.push([s,l]);s=-1}}if(s>=0&&T(l)-T(s)>=20)o.push([s,l]);
  return o.reduce((q,x)=>{const z=q.at(-1);if(z&&x[0]<=z[1]+1)z[1]=Math.max(z[1],x[1]);else q.push([...x]);return q},[])};
 /* Höhe an einem Ende: Median der Rohwerte im Stehen, damit die Glättung keine Meter kostet */
 const edge=(i,s)=>{const a=[];for(let j=i;j>=0&&j<n&&Math.abs(T(j)-T(i))<=9;j+=s)a.push(hs[j]);for(let j=i-s;j>=0&&j<n&&Math.abs(T(j)-T(i))<=1.5;j-=s)a.push(hs[j]);a.sort((x,y)=>x-y);return a[a.length>>1]};
 /* Talfahrt in der Gondel: gleichmäßig, schnurgerade, nie schnell */
 const cabin=(a,b)=>{const d=D[b]-D[a];if(d<250||T(b)-T(a)<50)return false;let mx=0,s=0,q=0,c=0;for(let i=a;i<=b;i++){if(v[i]>mx)mx=v[i];if(v[i]>1.5){s+=v[i];q+=v[i]*v[i];c++}}const m=s/Math.max(c,1),sd=Math.sqrt(Math.max(q/Math.max(c,1)-m*m,0));return mx<14&&sd/m<.24&&Math.hypot(p[b].x-p[a].x,p[b].y-p[a].y)/d>.98};
 /* Auto oder Bus: lange fast flach oder über Kilometer schneller, als man im Schnitt fährt */
 const road=(a,b)=>{const d=D[b]-D[a],h=H[a]-H[b],m=moving(a,b);return d>2500&&(h/d<.03||m>0&&d/m>22)};
 const addRun=L=>{const s=L[0][0],e=L.at(-1)[1],drop=edge(s,-1)-edge(e,1),d=L.reduce((a,[x,y])=>a+D[y]-D[x],0);if(drop<PSH*.8||d<60)return;let top=0,tt=p[s].t,m=0,st=0;for(const[a,b]of L){const[x,at]=peak(a,b);if(x>top){top=x;tt=at}m+=moving(a,b);st=Math.max(st,steep(a,b))}
  const js=jumps.filter(j=>j.t>=p[s].t-2000&&j.t<=p[e].t+2000);out.runs.push({i0:s,i1:e,t0:p[s].t,t1:p[e].t,dur:T(e)-T(s),mov:m,drop,dist:Math.hypot(d,drop),top,tt,avg:m>0?d/m:0,sl:drop/d,st,j:js.length,ja:Math.max(0,...js.map(j=>j.d)),sp:Math.max(0,...js.map(j=>j.s||0)),sw:turns.reduce((q,x)=>q+(x>=p[s].t&&x<=p[e].t?1:0),0)})};
 const addLift=(s,e,down)=>{const up=edge(e,1)-edge(s,-1);out.lifts.push({i0:s,i1:e,t0:p[s].t,t1:p[e].t,up,dur:T(e)-T(s),...(down&&{down:1})})};
 for(let k=1;k<piv.length;k++){const[a,ka]=piv[k-1],[b]=piv[k];if(b<=a)continue;
  if(ka==='o'){/* Abfahrt: an Pausen in Stücke teilen, Gondel und Straße aussortieren, kurze Pausen gehören dazu, eine lange Rast (4 Minuten) trennt */
   const leg=[];let s=a;for(const[x,y]of[...stops(a,b),[b,b]]){if(x>s){const[q,w]=mv(s,x,1);if(w>q)leg.push([q,w])}s=y}let cur=[];const fin=()=>{if(cur.length)addRun(cur);cur=[]};
   for(const l of leg){if(cabin(...l)){fin();addLift(...l,1);continue}if(road(...l)){fin();continue}const c=cur.at(-1);if(c&&T(l[0])-T(c[1])>=240&&H[cur[0][0]]-H[c[1]]>=PSH&&H[l[0]]-H[b]>=PSH)fin();cur.push(l)}fin()}
  else{const[s,e]=mv(a,b,.6);if(e<=s)continue;const up=H[e]-H[s],m=moving(s,e,.4)||T(e)-T(s);/* im Stehen wandert die GPS-Höhe auch einmal 20 m: ein Lift bewegt sich */if(up<PSH*.8||D[e]-D[s]<40||(D[e]-D[s])/(T(e)-T(s))<.5&&up<60)continue;/* wer zu Fuß aufsteigt, schafft selten mehr als 800 Höhenmeter pro Stunde */if(up/m<.22){out.foot+=up;continue}addLift(s,e)}}
 for(const r of out.runs){out.drop+=r.drop;out.dist+=r.dist;out.ride+=r.mov;if(r.top>out.top){out.top=r.top;out.topT=r.tt}}for(const l of out.lifts){if(!l.down)out.up+=l.up;out.lift+=l.dur}
 if(hasH){const[a,b]=minmax(H);out.lo=a;out.hi=b}out.H=H;out.v=v;out.D=D;
 /* was gerade passiert: für die Anzeige unterwegs */
 {const e=n-1;let j=e;while(j>0&&T(e)-T(j)<20)j--;const vz=T(e)>T(j)?(H[e]-H[j])/(T(e)-T(j)):0,sp=v[e];out.vz=vz;out.now=vz>.35?'lift':sp>2.2&&vz<.12?'run':sp<1.2?'rest':out.last||'rest';const lp=piv.at(-1),kp=piv.at(-2);out.open=kp?{k:kp[1]==='o'?'run':'lift',i:kp[0],drop:H[kp[0]]-H[e]}:null}
 return out}
const minmax=a=>{let x=a[0],y=a[0];for(const q of a){if(q<x)x=q;if(q>y)y=q}return[x,y]};
/* Stelle des größten (s=1) oder kleinsten (s=-1) Werts ab a */
function argEx(H,a,n,s){let b=a;for(let i=a;i<n;i++)if((H[i]-H[b])*s>0)b=i;return b}
/* Gefälle in Prozent zur Pistenfarbe nach ÖNORM S 4611 und DIN 32912: blau bis 25 %, rot bis 40 %, darüber schwarz */
const pFar=s=>s<=.25?'blau':s<=.4?'rot':'schwarz',pCol={blau:'var(--pb)',rot:'var(--pr)',schwarz:'var(--ps)'};
