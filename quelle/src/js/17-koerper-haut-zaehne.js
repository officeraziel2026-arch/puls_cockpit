/* ---------- Körper, Haut, Zähne ---------- */
const FLOOR=()=>fem()?18:10;
function touchBody(){S.body.u=Date.now();SY.dirty.add('body');persist(true)}
function touchCare(){S.care.u=Date.now();SY.dirty.add('care');persist(true)}
const lastOf=f=>{const l=S.body.log;for(let i=l.length-1;i>=0;i--)if(f(l[i]))return l[i];return null};
/* Quelle nach Verlässlichkeit: eigener Messwert (z. B. DXA) vor Maßband und Waage, dann nur Taille, Foto zuletzt. Eine Foto-Schätzung überschreibt keine Messung der letzten 60 Tage */
const BPR={manuell:5,navy:4,waage:4,google:4,rfm:3,foto:1},SRC={navy:'Maßband',rfm:'Taille',waage:'Waage',google:'Google Health',foto:'Foto-Schätzung',manuell:'eigener Wert'},BERR={navy:4,rfm:4,waage:4,google:4};
function bodyNow(){const w=lastOf(e=>e.kg!=null),l=S.body.log.filter(e=>e.bf!=null||e.lo!=null),nw=l.at(-1);let b=null;if(nw)for(const e of l)if(nw.t-e.t<=60*864e5&&(!b||(BPR[e.src]||0)>=(BPR[b.src]||0)))b=e;
 const tr=wTrend(),kg=w?.kg??(+P().kg||null),bf=b?(b.bf??(b.lo+b.hi)/2):null,h=(+P().cm||0)/100,lbm=kg&&bf!=null?kg*(1-bf/100):null,we=lastOf(e=>e.w!=null);
 return{kg,w,b,bf,est:!!b&&b.bf==null,lbm,ffmi:lbm&&h>1?lbm/h/h:null,fmi:lbm&&h>1?(kg-lbm)/h/h:null,tr:tr.at(-1)||null,wa:we,whr:we&&h>1?we.w/(h*100):null}}
/* US-Navy-Formel (Hodgdon & Beckett 1984) */
function navy(w,n,hip,cm){const L10=Math.log10;let v=null;if(!(w>0&&n>0&&cm>0))return null;
 if(fem()){if(hip>0&&w+hip-n>0)v=495/(1.29579-.35004*L10(w+hip-n)+.221*L10(cm))-450}else if(w-n>0)v=495/(1.0324-.19077*L10(w-n)+.15456*L10(cm))-450;
 return v!=null&&isFinite(v)&&v>=2&&v<=60?+v.toFixed(1):null}
/* Relative Fat Mass (Woolcott & Bergman 2018): braucht nur Taille und Größe */
function rfm(w,cm){const v=(fem()?76:64)-20*cm/w;return w>0&&cm>0&&v>=2&&v<=65?+v.toFixed(1):null}
const dShort=t=>new Date(t).toLocaleDateString('de-DE',{day:'numeric',month:'short'});
const noZ=v=>v.replace(/(,\d*?)0+$/,'$1').replace(/,$/,'');
function drawBody(){const B=bodyNow(),tile=(l,v,u,s)=>`<div><div class="sm mut">${l}</div><div class="num">${v}${v!=='–'&&u?`<small>${u}</small>`:''}</div><div class="sm mut">${s}</div></div>`,rt=rateOf(wTrend());
 $('bComp').innerHTML=tile('Gewicht',B.kg?nf(B.kg,1):'–','kg',B.w?dShort(B.w.t):'aus dem Profil')+tile('Trend',B.tr?nf(B.tr.m,1):'–','kg',rt!=null?`${rt>0?'+':rt<0?'−':'±'}${nf(Math.abs(rt),2)} kg/Woche`:'ab 3 Messungen')
 +tile('Körperfett',B.bf!=null?(B.est?`${nf(B.b.lo)}–${nf(B.b.hi)}`:nf(B.bf,1)):'–','%',B.b?`${SRC[B.b.src]||''}${BERR[B.b.src]&&!B.est?`, ± ${BERR[B.b.src]}`:''}`:'noch nicht gemessen')+tile('Magermasse',B.lbm?nf(B.lbm,1):'–','kg','alles außer Fett')
 +tile('FFMI',B.ffmi?nf(B.ffmi,1):'–','',`Mittel ${fem()?'15,4':'18,9'}`)+tile('Taille zu Größe',B.whr?nf(B.whr,2):'–','',B.whr?(B.whr<.5?'gut, unter 0,5':B.whr<.6?'erhöht, Ziel unter 0,5':'hoch, Ziel unter 0,5'):'Taille messen');
 const g=+S.body.goal||0,fl=FLOOR(),t=g?Math.max(g,fl):0;let h='';
 if(B.bf==null)h='<p class="mut">Miss zuerst deinen Körperfettanteil: am besten mit dem Maßband, schneller per Körper-Scan oder Waagen-Foto.</p>';
 else if(!t)h=`<p class="mut">Trag unten ein Ziel-Körperfett ein. Vorsichtige Untergrenze für dich: ${fl} %.</p>`;
 else{const kg=B.tr?.m||B.kg,lb=kg*(1-B.bf/100),tk=lb/(1-t/100),loss=kg-tk;
  if(loss<=.3)h=`<p><b>Ziel ${nf(t)} % erreicht.</b> Jetzt halten: Kalorien auf Erhalt, Eiweiß und Krafttraining beibehalten.</p>`;
  else{const ek=kcalPerKg(),rate=Math.min(.007*kg,500*7/ek),wk=Math.ceil(loss/rate),def=Math.round(rate*ek/7/10)*10;
   h=`<p><b>Ziel ${nf(t)} %</b>${g<fl?` <span class="mut">(${nf(g)} % liegt unter der gesunden Untergrenze, ich rechne mit ${fl} %)</span>`:''}: ${nf(tk,1)} kg bei gleicher Magermasse, also etwa <b>${nf(loss,1)} kg Fett</b> weniger.</p><p>Bei ${noZ(nf(rate,2))} kg pro Woche (rund ${nf(def)} kcal weniger am Tag) dauert das etwa <b>${wk} ${wk===1?'Woche':'Wochen'}</b>. Rund 0,7 % des Gewichts pro Woche schützt die Muskeln besser als schnelles Abnehmen (Garthe 2011).</p>${(z=>z?`<p>${z}</p>`:'')(kgZt(kgZiel()))}<p class="sm mut">Dazu Eiweiß ab 1,6 g pro kg (Morton 2018), 2–3× pro Woche Krafttraining und 7–9 h Schlaf.</p>${+P().goal<0?'':`<button id="bDef" data-def="${def>=375?-500:-250}">Kalorienziel auf Abnehmen stellen</button>`}`}}
 $('bGoal').innerHTML=h;
 const rows=S.body.log.slice(L.bAll?-60:-4).reverse();
 $('bHist').innerHTML=rows.length?`<ul class="log">${rows.map(e=>`<li class="r3"><span>${dShort(e.t)}<small>${SRC[e.src]||''}${e.w!=null?`, Taille ${nf(e.w,1)} cm`:''}</small></span><b>${[e.kg!=null?nf(e.kg,1)+' kg':'',e.bf!=null?nf(e.bf,1)+' %':e.lo!=null?nf(e.lo)+'–'+nf(e.hi)+' %':''].filter(Boolean).join(', ')}</b><button type="button" data-bx="${e.t}" aria-label="Messung vom ${dShort(e.t)} löschen">${ic('x')}</button></li>`).join('')}</ul>${!L.bAll&&S.body.log.length>4?`<button type="button" id="bMore" class="wide" style="margin-top:8px">Alle ${S.body.log.length} Messungen</button>`:''}`:'';
 /* Gewichtsverlauf */
 const tr=wTrend().filter(x=>dDiff(today(),x.k)<=120);$('bWc').hidden=tr.length<2;if(tr.length>1){const x0=Math.min(dx(tr[0].k),-13);plot('bW',{x0,x1:0,dots:tr.map(p=>({x:dx(p.k),v:p.kg})),line:tr.map(p=>({x:dx(p.k),v:p.m})),fmt:v=>nf(v,1),unit:'kg',xf:x=>dLong(xk(x)),xt:[x0,Math.round(x0/2),0].map(x=>({x,l:x?dShort(new Date(xk(x)+'T12:00')):'heute'})),names:['Waage','Trend'],r:3.5});
  const td=TD();$('bTd').innerHTML=td.v&&td.ok?`Dein echter Verbrauch der letzten 4 Wochen, aus Essen und Gewicht berechnet: <b>${nf(td.v)} kcal am Tag</b> (± ${nf(td.se)}). ${td.use?'Dein Kalorienziel richtet sich danach.':'Schalte ihn im Profil ein, dann richtet sich dein Kalorienziel danach.'}`:td.low?`Nach deinem Essen und Gewicht wären es nur ${nf(td.v)} kcal am Tag. Das ist ${td.v<bmr()?'weniger':'kaum mehr'}, als dein Körper schon in völliger Ruhe braucht: Wahrscheinlich fehlen Einträge. Das passiert fast jedem (Lichtman 1992). Trag ein paar Tage wirklich alles ein.`:`Trag dein Gewicht ein paar Mal pro Woche und dein Essen täglich ein: Nach zwei bis drei Wochen berechne ich deinen echten Kalorienverbrauch (bisher ${td.n||0} Tage Essen, ${td.w||0} Messungen).`}
 const fl2=S.body.log.filter(e=>(e.bf!=null||e.lo!=null)&&dDiff(today(),dk(e.t))<=365);$('bFc').hidden=fl2.length<2;if(fl2.length>1){const pt=fl2.map(e=>({x:dx(dk(e.t)),v:e.bf??(e.lo+e.hi)/2})),x0=Math.min(pt[0].x,-13);plot('bF',{x0,x1:0,dots:pt,goal:t||null,fmt:v=>nf(v,1),unit:'%',xf:x=>dLong(xk(x)),xt:[x0,Math.round(x0/2),0].map(x=>({x,l:x?dShort(new Date(xk(x)+'T12:00')):'heute'})),h:150})}drawPhotos()}

