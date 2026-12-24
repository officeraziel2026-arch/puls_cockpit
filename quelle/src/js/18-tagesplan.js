/* ---------- Tagesplan: feste Regeln, offline und ohne KI; auf Wunsch formuliert ihn die KI ---------- */
const PB={training:['run','Training'],essen:['food','Essen'],erholung:['moon','Erholung'],pflege:['face','Pflege']};
const PFOOD=['Magerquark','Hähnchenbrust gebraten','Skyr','Thunfisch im eigenen Saft (Dose)','Körniger Frischkäse mager','Lachs gebraten','Ei gekocht','Linsen gekocht','Tofu gebacken'];
function planRules(){const d=day(),h=new Date().getHours()+new Date().getMinutes()/60,{t}=totals(d),tg=kcalTarget(d),pt=protTarget(today()),w=weekAct(),st=dStrain(d),c=d.c||[],si=sleepInfo(),bad=signals().filter(x=>x.bad),m=hrMax(),o=[],add=(p,b,x)=>o.push({p,b,x});let ti;
 const z=(a,b)=>`${Math.round(m*a)}–${Math.round(m*b)} Schläge pro Minute`,left=Math.max(0,150-w.eq),spp=spPlan(d),gh=gymHab(),gt=gh.on[new Date().getDay()],gu=gh.h!=null&&h<gh.h+1?`, meist gegen ${gh.h} Uhr`:'';
 if(d.rec==null){ti='Mach zuerst den Morgen-Check, dann weißt du, was heute geht.';add(9,'erholung',GH.info().on?'Öffne Google Health kurz, damit dein Armband abgleicht. Dann kommen die Werte von allein.':'Trag Ruhepuls, HRV und Schlaf ein oder lies einen Screenshot ein. Dauert keine Minute.')}
 else if(bad.length>=2){ti='Mehrere Körpersignale sind heute auffällig. Mach ruhig.';add(9,'training','Kein hartes Training heute. Ein Spaziergang reicht. Fühlst du dich krank, ruh dich aus.')}
 else if(spp){ti=spp.ti;add(9,'training',spp.tr)}
 else{const[a,b]=tgt(d.rec),done=(d.w||[]).filter(e=>!isWay(e)&&e.dur>=15),dn=[...new Set(done.map(e=>e.nm||WTN[e.typ]))].slice(0,2).join(' und ');if(st>=a){ti=`Belastung ${nf(st,1)} erreicht. Jetzt zählt die Erholung.`;add(6,'training',`Dein Ziel ${a}–${b} ist geschafft. Alles Weitere heute nur noch locker.`)}
  /* heute schon trainiert, Ziel noch nicht erreicht: nicht noch einmal losschicken */
  else if(done.length&&st>=4){ti=d.rec>=34?'Training ist drin, gut gemacht.':'Training ist drin. Jetzt ruhig machen.';add(6,'training',d.rec>=34?`${dn}: Belastung ${nf(st,1)}. Bis ${a}–${b} wäre heute noch Luft, nötig ist es nicht.`:`${dn}: Belastung ${nf(st,1)}. Deine Erholung liegt bei ${d.rec} %, den Rest des Tages lieber locker.`)}
  /* spät am Abend: niemanden mehr ins Training schicken */
  else if(h>=21.5||h<4){ti='Der Tag ist fast geschafft. Jetzt zählt der Schlaf.';add(5,'training',gh.on[(new Date().getDay()+(h<4?0:1))%7]?`Heute kein Training mehr. ${h<4?'Heute':'Morgen'} ist meist dein Krafttag.`:'Heute kein Training mehr. Hartes Training in der letzten Stunde vor dem Schlafen kann den Schlaf stören.')}
  else if(d.rec>=67){ti='Gut erholt: ein guter Tag für hartes Training.';add(8,'training',gt||w.n<2||musLow().length?`${gt?`Heute ist dein üblicher Krafttag${gu}`:`Krafttraining wäre dran${w.n<2?`: diese Woche ${w.n} von 2 Einheiten`:''}`}.${musLow().length?` Zu kurz kamen zuletzt ${musLow().join(' und ')}.`:''} Ziel-Belastung heute ${a}–${b}.`:`Intervalle oder eine lange Einheit passen. Ziel-Belastung ${a}–${b}, harte Abschnitte bei ${z(.8,.9)}.`)}
  else if(d.rec>=34){ti='Solide erholt: dosiert trainieren.';add(8,'training',`${gt?`Heute ist dein üblicher Krafttag${gu}. Lass bei jedem Satz zwei Wiederholungen übrig`:`30–45 Minuten ruhige Ausdauer bei ${z(.6,.7)}${w.n<2?' oder Krafttraining ohne letzte Wiederholung':''}`}. Ziel-Belastung ${a}–${b}.`)}
  else{ti='Heute hat Erholung Vorrang.';add(8,'training',`Pause oder ein Spaziergang. Verschieb ${gt?'dein Krafttraining':'harte Einheiten'} auf morgen. Ziel-Belastung höchstens ${b}.`)}}
 if(left>0&&h>9&&(d.rec==null||d.rec>=34)&&st<8)add(3,'training',`Dir fehlen diese Woche noch ${nf(left)} aktive Minuten bis zur WHO-Empfehlung von 150. ${left<=40?'Eine Einheit reicht.':'Verteil sie auf zwei bis drei Tage.'}`);
 if(spp){if(d.rec==null){ti=spp.ti;add(8.5,'training',spp.tr)}if(spp.es)add(8,'essen',spp.es)}
 /* Essen */
 const pr=pt-t.prot,kr=tg-t.kcal;if(!ate(d)&&h>=10.5)add(7,'essen','Heute ist noch nichts eingetragen. Fotografier deine nächste Mahlzeit oder tippe auf „Wie gestern“.');
 else if(pr>15&&h>=11){let rest=Math.min(pr,75),k=kr,pick=[];for(const f of protPick()){const p=f.v[IX.prot]*f.pg/100,q=f.v[0]*f.pg/100;if(p<10||q>Math.max(k,150))continue;pick.push(`${f.n.replace(/ \(.*\)/,'')} (${f.pl}, ${nf(p)} g)`);rest-=p;k-=q;if(rest<8||pick.length>=2)break}
  add(h>=15?7:5,'essen',`Es fehlen noch ${nf(pr)} g Eiweiß${kr>50?` bei ${nf(kr)} kcal Spielraum`:''}.${pick.length?` Zum Beispiel ${pick.join(' und ')}.`:''}`)}
 else if(ate(d)&&kr<-150&&h>=15)add(5,'essen',`Du liegst ${nf(-kr)} kcal über dem Ziel. Ein Tag ändert nichts, iss morgen einfach wieder normal.`);
 const w7=weekAvg(dayKey(1));if(w7.n>=3){const low=COV.filter(r=>r[0]!=='vD').map(r=>({r,p:w7.t[r[0]]/refOf(r[0],tg)})).sort((a,b)=>a.p-b.p)[0];if(low&&low.p<.75){const s=srcFor(low.r[0],refOf(low.r[0],tg)),f=s[(dDiff(today(),'2026-01-01')+9e3)%Math.min(5,s.length)]||s[0];if(f)add(5,'essen',`${low.r[1]} lag zuletzt bei ${nf(low.p*100)} % des Ziels. Gute Quelle: ${f.q.n}, ${f.q.pl} deckt ${nf(f.x/refOf(low.r[0],tg)*100)} %.`)}}
 {const s=spFe(),v=w7.n>=3?w7.t.fe/refOf('fe',tg):1;if(s&&v<1){const q=srcFor('fe',refOf('fe',tg)),f=q[(dDiff(today(),'2026-01-01')+9e3)%Math.min(5,q.length)]||q[0];if(f)add(6,'essen',`Nach deiner Blutspende zählt Eisen doppelt, zuletzt waren es ${nf(v*100)} % des Ziels. Gute Quelle: ${f.q.n}, dazu etwas mit Vitamin C.`)}}
 const wg=waterGoal(d),wsoll=wg*cl((h-7)/14,0,1);if(h>=11&&drunk(d)<wsoll-600)add(4,'essen',`Trink noch etwas: ${lit(drunk(d))} von ${lit(wg)} Litern bisher.`);
 /* Sauna: Schweiß nachtrinken; nach dem Krafttraining an die Infrarotkabine erinnern, wenn jemand ohnehin in die Sauna geht */
 if(saMin(d)&&drunk(d)<wg-400&&h>=11)add(6.5,'essen',`Nach der Sauna nachtrinken: Dir fehlen noch ${lit(wg-drunk(d))} Liter bis zum Ziel, rund ${lit(Math.round(saMl(d)/50)*50)} davon hast du ausgeschwitzt.`);
 else if(!saMin(d)&&saW(today(),21).d>=2&&(d.w||[]).some(x=>x.typ==='kraft')&&!saWarn(today()).length){const n=aufN('bhs');add(4,'erholung',`Gehst du noch in die Sauna? Nach dem Krafttraining passt die Infrarot-Sauna: Sie linderte im Versuch den Muskelkater.${n!=null&&n-h<2.6?` Nächster Aufguss in der Blockhaussauna: ${m2t(n*60)} Uhr.`:''}`)}
 /* Erholung */
 const bed=si.go;if(d.sl!=null&&d.sl<si.nd-1)add(6,'erholung',`Nur ${hm(d.sl)} geschlafen. ${bed!=null?`Geh heute bis ${m2t(bed)} Uhr ins Bett.`:'Geh heute früher ins Bett.'}${+P().goal<0||kgZiel()?.d<-.3?' Mit zu wenig Schlaf verlierst du beim Abnehmen weniger Fett und mehr Magermasse.':''}`);
 else if(si.acc!=null&&si.n>=4&&si.acc<-3)add(5,'erholung',`Dein Schlafkonto liegt bei −${hm(-si.acc)} in 7 Tagen. ${bed!=null?`Ins Bett bis ${m2t(bed)} Uhr`:'Eine Stunde früher ins Bett'} hilft.`);
 else if(si.cof!=null&&h<si.cof/60)add(3,'erholung',`Letzter Kaffee bis ${m2t(si.cof)} Uhr, sonst stört er deinen Schlaf.`);
 else if(h>=19&&bed!=null)add(3,'erholung',`Für ${hm(si.nd)} Schlaf bis ${m2t(bed)} Uhr ins Bett. Handy vorher weglegen.`);
 const s=stress();if(s!=null&&s>=2&&!L.sess)add(6,'erholung','Dein Stresswert ist hoch. Zwei Minuten Atemübung senken ihn oft spürbar.');
 /* Pflege */
 if(h<14&&uvDay(today())&&!c.includes('spf'))add(2,'pflege','Sonnenschutz LSF 30+ auftragen. Er ist das bestbelegte Mittel gegen Hautalterung.');if(h<14&&!uvDay(today())&&!c.includes('zm'))add(2,'pflege','Zwei Minuten Zähne putzen mit Fluorid-Zahnpasta, ausspucken und nicht nachspülen.');
 if(h>=19&&c.includes('fl')&&!c.includes('pm')&&S.care.h0){const H=hPlan(),t=hTyp(today(),H);add(3,'pflege',`${HWT[t]}: ${hEve(today(),H).map(([x])=>x).join(', dann ')}.`)}
 if(h>=19&&!c.includes('fl'))add(3,'pflege','Zwischenräume reinigen, dann zwei Minuten putzen und nicht nachspülen: Das Fluorid soll auf den Zähnen bleiben.');
 const out=[],seen={};for(const x of o.sort((a,b)=>b.p-a.p)){if((seen[x.b]||0)>=(x.b==='essen'?2:1))continue;seen[x.b]=(seen[x.b]||0)+1;out.push(x);if(out.length===3)break}
 return{ti,p:out}}
