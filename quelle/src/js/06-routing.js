/* ---------- routing ---------- */
const SCR=['heute','training','erholung','essen','koerper','coach','mehr','ki','koerperalter','verlauf','profil','daten','einrichtung','methoden'],TAB={ki:'mehr',koerperalter:'mehr',verlauf:'mehr',profil:'mehr',daten:'mehr',einrichtung:'mehr',methoden:'mehr'};
const SUBT={ki:'KI',koerperalter:'Körperalter',verlauf:'Verlauf',profil:'Profil',daten:'Daten',einrichtung:'Armband',methoden:'Studien'};
L.sp={};
function route(){if(!L.up)return;if(APP){const q=/^#pc1=(.+)$/.exec(location.hash);if(q){/* Zugang sofort aus der Adresszeile nehmen */history.replaceState(null,'',location.pathname+'#heute');setTimeout(()=>qrStray(q[1]),400)}}
 const h=location.hash.slice(1),s=SCR.includes(h)?h:'heute',old=L.scr,first=L.rt==null;L.rt=1;if(!first&&!$('s-'+old)?.hidden)L.sp[old]=scrollY;if(L.hs&&!$('sheet').hidden){L.hs=0;closeSheet(true)}
 L.scr=s;L.anim=Date.now()+600;if(s!=='essen')L.fd='';for(const x of SCR)$('s-'+x).hidden=x!==s;const tab=TAB[s]||s,sub=!!TAB[s];for(const a of document.querySelectorAll('.tb a'))a.toggleAttribute('aria-current',a.dataset.s===tab),a.dataset.s===tab&&a.setAttribute('aria-current','page');
 $('navBack').hidden=!sub;$('topLogo').hidden=sub;$('topMore').hidden=tab==='mehr';const el=$('s-'+s);el.classList.remove('push','pop');if(!first&&s!==old){void el.offsetWidth;if(sub&&!TAB[old])el.classList.add('push');else if(!sub&&TAB[old]&&TAB[old]===s)el.classList.add('pop')}
 if(s==='koerperalter')fillAge();if(s==='ki')fillKi();if(s==='koerper')$('mGoal').value=S.body.goal??'';if(s==='erholung')fillRec();render();const y=!sub&&s!==old?L.sp[s]||0:0;scrollTo(0,y);if(L.go){const g=L.go;L.go='';requestAnimationFrame(()=>$(g)?.scrollIntoView({behavior:first?'auto':'smooth',block:'start'}))}}
addEventListener('hashchange',route);
/* zu einer Stelle springen, auch wenn der Bereich schon offen ist */
function goTo(s,id){L.go=id||'';if(location.hash==='#'+s)route();else location.hash='#'+s}
document.querySelector('.tb').addEventListener('click',e=>{const a=e.target.closest('a');if(a&&a.hash==='#'+L.scr){e.preventDefault();scrollTo({top:0,behavior:'smooth'})}});
$('navBack').onclick=()=>{location.hash='#'+(TAB[L.scr]||'heute')};
function render(){if(!L.up)return;live();const s=L.scr;if(s==='heute')drawHeute();if(s==='erholung')drawRec();if(s==='essen')drawFood();if(s==='training'){drawTrainBtns();drawWork();drawPiste()}if(s==='mehr')drawMehr();if(s==='koerper')drawKoerper();if(s==='coach')drawCoach();if(s==='koerperalter')drawAge();if(s==='verlauf')drawHist();if(s==='profil'){info();drawMe()}if(s==='daten')drawDaten();if(s==='einrichtung')drawSetup();if(s==='methoden')drawStudies();/* offener Morgen- oder Abend-Check: neue Werte vom Armband gleich zeigen */if(L.tcD&&$('tcB'))L.tcD()}