const FACE=[['akne','Entzündete Pickel'],['mitesser','Mitesser & Poren'],['roetung','Rötungen'],['flecken','Flecken & Pickelmale'],['textur','Hautstruktur'],['linien','Feine Linien'],['trocken','Trockenheit'],['glanz','Fettiger Glanz']],FK=FACE.map(x=>x[0]);
const FTIP={akne:['Benzoylperoxid 2,5–5 % (Apotheke) einmal täglich dünn auftragen, dazu milde Pflege. Azelainsäure ist die sanftere Wahl. Hält es an, verschreibt die Hautärztin Adapalen.','stark','Reynolds 2024; Liu 2020'],
 mitesser:['Salicylsäure 0,5–2 % oder ein Retinoid am Abend. Gut belegt ist nur das verschreibungspflichtige Adapalen, bei Retinol sind die Belege schwach. Nicht ausdrücken.','mittel','Reynolds 2024'],
 roetung:['Reizarme Pflege ohne Duftstoffe, Azelainsäure oder Niacinamid 4–5 %, täglich Sonnenschutz. Bleibt die Rötung, vor allem mit Knötchen: Rosazea abklären lassen.','mittel','King 2023; Bissett 2005'],
 flecken:['Sonnenschutz LSF 30+ ist die Grundlage, dazu Azelainsäure oder Niacinamid 4–5 %. Pickelmale verblassen langsam: Mit Cremes wurden sie bei 72 von 100 besser, ganz weg waren sie bei 5.','mittel','King 2023; Kashetsky 2024'],
 textur:['Retinal oder Fruchtsäure an zwei bis drei Abenden pro Woche, nie beides am selben. Dazu täglich Sonnenschutz.','gering','Kwon 2018; Abels 2011'],
 linien:['Täglicher Sonnenschutz bremst neue Linien, das ist gut belegt. Retinol kann etwas glätten, die Belege dafür sind schwach.','stark','Hughes 2013; Spierings 2021'],
 trocken:['Lauwarm und mild reinigen, direkt danach Creme mit Glycerin oder Ceramiden.','mittel','Purnamawati 2017'],
 glanz:['Morgens und abends mild reinigen; Niacinamid 2–5 % senkt die Talgmenge.','gering','Draelos 2006']};
const lvBar=(v,c)=>`<span class="lv" role="img" aria-label="Stufe ${v} von 3">${[1,2,3].map(i=>`<i style="${i<=v?`background:${c}`:''}"></i>`).join('')}</span>`;
const EV=e=>e?`<span class="ev">Belege ${e}</span>`:'';
const faceIdx=f=>Math.round(100-FK.reduce((s,k)=>s+(f[k]||0),0)/24*100);
function drawFace(){const a=S.care.fh,f=a.at(-1);if(!f){$('faceRes').innerHTML='<p class="mut" style="margin-top:8px">Noch kein Scan. Ein Foto bei Tageslicht ohne Make-up zeigt, welche Pflegethemen sichtbar sind und welche Wirkstoffe laut Studien helfen.</p>';return}
 const ix=faceIdx(f.f),pv=a.at(-2),d=pv?ix-faceIdx(pv.f):0,on=FACE.filter(([k])=>f.f[k]>0).sort((x,y)=>f.f[y[0]]-f.f[x[0]]),off=FACE.filter(([k])=>!f.f[k]);
 $('faceRes').innerHTML=`<div style="display:flex;align-items:baseline;gap:10px;margin-top:8px;flex-wrap:wrap"><span class="num" style="font-size:44px">${ix}</span><span class="mut">Haut-Index von 100${d?`, ${d>0?'+':'−'}${Math.abs(d)} seit ${dShort(pv.t)}`:''}</span></div><p class="sm mut" style="margin:0">${esc(f.sum)} (Scan vom ${dShort(f.t)})</p>
 ${f.arzt?`<p class="warn">Bitte ärztlich anschauen lassen: ${esc(f.ag||'eine auffällige Stelle')}</p>`:''}
 ${on.map(([k,n])=>`<div class="fd"><div class="lnk"><b>${n}</b>${lvBar(f.f[k],f.f[k]>=2?'var(--r)':'var(--y)')}</div>${f.n?.[k]?`<div class="sm mut">${esc(f.n[k])}</div>`:''}<div class="sm" style="margin-top:4px">${FTIP[k][0]} ${EV(FTIP[k][1])} <span class="mut">${FTIP[k][2]}</span></div></div>`).join('')}
 ${off.length?`<p class="sm mut" style="margin-top:8px">Unauffällig: ${off.map(x=>x[1]).join(', ')}.</p>`:''}<p class="sm mut">Grundlage für alle: milde Reinigung, Feuchtigkeit und Sonnenschutz LSF 30+ (Hughes 2013), in Mitteleuropa vor allem von April bis September.</p>`}

