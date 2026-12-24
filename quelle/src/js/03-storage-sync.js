/* ---------- storage & sync ---------- */
const str=(x,n)=>String(x??'').slice(0,n),num=(x,a,b)=>x!=null&&x!==''&&isFinite(+x)&&+x>=a&&+x<=b?+x:null;
const isDay=k=>/^\d{4}-\d\d-\d\d$/.test(k);
function cleanBody(b){b=b||{};return{log:(Array.isArray(b.log)?b.log:[]).slice(-1500).map(e=>{const o={t:+e.t||0,kg:num(e.kg,20,350),bf:num(e.bf,2,70),lo:num(e.lo,2,70),hi:num(e.hi,2,70),w:num(e.w,30,250),n:num(e.n,20,70),h:num(e.h,40,250),src:SRC[e.src]?e.src:'manuell'};if(o.lo==null||o.hi==null)o.lo=o.hi=null;return o}).filter(e=>e.t&&(e.kg!=null||e.bf!=null||e.lo!=null||e.w!=null)).sort((a,c)=>a.t-c.t),goal:num(b.goal,3,50)??'',u:+b.u||0}}
function cleanCare(c){c=c||{};const lv=x=>Math.round(num(x,0,3)??0),arr=x=>Array.isArray(x)?x:[];
 return{prods:arr(c.prods).slice(-40).map(p=>({id:str(p.id||uid(),24),n:str(p.n,80)||'Produkt',brand:str(p.brand,40),area:p.area==='zahn'?'zahn':'haut',typ:TYP[p.typ]?p.typ:'sonstiges',act:arr(p.act).slice(0,8).map(a=>({n:str(a?.n,40),k:str(a?.k,16)})).filter(a=>a.n),f:num(p.f,1,6000),lsf:num(p.lsf,1,100),h2o2:num(p.h2o2,0,40),zeit:str(p.zeit,10),note:str(p.note,200)})),
  fh:arr(c.fh).slice(-60).map(f=>({t:+f.t||0,f:Object.fromEntries(FK.map(k=>[k,lv(f.f?.[k])])),n:Object.fromEntries(FK.filter(k=>f.n?.[k]).map(k=>[k,str(f.n[k],120)])),sum:str(f.sum,240),arzt:f.arzt===true,ag:str(f.ag,200)})).filter(f=>f.t),
  th:arr(c.th).slice(-60).map(t=>({t:+t.t||0,vita:VITA.includes(t.vita)?t.vita:'A2',sic:['niedrig','mittel','hoch'].includes(t.sic)?t.sic:'niedrig',v:lv(t.v),b:lv(t.b),z:lv(t.z),n:str(t.n,240),arzt:t.arzt===true,ag:str(t.ag,200)})).filter(t=>t.t),u:+c.u||0,/* Hautplan: Ziele, Start, Abende je Woche, Pause bis */...(+c.hz?.t&&{hz:{t:+c.hz.t,k:arr(c.hz.k).filter(k=>FK.includes(k))}}),...(isDay(c.h0)&&{h0:c.h0,hs:+c.hs===3?3:2}),...(isDay(c.hp)&&{hp:c.hp})}}
