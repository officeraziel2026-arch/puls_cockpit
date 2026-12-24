/* ---------- Verlauf ---------- */
L.vr='d';
$('hRange').onclick=e=>{const b=e.target.closest('[data-hr]');if(!b)return;L.vr=b.dataset.hr;drawHist()};
/* 14 einzelne Tage oder 12 Wochen als Wochenschnitt */
/* cum: Werte, die über den Tag wachsen (Essen, Schritte, Belastung). Der laufende Tag zählt nicht in den Schnitt. */
function histItems(get,cum){if(L.vr==='d')return Array.from({length:14},(_,i)=>{const k=dayKey(13-i),d=S.days[k],pt=cum&&i===13;return{k,l:i%2?'':wd2(k),t:pt?'heute bisher':dLong(k),part:pt,v:d?get(d,k):null}});
 return Array.from({length:12},(_,i)=>{const n=(11-i)*7,ks=Array.from({length:7},(_,j)=>dayKey(n+j)),v=ks.filter(k=>!cum||k!==today()).map(k=>S.days[k]?get(S.days[k],k):null).filter(x=>x!=null&&x>0),a=ks.at(-1);return{k:a,l:i%3?'':new Date(a+'T12:00').toLocaleDateString('de-DE',{day:'numeric',month:'numeric'}),t:`Woche ab ${dShort(new Date(a+'T12:00'))}`,v:v.length?mean(v):null}})}
const wkMean=(g,a,b,cum)=>{const v=[];for(let i=a+(cum?1:0);i<b+(cum?1:0);i++){const k=dayKey(i),d=S.days[k],x=d?g(d,k):null;if(x!=null&&x>0)v.push(x)}return v.length>=2?mean(v):null};
function drawHist(){for(const b of $('hRange').querySelectorAll('button'))b.setAttribute('aria-pressed',b.dataset.hr===L.vr);
 const eat=d=>ate(d)?totals(d).t:null,o={wk:L.vr!=='d'};
 const rec=histItems(d=>d.rec??null);bars('cRec',{...o,items:rec.map(x=>({...x,c:x.v!=null?recCol(x.v):''})),max:100,unit:'%'});
 bars('cStr',{...o,items:histItems(d=>dayTr(d)>0?dStrain(d):null,1),max:21,fmt:v=>nf(v,1),col:'var(--blue)'});
 const si=histItems(d=>d.sl??null);$('cSlC').hidden=!si.some(x=>x.v);bars('cSl',{...o,items:si,goal:+P().sleep||8,goalN:'Bedarf',fmt:hm,col:'var(--s1)'});
 bars('cKc',{...o,items:histItems(d=>eat(d)?.kcal??null,1),goal:Math.round(Math.max(bmr(),dailyBase()+(+P().goal||0))),goalN:'Ziel',unit:'kcal',col:'var(--acc)'});
 bars('cPr',{...o,items:histItems(d=>eat(d)?.prot??null,1),goal:protTarget(),unit:'g',col:'var(--acc)'});
 const st=histItems(d=>d.st??null,1);$('cStC').hidden=!st.some(x=>x.v);bars('cSt',{...o,items:st,goal:(+P().age||30)>=60?7000:8000,col:'var(--blue)'});
 /* diese Woche gegen die Woche davor */
 /* Name, Wert, Anzeige, gute Richtung, ab wie viel Prozent es mehr als normales Schwanken ist, Ziel (darüber ist ein Rückgang nicht schlecht) */
 const M=[['Erholung',d=>d.rec??null,v=>nf(v)+' %',1,5],['Belastung',d=>dayTr(d)>0?dStrain(d):null,v=>nf(v,1),0,5],['Schlaf',d=>d.sl??null,hm,1,3,+P().sleep||8],['HRV',d=>d.hrv??null,v=>nf(v)+' ms',1,5],['Ruhepuls',d=>d.rhr??null,v=>nf(v,1),-1,2],['Schritte',d=>d.st??null,v=>nf(v),1,5,(+P().age||30)>=60?7000:8000],['Kalorien',d=>eat(d)?.kcal??null,v=>nf(v)+' kcal',0,3],['Eiweiß',d=>eat(d)?.prot??null,v=>nf(v)+' g',1,5,protTarget()],['Nährstoffe',d=>ate(d)?cover(d):null,v=>nf(v)+' %',1,3,95]];
 const rows=M.map(([n,g,f,dir,min,goal])=>{const cum=['Belastung','Schritte','Kalorien','Eiweiß','Nährstoffe'].includes(n),a=wkMean(g,0,7,cum),b=wkMean(g,7,14,cum);return a==null?'':`<li><span>${n}</span><b>${f(a)}</b><span class="sm">${b==null?'<span class="mut">neu</span>':(()=>{const p=(a-b)/Math.abs(b)*100,s=Math.abs(p)<min;return`<span style="color:${s||!dir||(p*dir<0&&goal&&a>=goal)?'var(--mut)':p*dir>0?'var(--g)':'var(--r)'}">${s?'gleich':(p>0?'▲ ':'▼ ')+nf(Math.abs(p))+' %'}</span>`})()}</span></li>`}).join('');
 $('wkRep').innerHTML=rows?`<ul class="kv k3">${rows}</ul><p class="sm mut" style="margin:10px 0 0">Schnitt der letzten 7 Tage, verglichen mit den 7 Tagen davor. Belastung, Schritte und Essen zählen bis gestern, weil der heutige Tag noch läuft.</p>`:'<p class="mut" style="margin:8px 0 0">Nach zwei Tagen mit Werten erscheint hier dein Wochenbericht.</p>';
 drawMst()}