const VITA=['B1','A1','B2','D2','A2','C1','C2','D4','A3','D3','B3','A3.5','B4','C3','A4','C4'],VC=['#F4EFDF','#EFE7D0','#ECE2C5','#E4DBC6','#E8DABA','#E1D7BF','#D8CBB0','#D9CCAA','#E0CCA2','#D5C6A7','#DECA9C','#D8BF90','#D6BE8B','#CCBB9B','#CEB283','#BEA885'];
const TTIP={v:['Verfärbungen','Eine professionelle Zahnreinigung entfernt Auflagerungen von Kaffee, Tee, Rotwein und Rauch. Danach hilft: Wasser nachtrinken und nicht rauchen.','',''],
 b:['Beläge','Elektrische Zahnbürsten hinterlassen nach drei Monaten rund 21 % weniger Belag als Handzahnbürsten. Dazu täglich Bürstchen oder Zahnseide für die Zwischenräume.','mittel','Yaacob 2014'],
 z:['Zahnfleisch','Rotes oder blutendes Zahnfleisch kommt meist von Belag am Rand: dort sanft putzen, Zwischenräume täglich reinigen. Hält es über 2 Wochen an: Zahnarzt.','gering','Worthington 2019']};
const WHITE=`<details class="fd"><summary class="sum">So werden Zähne weißer, laut Studien</summary><ol class="sm" style="padding-left:20px;margin:4px 0 0">
<li>Zweimal täglich 2 Minuten mit Fluorid-Zahnpasta (1450 ppm), ausspucken, nicht nachspülen (Walsh 2019).</li>
<li>Professionelle Zahnreinigung entfernt Verfärbungen von Kaffee, Tee und Rauch.</li>
<li>Bleaching mit Schiene über die Zahnarztpraxis hellt in Studien stärker auf als ein Scheinmittel. Die Studien sind klein und kurz, die Sicherheit der Belege ist gering (Cochrane, Eachempati 2018). Häufige Nebenwirkung: einige Tage empfindliche Zähne.</li>
<li>Frei verkäufliche Produkte dürfen in der EU höchstens 0,1 % Wasserstoffperoxid enthalten und bleichen kaum; stärkere nur über Zahnärzte und erst ab 18 (Richtlinie 2011/84/EU).</li>
<li>Lass Aktivkohle weg: Nutzen und Sicherheit sind nicht belegt (Brooks 2017). Zitrone und andere Säuren greifen den Zahnschmelz an.</li>
<li>Füllungen und Kronen bleichen nicht mit; das klärt die Zahnarztpraxis vorher.</li></ol></details>`;
function drawTeeth(){const a=S.care.th,t=a.at(-1);if(!t){$('teethRes').innerHTML='<p class="mut" style="margin-top:8px">Noch kein Scan. Ein Foto vom Lächeln zeigt ungefähr deine Zahnfarbe nach VITA-Skala, Beläge und Zahnfleisch.</p>'+WHITE;return}
 const i=VITA.indexOf(t.vita),pv=a.at(-2),pi=pv?VITA.indexOf(pv.vita):-1;
 $('teethRes').innerHTML=`<div style="display:flex;align-items:baseline;gap:10px;margin-top:8px;flex-wrap:wrap"><span class="num" style="font-size:44px">${esc(t.vita)}</span><span class="mut">Stufe ${i+1} von 16 (1 = am hellsten)${pi>=0&&pi!==i?`, ${pi>i?'heller':'dunkler'} als am ${dShort(pv.t)}`:''}</span></div>
 <div class="shade" aria-hidden="true">${VC.map((c,j)=>`<i style="background:${c}"${j===i?' class="on"':''}></i>`).join('')}</div><p class="sm mut" style="margin:0">Scan vom ${dShort(t.t)}, Sicherheit ${esc(t.sic)}: Licht und Kamera verändern die Farbe stark.</p>
 ${t.arzt?`<p class="warn">Bitte beim Zahnarzt anschauen lassen: ${esc(t.ag||'eine auffällige Stelle')}</p>`:''}
 ${['v','b','z'].map(k=>`<div class="fd"><div class="lnk"><b>${TTIP[k][0]}</b>${lvBar(t[k],t[k]>=2?'var(--r)':t[k]?'var(--y)':'var(--g)')}</div>${t[k]?`<div class="sm" style="margin-top:4px">${TTIP[k][1]} ${EV(TTIP[k][2])} <span class="mut">${TTIP[k][3]}</span></div>`:'<div class="sm mut">Unauffällig</div>'}</div>`).join('')}${t.n?`<p class="sm mut">${esc(t.n)}</p>`:''}`+WHITE}

const TYP={reiniger:['Reiniger',1,'beide'],toner:['Toner',2,'beide'],serum:['Serum',3,'beide'],saeure:['Säure-Peeling',3,'abends'],bpo:['Benzoylperoxid',3,'beide'],retinoid:['Retinoid',3,'abends'],augen:['Augenpflege',4,'beide'],maske:['Maske',4,'abends'],feuchtigkeit:['Feuchtigkeit',5,'beide'],sonnenschutz:['Sonnenschutz',6,'morgens'],
 interdental:['Zwischenraumbürstchen',11,'abends'],zahnseide:['Zahnseide',11,'abends'],zahnbuerste:['Zahnbürste',12,'beide'],zahnpasta:['Zahnpasta',12,'beide'],zungenreiniger:['Zungenreiniger',13,'beide'],bleaching:['Bleaching',14,'abends'],mundspuelung:['Mundspülung',15,'tagsüber'],sonstiges:['Pflege',8,'beide']};
const RETX=/retinol|retinal|retinyl|adapalen|tretinoin|retinoat/;
function pZeit(p){return p.typ==='sonnenschutz'?'morgens':['retinoid','saeure','maske','bleaching'].includes(p.typ)?'abends':p.typ==='mundspuelung'?'tagsüber':['morgens','abends','beide'].includes(p.zeit)?p.zeit:TYP[p.typ]?.[2]||'beide'}
const has=(p,re)=>re.test([p.n,...(p.act||[]).map(a=>a.n)].join(' ').toLowerCase());
function pEv(p){const o=[];if(p.typ==='sonnenschutz')o.push('Täglicher Sonnenschutz: weniger Hautalterung (Hughes 2013, Belege stark)');
 if(has(p,/niacinamid/))o.push('Niacinamid: weniger Flecken, Rötung und Talg (Hakozaki 2002; Draelos 2006)');
 if(p.typ==='retinoid'||has(p,RETX))o.push(has(p,/adapalen|tretinoin/)?'Retinoid: gegen Pickel und Mitesser (Reynolds 2024, stark empfohlen)':'Retinol oder Retinal: glattere Haut, Belege schwach (Spierings 2021; Kwon 2018)');if(has(p,AHAX))o.push('Fruchtsäure: besserte leichte Akne (Abels 2011, eine Studie)');
 if(has(p,/salicyl|\bbha\b/))o.push('Salicylsäure: gegen Mitesser (Reynolds 2024, bedingt empfohlen)');
 if(p.typ==='bpo'||has(p,/benzoyl/))o.push('Benzoylperoxid: gegen entzündliche Pickel (Reynolds 2024, stark empfohlen)');
 if(has(p,/azelain/))o.push('Azelainsäure: gegen Rötungen, Pickel und Flecken (King 2023; Reynolds 2024)');
 if(has(p,/ascorb|vitamin c/))o.push('Vitamin C: hellere, glattere Haut in kleinen Studien (Correia 2023)');
 if(has(p,/ceramid|glycerin|hyaluron|urea|harnstoff/))o.push('Stärkt die Hautbarriere (Purnamawati 2017)');
 if(p.f||has(p,/fluorid|fluoride|monofluorphosphat/))o.push('Fluorid: weniger Karies (Walsh 2019, Belege stark)');
 if(['zahnseide','interdental'].includes(p.typ))o.push('Zwischenräume reinigen: womöglich weniger Zahnfleischentzündung (Worthington 2019, Belege gering)');
 if(p.typ==='zahnbuerste'&&has(p,/elektr|oral-b|sonicare|schall|rotier/))o.push('Elektrische Zahnbürste: rund 21 % weniger Belag nach drei Monaten (Yaacob 2014)');
 return o}