function cleanEntry(e){return{id:str(e.id||uid(),24),n:str(e.n,90),g:cl(+e.g||0,0,5000),t:+e.t||0,src:str(e.src,10),m:e.m?str(e.m,24):undefined,mn:e.mn?str(e.mn,60):undefined,sl:SLOTS.includes(e.sl)?e.sl:undefined,u:e.u?str(e.u,10):undefined,dr:e.dr?1:undefined,v:vecOf(e.v)}}
const cleanTpl=r=>({...cleanEntry(r),c:str(r.c,30),code:r.code?str(r.code,20):undefined,warn:r.warn?true:undefined,pl:str(r.pl||'100 g',30),pg:+r.pg||100});
function cleanWork(w){w=w||{};const mv=Array.isArray(w.mv)?[cl(+w.mv[0]||0,0,36000),cl(+w.mv[1]||0,0,36000)]:[0,0];return{id:str(w.id||uid(),40),t:+w.t||0,typ:WTN[w.typ]?w.typ:'sonst',nm:w.nm?str(w.nm,40):undefined,gg:w.gg?1:undefined,dur:cl(Math.round(+w.dur||0),0,900),avg:num(w.avg,40,230),rpe:num(w.rpe,1,10),es:w.es?1:undefined,kc:cl(Math.round(+w.kc||0),0,8000),tr:cl(+w.tr||0,0,1500),z:Number.isInteger(+w.z)?cl(+w.z,-1,4):-1,net:cl(Math.round(+w.net||0),0,8000),mv,km:num(w.km,0,500)??undefined,ex:Array.isArray(w.ex)&&w.ex.length?w.ex.slice(0,30).map(x=>({n:str(x?.n,30)||'Übung',s:cl(Math.round(+x?.s||1),1,50),r:cl(Math.round(+x?.r||1),1,200),kg:cl(+x?.kg||0,0,600),m:MUN[x?.m]||x?.m==='-'?x.m:undefined})):undefined,ps:w.ps?cleanPs(w.ps):undefined}}
const DNUM={rec:[1,99],rhr:[25,130],hrv:[3,300],sl:[0,16],st:[0,120000],bt:[0,1439],wt:[0,1439],kz:[500,12000],br:[4,40],ox:[60,100],tp:[25,42],wa:[0,8000]};
function cleanDay(d){const e=blank();e.trimp=Math.max(0,+d.trimp||0);e.z=[0,1,2,3,4].map(i=>+(d.z||[])[i]||0);e.tk=Math.max(0,+d.tk||0);e.mv=[0,1].map(i=>+(d.mv||[])[i]||0);e.food=Array.isArray(d.food)?d.food.slice(0,300).map(cleanEntry):[];e.u=+d.u||0;
 for(const f in DNUM){const v=num(d[f],...DNUM[f]);if(v!=null)e[f]=v}
 if(['n','k','b'].includes(d.hm))e.hm=d.hm;if(d.ra)e.ra=1;if(Array.isArray(d.gz))e.gz=[0,1,2,3].map(i=>cl(Math.round(+d.gz[i]||0),0,1440));if(Array.isArray(d.hc)&&d.hc.length===96)e.hc=d.hc.map(x=>cl(Math.round(+x||0),0,240));if(Array.isArray(d.ss))e.ss=[0,1,2,3].map(i=>cl(Math.round(+d.ss[i]||0),0,1000));
 if(Array.isArray(d.pm))e.pm=d.pm.slice(-20).map(p=>({t:+p?.t||0,hr:num(p?.hr,30,230),hv:num(p?.hv,3,300)})).filter(p=>p.t&&p.hr);
 if(Array.isArray(d.j))e.j=d.j.filter(x=>JT.some(([q])=>q===x)||/^x\d{1,2}$/.test(x));if(Array.isArray(d.c))e.c=d.c.filter(x=>CARE.some(([q])=>q===x));if(Array.isArray(d.w))e.w=d.w.slice(0,40).map(cleanWork).filter(x=>x.dur>0);
 if(Array.isArray(d.sa)){const a=d.sa.slice(0,20).map(x=>({i:str(x?.i||uid(),24),s:x?.s,m:cl(Math.round(+x?.m||0),0,180)})).filter(x=>SAU[x.s]&&x.m>0);if(a.length)e.sa=a}
 if(d.sp&&SPN[d.sp.a])e.sp={a:d.sp.a,ml:cl(Math.round(+d.sp.ml||500),100,1000),...(num(d.sp.eu,.5,500)!=null&&{eu:num(d.sp.eu,.5,500)})};
 if(d.brief?.ti)e.brief={t:+d.brief.t||0,ti:str(d.brief.ti,120),p:(Array.isArray(d.brief.p)?d.brief.p:[]).slice(0,3).map(x=>({b:['training','essen','erholung','pflege'].includes(x?.b)?x.b:'erholung',x:str(x?.x,200)}))};return e}