function drawPlan(){const c=$('hPlan'),b=day().brief,r=b||planRules(),ai=APP?!noKey():!!L.smp;
 c.innerHTML=`<div class="lnk"><b style="display:flex;align-items:center;gap:8px">${ic(b?'spark':'check',18)}Dein Tagesplan</b>${b?`<button type="button" id="plBack" class="tiny">Standard</button>`:''}</div><div class="pt">${esc(r.ti)}</div><ul>${r.p.map(x=>`<li><span class="ic">${ic(PB[x.b][0])}</span><div><div class="sm">${PB[x.b][1]}</div>${esc(x.x)}</div></li>`).join('')}</ul>`
 +(L.plan?`<p class="mut sm" style="margin:14px 0 0;display:flex;align-items:center;gap:10px"><span class="spin s"></span>${AIN()} plant deinen Tag …</p>`:ai?`<button type="button" class="wide" id="plGo" style="margin-top:14px">${ic('spark',18)}${b?'Neu schreiben lassen':'Ausführlicher mit KI'}</button>`:'')+(L.planErr?`<p class="sm" style="color:var(--r);margin:10px 0 0">${esc(L.planErr)}</p>`:'');
 c.hidden=false;if($('plGo'))$('plGo').onclick=makePlan;if($('plBack'))$('plBack').onclick=()=>{delete day().brief;touch();drawPlan()}}
