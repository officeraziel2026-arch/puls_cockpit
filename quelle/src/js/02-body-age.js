/* ---------- body age ---------- */
/* Jahre = ln(Risiko)/0,085: das Sterberisiko verdoppelt sich etwa alle 8 Jahre (Gompertz) */
const GB=.085,yrs=(hr,ref)=>cl(Math.log(hr/ref)/GB,-5,5);
const ilog=(p,x)=>{if(x<=p[0][0])return p[0][1];for(let i=1;i<p.length;i++){const[a,ha]=p[i-1],[b,hb]=p[i];if(x<=b)return Math.exp(Math.log(ha)+(x-a)/(b-a)*(Math.log(hb)-Math.log(ha)))}return p[p.length-1][1]};
const STEPS=[[3553,1],[5801,.6],[7842,.55],[10901,.47]];               /* Paluch 2022 */
const MOD=[[0,1],[75,.84],[225,.76],[450,.72],[800,.7]],VIG=[[0,1],[37.5,.835],[112.5,.79],[225,.78],[400,.77]]; /* Mittel aus Arem 2015 und Lee 2022 */
const STR=[[0,1],[20,.91],[40,.83]];                                     /* Momma 2022: Bestwert bei 40 Min., darüber unsicher: konstant */
const SRIH=[[62,1.33],[75.5,1.07],[81,1],[85,.96],[90,.93]];             /* Windred 2024, bezogen auf den Median */
const REG={1:.92,2:1,3:1.15,4:1.42},REGT={1:'sehr regelmäßig',2:'regelmäßig',3:'unregelmäßig',4:'sehr unregelmäßig'};
const FR={m:[[25,48],[35,42.4],[45,37.8],[55,32.6],[65,28.2],[75,24.4]],f:[[25,37.6],[35,30.2],[45,26.7],[55,23.4],[65,20],[75,18.3]]}; /* FRIEND 2015, 50. Perzentile Laufband */
function vo2Ref(){const a=+P().age||30,t=FR[fem()?'f':'m'];if(a<=t[0][0])return t[0][1];for(let i=1;i<t.length;i++)if(a<=t[i][0])return t[i-1][1]+(a-t[i-1][0])/10*(t[i][1]-t[i-1][1]);return t[5][1]}
const sleepHR=h=>h<7?1.06**cl(7-h,0,4):h>9?1.13**cl(h-9,0,3):1;           /* Yin 2017; 7–9 h empfohlen (AASM, NSF) */
const bmiHR=b=>b>25?(fem()?1.3:1.51)**((b-25)/5):b>=20?1:b>=18.5?1.13:1.51; /* Global BMI Mortality Collaboration 2016 */
const fmiHR=f=>{const l=fem()?9:6;return f>l?1.11**((f-l)/2):1};           /* Jayedi 2022; Normalbereich nach Kelly 2009 */
const BAF=[['bSteps','steps'],['bMod','mod'],['bVig','vig'],['bStr','str'],['bSl','sl'],['bRhr','rhr'],['bReg','reg']];
/* Sleep Regularity Index (Phillips 2017) aus Einschlaf- und Aufwachzeiten: wie oft bist du zur gleichen Uhrzeit im gleichen Zustand (0–100). 8 Punkte Abschlag für Wachphasen, die in reinen Bettzeiten fehlen */
function sri(n=14){const M=1440,st=[],ks=[];for(let i=n-1;i>=0;i--)ks.push(dayKey(i));for(const k of ks){const d=S.days[k];st.push(d&&d.bt!=null&&d.wt!=null?[d.bt,d.wt]:null)}
 const line=new Int8Array(n*M).fill(-1);st.forEach((x,i)=>{if(!x)return;const s=i*M+(x[0]>x[1]?x[0]-M:x[0]),e=i*M+x[1];for(let t=Math.max(0,s-360);t<Math.min(n*M,e+720);t++)if(line[t]<1)line[t]=0;for(let t=Math.max(0,s);t<Math.min(n*M,e);t++)line[t]=1});
 let same=0,all=0;for(let t=0;t<(n-1)*M;t+=5){const a=line[t],b=line[t+M];if(a<0||b<0)continue;all++;if(a===b)same++}const nn=st.filter(Boolean).length;return nn>=6&&all>M*.8?cl(-108+200*same/all,0,100):null}
