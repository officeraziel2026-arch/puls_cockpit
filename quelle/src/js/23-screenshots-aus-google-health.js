/* ---------- Screenshots aus Google Health ---------- */
GUIDE.night=GUIDE.work='<rect x="33" y="7" width="34" height="86" rx="7"/><path d="M45 13h10M40 28h20M40 37h13M40 52h20M40 61h16M40 76h20"/>';
CHECKS.night=['Ruhepuls','HRV','Schlaf','Schritte'];CHECKS.work=['Sportart','Dauer','Ø Puls','kcal'];
SCANS.night={t:'Werte aus Screenshot',tips:['In Google Health die Ansicht mit Schlaf, Ruhepuls und HRV öffnen.','Screenshot machen: Seitentaste und Lauter-Taste gleichzeitig drücken.','Du kannst bis zu 3 Screenshots auf einmal wählen.'],note:'Die KI liest nur Zahlen ab, die klar zu sehen sind. Du prüfst sie, bevor die Erholung berechnet wird.'};
SCANS.work={t:'Training aus Screenshot',tips:['In Google Health das Training öffnen.','Screenshot der Übersicht mit Dauer, Puls und Kalorien machen.'],note:'Die Werte landen im Formular, du prüfst sie vor dem Eintragen.'};
PR.night=()=>`Auf den Screenshots ist eine Gesundheits-App (zum Beispiel Google Health oder Fitbit). Lies die Werte der letzten Nacht bzw. von heute ab, aber nur, wenn sie eindeutig zu sehen sind:
- ruhepuls: Ruheherzfrequenz in Schlägen pro Minute
- hrv: Herzfrequenzvariabilität in Millisekunden
- schlaf: tatsächliche Schlafzeit in Stunden als Dezimalzahl (7 Std. 30 Min. = 7.5), nicht die Zeit im Bett
- eingeschlafen, aufgewacht: Uhrzeiten als "HH:MM" (24 Stunden)
- schritte: Schritte des gezeigten Tages
- vo2max: Cardio-Fitness-Wert bzw. VO2max (bei einem Bereich wie 45–49 die Mitte)
- datum: der gezeigte Tag als JJJJ-MM-TT. Heute ist der ${today()}. Steht dort „Heute“, nimm dieses Datum. Fehlt das Jahr, nimm das passende Jahr. Ist kein Tag zu sehen: null
Nicht sichtbare Werte als null. Antworte nur mit JSON: {"ok":true,"ruhepuls":56,"hrv":48,"schlaf":7.3,"eingeschlafen":"23:10","aufgewacht":"06:50","schritte":null,"vo2max":null,"datum":"${today()}"}. Ist keine solche App zu sehen: {"ok":false,"grund":"kurzer Satz"}`;
PR.work=()=>`Auf dem Screenshot ist die Übersicht eines Trainings aus einer Fitness-App (zum Beispiel Google Health, Fitbit oder Strava). Lies ab, aber nur, was eindeutig zu sehen ist:
- sportart: genau einer dieser Schlüssel: ${WT.map(([k,n])=>`${k} (${n})`).join(', ')}
- dauer_min: Dauer in Minuten (1:05:30 = 66)
- puls_avg: durchschnittlicher Puls in Schlägen pro Minute
- kcal: verbrannte Kalorien laut App
- datum: Tag des Trainings als JJJJ-MM-TT, heute ist der ${today()}, null wenn nicht zu sehen
Nicht sichtbare Werte als null. Antworte nur mit JSON: {"ok":true,"sportart":"lauf","dauer_min":42,"puls_avg":148,"kcal":510,"datum":null}. Ist kein Training zu sehen: {"ok":false,"grund":"kurzer Satz"}`;
/* Zeigt der Screenshot einen anderen Tag, landen die Werte auch dort */
SV.night=r=>{const rh=num(r.ruhepuls,30,120),hv=num(r.hrv,5,250),sl=num(r.schlaf,0,16),vo=num(r.vo2max,15,90),st=num(r.schritte,1,120000),bt=t2m(r.eingeschlafen),wt=t2m(r.aufgewacht);if(rh==null&&hv==null&&sl==null&&vo==null&&st==null)return fail(str(r.grund,200)||'Ich konnte keine Werte lesen. Zeig mir die Ansicht mit Schlaf, Ruhepuls oder HRV.');
 const k=isDay(r.datum||'')&&r.datum<=today()&&dDiff(today(),r.datum)<=60?r.datum:today(),old=k!==today(),had=rh!=null||hv!=null||sl!=null;let vt='';if(vo!=null&&+P().vo2!==vo){P().vo2=+vo.toFixed(1);P().vg=0;touchProf();fillProf();vt=' VO₂max steht jetzt in deinem Profil.'}
 const list=[rh!=null&&`Ruhepuls ${Math.round(rh)}`,hv!=null&&`HRV ${Math.round(hv)} ms`,sl!=null&&`Schlaf ${hm(sl)}`,bt!=null&&wt!=null&&`${m2t(bt)} bis ${m2t(wt)} Uhr`,st!=null&&`${nf(st)} Schritte`,vo!=null&&`VO₂max ${nf(vo,1)}`].filter(Boolean).join(', ');
 if(old){const d=day(k);if(st!=null){d.st=Math.round(st);touch(k)}let rc=null;if(had)rc=setMorning(k,{...(rh!=null&&{rhr:Math.round(rh)}),...(hv!=null&&{hrv:Math.round(hv)}),...(sl!=null&&{sl:+sl.toFixed(2)}),...(bt!=null&&{bt}),...(wt!=null&&{wt}),hm:'n'});render();scDone(`<p><b>Gelesen:</b> ${list}.</p><p>Der Screenshot zeigt ${dLong(k)}. Ich habe die Werte dort eingetragen${rc!=null?`: Erholung ${rc} %`:''}.${vt}</p>`);return}
 if(st!=null){day().st=Math.round(st);touch()}if(rh!=null)$('fRhr').value=Math.round(rh);if(hv!=null)$('fHrv').value=Math.round(hv);if(sl!=null){$('fSl').value=nf(sl,1);delete $('fSl').dataset.auto}if(bt!=null)$('fBt').value=m2t(bt);if(wt!=null)$('fWt').value=m2t(wt);L.hm='n';
 scDone(`<p><b>Gelesen:</b> ${list}.</p>${had?`<p class="sm mut">Die Werte stehen im Morgen-Check. Stimmen sie?${vt}</p>`:`<p class="sm mut">Übernommen.${vt}</p>`}`);
 const f=$('aiBox')?.querySelector('[data-close]');if(f&&had){f.removeAttribute('data-close');f.textContent='Erholung berechnen';f.onclick=()=>{closeSheet();$('bRec').click();if(location.hash!=='#erholung')location.hash='#erholung'}}};
SV.work=r=>{const dur=num(r.dauer_min,1,600);if(dur==null)return fail(str(r.grund,200)||'Ich konnte keine Trainingsdauer lesen.');const n=isDay(r.datum||'')?dDiff(today(),r.datum):0;if(n>2)toast('Der Screenshot ist älter als zwei Tage. Prüf bitte den Tag.');workSheet({typ:WTN[r.sportart]?r.sportart:'sonst',dur:Math.round(dur),avg:num(r.puls_avg,40,230)??'',kc:num(r.kcal,0,5000)??'',k:dayKey(cl(n,0,2)),fromShot:true})};