async function makePlan(){if(!needAI())return;const s=await SMP();if(!s||L.plan)return;L.plan=true;L.planErr='';drawPlan();
 try{const r=await s.json(RULES+'\n\n'+coachData()+`\n\nVorschlag nach festen Regeln: ${planRules().p.map(x=>x.x).join(' ')}\n\nAufgabe: Erstelle das Tagesbriefing für heute. Antworte nur mit JSON: {"titel":"ein Satz, höchstens 12 Wörter, worauf es heute ankommt","punkte":[{"bereich":"training|essen|erholung|pflege","text":"konkrete Empfehlung mit Zahl, Uhrzeit oder Lebensmittel, höchstens 24 Wörter"}]}. Genau 3 Punkte aus verschiedenen Bereichen, passend zu Erholung, Belastungsziel, Essen und Pflege von heute. Fehlen Werte, empfiehl, sie zu erfassen. Keine Diagnosen.`,{});
  const pts=(Array.isArray(r?.punkte)?r.punkte:[]).slice(0,3).map(x=>({b:PB[x?.bereich]?x.bereich:'erholung',x:str(x?.text,200)})).filter(x=>x.x);
  if(!r?.titel||!pts.length)throw{code:'invalid_json'};day().brief={t:Date.now(),ti:str(r.titel,120),p:pts};touch()}
 catch(e){L.planErr=AIERR(e?.code);if(e?.code==='not_granted'||e?.code==='sampling_disabled')L.smp=null}
 finally{L.plan=false;if(L.scr==='heute')drawPlan()}}

