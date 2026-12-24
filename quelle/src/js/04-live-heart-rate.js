/* ---------- live heart rate ---------- */
function onHR(hr,rr,t){if(!hr||hr<25||hr>240)return;const dt=L.lastT?Math.min((t-L.lastT)/1000,5):1;L.lastT=t;L.hr=hr;
 L.hist.push({t,hr});while(L.hist.length&&t-L.hist[0].t>600000)L.hist.shift();for(const v of rr)L.rr.push({t,v});while(L.rr.length&&t-L.rr[0].t>300000)L.rr.shift();
 if(L.mode==='ble'&&!P().hrmax&&L.hist.length>=20){const m=Math.min(...L.hist.slice(-20).map(x=>x.hr));if(m>hrMax()){P().obs=m;touchProf(false)}}
 const d=hrDay(),w=trimpW(hr,dt),z=zoneOf(hr),x=hrr(hr);d.trimp+=w;if(z>=0)d.z[z]+=dt;if(x>=.4)d.mv[x>=.6?1:0]+=dt;
 const s=L.sess;if(s){const kc=dt/60*kcalMin(hr);s.tr+=w;s.dur+=dt;s.sum+=hr*dt;s.max=Math.max(s.max,hr);s.kcal+=kc;if(z>=0)s.z[z]+=dt;d.tk+=Math.max(kc-dt/60*dailyBase()/1440,0);
  if($('speak').checked&&z!==L.lastZ&&z>=0&&t-L.lastSay>8000){say(`Zone ${z+1}, ${hr}`);L.lastSay=t}}
 L.lastZ=z;if(L.meas){L.meas.hr.push({t,hr});for(const v of rr)L.meas.rr.push({t,v})}
 if(L.mode==='ble')touch(today(),false);const h=$('heart');if(h){h.classList.remove('beat');void h.offsetWidth;h.classList.add('beat')}sched()}
function parse(dv){const f=dv.getUint8(0);let i=1;const hr=f&1?dv.getUint16(i,true):dv.getUint8(i);i+=f&1?2:1;if(f&8)i+=2;const rr=[];if(f&16)for(;i+1<dv.byteLength;i+=2)rr.push(dv.getUint16(i,true)*1000/1024);return{hr,rr}}
const onVal=e=>{const p=parse(e.target.value);onHR(p.hr,p.rr,Date.now())};
function setStat(k,t){$('dot').className='dot'+(k==='on'?' on':k==='demo'?' demo':k==='err'?' err':'');$('stat').textContent=t}
/* Knopf oben: Bluetooth, wo es geht; in der App sonst der Google-Abgleich */
function pill(){if(L.mode!=='off')return;if(btOk())return setStat('off','Verbinden');if(!APP)return setStat('off','Armband');const g=GH.info();if(!g.on)return setStat('off','Armband');if(L.sy.busy)return setStat('off','Hole Daten …');if(g.need)return setStat('err','Neu anmelden');setStat('on',g.last?new Date(g.last).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'}):'Verbunden')}
function pillTap(){if(L.mode!=='off'||btOk())return connect();if(APP&&GH.info().on)return GH.info().need?GH.login():GH.sync(true);location.hash='#einrichtung'}
const btBlocked=()=>{try{const fp=document.permissionsPolicy||document.featurePolicy;return fp?.allowsFeature?!fp.allowsFeature('bluetooth'):false}catch{return false}};
const btOk=()=>!!navigator.bluetooth&&!btBlocked();
async function connect(){if(L.mode==='ble'){disconnect();return}
 if(!btOk()){location.hash='#einrichtung';toast('Dieser Browser kann kein Bluetooth.');return}
 try{const dev=await navigator.bluetooth.requestDevice({filters:[{services:['heart_rate']},{namePrefix:'Fitbit'},{namePrefix:'Google'}],optionalServices:['heart_rate','battery_service']});
  if(L.mode==='demo')stopDemo();L.dev=dev;dev.addEventListener('gattserverdisconnected',lost);L.tries=0;await attach()}
 catch(e){const m=String(e?.message||e);if(e?.name==='SecurityError'||/policy|disallowed/i.test(m)){location.hash='#einrichtung';toast('Bluetooth ist in diesem Fenster gesperrt.')}else if(e?.name==='NotFoundError')toast('Kein Armband gewählt. „Herzfrequenz teilen“ in Google Health an?');else toast('Verbindung fehlgeschlagen: '+m.slice(0,80))}}
async function attach(){setStat('off','Verbinde …');const g=await L.dev.gatt.connect();const ch=await(await g.getPrimaryService('heart_rate')).getCharacteristic('heart_rate_measurement');
 ch.addEventListener('characteristicvaluechanged',onVal);await ch.startNotifications();L.mode='ble';L.tries=0;L.lastT=0;setStat('on','Verbunden');toast('Armband verbunden: '+(L.dev.name||'Pulsgurt'));render()}
function retry(){if(!L.dev)return;if(L.tries++<6){setStat('off',`Neu verbinden ${L.tries} …`);setTimeout(()=>L.dev&&attach().catch(retry),1500*L.tries)}else{setStat('off','Getrennt');toast('Verbindung zum Armband verloren.')}}
function lost(){if(!L.dev)return;L.mode='off';L.hr=0;retry();render()}
function disconnect(){const d=L.dev;L.dev=null;L.mode='off';L.hr=0;try{d?.gatt.disconnect()}catch{}pill();flush();render()}
function demoTick(){const t=Date.now(),sec=t/1000,tg=L.demo==='easy'?128:L.demo==='hard'?(Math.floor(sec/40)%2?176:142):(L.br?56:64);
 L.dh+=(tg-L.dh)*.07+(Math.random()-.5)*1.6;const hr=Math.round(L.dh),amp=cl(62-(hr-60)*.5,5,62),rr=[];for(let a=0;a<1000;){const v=60000/hr+amp*Math.sin(2*Math.PI*.25*(sec+a/1000))+(Math.random()-.5)*amp*.4;rr.push(v);a+=v}onHR(hr,rr,t)}
function startDemo(){if(L.mode==='ble')disconnect();L.mode='demo';L.dd={trimp:0,z:[0,0,0,0,0],tk:0,mv:[0,0]};L.dh=72;L.lastT=0;L.timer=setInterval(demoTick,1000);setStat('demo','Demo');$('demoBar').hidden=false;render()}
function stopDemo(){clearInterval(L.timer);L.timer=null;L.mode='off';L.hr=0;L.hist=[];L.rr=[];L.sess=null;L.last=null;L.meas=null;pill();$('demoBar').hidden=true;$('bSess').textContent='Training starten';render()}
function say(t){try{const u=new SpeechSynthesisUtterance(t);u.lang='de-DE';speechSynthesis.cancel();speechSynthesis.speak(u)}catch{}}
/* solange auf der Piste aufgezeichnet wird, lässt nur das Ende der Aufzeichnung den Bildschirm wieder los (f) */
async function wake(on,f){if(!on&&R&&!f)return;try{if(on)L.wl=await navigator.wakeLock.request('screen');else{await L.wl?.release();L.wl=null}}catch{}}
document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'){UPD.hid=Date.now();saveLocal();flush()}else{if(L.sess||L.br||$('gT')||$('ppV'))wake(true);/* iOS gibt die Bildschirmsperre beim Wechsel frei */resume()}});
addEventListener('pagehide',()=>saveLocal());