function pWarn(p){const w=[];if(p.typ==='sonnenschutz'&&p.lsf&&p.lsf<30)w.push('LSF unter 30: für jeden Tag LSF 30–50 nehmen.');
 if(p.typ==='zahnpasta'){if(!p.f&&!has(p,/fluor/))w.push('Kein Fluorid erkannt: Fluorid-Zahnpasta (1450 ppm) schützt nachweislich vor Karies.');else if(p.f&&p.f<1000)w.push('Unter 1000 ppm Fluorid: für Erwachsene sind 1450 ppm empfohlen.')}
 if(has(p,/kohle|charcoal/))w.push('Aktivkohle: Nutzen und Sicherheit sind nicht belegt (Brooks 2017).');
 if(p.h2o2>.1)w.push('Mehr als 0,1 % Wasserstoffperoxid: in der EU nur über Zahnärzte erlaubt.');
 if(p.typ==='retinoid'||has(p,RETX))w.push('Nicht in Schwangerschaft oder Stillzeit. Mit 2–3 Abenden pro Woche starten.');
 if(p.typ==='mundspuelung')w.push('Nicht direkt nach dem Putzen, sonst spült sie das Fluorid weg: lieber mittags.');
 return w}
function routineWarn(){const H=S.care.prods.filter(p=>p.area==='haut'),pm=H.filter(p=>pZeit(p)!=='morgens'),w=[],ret=pm.some(p=>p.typ==='retinoid'||has(p,RETX)),ac=pm.some(p=>p.typ==='saeure'||has(p,/salicyl|glycol|milchsäure|mandelsäure|\baha\b|\bbha\b/)),bp=pm.some(p=>p.typ==='bpo'||has(p,/benzoyl/));
 if(ret&&ac&&!S.care.h0)w.push('Retinoid und Säure nicht am selben Abend, sonst reizt es. Der Hautplan oben teilt sie für dich auf.');
 if(ret&&bp)w.push('Benzoylperoxid morgens, Retinoid abends: so verträgt die Haut beides besser.');
 if((ret||ac)&&!H.some(p=>p.typ==='sonnenschutz'))w.push('Mit Retinoid oder Säure ist täglicher Sonnenschutz Pflicht. Du hast noch keinen eingetragen.');
 return w}
function drawProds(){const A=S.care.prods,so=(a,b)=>a.area.localeCompare(b.area)||(TYP[a.typ][1]-TYP[b.typ][1]),am=A.filter(p=>['morgens','beide'].includes(pZeit(p))).sort(so),pm=A.filter(p=>['abends','beide'].includes(pZeit(p))).sort(so);
 const tpl={am:['Mild reinigen oder nur Wasser','Feuchtigkeitscreme','Sonnenschutz LSF 30+','Zähne 2 Min. mit Fluorid-Zahnpasta, ausspucken, nicht nachspülen'],pm:['Reinigen','Wirkstoff passend zum Scan, z. B. Retinol oder Benzoylperoxid','Feuchtigkeitscreme','Zahnseide oder Bürstchen, dann Zähne putzen']};
 /* läuft der Hautplan, stehen bei Retinoid und Säure die Wochentage */
 const H=hPlan(),dys=p=>{if(!H.on||p.area!=='haut')return'';const f=['ret','bha','aha'].find(f=>H.o[f]?.id===p.id);if(!f)return'';const d=WKO.filter(x=>H.w[x]===f).map(x=>WK2[x]);return d.length?`, ${d.join(' und ')}`:', gerade Pause'};
 const col=(t,a,k)=>`<div><b>${t}</b><ol>${A.length?(a.length?a.map(p=>`<li>${esc(p.n)} <span class="mut sm">${TYP[p.typ][0]}${k==='pm'?dys(p):''}</span></li>`).join(''):'<li class="mut">Noch nichts für diese Zeit</li>'):tpl[k].map(x=>`<li>${x}</li>`).join('')}</ol></div>`;
 $('routines').innerHTML=(A.length?'':'<p class="sm mut" style="grid-column:1/-1;margin:0">Vorschlag nach Studienlage, bis du eigene Produkte einträgst:</p>')+col('Morgens',am,'am')+col('Abends',pm,'pm')+(A.some(p=>p.typ==='mundspuelung')?'<p class="sm mut" style="grid-column:1/-1;margin:0">Mundspülung tagsüber, nicht direkt nach dem Putzen.</p>':'');
 const rw=routineWarn();
 $('prods').innerHTML=rw.map(x=>`<p class="warn">${x}</p>`).join('')+(A.length?A.map(p=>{const ev=pEv(p),wn=pWarn(p);return`<div class="prod"><div><b>${esc(p.n)}</b>${p.brand?` <span class="mut sm">${esc(p.brand)}</span>`:''}<div class="sm mut">${TYP[p.typ][0]}, ${pZeit(p)}${p.act.length?': '+p.act.map(a=>esc(a.n+(a.k?' '+a.k:''))).join(', '):''}</div>${ev.map(x=>`<div class="sm">✓ ${x}</div>`).join('')}${wn.map(x=>`<div class="sm" style="color:var(--r)">! ${x}</div>`).join('')}</div><button type="button" data-px="${esc(p.id)}" aria-label="${esc(p.n)} entfernen"><svg class="i"><use href="#i-x"/></svg></button></div>`}).join(''):'<p class="sm mut">Fotografier deine Pflegeprodukte (Creme, Sonnenschutz, Zahnpasta …). Die KI liest die Wirkstoffe, und ich ordne sie mit Studienlage in deine Routine ein.</p>')}
function drawKoerper(){$('mHipL').hidden=!fem();$('mKg').placeholder=bodyNow().kg?nf(bodyNow().kg,1):'';drawBody();drawFace();drawHaut();drawTeeth();drawProds();SMP().then(s=>{const n=$('scanNote');n.hidden=noKey()?false:!!s&&L.img;if(noKey())n.innerHTML='Die Scans brauchen den kostenlosen KI-Schlüssel: <a href="#ki">jetzt einrichten</a>. Maßband und Routinen gehen ohne.';else n.textContent=!s?'Die Foto-Scans laufen mit Claude, also in der Claude-App bzw. auf claude.ai. Maßband und Routinen gehen überall.':'Diese Ansicht kann keine Bilder senden. Maßband und Routinen gehen trotzdem.'})}