function cleanProf(p){const n={...S.prof,ba:{}};p=p||{};n.name=typeof p.name==='string'?p.name.trim().slice(0,30):'';const R={age:[10,110],kg:[25,350],cm:[100,240],sleep:[4,12],pal:[1.2,2.4],goal:[-1000,1000],prot:[.6,3],obs:[0,230],set:[0,9],tdee:[0,1],vg:[0,1],tel:[15,40]};
 for(const k in R){const v=num(p[k],...R[k]);if(v!=null)n[k]=v}
 n.hrmax=num(p.hrmax,100,230)??'';n.vo2=num(p.vo2,10,95)??'';if(p.sex==='f'||p.sex==='m')n.sex=p.sex;n.cal=(Array.isArray(p.cal)?p.cal:[]).map(x=>num(x,.2,5)).filter(x=>x!=null).slice(-20);if(p.tel===''||p.tel===null)n.tel='';/* Notizen, Abneigungen, eigene Merkmale */if(Array.isArray(p.me))n.me=p.me.map(x=>str(x,140).trim()).filter(Boolean).slice(0,12);if(typeof p.no==='string')n.no=p.no.trim().slice(0,160);if(Array.isArray(p.jx))n.jx=p.jx.filter(x=>/^x\d{1,2}$/.test(x?.k)&&str(x.n,28).trim()).slice(0,60).map(x=>({k:x.k,n:str(x.n,28).trim(),...(isDay(x.s)&&{s:x.s}),...(x.off&&{off:1})}));if(Array.isArray(p.sup))n.sup=p.sup.slice(0,20).map(s=>({n:str(s?.n,50)||'Präparat',v:vecOf(s?.v).map(x=>x??0),pl:str(s?.pl,20)||'1 Dosis',pg:num(s?.pg,.1,100)??1,u:str(s?.u,10)||'Dosis',...(s?.code&&{code:str(s.code,20)})}));
 for(const k of['steps','mod','vig','str','sl','rhr','reg']){const v=pn(p.ba?.[k]);if(v!=null&&v>=0)n.ba[k]=String(v)}return n}
function clean(o){const n={prof:cleanProf(o?.prof),days:{},recent:[],favs:[],ages:{},pu:+o?.pu||0,body:cleanBody(o?.body),care:cleanCare(o?.care)};
 for(const[k,d]of Object.entries(o?.days||{}))if(isDay(k)&&d)n.days[k]=cleanDay(d);
 if(Array.isArray(o?.recent))n.recent=o.recent.slice(0,20).map(cleanTpl);
 if(Array.isArray(o?.favs))n.favs=o.favs.slice(0,60).map(f=>({id:str(f?.id||uid(),24),n:str(f?.n,60)||'Mahlzeit',it:(Array.isArray(f?.it)?f.it:[]).slice(0,20).map(cleanEntry)})).filter(f=>f.it.length);
 for(const[k,v]of Object.entries(o?.ages||{}))if(isDay(k)&&isFinite(+v))n.ages[k]=+v;return n}
/* localStorage ist der schnelle Startspeicher (letzte 45 Tage und alles, was noch nicht im großen Speicher steht), der große Speicher ist IndexedDB bzw. das Claude-Konto */
function slim(all=true){const cut=dayKey(45),o={...S,days:{}};for(const k in S.days)if((k>=cut||all&&SY.dirty.has('d-'+k))&&S.days[k].u)o.days[k]=S.days[k];return o}
/* L.up: erst wenn start() die Daten geladen hat. Vorher ist S leer, und Wegwischen beim Öffnen einer neuen Fassung hätte den schnellen Speicher mit nichts überschrieben */
function saveLocal(){if(L.gone||!L.up)return;const put=x=>localStorage.setItem(KEY,JSON.stringify(x));try{put(SY.ready?slim():S)}catch{try{put(slim())}catch{try{put(slim(false))}catch{}}}}
function loadLocal(){try{const s=localStorage.getItem(KEY);return s?clean(JSON.parse(s)):null}catch{return null}}
const SY={col:null,wdoc:null,ready:false,dirty:new Set(),timer:0,due:0,busy:false,state:'local',wlast:''};
function touch(k=today(),urgent=true){const d=S.days[k];if(!d)return;d.u=Date.now();SY.dirty.add('d-'+k);TDc=null;persist(urgent)}
function touchProf(urgent=true){S.pu=Date.now();SY.dirty.add('profile');TDc=null;persist(urgent)}
function persist(urgent){if(urgent||++L.n>=10){saveLocal();L.n=0}flushIn(urgent?(APP?150:1500):60000)}
function flushIn(ms){if(!SY.ready)return;const at=Date.now()+ms;if(SY.timer&&SY.due<=at)return;clearTimeout(SY.timer);SY.due=at;SY.timer=setTimeout(()=>{SY.timer=0;flush()},ms)}
async function flush(){if(SY.busy||!SY.ready)return;SY.busy=true;saveLocal();
 try{for(const id of[...SY.dirty]){SY.dirty.delete(id);let body=null;if(id==='profile')body={prof:S.prof,recent:S.recent,favs:S.favs,ages:S.ages,u:S.pu||Date.now()};else if(id==='body'||id==='care')body=S[id];else{const d=S.days[id.slice(2)];if(d)body=d}
   if(!body)continue;try{await SY.col.doc(id).set(JSON.parse(JSON.stringify(body)))}catch(e){SY.dirty.add(id);if(e?.code==='quota_exceeded'||e?.name==='QuotaExceededError'){setSync('full');break}if(['revoked','not_granted','capability_disabled','capability_removed'].includes(e?.code)){SY.ready=false;setSync('local');break}if(e?.code==='invalid_argument'){SY.dirty.delete(id)}break}}
  await writeWidget()}
 finally{SY.busy=false;if(SY.dirty.size&&SY.ready)flushIn(8000)}}
