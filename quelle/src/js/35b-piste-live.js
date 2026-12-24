/* ---------- Piste live: Snowboard und Ski mit dem GPS des iPhones aufzeichnen ---------- */
/* Eine Web-App bekommt den Standort nur, solange sie offen ist. Darum der schwarze Taschen-Bildschirm: Das Display bleibt an, Berührungen zählen nicht.
   Alle 30 Sekunden landen die Rohpunkte in der Datenbank, ein Absturz kostet höchstens diese halbe Minute */
const PTYP={snow:'Snowboard',ski:'Ski'},kmh=v=>v*3.6,hms=s=>{s=Math.round(s/60);return s<60?`${s} Min.`:`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')} h`};
const pstGet=()=>{try{const g=JSON.parse(LS.get('pc.pst')||'null');return g?.id&&g.t0?g:null}catch{return null}},pstSave=()=>LS.set('pc.pst',R?JSON.stringify(R.s):'');
const pstOpt=()=>{let o={};try{o=JSON.parse(LS.get('pc.pso')||'{}')||{}}catch{}return{typ:PTYP[o.typ]?o.typ:'snow',mot:o.mot!==0,say:!!o.say,wx:o.wx!==0}};
/* Wintersaison: ab Mitte Oktober bis Mitte Mai, sonst nur, wer im letzten Jahr gefahren ist */
const skiZeit=(t=new Date())=>{const m=t.getMonth()*100+t.getDate();return m>=915||m<=415};
let R=null;
/* Sprünge, Schwünge und Kurvendruck aus den Bewegungssensoren. In der Luft misst der Sensor fast nichts: unter 0,6 g für mindestens 0,35 Sekunden, danach die Landung.
   Ein einfaches Schwellenverfahren fand Sprünge ab einer halben Sekunde zu 94 %, kleinere nur zu 44 % (Kranzinger 2024). Schwünge: Drehung um die Körperachse, die um mindestens 25 Grad hin und her wechselt. Dieselbe Drehung, nur in der Luft gezählt, ergibt den Dreher im Sprung */
function mkMot(emit){let lt=0,m1=1,m2=1,gx=0,gy=0,gz=0,air=null,cd=null,w1=0,yaw=0,hi=0,lo=0,dir=0,q=[],qs=0,lj=0,rot=0;
 return(t,x,y,z,a,b,c,v)=>{if(x==null)return;const m0=Math.hypot(x,y,z)/9.80665,m=Math.max(Math.min(m0,m1),Math.min(Math.max(m0,m1),m2));m2=m1;m1=m0;const dt=lt?Math.min((t-lt)/1000,.1):0;lt=t;const ride=v>=2.5;
  if(m<.6){air??={t0:t,s:0,n:0,r:rot};air.r1=rot;air.t1=t;air.s+=m;air.n++}else if(air&&t-air.t1>70){const d=(air.t1-air.t0)/1000+.017;if(d>=.35&&d<6&&air.s/air.n<.45)cd={t:air.t0,te:air.t1,d,mx:m,r:Math.abs(air.r1-air.r)};air=null}
  if(cd){cd.mx=Math.max(cd.mx,m);if(t-cd.te>350){if(cd.mx>=1.3&&ride){lj=t;emit('j',cd.t,+cd.d.toFixed(2),Math.round(cd.r))}cd=null}}
  /* Kurvendruck: Mittel über eine Sekunde, ohne Sprünge und Landungen */
  q.push([t,m0]);qs+=m0;while(q.length&&t-q[0][0]>1000)qs-=q.shift()[1];if(v>=5&&q.length>20&&t-lj>2000&&!air&&!cd)emit('g',t,qs/q.length);
  /* Drehung um die Achse, in die das Gewicht zeigt */
  if(a==null||!dt)return;/* in der Luft fehlt das Gewicht: letzte Richtung behalten */if(!air){const f=Math.min(dt/.8,1);gx+=(x-gx)*f;gy+=(y-gy)*f;gz+=(z-gz)*f}const G=Math.hypot(gx,gy,gz);if(G<3)return;const w0=(b*gx+c*gy+a*gz)/G;rot+=w0*dt;w1+=(w0-w1)*dt/(.2+dt);yaw+=w1*dt;
  if(yaw>hi)hi=yaw;if(yaw<lo)lo=yaw;if(dir>=0&&hi-yaw>=25){dir=-1;lo=yaw;if(ride)emit('s',t)}else if(dir<=0&&yaw-lo>=25){dir=1;hi=yaw;if(ride)emit('s',t)}}}
