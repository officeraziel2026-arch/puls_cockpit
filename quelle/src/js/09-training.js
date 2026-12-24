/* ---------- Training ---------- */
function toggleSess(){if(L.sess){L.last=L.sess;L.sess=null;wake(false);if(L.mode==='ble')touch();toast(`Training gespeichert: ${md(L.last.dur)}, ${nf(L.last.kcal)} kcal, Belastung ${nf(strain(L.last.tr),1)}`)}
 else{if(L.mode==='off'){connect();return}L.sess={t0:Date.now(),tr:0,dur:0,sum:0,max:0,kcal:0,z:[0,0,0,0,0]};wake(true)}$('bSess').textContent=L.sess?'Training beenden':'Training starten';render()}
$('bSess').onclick=toggleSess;$('speak').onchange=e=>{if(e.target.checked)say('Ansagen an')};
function drawTrain(){const s=L.sess||L.last,it=[['Dauer',s?md(s.dur):'0:00'],['Ø Puls',s&&s.dur?Math.round(s.sum/s.dur):'–'],['Max.',s&&s.max?s.max:'–'],['kcal',s?nf(s.kcal):'0'],['Belastung',s?nf(strain(s.tr),1):'0,0']];
 $('sStats').innerHTML=it.map(([a,b])=>`<div><div class="sm mut">${a}</div><div class="num">${b}</div></div>`).join('');
 const tt=s?s.z.reduce((a,b)=>a+b,0):0;$('sZones').innerHTML=['Z1 Locker','Z2 Grundlage','Z3 Ausdauer','Z4 Schwelle','Z5 Maximum'].map((n,i)=>`<div class="zr"><span>${n}</span><div class="bar"><i style="width:${tt?s.z[i]/tt*100:0}%;background:${ZH[i]}"></i></div><span>${md(s?s.z[i]:0)}</span></div>`).join('');drawChart()}
function drawChart(){const cv=$('cv'),c=cv.getContext('2d'),W=cv.width,H=cv.height,dp=devicePixelRatio||1;if(!W||!H)return;c.clearRect(0,0,W,H);
 const m=hrMax(),lo=40,hi=m+5,y=v=>H-(cl(v,lo,hi)-lo)/(hi-lo)*H,now=Date.now(),mut=getComputedStyle($('hDate')).color,ink=getComputedStyle(document.body).color;
 for(let i=0;i<5;i++){const a=m*(.5+.1*i),b=i===4?hi:m*(.6+.1*i);c.fillStyle=ZH[i]+'22';c.fillRect(0,y(b),W,y(a)-y(b))}
 c.font=`${13*dp}px "Instrument Sans",sans-serif`;c.fillStyle=mut;for(let i=0;i<5;i++){const v=Math.round(m*(.5+.1*i));c.fillText(v,8*dp,y(v)-4*dp)}
 const pts=L.hist.filter(p=>now-p.t<300000);if(pts.length>1){const span=cl(now-pts[0].t,60000,300000);c.strokeStyle=ink;c.lineWidth=2.5*dp;c.lineJoin='round';c.beginPath();pts.forEach((p,i)=>{const x=W*(1-(now-p.t)/span);i?c.lineTo(x,y(p.hr)):c.moveTo(x,y(p.hr))});c.stroke()}
 else{c.textAlign='center';c.fillText('Pulsverlauf der letzten 5 Minuten',W/2,H/2);c.textAlign='left'}}
new ResizeObserver(()=>{const cv=$('cv'),r=cv.getBoundingClientRect(),dp=devicePixelRatio||1;if(!r.width)return;cv.width=Math.round(r.width*dp);cv.height=Math.round(r.height*dp);drawChart()}).observe($('cv'));
$('demoBar').onclick=e=>{const b=e.target.closest('[data-d]');if(!b)return;L.demo=b.dataset.d;for(const x of $('demoBar').querySelectorAll('[data-d]'))x.setAttribute('aria-pressed',x===b)};
$('demoOff').onclick=stopDemo;$('connPill').onclick=pillTap;$('bConn2').onclick=connect;$('bDemo2').onclick=()=>{startDemo();location.hash='#training'};

if($('pisC'))$('pisB').onclick=e=>{const a=e.target.closest('[data-pt]'),o=e.target.closest('[data-we]');if(a)pisteSheet(a.dataset.pt);if(o)pisteInfo(o.dataset.we,o.dataset.wk);if(e.target.id==='piA'){L.piA=true;drawPiste()}};
/* Woche: Bewegung gegen die WHO-Empfehlung (150 Min. moderat oder 75 Min. intensiv, 2x Kraft) */
function drawWeek(){const w=weekAct(),row=(n,v,g,u,c)=>`<div class="mini" style="grid-template-columns:7.5em minmax(0,1fr) auto"><span>${n}</span><div class="bar"><i style="width:${cl(v/g,0,1)*100}%;background:${v>=g?'var(--g)':c}"></i></div><span>${nf(v)} / ${g}${u}</span></div>`;
 $('wkAct').innerHTML=row('Aktiv gesamt',w.eq,150,' Min.','var(--blue)')+row('Krafttraining',w.n,2,' Tage','var(--blue)')+`<p class="sm mut" style="margin:8px 0 0">Davon moderat ${nf(w.mo)} Min., intensiv ${nf(w.vi)} Min. Intensive Minuten zählen doppelt (WHO 2020).${w.eq>=150&&w.n>=2?' Beides geschafft.':''}</p>`}