function widgetData(){const d=day(),{t}=totals(d),am=ageModel(),y=S.days[dayKey(1)],yt=y?totals(y).t:null,tg=tgt(d.rec)||[null,null];
 return{date:today(),rec:d.rec??null,tgtLo:tg[0],tgtHi:tg[1],strain:+dStrain(d).toFixed(1),kcal:Math.round(t.kcal),kcalTarget:kcalTarget(d),yStrain:y?+dStrain(y).toFixed(1):null,yKcal:y&&y.food.length?Math.round(yt.kcal):null,yKcalTarget:y?kcalTarget(y):null,bodyAge:am.have>=3?+am.ba.toFixed(1):null,age:am.a,hrv:d.hrv??null,rhr:d.rhr??null,sleep:d.sl??null}}
async function writeWidget(){if(!SY.wdoc)return;const w=widgetData(),s=JSON.stringify(w);if(s===SY.wlast)return;try{await SY.wdoc.set({...w,at:new Date().toISOString()});SY.wlast=s}catch{}}
function setSync(s){SY.state=s;const t={local:'Nur auf diesem Gerät',loading:'Synchronisiere …',ok:'Synchronisiert',offline:'Offline, später',full:'Speicher voll'}[s];$('syncPill').hidden=APP||s==='local';$('syncT').textContent=s==='ok'?'Sync':s==='loading'?'…':'!';$('syncPill').title=t;if(L.scr==='daten')drawDaten()}
async function initSync(n=0){if(!window.claude?.use)return;try{const[db,user]=await Promise.all([claude.use('db'),claude.use('user')]);if(!db||!user)return;const id=await user.id();if(!id)return;
  SY.col=db.collection('data/users/'+id);setSync('loading');let done=false;const to=setTimeout(()=>{if(!done)setSync('offline')},10000);
  const snap=await SY.col.get();done=true;clearTimeout(to);if(snap.metadata?.fromCache&&snap.empty){setSync('offline');return}
  mergeRemote(snap.docs);SY.ready=true;setSync('ok');if(!APP&&await user.isOwner?.())SY.wdoc=db.doc('widget/heute');flushIn(500)}
 /* Speicher klemmt: mit den Daten aus dem schnellen Speicher weiterarbeiten und im Hintergrund neu versuchen */
 catch{setSync('local');if(APP&&n<8)setTimeout(()=>initSync(n+1).then(()=>{if(SY.ready&&P().set&&!$('ob').hidden&&OB.i===0)closeOb()}),2000*(n+1))}}
function mergeRemote(docs){let ch=false;const seen=new Set();
 for(const s of docs){if(!s.exists)continue;const x=s.data()||{};seen.add(s.id);
  if(s.id==='profile'){if((+x.u||0)>(S.pu||0)){const c=clean({prof:x.prof,recent:x.recent,favs:x.favs,ages:x.ages});S.prof=c.prof;S.recent=c.recent;S.favs=c.favs;S.ages={...S.ages,...c.ages};S.pu=+x.u;ch=true}else if((S.pu||0)>(+x.u||0))SY.dirty.add('profile')}
  else if(s.id==='body'||s.id==='care'){const loc=S[s.id];if((+x.u||0)>(loc.u||0)){S[s.id]=s.id==='body'?cleanBody(x):cleanCare(x);ch=true}else if((loc.u||0)>(+x.u||0))SY.dirty.add(s.id)}
  else if(/^d-\d{4}-\d\d-\d\d$/.test(s.id)){const k=s.id.slice(2),loc=S.days[k];if(!loc||(+x.u||0)>(loc.u||0)){S.days[k]=cleanDay(x);ch=true}else if((loc.u||0)>(+x.u||0))SY.dirty.add(s.id)}}
 if(!seen.has('profile')&&S.pu)SY.dirty.add('profile');for(const k of['body','care'])if(!seen.has(k)&&S[k].u)SY.dirty.add(k);for(const k in S.days)if(!seen.has('d-'+k)&&S.days[k].u)SY.dirty.add('d-'+k);
 /* ab hier weiß SY.dirty, was noch nicht im großen Speicher steht */SY.ready=true;if(ch){BC=null;TDc=null;saveLocal();fillForms();render()}}