const pstId=n=>`pst-${R.s.id}-${String(n).padStart(5,'0')}`;
/* Puffer in die Datenbank; klappt es nicht, bleibt alles im Puffer */
function pstFlush(){const r=R;if(!r)return Promise.resolve();if(r.fl)return r.fl;if(!r.buf.length&&!r.mo.length)return Promise.resolve();const b=r.buf,m=r.mo,n=r.n;r.buf=[];r.mo=[];r.ft=Date.now();
 return r.fl=PCDB.set('kv',pstId(n),{p:b,m}).then(()=>{r.n=n+1},()=>{r.buf=[...b,...r.buf];r.mo=[...m,...r.mo]}).finally(()=>{r.fl=null})}
const motIn=(r,[k,t,d,s])=>{if(k==='j')r.j.push({t,d,s:s||0});else if(k==='s')r.sw.push(t);else if(k==='g'&&d>(r.g?.[1]||0))r.g=[t,d]};
function pstMotion(e){const r=R;if(!r||r.s.pz)return;const a=e.accelerationIncludingGravity,w=e.rotationRate||{};if(!a)return;const c=r.cur;r.mk(Date.now(),a.x,a.y,a.z,w.alpha,w.beta,w.gamma,c&&Date.now()-c[0]<4000?(c[4]??0):0)}
const motOn=on=>{const r=R;if(!r||!r.s.mot||!!r.mon===on)return;r.mon=on;on?addEventListener('devicemotion',pstMotion):removeEventListener('devicemotion',pstMotion)};
function pstPos(p){const r=R;if(!r)return;const c=p.coords,now=Date.now();let t=Math.round(+p.timestamp||0);
 /* alte Position aus dem Zwischenspeicher nicht übernehmen; kommt die Zeit dauerhaft falsch, zählt die eigene Uhr */
 if(Math.abs(now-t)>15e3){if(++r.odd<5)return;t=now}else r.odd=0;r.err='';r.acc=c.accuracy;r.lt=now;r.gro=c.accuracy>400?r.gro+1:0;const l=r.cur;if(l&&t-l[0]<400)return;
 const q=[t,+c.latitude.toFixed(6),+c.longitude.toFixed(6),c.altitude==null||c.altitudeAccuracy>80?null:+c.altitude.toFixed(1),c.speed==null||!(c.speed>=0)?null:+c.speed.toFixed(2),Math.round(c.accuracy)];r.cur=q;if(r.s.pz)return;r.pts.push(q);r.buf.push(q);if(now-r.ft>3e4)pstFlush();if(r.s.wx===1&&c.accuracy<2000)pstWx(q)}
function pstErr(e){const r=R;if(!r)return;r.err=e.code===1?'aus':e.code===2?'weg':'';if(e.code===1){try{navigator.geolocation.clearWatch(r.w)}catch{}r.w=null}if(!r.bk)pstTick()}
/* Wetter und Schnee am Ort, frei und ohne Schlüssel von Open-Meteo; der Standort geht auf rund 1 km gerundet hin */
async function pisteWx(la,lo,al){const u='https://api.open-meteo.com/v1/forecast?'+new URLSearchParams({latitude:la.toFixed(2),longitude:lo.toFixed(2),...(al!=null&&{elevation:String(Math.round(al/50)*50)}),current:'temperature_2m,apparent_temperature,wind_gusts_10m,weather_code',hourly:'snow_depth,snowfall,freezing_level_height',past_days:'1',forecast_days:'1',timezone:'auto'}),c=new AbortController(),to=setTimeout(()=>c.abort(),9000);
 try{const r=await fetch(u,{signal:c.signal});if(!r.ok)return null;const j=await r.json(),h=j.hourly||{},x=j.current||{},i=Math.max(0,(h.time||[]).findIndex(q=>q>=String(x.time||'').slice(0,13))),nw=(h.snowfall||[]).slice(Math.max(0,i-23),i+1).reduce((a,v)=>a+(+v||0),0),o={t:num(x.temperature_2m,-70,50),f:num(x.apparent_temperature,-90,60),w:num(x.wind_gusts_10m,0,300),c:num(x.weather_code,0,99),s:h.snow_depth?.[i]!=null?Math.round(h.snow_depth[i]*100):null,n:Math.round(nw),z:h.freezing_level_height?.[i]!=null?Math.round(h.freezing_level_height[i]/50)*50:null};return o.t==null?null:o}catch{return null}finally{clearTimeout(to)}}
