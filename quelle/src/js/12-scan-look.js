/* ---------- scan look ---------- */
const GUIDE={body:'<circle cx="50" cy="16" r="8"/><path d="M35 31q15-6 30 0l5 28-6 1-3-17v24l-3 29h-5l-3-25-3 25h-5l-3-29V43l-3 17-6-1z"/>',
 face:'<ellipse cx="50" cy="50" rx="22" ry="31"/><path d="M38 43h7M55 43h7M50 49v9M43 66q7 4 14 0"/>',
 teeth:'<path d="M16 50q34-26 68 0q-34 28-68 0z"/><path d="M25 50q25-8 50 0M37 46v8M45 45v9M55 45v9M63 46v8"/>',
 product:'<path d="M43 12h14v10l6 7v55a4 4 0 0 1-4 4H41a4 4 0 0 1-4-4V29l6-7z"/><path d="M37 47h26v22H37z"/>',
 scale:'<rect x="17" y="18" width="66" height="66" rx="10"/><rect x="37" y="29" width="26" height="13" rx="2"/>',
 label:'<rect x="27" y="13" width="46" height="74" rx="5"/><path d="M34 26h20M34 39h32M34 49h32M34 59h32M34 69h32M54 39v36"/>',
 food:'<circle cx="50" cy="50" r="36"/><circle cx="50" cy="50" r="23"/>'};
const CHECKS={body:['Fettverteilung','Bauch','Taille','Arme'],face:['Pickel','Mitesser','Rötung','Flecken','Struktur','Linien','Trockenheit','Glanz'],teeth:['Zahnfarbe','Verfärbungen','Beläge','Zahnfleisch'],product:['Produkt','Wirkstoffe','Konzentrationen','Anwendung'],scale:['Gewicht','Körperfett'],food:['Bestandteile','Mengen','Nährwerte'],label:['Tabelle','Mengen','Einheiten','Prozentangaben']};
function scanBox(k,url,intro){return`<div class="scanv${intro?' intro':''}" id="scv">${url?`<img src="${url}" alt="Dein Foto">`:''}<svg class="guide" viewBox="0 0 100 100" aria-hidden="true">${GUIDE[k]}</svg><div class="sgrid"></div><div class="sline"></div><i class="cn tl"></i><i class="cn tr"></i><i class="cn bl"></i><i class="cn br"></i><div class="sstat" id="sst" aria-live="polite"><span class="spin"></span><span id="sstT">${AIN()} analysiert …</span></div></div>${intro?'':`<div class="schk" id="schk">${CHECKS[k].map(c=>`<span>${c}</span>`).join('')}</div>`}`}
function scanRun(){const t0=Date.now();clearInterval(L.sct);L.sct=setInterval(()=>{const t=$('sstT');if(t)t.textContent=`${AIN()} analysiert … ${Math.round((Date.now()-t0)/1000)} s`;else clearInterval(L.sct)},1000)}
function scanEnd(ok){clearInterval(L.sct);const v=$('scv');if(!v)return;v.classList.add(ok?'done':'err');$('sst').innerHTML=ok?'<svg class="i" style="width:18px;height:18px;color:#86f2b4"><use href="#i-check"/></svg>Scan fertig':'Scan nicht möglich';if(ok)$('schk')?.classList.add('done')}