/* zwei Stände desselben Tages zusammenführen: Trainings und Essen ergänzen sich, nichts zählt doppelt */
const wSum=d=>(d.w||[]).reduce((a,e)=>{a.tr+=e.tr||0;a.net+=e.net||0;if(e.z>=0)a.z[e.z]+=e.dur*60;a.mv[0]+=e.mv?.[0]||0;a.mv[1]+=e.mv?.[1]||0;return a},{tr:0,net:0,z:[0,0,0,0,0],mv:[0,0]});
function mergeDay(l,d){const A=wSum(l),X=wSum(d),mx=(p,q)=>Math.max(p,q,0),live={tr:mx(l.trimp-A.tr,d.trimp-X.tr),net:mx(l.tk-A.net,d.tk-X.net),z:l.z.map((v,i)=>mx(v-A.z[i],d.z[i]-X.z[i])),mv:l.mv.map((v,i)=>mx(v-A.mv[i],d.mv[i]-X.mv[i]))};
 if(d.w?.length){const ids=new Set((l.w||[]).map(x=>x.id));for(const x of d.w)if(!ids.has(x.id))(l.w??=[]).push(x)}const W=wSum(l);l.trimp=live.tr+W.tr;l.tk=live.net+W.net;l.z=live.z.map((v,i)=>v+W.z[i]);l.mv=live.mv.map((v,i)=>v+W.mv[i]);
 if(l.rec==null&&d.rec!=null&&d.ra)l.ra=1;for(const f of[...Object.keys(DNUM),'hm','gz','ss','hc'])if(f!=='wa'&&l[f]==null&&d[f]!=null)l[f]=d[f];if(d.wa!=null)l.wa=Math.max(l.wa||0,d.wa);for(const f of['j','c'])if(d[f])l[f]=[...new Set([...(l[f]||[]),...d[f]])];if(!l.brief&&d.brief)l.brief=d.brief;if(!l.sp&&d.sp)l.sp=d.sp;if(d.sa){const h=new Set((l.sa||[]).map(x=>x.i));for(const x of d.sa)if(!h.has(x.i))(l.sa??=[]).push(x)}if(d.pm){const h=new Set((l.pm||[]).map(p=>p.t));l.pm=[...(l.pm||[]),...d.pm.filter(p=>!h.has(p.t))].sort((a,b)=>a.t-b.t)}
 const have=new Set(l.food.map(e=>e.id)),h2=new Set(l.food.map(e=>e.t+'|'+e.n));for(const e of d.food)if(!have.has(e.id)&&!h2.has(e.t+'|'+e.n))l.food.push(e);l.food.sort((a,c)=>a.t-c.t)}
function mergeBackup(o){if(!o||typeof o!=='object'||(!o.days&&!o.prof))throw new Error('kein Backup');const b=clean(o);for(const[k,d]of Object.entries(b.days)){if(S.days[k]&&S.days[k].u)mergeDay(S.days[k],d);else S.days[k]=d;S.days[k].u=Date.now();SY.dirty.add('d-'+k)}
 const ts=new Set(S.body.log.map(e=>e.t));if(b.body.log.length){S.body.log=[...S.body.log,...b.body.log.filter(e=>!ts.has(e.t))].sort((a,c)=>a.t-c.t);if(S.body.goal==='')S.body.goal=b.body.goal;S.body.u=Date.now();SY.dirty.add('body')}
 if(b.care.u>(S.care.u||0)){S.care=b.care;SY.dirty.add('care')}
 if(b.pu>(S.pu||0)||!P().set){S.prof=b.prof;S.recent=b.recent.length?b.recent:S.recent}const fn=new Set(S.favs.map(f=>f.n));S.favs=[...S.favs,...b.favs.filter(f=>!fn.has(f.n))];S.ages={...b.ages,...S.ages};BC=null;TDc=null;touchProf()}