const WXC=c=>c==null?'':c===0?'Klar':c<=2?'Leicht bewölkt':c===3?'Bedeckt':c<=48?'Nebel':c<=57?'Nieselregen':c<=67?'Regen':c<=77?'Schneefall':c<=82?'Regenschauer':c<=86?'Schneeschauer':'Gewitter';
const wxT=w=>w?[WXC(w.c),`${nf(w.t)} °C`,w.f!=null&&w.t-w.f>=2?`gefühlt ${nf(w.f)}`:'',w.w>=25?`Böen ${nf(w.w)} km/h`:'',w.s>0?`${nf(w.s)} cm Schnee`:'',w.n>0?`${nf(w.n)} cm neu`:''].filter(Boolean).join(', '):'';
async function pstWx(q){const r=R;r.s.wx=2;const w=await pisteWx(q[1],q[2],q[3]);if(R!==r)return;if(w){r.s.wx=w;pstSave();pstDraw()}else{r.s.wx=0;r.wt=Date.now()}}

/* ---------- Start ---------- */
const geoOk=()=>APP&&!!navigator.geolocation;
function pisteStart(typ,o){if(R)return pstShow();const s={id:uid(),typ,t0:Date.now(),mot:o.mot?1:0,say:o.say?1:0,wx:o.wx?1:0};pstOpen(s,[]);pstSave()}
/* alles in Gang setzen: muss direkt aus einem Tipp kommen, sonst fragt iOS nicht nach den Sensoren */
/* Erlaubnis für die Sensoren holen. Ohne Tipp lehnt iOS ab, dann noch einmal beim nächsten Tipp (r.mw) */
function motAsk(){const r=R,D=window.DeviceMotionEvent;if(!r?.s.mot)return;if(!D){r.s.mot=0;return}if(!D.requestPermission){motOn(true);return}r.mw=0;D.requestPermission().then(x=>{if(R!==r)return;if(x==='granted'){if(r.c?.now!=='lift'&&!r.s.pz)motOn(true)}else{r.s.mot=0;pstSave()}},()=>{r.mw=(r.mt=(r.mt||0)+1)<6?1:0})}
addEventListener('click',()=>{if(R?.mw)motAsk();if(R&&!wlOk())pstWake()},{capture:true,passive:true});
/* Bildschirm wach halten. Gibt iOS die Sperre frei oder lehnt sie ab, alle zehn Sekunden neu versuchen und Bescheid sagen */
const wlOk=()=>!!L.wl&&!L.wl.released,pstWake=()=>{const r=R;if(!r)return;r.wk=Date.now();wake(true).then(()=>{r.nw=!wlOk()})};
function pstOpen(s,pts){R={s,pts,buf:[],mo:[],n:0,j:[],sw:[],g:null,odd:0,gro:0,acc:null,lt:0,ft:Date.now(),at:Date.now(),cur:pts.at(-1)||null,said:-1,cm:0,err:''};const r=R;
 r.mk=mkMot((k,t,d,z)=>{const x=d==null?[k,t]:z==null?[k,t,d]:[k,t,d,z];if(k==='g'){if(!(d>(r.g?.[1]||0)+.02))return}motIn(r,x);r.mo.push(x)});
 motAsk();
 pstWatch();pstWake();r.iv=setInterval(pstTick,1000);closeSheet();pstShow();pstTick()}
