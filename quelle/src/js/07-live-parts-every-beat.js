/* ---------- live parts (every beat) ---------- */
function live(){const hr=L.hr,z=hr?zoneOf(hr):-1,m=hrMax(),hd=hrDay(),st=dStrain(hd),lv=L.mode!=='off'||btOk();
 const zt=!hr?(L.mode==='off'?'Nicht verbunden':'Warte auf Puls'):z>=0?ZN[z]:'Unter Zone 1 · Ruhe';
 if(L.scr==='heute'){if(lv){$('hBpm').textContent=hr||'';$('hBpm').hidden=!hr;$('hZone').hidden=false;$('hZone').textContent=z>=0?'Zone '+(z+1):hr?'Ruhe':'–';$('hZone').style.background=z>=0?ZH[z]+'33':'';$('hLiveS').textContent=L.mode==='demo'?'Demo · '+zt:zt;drawSpark()}drawRings()}
 if(L.scr==='training'){const alt=!hr&&!lv;$('liveCard').hidden=alt&&!L.last;
  if(alt){const s2=dStrain(day()),tg=day().rec!=null?target(day().rec):null;$('arc').style.strokeDasharray=`${75*s2/21} 100`;$('arc').style.stroke='#b2cdff';$('arc').style.opacity=s2>0?1:0;$('bpm').textContent=nf(s2,1);$('bpm').hidden=false;$('bpmL').hidden=false;$('bpmL').textContent='Belastung heute';$('zone').textContent=tg?`Ziel heute ${tg[0]}–${tg[1]}`:'von 21'}
  else{if(!$('heart'))$('bpmL').innerHTML='<span class="heart" id="heart">♥</span> Schläge pro Minute';const f=hr?cl((hr-40)/(m-40),0,1):0;$('arc').style.strokeDasharray=`${75*f} 100`;$('arc').style.stroke=z>=0?HZ[z]:'rgb(255 255 255/.5)';$('bpm').textContent=hr||'';$('bpm').hidden=!hr;$('bpmL').hidden=!hr;$('arc').style.opacity=hr?1:0;$('zone').textContent=zt}$('tStrain').textContent='Belastung '+nf(st,1);if(!$('liveCard').hidden)drawTrain()}
 if(L.scr==='erholung'){drawMeas();drawStress()}}
function drawSpark(){const sv=$('hSpark'),now=Date.now(),p=L.hist.filter(x=>now-x.t<300000);if(p.length<2){sv.innerHTML='';return}const span=cl(now-p[0].t,60000,300000),W=300,H=64,lo=Math.min(...p.map(x=>x.hr))-5,hi=Math.max(...p.map(x=>x.hr))+5;sv.setAttribute('viewBox',`0 0 ${W} ${H}`);
 sv.innerHTML=`<polyline fill="none" stroke="var(--acc)" stroke-width="2.5" stroke-linejoin="round" vector-effect="non-scaling-stroke" points="${p.map(x=>(W*(1-(now-x.t)/span)).toFixed(1)+','+(H-(x.hr-lo)/(hi-lo)*H).toFixed(1)).join(' ')}"/>`}