function autoVals(){const d=day(),b=base(),p30=Object.keys(S.days).filter(k=>k>=dayKey(29)).map(k=>S.days[k]),/* Bewegung: Schnitt pro Woche aus bis zu 4 Wochen, damit eine einzelne Woche das Alter nicht springen lässt */first=Object.keys(S.days).filter(k=>S.days[k].u).sort()[0]||today(),span=cl(dDiff(today(),first)+1,7,28),pw=Object.keys(S.days).filter(k=>k>=dayKey(span-1)&&k<=today()).map(k=>S.days[k]),sl=p30.filter(x=>x.sl!=null).map(x=>x.sl),mv=pw.map(mvpa),mo=mv.reduce((s,x)=>s+x.mo,0)*7/span,vi=mv.reduce((s,x)=>s+x.vi,0)*7/span,sm=pw.reduce((s,x)=>s+(x.w||[]).filter(e=>e.typ==='kraft').reduce((a,e)=>a+e.dur,0),0)*7/span,/* das Armband hat mitgezählt: dann ist null wirklich null und fehlt nicht */gz=pw.filter(x=>x.gz).length>=7,st=Object.keys(S.days).filter(k=>k>=dayKey(30)&&k<today()&&S.days[k].st>500).map(k=>S.days[k].st);
 return{str:sm>0?Math.round(sm):null,sl:sl.length>=3?+mean(sl).toFixed(1):null,rhr:b.nr>=4?Math.round(b.rM):d.rhr||null,mod:mo>=1||gz?Math.round(mo):null,vig:vi>=1||gz?Math.round(vi):null,vo2:+P().vo2||null,steps:st.length>=3?Math.round(mean(st)):null,sri:sri()}}
function ageModel(){const b=P().ba||{},av=autoVals(),a=+P().age||30,R=[],own=k=>{const v=pn(b[k]);return v!=null?v:null},g=k=>own(k)??av[k]??null;
 const add=(n,v,txt,ref,hr,hrRef,x={})=>{let d=v==null?0:yrs(hr,hrRef);if(x.cap!=null)d=Math.min(d,x.cap);R.push({n,miss:v==null,txt:v==null?'fehlt':txt,ref,d,auto:!!x.auto})};
 const reg=own('reg');if(reg==null&&av.sri!=null)add('Schlafrhythmus',av.sri,`Regelmäßigkeit ${nf(av.sri)} von 100`,'81 oder mehr',ilog(SRIH,av.sri),1,{auto:1});else add('Schlafrhythmus',reg,REGT[reg],'regelmäßig',REG[reg],1);
 const sl=g('sl');add('Schlafdauer',sl,`${nf(sl,1)} h`,'7–9 h',sl!=null&&sleepHR(sl),1);
 const st=g('steps'),sr=a>=60?7000:8000;add('Schritte',st,`${nf(st)} pro Tag`,`${nf(sr)} pro Tag`,st!=null&&ilog(STEPS,st),ilog(STEPS,sr));
 const mo=g('mod'),vi=g('vig');add('Moderate Bewegung',mo,`${nf(mo)} Min./Woche`,'150 Min.',mo!=null&&ilog(MOD,mo),ilog(MOD,150),vi>=150?{cap:0}:{});
 add('Intensive Bewegung',vi,`${nf(vi)} Min./Woche`,'75 Min.',vi!=null&&ilog(VIG,vi),ilog(VIG,75),mo>=300?{cap:0}:{});
 const sg=g('str');add('Krafttraining',sg,`${nf(sg)} Min./Woche`,'ab 40 Min.',sg!=null&&ilog(STR,sg),ilog(STR,40));
 const vo=g('vo2'),vr=vo2Ref();add('VO₂max',vo,nf(vo,1),`${nf(vr,1)} (Mitte deines Alters)`,vo!=null&&.88**((vo-vr)/3.5),1);
 const rh=g('rhr');add('Ruhepuls',rh,`${nf(rh)} pro Minute`,'60',rh!=null&&1.13**((Math.max(rh,45)-60)/10),1);
 const kg=+P().kg,cm=+P().cm,bm=kg&&cm?kg/(cm/100)**2:null,bd=bodyNow(),fmi=bm&&bd.bf!=null&&!bd.est&&Date.now()-bd.b.t<180*864e5?bm*bd.bf/100:null;
 if(fmi!=null)add('Körperfett (FMI)',fmi,`${nf(fmi,1)} kg Fett je m²`,`bis ${fem()?9:6}`,fmiHR(fmi),1);else add('Körperbau (BMI)',bm,nf(bm,1),'20–25',bm!=null&&bmiHR(bm),1);
 /* ohne Profil wäre es das Alter eines Durchschnittsmenschen, also keins zeigen */const np=APP&&!P().set,have=np?0:R.filter(r=>!r.miss).length,sum=cl(R.reduce((s,r)=>s+r.d,0),-15,15);return{R,av,have,sum,ba:a+sum,a,np}}