function pstWatch(){const r=R;if(!r||r.w!=null)return;try{r.w=navigator.geolocation.watchPosition(pstPos,pstErr,{enableHighAccuracy:true,maximumAge:0,timeout:30000})}catch{r.err='aus'}}
/* nach einem Neustart der App: gespeicherte Punkte laden */
async function pstLoad(s){const l=await PCDB.range('kv',`pst-${s.id}-`),pts=[],mo=[];for(const[,v]of l){pts.push(...(v?.p||[]));mo.push(...(v?.m||[]))}pts.sort((a,b)=>a[0]-b[0]);return{pts,mo,n:l.length?+String(l.at(-1)[0]).split('-').pop()+1:0}}
const pstBack=(s,l)=>{pstOpen(s,l.pts);R.n=l.n;for(const x of l.mo)motIn(R,x);R.said=-1;if(l.pts.length>1)pstCalc()};
async function pstResume(){const s=pstGet();if(!s||R)return pstShow();const D=window.DeviceMotionEvent;/* Erlaubnis noch im Tipp holen */const pm=s.mot&&D?.requestPermission?D.requestPermission().catch(()=>''):null;const l=await pstLoad(s);await pm;if(!R)pstBack(s,l)}
/* Die App wurde mitten in der Aufzeichnung neu geladen, zum Beispiel nach einem Absturz: ohne Tipp weitermachen, wenn der letzte Punkt keine Viertelstunde alt ist */
async function pstAuto(){const s=pstGet();if(!s||R||s.pz||!geoOk())return;const l=await pstLoad(s).catch(()=>null),z=l?.pts.at(-1);if(z&&Date.now()-z[0]<9e5&&Date.now()>=z[0]-6e4&&!R)pstBack(s,l)}
const pstStop=()=>{const r=R;if(!r)return;motOn(false);try{if(r.w!=null)navigator.geolocation.clearWatch(r.w)}catch{}clearInterval(r.iv);r.w=null;if(!(L.sess||L.br||$('gT')||$('ppV')))wake(false,1)};
async function pstClear(id){for(const[k]of await PCDB.range('kv',`pst-${id}-`).catch(()=>[]))await PCDB.del('kv',k).catch(()=>{})}

/* ---------- Rechnen und Anzeigen ---------- */
const pstCalc=()=>{const r=R,t=performance.now();r.c=pisteCalc(r.pts,{jumps:r.j,turns:r.sw});r.ms=performance.now()-t;r.cm=Date.now();const c=r.c,op=c.open?.k==='run'&&c.runs.length&&c.runs.at(-1).i1>=c.open.i;r.done=c.runs.length-(op?1:0);r.op=!!op;return c};
const runT=q=>`${nf(kmh(q.top))} km/h Spitze, ${nf(kmh(q.avg))} im Schnitt, ${nf(q.drop)} Höhenmeter`;
function pstSay(){const r=R;if(r.said<0){r.said=r.done;return}if(r.done>r.said){r.said=r.done;if(r.s.say){const q=r.c.runs[r.done-1];try{if(navigator.audioSession)navigator.audioSession.type='transient'}catch{}say(`Abfahrt ${r.done}. Spitze ${Math.round(kmh(q.top))}, Schnitt ${Math.round(kmh(q.avg))} Kilometer pro Stunde. ${Math.round(q.drop)} Höhenmeter.`)}}}
function pstTick(){const r=R;if(!r)return;const now=Date.now(),still=r.lt&&now-r.lt>12e3;
 if(document.visibilityState==='visible'){if(wlOk())r.nw=false;else if(now-(r.wk||0)>1e4)pstWake()}
 /* bleibt das GPS stumm, neu anmelden */
 if(r.w!=null&&now-Math.max(r.lt,r.wt0||r.s.t0)>45e3&&document.visibilityState==='visible'){r.wt0=now;try{navigator.geolocation.clearWatch(r.w)}catch{}r.w=null;pstWatch()}
 if(now-r.cm>(r.bk?1e4:Math.max(3000,(r.ms||0)*60))&&r.pts.length>1){pstCalc();pstSay();/* Sensoren nur beim Fahren, das spart Akku */if(!r.s.pz)motOn(r.c.now!=='lift')}
 /* niemand tippt und es geht vorwärts: Bildschirm von allein dunkel, auch wenn gerade der Rest der App offen ist */
 const zu=$('ps').hidden;if(!r.bk&&(zu||$('psX').hidden)&&now-r.at>(zu?6e4:3e4)&&(r.cur?.[4]||0)>1.5&&!still){if(zu)pstShow();pocket(true)}if(r.bk)return;if(zu){pstMi();return}pstDraw()}