/* scans */
const SCANS={body:{t:'Körper-Scan',tips:['Gleichmäßiges Licht von vorn, kein Gegenlicht.','Enge Sportkleidung, Bauch und Oberkörper gut zu sehen.','Gerade und entspannt stehen, iPhone auf Hüfthöhe abstellen.','Für Vergleiche immer morgens am gleichen Ort.'],note:'Schätzt den Körperfettanteil als Bereich. Ein Foto ersetzt keine Messung: Für solche KI-Schätzungen gibt es noch keine Prüfung, das Maßband ist besser belegt. Größe und Gewicht kommen aus deinem Profil und von der Waage, ein Foto zeigt sie nicht. Nur für Erwachsene.'},
 scale:{t:'Waage ablesen',tips:['Display gerade und scharf fotografieren, ohne Spiegelung.','Oder einen Screenshot aus der Waagen-App nehmen.'],note:'Körperfett-Waagen messen per Strom (BIA) und schwanken mit dem Wasserhaushalt um mehrere Prozentpunkte. Für den Trend immer morgens nüchtern wiegen.'},
 face:{t:'Gesichts-Scan',tips:['Tageslicht von vorn, ohne Filter und Make-up.','Gesicht gerade und ganz im Bild, Haare aus der Stirn.','Für Vergleiche: gleicher Ort, gleiche Tageszeit.'],note:'Beschreibt sichtbare Pflegethemen auf einer Skala von 0 bis 3 und ordnet ihnen Wirkstoffe mit Studienlage zu. Keine Diagnose und keine Bewertung deines Aussehens.'},
 teeth:{t:'Zahn-Scan',tips:['Breit lächeln, Tageslicht von vorn, ohne Blitz.','Kamera auf Höhe der Zähne, nah und scharf.','Für Vergleiche immer gleich fotografieren: Licht verändert die Farbe stark.'],note:'Schätzt Zahnfarbe (VITA-Skala), Beläge und Zahnfleisch. Die genaue Farbe trifft KI auf Fotos nicht, der Vergleich mit dir selbst zählt. Ersetzt keine Kontrolle beim Zahnarzt.'},
 product:{t:'Pflegeprodukt',tips:['Vorder- oder Rückseite mit den Inhaltsstoffen fotografieren.'],note:'Die KI liest Name, Wirkstoffe und Konzentrationen, und ich ordne das Produkt mit Studienlage in deine Routine ein.'}};
const PRIV=()=>APP?'Das Foto geht zur Auswertung an Google (Gemini). In der EU, der Schweiz und Großbritannien nutzt Google es nicht zum Trainieren.':'Das Foto geht nur zur Auswertung an die KI und wird nicht gespeichert.';
const KEEP=['body','face','teeth'];
function scanSheet(k){const c=SCANS[k];if(k==='body'&&(+P().age||30)<18){toast('Der Körper-Scan ist nur für Erwachsene.');return}if(!needAI(true))return;
 openSheet(shd(c.t)+scanBox(k,null,true)+`<ul style="padding-left:20px;margin-top:4px">${c.tips.map(t=>`<li>${t}</li>`).join('')}</ul><p class="sm mut">${c.note}</p>${APP&&KEEP.includes(k)?`<label class="chk"><input type="checkbox" id="scKeep"${LS.get('pc.keep')?' checked':''}> Foto zum Vergleichen auf diesem iPhone behalten</label>`:''}
 ${camOk()&&k==='body'?'<label class="chk"><input type="checkbox" id="sc3"> Drei Fotos: vorn, seitlich, hinten</label>':''}${camOk()&&k!=='night'&&k!=='work'?`<button class="pri wide" id="scCam">${ic('cam')}Kamera mit Hilfslinien</button><button class="wide" id="scGo" style="margin-top:10px">${ic('file')}Foto wählen</button>`:`<button class="pri wide" id="scGo">${ic(k==='night'||k==='work'?'phone':'cam')}${k==='night'||k==='work'?'Screenshot wählen':'Foto aufnehmen oder wählen'}</button>`}${k==='product'?`<form id="pTF" class="sform" style="margin-top:10px"><input id="pTxt" placeholder="oder Produktname eingeben" aria-label="Produktname"><button aria-label="Erkennen">${ic('send',18)}</button></form>`:''}<p class="sm mut" style="margin-top:12px">${PRIV()}</p>`);
 if($('scKeep'))$('scKeep').onchange=e=>LS.set('pc.keep',e.target.checked?'1':'');
 $('scGo').onclick=()=>{L.scanK=k;$('scanIn').value='';$('scanIn').multiple=k==='night'||k==='body';$('scanIn').click()};
 if($('scCam'))$('scCam').onclick=()=>camSheet(k,{n:$('sc3')?.checked?3:1,onShot:b=>runScan(k,b[0],null,b.slice(1))});
 if(k==='product')$('pTF').onsubmit=e=>{e.preventDefault();const t=$('pTxt').value.trim();if(t)runScan('product',null,t)}}
