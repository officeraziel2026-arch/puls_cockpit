/* ---------- UI helpers ---------- */
function toast(t,btn,fn,ms=4500){$('toastT').textContent=t;const b=$('toastB');b.hidden=!btn;b.textContent=btn||'';b.onclick=()=>{$('toast').hidden=true;fn?.()};$('toast').hidden=false;clearTimeout(toast.t);toast.t=setTimeout(()=>$('toast').hidden=true,ms)}
/* leichtes Tippen spüren: iOS gibt beim Umlegen eines Schalters eine Haptik aus, andere Geräte vibrieren */
let HAP=null;function haptic(){try{if(navigator.vibrate){navigator.vibrate(8);return}if(!HAP){HAP=document.createElement('label');HAP.setAttribute('aria-hidden','true');HAP.style.cssText='position:fixed;left:-99px;top:0;width:1px;height:1px;overflow:hidden;opacity:0;pointer-events:none';HAP.innerHTML='<input type="checkbox" switch tabindex="-1">';document.body.appendChild(HAP)}HAP.click()}catch{}}
/* Fenster von unten: Zurück-Wischen und Herunterziehen schließen es */
/* Jedes Fenster bekommt einen eigenen Verlaufseintrag; verspätete Rückmeldungen des Browsers schließen kein neues Fenster */
const boxBlur=()=>{const a=document.activeElement;if(a&&a!==document.body&&$('sheetBox').contains(a))a.blur()};
/* Feld im Fenster vorwählen, außer man tippt schon in ein anderes */
const foc=id=>setTimeout(()=>{if(!$('sheetBox').contains(document.activeElement))$(id)?.focus()},60);
let SID=0;function openSheet(html){$('toast').hidden=true;boxBlur();const b=$('sheetBox'),was=$('sheet').hidden,oc=L.onClose;L.onClose=null;if(!was)oc?.();b.innerHTML=html;b.setAttribute('aria-label',b.querySelector('h2,h3')?.textContent.trim()||'Fenster');b.scrollTop=0;b.style.transform='';$('sheet').hidden=false;document.documentElement.classList.add('lock');if(was){L.pf=document.activeElement;b.classList.remove('up');void b.offsetWidth;b.classList.add('up')}if(!L.hs){L.hs=++SID;try{history.pushState({sheet:L.hs},'')}catch{}}}
function closeSheet(fromPop){if($('sheet').hidden)return;boxBlur();$('sheet').hidden=true;setTimeout(kbFix,80);$('sheetBox').innerHTML='';$('sheetBox').style.transform='';document.documentElement.classList.remove('lock');L.ai?.abort?.();clearInterval(L.sct);L.onClose?.();L.onClose=null;try{L.pf?.focus?.({preventScroll:true})}catch{}L.pf=null;
 if(fromPop===true){L.hs=0;return}const id=L.hs;setTimeout(()=>{if(id&&$('sheet').hidden&&L.hs===id){L.hs=0;if(history.state?.sheet===id){L.back=(L.back||0)+1;clearTimeout(L.bkt);L.bkt=setTimeout(()=>L.back=0,3000);history.back()}}},60)}
addEventListener('popstate',()=>{if(L.back>0){L.back--;if(!$('sheet').hidden&&L.hs&&history.state?.sheet!==L.hs)try{history.pushState({sheet:L.hs},'')}catch{}return}if(!$('sheet').hidden)closeSheet(true);else L.hs=0});
$('sheet').addEventListener('click',e=>{if(e.target.id==='sheet'||e.target.closest('[data-close]'))closeSheet()});
document.addEventListener('keydown',e=>{if($('sheet').hidden)return;if(e.key==='Escape')closeSheet();if(e.key==='Tab'){const f=[...$('sheetBox').querySelectorAll('button,a[href],input,select,textarea,summary')].filter(x=>!x.disabled&&x.offsetParent);if(!f.length)return;const a=f[0],z=f.at(-1);if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});
{const b=$('sheetBox');let y0=null,dy=0,t0=0;b.addEventListener('touchstart',e=>{const r=b.getBoundingClientRect(),y=e.touches[0].clientY;y0=b.scrollTop<=0&&y-r.top<76&&!e.target.closest('button,input,a')?y:null;dy=0;t0=Date.now()},{passive:true});
 b.addEventListener('touchmove',e=>{if(y0==null)return;dy=Math.max(0,e.touches[0].clientY-y0);b.style.transition='none';b.style.transform=`translateY(${dy}px)`},{passive:true});
 const end=()=>{if(y0==null)return;y0=null;b.style.transition='';if(dy>130||dy>40&&dy/(Date.now()-t0)>.6){b.style.transform='translateY(100%)';setTimeout(closeSheet,170)}else b.style.transform=''};b.addEventListener('touchend',end);b.addEventListener('touchcancel',end)}
const shd=t=>`<div class="shd"><h2>${t}</h2><button data-close aria-label="Schließen"><svg class="i"><use href="#i-x"/></svg></button></div>`;
const ic=(n,s)=>`<svg class="i"${s?` style="width:${s}px;height:${s}px"`:''} aria-hidden="true"><use href="#i-${n}"/></svg>`;
function ring(v,max,col,txt,size=128,w=10){const r=50-w/2-1,f=cl(max?v/max:0,0,1);return`<div class="rg${(L.anim||0)>Date.now()?' an':''}" style="width:min(100%,${size}px)"><svg viewBox="0 0 100 100" aria-hidden="true"><circle class="t" cx="50" cy="50" r="${r}" stroke-width="${w}"/>${f>.004?`<circle class="p" cx="50" cy="50" r="${r}" stroke-width="${w}" stroke="${col}" pathLength="100" stroke-dasharray="${(f*100).toFixed(1)} 100"/>`:''}</svg><span>${txt}</span></div>`}
function sched(){if(!L.raf)L.raf=requestAnimationFrame(()=>{L.raf=0;live()})}
async function copyText(t,ok='Kopiert'){try{await navigator.clipboard.writeText(t);toast(ok);haptic();return true}catch{const a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();let r=false;try{r=document.execCommand('copy')}catch{}a.remove();toast(r?ok:'Kopieren hat nicht geklappt. Halte den Text gedrückt.');return r}}
/* Zahlenfelder nehmen Komma und Punkt an */
const KBF='input:not([type=checkbox]):not([type=range]):not([type=file]),textarea,select';
/* Tastatur offen? Safari meldet kein Verlassen, wenn das Feld samt Fenster verschwindet: darum nach jedem Tippen nachsehen, sonst bliebe die Leiste unten versteckt */
const kbFix=()=>{const a=document.activeElement;if(!a?.isConnected||!a.matches?.(KBF))document.documentElement.classList.remove('kb')};
document.addEventListener('focusin',e=>{if(e.target.matches?.(KBF))document.documentElement.classList.add('kb')});
for(const ev of['focusout','pointerup','keyup'])document.addEventListener(ev,()=>setTimeout(kbFix,80));