function pstDraw(){const r=R;if(!r||r.bk||$('ps').hidden)return;const c=r.c,now=Date.now(),old=!r.lt||now-r.lt>6000,v=old||r.s.pz?0:r.cur?.[4]??c?.v?.at(-1)??0,top=Math.max(c?.top||0,0),mx=Math.max(60,Math.ceil(kmh(Math.max(top,v))*1.08/20)*20),sl=c&&v>2?cl(-c.vz/Math.max(Math.sqrt(Math.max(v*v-c.vz*c.vz,.5)),.7),0,1.5):0,st=r.s.pz?'pz':c?.now||'rest',f=cl(kmh(v)/mx,0,1);
 $('psU').textContent=hms((now-r.s.t0)/1000);$('psG').textContent=r.err==='aus'?'Standort aus':r.err==='weg'||old?'Suche GPS …':r.acc<=10?`GPS gut, ± ${Math.round(r.acc)} m`:r.acc<=30?`GPS ± ${Math.round(r.acc)} m`:'GPS ungenau';$('psG').dataset.q=r.err||old?'0':r.acc<=15?'2':'1';
 $('psV').textContent=old?'–':nf(kmh(v));$('psA').setAttribute('stroke-dasharray',`${(75*f).toFixed(1)} 100`);$('psA').style.stroke=st==='run'?PLC[pFar(sl)]:'#8b98ad';$('psA').style.opacity=f>.004?1:0;$('psTm').setAttribute('transform',`rotate(${(270*cl(kmh(top)/mx,0,1)).toFixed(1)} 100 100)`);$('psTm').style.opacity=top>1?1:0;$('psM').textContent=top>1?`Spitze heute ${nf(kmh(top))}`:'Noch keine Abfahrt';
 const op=r.op?c.runs.at(-1):null;$('psS').innerHTML=r.s.pz?'<b>Pause</b><span>Es wird nichts aufgezeichnet.</span>':r.err==='aus'?'<b>Kein Zugriff auf den Standort</b><span><button type="button" id="psHp">So schaltest du ihn ein</button></span>':r.gro>4?'<b>Standort zu ungenau</b><span><button type="button" id="psHp">„Genauer Standort“ einschalten</button></span>':st==='lift'?`<b>Lift</b><span>${c.open?.k==='lift'?`${nf(-c.open.drop)} Höhenmeter hinauf`:'geht hinauf'}</span>`:op?`<b>Abfahrt ${c.runs.length}</b><span>${nf(op.drop)} Höhenmeter, Spitze ${nf(kmh(op.top))}</span>`:st==='run'?'<b>Abfahrt</b><span>geht los</span>':`<b>${r.pts.length<5?'Bereit':'Pause'}</b><span>${r.pts.length<5?'Fahr einfach los. Lift und Abfahrt erkennt die App selbst.':'Lift und Abfahrt erkennt die App selbst.'}</span>`;
 const h=c?.H?.at(-1);$('psK').innerHTML=[['Abfahrten',nf(c?.runs.length||0)],['Höhenmeter',nf(c?.drop||0)],['Pisten-km',nf((c?.dist||0)/1000,1)],['Fahrzeit',hms(c?.ride||0)],['Höhe',h!=null&&c.hi!=null?nf(h)+' m':'–'],r.s.mot?['Sprünge',nf(r.j.length)]:['Lift',hms(c?.lift||0)]].map(([a,b])=>`<div><span class="num">${b}</span><span>${a}</span></div>`).join('');
 const la=r.done>0?c.runs[r.done-1]:null;$('psL').textContent=la?`Letzte Abfahrt: ${runT(la)}`:'';$('psW').textContent=typeof r.s.wx==='object'?wxT(r.s.wx):'';$('psN').hidden=!r.nw;$('psP').innerHTML=c&&c.n>20&&c.hi-c.lo>25?profil(c,340,64,1):'';$('psPz').innerHTML=r.s.pz?'Weiter':'Pause'}