$('scanIn').onchange=e=>{const fs=[...(e.target.files||[])].slice(0,3);if(fs.length&&L.scanK)runScan(L.scanK,fs[0],null,fs.slice(1))};
const PR={
 body:()=>`Du schätzt für eine Fitness-App den Körperfettanteil eines Erwachsenen anhand von Fotos (bis zu drei Ansichten derselben Person). Sei vorsichtig und ehrlich.
Profil: ${fem()?'weiblich':'männlich'}, ${+P().age||'?'} Jahre, ${+P().cm||'?'} cm, ${+P().kg||'?'} kg.${bodyNow().wa?` Taillenumfang ${bodyNow().wa.w} cm.`:''}
Regeln:
- Könnte die Person minderjährig sein, ist kein Körper erkennbar oder sind mehrere Personen zu sehen: {"ok":false,"grund":"kurzer Satz"}.
- Gib einen Bereich in Prozent an (z. B. 15–19, Spanne 4–6 Punkte), keine Einzelzahl. Gemeint ist der Anteil wie in einer DXA-Messung.
- Keine Bewertung von Attraktivität oder Aussehen, nur sichtbare Merkmale der Fettverteilung.
Antworte nur mit JSON: {"ok":true,"lo":15,"hi":19,"sicherheit":"niedrig|mittel","merkmale":["kurz, woran erkannt"],"foto":"ein Tipp für ein besser vergleichbares Foto"}`,
 scale:()=>`Auf dem Foto ist das Display einer Körperwaage oder die Anzeige einer Waagen-App. Lies die Werte genau ab; Pfund in kg umrechnen.
Antworte nur mit JSON: {"ok":true,"kg":78.4,"bf":18.2} (nicht sichtbare Werte als null). Ist nichts lesbar: {"ok":false,"grund":"kurzer Satz"}`,
 face:()=>`Du hilfst bei der Hautpflege (keine Diagnose). Beschreibe sichtbare Hautmerkmale im Gesicht auf dem Foto.
Bewerte jedes Merkmal von 0 bis 3 (0 nicht sichtbar, 1 leicht, 2 mäßig, 3 deutlich), nur mit diesen Schlüsseln:
akne (entzündete Pickel), mitesser (Mitesser, verstopfte Poren), roetung (Rötungen), flecken (Pigmentflecken, Pickelmale), textur (unebene Struktur, große Poren), linien (feine Linien), trocken (Trockenheit, Schüppchen), glanz (fettiger Glanz).
Regeln: Keine Bewertung von Attraktivität, Gesichtsform, Gewicht, Alter oder Herkunft. Beleuchtung, Filter und Make-up verfälschen; sag das in "foto", wenn es zutrifft.
Siehst du ein Muttermal oder eine Stelle, die ungewöhnlich wirkt (unregelmäßig, mehrfarbig, offen, blutend) oder knotige, tiefe Akne: "arzt":true mit kurzer, neutraler Begründung ohne Diagnose.
Ist kein Gesicht erkennbar oder könnte die Person unter 18 sein: {"ok":false,"grund":"kurzer Satz"}.
Antworte nur mit JSON: {"ok":true,"werte":{"akne":0,"mitesser":1,"roetung":0,"flecken":1,"textur":1,"linien":0,"trocken":0,"glanz":1},"notizen":{"mitesser":"kurz, wo"},"zusammenfassung":"ein neutraler Satz","arzt":false,"arzt_grund":"","foto":""}`,
 teeth:()=>`Du hilfst bei der Zahnpflege (keine Diagnose). Auf dem Foto sind Zähne.
Schätze: "vita" = nächste Farbe der oberen Schneidezähne aus [${VITA.join(', ')}]; "verfaerbung", "belag" (Plaque, Zahnstein, v. a. am Zahnfleischrand) und "zahnfleisch" (Rötung, Schwellung) jeweils 0 bis 3; "sicherheit" der Farbschätzung (Licht und Weißabgleich verfälschen stark).
Bei dunklen Stellen, Löchern, abgebrochenen Zähnen, starker Zahnfleischentzündung oder Schwellung: "arzt":true mit kurzer, neutraler Begründung ohne Diagnose.
Keine Bewertung des Aussehens außer diesen Punkten. Sind keine Zähne erkennbar: {"ok":false,"grund":"kurzer Satz"}.
Antworte nur mit JSON: {"ok":true,"vita":"A2","sicherheit":"niedrig|mittel","verfaerbung":1,"belag":1,"zahnfleisch":0,"notiz":"ein kurzer Satz","arzt":false,"arzt_grund":""}`,
 product:t=>`Erkenne das Haut- oder Zahnpflegeprodukt ${t?`aus dieser Beschreibung: """${t.slice(0,200)}"""`:'auf dem Foto'}. Lies Wirkstoffe und Konzentrationen vom Etikett, soweit sichtbar; sonst nur, was für genau dieses Produkt bekannt ist. Erfinde keine Konzentrationen.
"typ" ist genau einer von: ${Object.keys(TYP).join(', ')}.
Antworte nur mit JSON: {"ok":true,"name":"","marke":"","bereich":"haut|zahn","typ":"feuchtigkeit","wirkstoffe":[{"n":"Niacinamid","k":"5 %"}],"fluorid_ppm":null,"lsf":null,"h2o2_prozent":null,"zeit":"morgens|abends|beide","notiz":"ein Satz zur richtigen Anwendung"}
Ist kein Pflegeprodukt erkennbar: {"ok":false,"grund":"kurzer Satz"}`};
const scDone=(html,undo)=>{const b=$('aiBox');if(!b)return;b.innerHTML=html+`<div class="row"><button class="pri" data-close style="flex:1">Fertig</button>${undo?'<button id="scUndo">Verwerfen</button>':''}</div>`;if(undo)$('scUndo').onclick=()=>{undo();closeSheet();render();toast('Verworfen')}};
const fail=t=>{scanEnd(false);const b=$('aiBox');if(b)b.innerHTML=`<p>${esc(t)}</p><button data-close class="wide">Schließen</button>`};
const SV={
 body(r){const lo=num(r.lo,3,60),hi=num(r.hi,3,60);if(lo==null||hi==null||hi<lo)return fail('Ich konnte keinen verlässlichen Bereich schätzen. Versuch ein Foto mit besserem Licht.');
  const e={t:Date.now(),kg:null,bf:null,lo,hi,src:'foto'};S.body.log.push(e);touchBody();render();
  const bb=bodyNow();scDone(`<p><b>Geschätzt ${nf(lo)}–${nf(hi)} % Körperfett</b> (Sicherheit ${esc(str(r.sicherheit,10)||'niedrig')}).</p>${bb.b&&bb.b!==e?`<p class="sm">Dein gemessener Wert (${nf(bb.bf,1)} %, ${SRC[bb.b.src]}) bleibt gültig, weil er genauer ist.</p>`:''}${Array.isArray(r.merkmale)?`<ul class="sm">${r.merkmale.slice(0,4).map(m=>`<li>${esc(str(m,120))}</li>`).join('')}</ul>`:''}${r.foto?`<p class="sm mut">${esc(str(r.foto,160))}</p>`:''}`,()=>{S.body.log=S.body.log.filter(x=>x!==e);touchBody()})},
 scale(r){const kg=num(r.kg,20,350),bf=num(r.bf,2,70);if(kg==null&&bf==null)return fail(r.grund||'Ich konnte keine Werte lesen.');
  const old=P().kg,e={t:Date.now(),kg,bf,lo:null,hi:null,src:'waage'};S.body.log.push(e);touchBody();if(kg!=null){P().kg=kg;touchProf();fillProf()}render();
  scDone(`<p>Übernommen: ${kg!=null?`<b>${nf(kg,1)} kg</b>`:''}${kg!=null&&bf!=null?' und ':''}${bf!=null?`<b>${nf(bf,1)} % Körperfett</b>`:''}.</p>${kg!=null?'<p class="sm mut">Das Gewicht gilt jetzt auch für Kalorien und Eiweißziel.</p>':''}`,()=>{S.body.log=S.body.log.filter(x=>x!==e);touchBody();if(kg!=null){P().kg=old;touchProf();fillProf()}})},
 face(r){const w=r.werte&&typeof r.werte==='object'?r.werte:null;if(!w)return fail(r.grund||'Ich konnte kein Gesicht auswerten.');
  const f=cleanCare({fh:[{t:Date.now(),f:w,n:r.notizen,sum:r.zusammenfassung,arzt:r.arzt,ag:r.arzt_grund}]}).fh[0];S.care.fh.push(f);S.care.fh=S.care.fh.slice(-30);touchCare();render();
  const on=FACE.filter(([k])=>f.f[k]>0);scDone(`<p><b>Haut-Index ${faceIdx(f.f)} von 100.</b> ${esc(f.sum)}</p>${f.arzt?`<p class="warn">Bitte ärztlich anschauen lassen: ${esc(f.ag)}</p>`:''}<p class="sm">${on.length?'Sichtbar: '+on.map(([k,n])=>`${n} (${f.f[k]})`).join(', ')+'. Die passenden Wirkstoffe stehen jetzt unter „Haut“.':'Keine deutlichen Pflegethemen sichtbar.'}</p>${r.foto?`<p class="sm mut">${esc(str(r.foto,160))}</p>`:''}`,()=>{S.care.fh=S.care.fh.filter(x=>x!==f);touchCare()})},
 teeth(r){if(!VITA.includes(r.vita))return fail(r.grund||'Ich konnte die Zähne nicht auswerten.');
  const t=cleanCare({th:[{t:Date.now(),vita:r.vita,sic:r.sicherheit,v:r.verfaerbung,b:r.belag,z:r.zahnfleisch,n:r.notiz,arzt:r.arzt,ag:r.arzt_grund}]}).th[0];S.care.th.push(t);S.care.th=S.care.th.slice(-30);touchCare();render();
  scDone(`<p><b>Zahnfarbe etwa ${esc(t.vita)}</b> (Stufe ${VITA.indexOf(t.vita)+1} von 16, Sicherheit ${esc(t.sic)}).</p>${t.arzt?`<p class="warn">Bitte beim Zahnarzt anschauen lassen: ${esc(t.ag)}</p>`:''}<p class="sm">Verfärbungen ${t.v}, Beläge ${t.b}, Zahnfleisch ${t.z} (0 bis 3). Tipps stehen jetzt unter „Zähne“.</p>`,()=>{S.care.th=S.care.th.filter(x=>x!==t);touchCare()})},
 product(r){if(!r.name)return fail(r.grund||'Ich konnte kein Pflegeprodukt erkennen.');
  const p=cleanCare({prods:[{id:uid(),n:r.name,brand:r.marke,area:r.bereich,typ:r.typ,act:r.wirkstoffe,f:r.fluorid_ppm,lsf:r.lsf,h2o2:r.h2o2_prozent,zeit:r.zeit,note:r.notiz}]}).prods[0];S.care.prods.push(p);S.care.prods=S.care.prods.slice(-40);touchCare();render();
  const ev=pEv(p),wn=pWarn(p);scDone(`<p><b>${esc(p.n)}</b>${p.brand?` von ${esc(p.brand)}`:''}<br><span class="sm mut">${TYP[p.typ][0]}, ${pZeit(p)}${p.act.length?': '+p.act.map(a=>esc(a.n+(a.k?' '+a.k:''))).join(', '):''}</span></p>${ev.map(x=>`<div class="sm">✓ ${x}</div>`).join('')}${wn.map(x=>`<div class="sm" style="color:var(--r)">! ${x}</div>`).join('')}${p.note?`<p class="sm mut">${esc(p.note)}</p>`:''}`,()=>{S.care.prods=S.care.prods.filter(x=>x!==p);touchCare()})}};