/* Pistenfarben auf dunklem Grund: Schwarz wird Weiß */
const PLC={blau:'#5b9dff',rot:'#ff5c6c',schwarz:'#ffffff'};
/* Höhenprofil: Berg als Fläche, Abfahrten in Pistenfarbe */
function profil(c,W,H,dark){const n=c.n,t0=c.p[0].t,t1=c.p[n-1].t,lo=c.lo-(c.hi-c.lo)*.12,X=t=>(t-t0)/Math.max(t1-t0,1)*W,Y=h=>H-3-(h-lo)/Math.max(c.hi-lo,1)*(H-8),st=Math.max(1,Math.floor(n/220)),pt=(a,b,s)=>{const o=[];for(let i=a;i<b;i+=s)o.push(`${X(c.p[i].t).toFixed(1)},${Y(c.H[i]).toFixed(1)}`);o.push(`${X(c.p[b].t).toFixed(1)},${Y(c.H[b]).toFixed(1)}`);return o.join(' ')},al=pt(0,n-1,st);
 return`<polygon points="0,${H} ${al} ${W},${H}" fill="${dark?'rgb(255 255 255/.09)':'var(--trk)'}"/><polyline points="${al}" fill="none" stroke="${dark?'rgb(255 255 255/.35)':'var(--mut)'}" stroke-width="1.2" vector-effect="non-scaling-stroke"/>${c.runs.map(r=>`<polyline points="${pt(r.i0,r.i1,Math.max(1,Math.floor((r.i1-r.i0)/60)))}" fill="none" stroke="${dark?PLC[pFar(r.sl)]:pCol[pFar(r.sl)]}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke"/>`).join('')}`}

/* ---------- Bildschirm ---------- */
function pstShow(){const r=R;if(!r)return;const e=$('ps');$('psMi').hidden=true;r.at=Date.now();e.innerHTML=`<div class="pt1"><button type="button" id="psMn" aria-label="Zur App, die Aufzeichnung läuft weiter">${ic('chev',20)}</button><b>${PTYP[r.s.typ]}</b><span id="psU"></span><span class="pch" id="psG" data-q="0">Suche GPS …</span></div>
 <div class="pdl"><svg viewBox="0 0 200 200" aria-hidden="true"><g transform="rotate(135 100 100)"><circle class="k" cx="100" cy="100" r="88" pathLength="100"/><circle id="psA" cx="100" cy="100" r="88" pathLength="100" stroke-dasharray="0 100"/><g id="psTm"><path d="M182 100h13"/></g></g></svg><div><span class="num" id="psV" aria-live="off">–</span><span>km/h</span><b id="psM"></b></div></div>
 <div class="psg" id="psS" aria-live="polite"></div><div class="pgr" id="psK"></div><svg class="ppr" id="psP" viewBox="0 0 340 64" preserveAspectRatio="none" aria-hidden="true"></svg><p id="psN" hidden>Dein iPhone sperrt sich gerade von allein, dann stoppt die Messung. Schalte den Stromsparmodus aus oder stell <b>Einstellungen → Anzeige & Helligkeit → Automatische Sperre</b> auf <b>Nie</b>.</p><p id="psL"></p><p id="psW"></p>
 <div class="pbt"><button type="button" class="go" id="psPk">${ic('phone')}Einstecken</button><div><button type="button" id="psPz">Pause</button><button type="button" id="psEn">Beenden</button><button type="button" id="psSo">Notfall</button></div></div>
 <div id="psX" hidden></div><div id="psB" hidden><div class="pkt" id="pkT"></div><button type="button" id="pkH" aria-label="Gedrückt halten zum Öffnen"><svg viewBox="0 0 100 100" aria-hidden="true"><circle class="k" cx="50" cy="50" r="46"/><circle id="pkR" cx="50" cy="50" r="46" pathLength="100"/></svg><span>Halten</span></button></div>`;
 e.hidden=false;document.documentElement.classList.add('psx');for(const m of document.querySelectorAll('meta[name=theme-color]')){m.dataset.c??=m.content;m.content='#05070b'}
 e.onpointerdown=()=>{r.at=Date.now()};$('psMn').onclick=pstMin;$('psPk').onclick=()=>pocket(true);$('psPz').onclick=()=>{r.s.pz=r.s.pz?0:Date.now();if(r.s.pz){r.pz0=1;motOn(false);pstFlush()}else motOn(true);pstSave();haptic();pstDraw()};$('psEn').onclick=pstAsk;$('psSo').onclick=pstSos;e.onclick=x=>{if(x.target.id==='psHp')pstHelp()};
 const b=$('psB');let ht=0,sx=0,sy=0,on=0;const off=()=>{clearTimeout(ht);ht=0;b.classList.remove('hold')};
 b.onpointerdown=x=>{x.preventDefault();pkShow();if(x.target.closest('#pkH')&&!ht){on=x.pointerId;sx=x.clientX;sy=x.clientY;b.classList.add('hold');ht=setTimeout(()=>{off();haptic();pocket(false)},1300)}};b.onpointermove=x=>{if(ht&&x.pointerId===on&&Math.hypot(x.clientX-sx,x.clientY-sy)>45)off()};b.onpointerup=b.onpointercancel=x=>{if(x.pointerId===on)off()};b.oncontextmenu=x=>x.preventDefault();b.ontouchmove=x=>x.preventDefault();
 $('pkH').onkeydown=x=>{if(x.key==='Enter'||x.key===' ')pocket(false)};pstDraw()}
/* verkleinern: Die Aufzeichnung läuft weiter, unten steht ein Knopf zum Zurückkommen */
function pstMin(){pstHide();$('psMi').hidden=false;pstMi();render()}
const pstMi=()=>{const r=R;if(r)$('psMi').lastChild.textContent=` ${PTYP[r.s.typ]} ${r.s.pz?'pausiert':'läuft'}, ${hms((Date.now()-r.s.t0)/1000)}`};
$('psMi').onclick=()=>pstShow();addEventListener('pointerdown',()=>{if(R)R.at=Date.now()},{capture:true,passive:true});
const pstHide=()=>{$('psMi').hidden=true;const e=$('ps');e.hidden=true;e.innerHTML='';document.documentElement.classList.remove('psx');for(const m of document.querySelectorAll('meta[name=theme-color]'))if(m.dataset.c)m.content=m.dataset.c};
/* Taschen-Bildschirm: schwarz, damit das OLED kaum Strom braucht; jede Berührung zeigt nur kurz den Text */
function pocket(on){const r=R;if(!r)return;r.bk=on;$('psB').hidden=!on;if(on){pstFlush();pkShow(9000)}else{r.at=Date.now();if(r.pts.length>1)pstCalc();pstDraw()}}
function pkShow(ms=5000){const r=R,c=r?.c,b=$('psB');if(!r)return;$('pkT').innerHTML=`<b>${new Date().toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'})}</b><span>${r.s.pz?'Pausiert':r.err||r.lt&&Date.now()-r.lt>15e3?'Suche GPS …':'Aufzeichnung läuft'}</span><span>${c?.runs.length?`${c.runs.length} ${c.runs.length===1?'Abfahrt':'Abfahrten'}, Spitze ${nf(kmh(c.top))} km/h`:'Noch keine Abfahrt'}</span>`;b.classList.add('on');clearTimeout(r.pkt);r.pkt=setTimeout(()=>b.classList.remove('on'),ms)}
const pPan=h=>{const x=$('psX');x.innerHTML=`<div>${h}</div>`;x.hidden=false;x.onclick=e=>{if(e.target===x||e.target.closest('[data-pz]')){x.hidden=true;R&&(R.at=Date.now())}}};
/* Notfall: Nummern und Koordinaten */
function pstSos(){const q=R?.cur,g=q?`${nf(q[1],5)}° N, ${nf(q[2],5)}° O`:'';pPan(`<h2>Notfall</h2><a class="sos" href="tel:112"><b>112</b><span>Notruf in ganz Europa</span></a><a class="sos" href="tel:140"><b>140</b><span>Bergrettung in Österreich</span></a><a class="sos" href="tel:1414"><b>1414</b><span>Rega in der Schweiz</span></a>${q?`<div class="pco"><span>Dein Standort, vor ${Math.max(0,Math.round((Date.now()-q[0])/1000))} s, ± ${q[5]} m</span><b>${g}</b>${q[3]!=null?`<span>Höhe ${nf(q[3])} m</span>`:''}</div><button type="button" id="psCp">${ic('copy')}Koordinaten kopieren</button>`:'<p>Noch kein Standort. Nenn Piste, Lift oder Pistennummer am Rand.</p>'}<p>Sag, wo du bist, was passiert ist und wie viele verletzt sind. Leg erst auf, wenn die Leitstelle es sagt.</p><button type="button" data-pz>Zurück</button>`);if($('psCp'))$('psCp').onclick=()=>copyText(`${q[1]}, ${q[2]}${q[3]!=null?`, Höhe ${Math.round(q[3])} m`:''}`,'Koordinaten kopiert')}
const GEOH='<ol class="steps"><li>Öffne <b>Einstellungen → Datenschutz & Sicherheit → Ortungsdienste</b>. Der Schalter oben muss an sein.</li><li>Tippe weiter unten auf <b>Safari-Websites</b>, wähl <b>Beim Verwenden der App</b> und schalte <b>Genauer Standort</b> ein.</li><li>Öffne <b>Einstellungen → Apps → Safari → Standort</b> und wähl <b>Fragen</b> oder <b>Erlauben</b>.</li><li>Schließ das Puls-Cockpit ganz (nach oben wischen und wegschieben), öffne es neu und starte noch einmal.</li></ol>';
function pstHelp(){pPan(`<h2>Standort einschalten</h2>${GEOH}<button type="button" class="go" id="psAg">Noch einmal versuchen</button><button type="button" data-pz>Zurück</button>`);$('psAg').onclick=()=>{R.err='';R.w=null;pstWatch();$('psX').hidden=true;pstDraw()}}