async function runScan(k,file,text,more=[]){if(!needAI(!!file))return;const s=await SMP(),ctl=new AbortController(),url=file?URL.createObjectURL(file):null;
 openSheet(shd(SCANS[k].t)+scanBox(k,url)+`<div id="aiBox"><p class="sm mut">Meist 10–40 Sekunden.</p><button id="aiStop" class="wide">Abbrechen</button></div>`);L.ai=ctl;scanRun();$('aiStop').onclick=()=>closeSheet();
 try{const opt={modelTier:'complex',signal:ctl.signal};let im=[];if(file){im=await Promise.all([file,...more].map(f=>shrink(f,k==='night'||k==='work'?2000:1600)));opt.images=im}const r=await s.json(PR[k](text),opt);
  if(!r||typeof r!=='object'||r.ok===false){fail(str(r?.grund,200)||'Das konnte ich nicht auswerten. Versuch ein anderes Foto.');return}scanEnd(true);if(APP&&KEEP.includes(k)&&LS.get('pc.keep')&&im[0])photoKeep(k,im[0]);SV[k](r)}
 catch(e){if(e?.code==='cancelled')return;scanEnd(false);aiFail($('aiBox'),e?.code,()=>runScan(k,file,text,more));if(e?.code==='not_granted'||e?.code==='sampling_disabled')L.smp=null}
 finally{if(L.ai===ctl)L.ai=null}}

/* Vergleichsfotos: liegen nur im Speicher dieses iPhones, nie im Backup */
const PHN={body:'Körper',face:'Gesicht',teeth:'Zähne'};let PHO=null;
async function photoKeep(k,blob){const t=Date.now();try{await PCDB.set('photos',`${k}-${t}`,{k,t,a:await blob.arrayBuffer(),y:blob.type||'image/jpeg'});PHO=null;if(L.scr==='koerper')drawPhotos()}catch{toast('Das Vergleichsfoto passte nicht mehr in den Speicher.')}}
async function photos(){if(PHO)return PHO;const a=(await PCDB.all('photos').catch(()=>[])).map(([id,v])=>({id,...v,b:v.a?new Blob([v.a],{type:v.y}):v.b})).filter(p=>p.b&&PHN[p.k]).sort((x,y)=>x.t-y.t);return PHO=a}
async function drawPhotos(){const c=$('phC');if(!APP){c.hidden=true;return}const all=await photos(),ks=KEEP.filter(k=>all.some(p=>p.k===k));c.hidden=!ks.length;if(!ks.length)return;if(!ks.includes(L.phK))L.phK=ks.find(k=>all.filter(p=>p.k===k).length>1)||ks[0];const l=all.filter(p=>p.k===L.phK),n=l.length;if(L.phS!==L.phK+n){L.phS=L.phK+n;L.pa=0;L.pb=n-1}
 for(const u of L.phU||[])URL.revokeObjectURL(u);const U=L.phU=[],src=p=>{const u=URL.createObjectURL(p.b);U.push(u);return u},A=l[L.pa],Z=l[L.pb],opt=i=>l.map((p,j)=>`<option value="${j}"${j===i?' selected':''}>${new Date(p.t).toLocaleDateString('de-DE',{day:'numeric',month:'short',year:'2-digit'})}</option>`).join('');
 $('phB').innerHTML=(ks.length>1?`<div class="seg seg3" style="margin:12px 0">${ks.map(k=>`<button type="button" data-ph="${k}" aria-pressed="${k===L.phK}">${PHN[k]}</button>`).join('')}</div>`:'')+(n>1?`<div class="cmp" id="cmp" style="--x:50%"><img src="${src(A)}" alt="Früher"><img class="z" src="${src(Z)}" alt="Später"><i></i><input type="range" min="0" max="100" value="50" aria-label="Vorher und nachher vergleichen"></div><div class="fields" style="grid-template-columns:1fr 1fr"><label>Links<select id="phA">${opt(L.pa)}</select></label><label>Rechts<select id="phZ">${opt(L.pb)}</select></label></div>`:`<div class="cmp"><img src="${src(A)}" alt="${PHN[L.phK]} am ${dShort(A.t)}"></div><p class="sm mut" style="margin:10px 0 0">Ab dem zweiten Foto kannst du hier vorher und nachher vergleichen.</p>`)+`<button type="button" class="wide" id="phDel" style="margin-top:6px">Foto vom ${dShort(Z.t)} löschen</button>`;
 for(const b of $('phB').querySelectorAll('[data-ph]'))b.onclick=()=>{L.phK=b.dataset.ph;drawPhotos()};if(n>1){$('cmp').querySelector('input').oninput=e=>$('cmp').style.setProperty('--x',e.target.value+'%');$('phA').onchange=e=>{L.pa=+e.target.value;drawPhotos()};$('phZ').onchange=e=>{L.pb=+e.target.value;drawPhotos()}}
 $('phDel').onclick=async()=>{await PCDB.del('photos',Z.id).catch(()=>{});PHO=null;toast('Foto gelöscht','Rückgängig',async()=>{await PCDB.set('photos',Z.id,{k:Z.k,t:Z.t,a:await Z.b.arrayBuffer(),y:Z.b.type});PHO=null;drawPhotos()});drawPhotos()}}