/* ---------- Beenden ---------- */
function pstAsk(){const r=R;pstFlush();const c=r.pts.length>1?pstCalc():null,ok=c&&c.runs.length>0;let rpe=5;pPan(ok?`<h2>Fertig für heute?</h2><div class="pgr">${[['Spitze',nf(kmh(c.top))+' km/h'],['Abfahrten',nf(c.runs.length)],['Höhenmeter',nf(c.drop)]].map(([a,b])=>`<div><span class="num">${b}</span><span>${a}</span></div>`).join('')}</div><label>Wie anstrengend? <span id="psRt"></span><input type="range" min="1" max="10" step="1" value="5" id="psRp"></label><button type="button" class="go" id="psOk">Beenden und speichern</button><button type="button" data-pz>Weiterfahren</button><button type="button" class="ql" id="psNo">Aufzeichnung verwerfen</button>`
  :`<h2>Noch keine Abfahrt</h2><p>Bisher hat die App keine Abfahrt erkannt. Dafür braucht es rund 20 Höhenmeter bergab.</p><button type="button" class="go" data-pz>Weiter aufzeichnen</button><button type="button" class="ql" id="psNo">Beenden, ohne zu speichern</button>`);
 if(ok){const lb=()=>{$('psRt').textContent=`${rpe} von 10, ${RPEW[rpe]}`};lb();$('psRp').oninput=e=>{rpe=+e.target.value;lb()};$('psOk').onclick=()=>pstEnd(rpe)}
 $('psNo').onclick=e=>{const b=e.currentTarget;if(!b.dataset.ok&&r.pts.length>120){b.dataset.ok='1';b.textContent='Wirklich verwerfen? Noch einmal tippen';return}pstDrop()}}
async function pstDrop(){const id=R.s.id;pstStop();R=null;pstSave();pstHide();render();await pstClear(id)}
/* Rechnen, sichern, erst danach die Rohdaten löschen */
async function pstEnd(rpe){const r=R;if(r.end)return;r.end=1;pstStop();await r.fl;const c=pisteCalc(r.pts,{jumps:r.j,turns:r.sw}),id=await pisteKeep(c,{typ:r.s.typ,rpe,mot:!!(r.s.mot||r.j.length||r.sw.length),g:r.g?.[1],wx:typeof r.s.wx==='object'?r.s.wx:null,src:'live'}).catch(()=>null);
 if(!id){r.end=0;toast('Speichern hat nicht geklappt. Versuch es gleich noch einmal.');pstWatch();r.iv=setInterval(pstTick,1000);return}const old=r.s.id;R=null;pstSave();pstHide();await pstClear(old);pisteInfo(...id)}
document.addEventListener('visibilitychange',()=>{if(!R)return;if(document.visibilityState==='hidden')pstFlush();else{pstWake();if(R.w==null&&R.err!=='aus')pstWatch();pstTick()}});addEventListener('pagehide',()=>pstFlush());