/* Körper: Formular und Klicks */
$('mSave').onclick=()=>{const kg=pn($('mKg').value),w=pn($('mW').value),nk=pn($('mN2').value),hp=pn($('mH').value),bf0=pn($('mBf').value),cm=+P().cm,m=$('mMsg'),bad=(t,id)=>{m.textContent=t;$(id).focus()},raw=id=>$(id).value.trim()!=='';
 for(const[id,v,a,z,t]of[['mKg',kg,20,350,'Gewicht bitte in kg zwischen 20 und 350.'],['mW',w,40,250,'Taille bitte in cm zwischen 40 und 250.'],['mN2',nk,20,70,'Hals bitte in cm zwischen 20 und 70.'],['mH',hp,50,250,'Hüfte bitte in cm zwischen 50 und 250.'],['mBf',bf0,2,70,'Körperfett bitte zwischen 2 und 70 %.']])if(raw(id)&&(v==null||v<a||v>z))return bad(t,id);
 let bf=null,src='manuell',x='';if(bf0!=null)bf=bf0;else if(w!=null){const f=rfm(w,cm);if(nk!=null&&(!fem()||hp!=null)){bf=navy(w,nk,hp,cm);src='navy';if(bf==null)return bad('Mit diesen Maßen kommt kein sinnvoller Wert heraus. Miss Taille und Hals bitte nochmal.','mW');x=` Gegenprobe nur mit der Taille: ${nf(f,1)} %.`}else{bf=f;src='rfm';x=fem()&&nk!=null?' Mit Hüfte wird es genauer.':' Mit Halsumfang wird es genauer.'}}
 else if(nk!=null||hp!=null)return bad('Dazu brauche ich auch die Taille.','mW');if(kg==null&&bf==null)return bad('Trag Gewicht, Maße oder Körperfett ein.','mKg');
 S.body.log.push({t:Date.now(),kg,bf,lo:null,hi:null,w,n:nk,h:fem()?hp:null,src:bf==null?'waage':src});touchBody();TDc=null;if(kg!=null){P().kg=kg;touchProf();fillProf()}
 for(const id of['mKg','mW','mN2','mH','mBf'])$(id).value='';haptic();m.textContent=`Gespeichert${bf!=null?`: ${nf(bf,1)} % Körperfett${BERR[src]?` (± ${BERR[src]} Prozentpunkte)`:''}.${x}`:'.'}`;render()};
$('mGoal').onchange=e=>{const v=num(pn(e.target.value),3,50);S.body.goal=v??'';touchBody();drawBody();$('mMsg').textContent=v!=null&&v<FLOOR()?`Unter ${FLOOR()} % wird es auf Dauer ungesund: Hormone, Immunsystem und Knochen leiden (IOC-Konsens, Mountjoy 2023). Ich rechne mit ${FLOOR()} %.`:''};
document.addEventListener('click',e=>{const sc=e.target.closest('[data-scan]');if(sc){scanSheet(sc.dataset.scan);return}
 const bx=e.target.closest('[data-bx]');if(bx){const i=S.body.log.findIndex(x=>String(x.t)===bx.dataset.bx);if(i>=0){const[rm]=S.body.log.splice(i,1);TDc=null;touchBody();render();toast('Messung gelöscht','Rückgängig',()=>{S.body.log.push(rm);S.body.log.sort((a,b)=>a.t-b.t);TDc=null;touchBody();render()})}return}
 const px=e.target.closest('[data-px]');if(px){const i=S.care.prods.findIndex(x=>x.id===px.dataset.px);if(i>=0){const[rm]=S.care.prods.splice(i,1);touchCare();render();toast(`${rm.n} entfernt`,'Rückgängig',()=>{S.care.prods.splice(i,0,rm);touchCare();render()})}return}
 if(e.target.id==='bDef'){P().goal=+e.target.dataset.def;touchProf();fillProf();BC=null;render();toast(`Kalorienziel: ${nf(Math.abs(P().goal))} kcal weniger am Tag`)}if(e.target.id==='bMore'){L.bAll=true;drawBody()}});

/* Heute: Vers und Pflege */
const CARE=[['zm','Zähne morgens','i-tooth'],['za','Zähne abends','i-tooth'],['fl','Zahnseide','i-floss'],['spf','Sonnenschutz','i-shield'],['pm','Abendpflege','i-face']];
/* Vers des Tages: an Festtagen ein fester, sonst reihum durch alle, über ein Jahr ohne Wiederholung */
const dnr=(y,m,d)=>Math.round(Date.UTC(y,m,d)/864e5);
/* Ostersonntag (gregorianischer Kalender, Meeus) */
function ostern(y){const a=y%19,b=y/100|0,c=y%100,h=(19*a+b-(b>>2)-((b-((b+8)/25|0)+1)/3|0)+15)%30,l=(32+2*(b%4)+2*(c>>2)-h-c%4)%7,n=h+l-7*((a+11*h+22*l)/451|0)+114;return dnr(y,(n/31|0)-1,n%31+1)}
/* 0 1. Advent, 1 bis 3 Weihnachten, 4 Silvester, 5 Neujahr, 6 Karfreitag, 7 und 8 Ostern, 9 Pfingsten */
function fest(t=new Date()){const y=t.getFullYear(),w=dnr(y,11,25),o=ostern(y);return{[w-21-(new Date(y,11,25).getDay()||7)]:0,[w-1]:1,[w]:2,[w+1]:3,[w+6]:4,[dnr(y,0,1)]:5,[o-2]:6,[o]:7,[o+1]:8,[o+49]:9}[dnr(y,t.getMonth(),t.getDate())]}
function verseOf(t=new Date()){const f=fest(t);return f!=null?VERSES.F[f]:['Vers des Tages',...VERSES.V[dnr(t.getFullYear(),t.getMonth(),t.getDate())%VERSES.V.length]]}
function drawVerse(){const[n,r,t]=verseOf();
 $('hVerse').innerHTML=`<div class="sm mut" style="display:flex;align-items:center;gap:6px"><svg class="i" style="width:16px;height:16px"><use href="#i-book"/></svg>${esc(n)}<button type="button" class="vsh" data-go="verse" aria-label="Vers teilen">${ic('share',18)}</button></div><q>${esc(t)}</q><div class="sm"><b>${esc(r)}</b> <span class="mut">Lutherbibel 1912</span></div>`}
const shareVerse=async()=>{const[,r,t]=verseOf(),x=`${t}\n${r}, Lutherbibel 1912`;try{if(navigator.share){await navigator.share({text:x});return}}catch(e){if(e?.name==='AbortError')return}try{await navigator.clipboard.writeText(x);toast('Vers kopiert.')}catch{toast('Teilen geht hier nicht.')}};
/* Sonnenschutz zählt von April bis September (WHO: ab UV-Index 3) oder ganzjährig, wenn Retinoid oder Säure in der Routine ist */
const uvDay=k=>{const m=+k.slice(5,7);return m>=4&&m<=9||S.care.prods.some(p=>p.area==='haut'&&(['retinoid','saeure'].includes(p.typ)||has(p,RETX)))};
const careNeed=(k=today())=>CARE.filter(([c])=>c!=='spf'||uvDay(k)),careAll=k=>{const c=S.days[k]?.c||[];return careNeed(k).every(([q])=>c.includes(q))};
function careStreak(){let n=0;for(let i=0;i<1500;i++){if(careAll(dayKey(i)))n++;else if(i>0)break}return n}
function drawCare(){const c=day().c||[];$('hCare').innerHTML=CARE.map(([k,n,ic])=>{const on=c.includes(k);return`<button type="button" class="ct" data-c="${k}" aria-pressed="${on}"><svg class="i"><use href="#${on?'i-check':ic}"/></svg><span>${n}${k==='spf'&&!uvDay(today())?'<small>im Winter freiwillig</small>':k==='pm'&&hTile(today())?`<small>${hTile(today())}</small>`:''}</span></button>`}).join('');drawCareSum()}
function drawCareSum(){const c=day().c||[],nd=careNeed(),s=careStreak();$('hCareS').textContent=`${nd.filter(([k])=>c.includes(k)).length} von ${nd.length} erledigt${s?`, ${s} ${s===1?'Tag':'Tage'} in Folge komplett`:''}`}
$('hCare').addEventListener('click',e=>{const b=e.target.closest('[data-c]');if(!b)return;const k=b.dataset.c,d=day(),on=!(d.c||[]).includes(k);d.c=(d.c||[]).filter(x=>x!==k);if(on)d.c.push(k);touch();drawCare();haptic();if(on&&careAll(today()))toast('Pflege für heute komplett.')});

