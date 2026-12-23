const APP=!!window.__APP__;
const AIN=()=>APP?'Die KI':'Claude';
const FOODS=/*FOODS*/;
const K=FOODS.keys,IX=Object.fromEntries(K.map((k,i)=>[k,i])),NK=K.length;
const $=id=>document.getElementById(id);
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const cl=(v,a,b)=>Math.min(b,Math.max(a,v));
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length;
const med=a=>{const b=[...a].sort((x,y)=>x-y),n=b.length;return n%2?b[(n-1)/2]:(b[n/2-1]+b[n/2])/2};
const sdv=a=>{const m=mean(a);return Math.sqrt(a.reduce((s,x)=>s+(x-m)**2,0)/Math.max(1,a.length-1))};
/* Nährstoffmenge kurz: 0, 0,42, 1,2, 5, 135 */
const nq=x=>(+(+x||0).toFixed(x<1?2:x<10?1:0)).toLocaleString('de-DE');
const nf=(v,d=0)=>{const x=+(+v||0).toFixed(d);return(Object.is(x,-0)?0:x).toLocaleString('de-DE',{minimumFractionDigits:d,maximumFractionDigits:d})};
const pn=v=>{const s=String(v??'').trim().replace(/\s/g,'').replace(',','.');return s===''||!isFinite(+s)?null:+s};
const dk=t=>{const d=new Date(t);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
const dayKey=(n=0,from)=>{const d=from?new Date(from+'T12:00'):new Date();d.setHours(12,0,0,0);d.setDate(d.getDate()-n);return dk(d)};
const dDiff=(a,b)=>Math.round((new Date(a+'T12:00')-new Date(b+'T12:00'))/864e5);
const uid=()=>Math.random().toString(36).slice(2,10)+Date.now().toString(36).slice(-4);
const norm=s=>String(s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss');
const KEY='pulscockpit.v1';
const LS={get:k=>{try{return localStorage.getItem(k)||''}catch{return''}},set:(k,v)=>{try{v?localStorage.setItem(k,v):localStorage.removeItem(k)}catch{}}};
const STAND=()=>{try{return matchMedia('(display-mode: standalone)').matches||navigator.standalone===true}catch{return false}},IOS=/iPhone|iPad|iPod/.test(navigator.userAgent);
const JT=[['alk','Alkohol'],['kof','Koffein nach 14 Uhr'],['spat','Spät gegessen'],['scr','Handy im Bett'],['kr','Krank, erkältet'],['str','Viel Stress']];
const ZN=['Zone 1 · Locker','Zone 2 · Grundlage','Zone 3 · Ausdauer','Zone 4 · Schwelle','Zone 5 · Maximum'];
const ZH=['#94a3b8','#3b82f6','#22c55e','#f59e0b','#ef4444'],HZ=['#e6e9f0','#a9c8ff','#86f2b4','#ffd76e','#ffb3c1'];

/* DGE/ÖGE-Referenzwerte, 3. Auflage 2025, nach Alter und Geschlecht (a = Alter, f = Frau). g: Gruppe v Vitamine, m Mineralstoffe, x Weiteres, l Grenze */
const REFS=[
 ['vA','Vitamin A','µg','v',(a,f)=>a<19?(f?800:950):f?700:a>=65?800:850],['b1','Vitamin B1','mg','v',(a,f)=>f?(a<19?1.1:1):a<19?1.4:a<25?1.3:a<65?1.2:1.1],['b2','Vitamin B2','mg','v',(a,f)=>a<19?(f?1.2:1.6):f?(a<51?1.1:1):a<51?1.4:1.3],
 ['b3','Niacin','mg','v',(a,f)=>a<19?(f?13:17):f?(a<25?13:a<51?12:11):a<25?16:a<65?15:14],['b5','Pantothensäure','mg','v',()=>5],['b6','Vitamin B6','mg','v',(a,f)=>f?1.4:1.6],['b7','Biotin','µg','v',()=>40],['fol','Folat','µg','v',()=>300],['b12','Vitamin B12','µg','v',()=>4],
 ['vC','Vitamin C','mg','v',(a,f)=>a<19?(f?90:105):f?95:110],['vD','Vitamin D','µg','v',()=>20],['vE','Vitamin E','mg','v',()=>8],['vK','Vitamin K','µg','v',(a,f)=>a>=51?(f?65:80):f?60:70],
 ['ca','Calcium','mg','m',a=>a<19?1200:1000],['mg','Magnesium','mg','m',(a,f)=>a<19?(f?260:330):f?300:350],['ka','Kalium','mg','m',()=>4000],['ph','Phosphor','mg','m',a=>a<19?660:550],['fe','Eisen','mg','m',(a,f)=>f?(a<51?16:14):11],['zn','Zink','mg','m',(a,f)=>f?8:14],['id','Jod','µg','m',()=>150],['cu','Kupfer','mg','m',()=>1],['mn','Mangan','mg','m',()=>2],
 ['fib','Ballaststoffe','g','x',()=>30],['ala','Omega-3 (ALA)','g','x',(a,f,kc)=>kc*.005/9],['epa','Omega-3 (EPA + DHA)','mg','x',()=>250],
 ['salt','Salz','g','l',()=>6],['sfa','Gesättigte Fettsäuren','g','l',(a,f,kc)=>kc*.1/9]];
const REFN=Object.fromEntries(REFS.map(r=>[r[0],r]));
const refOf=(k,kc)=>REFN[k][4](+P().age||30,fem(),kc||kcalTarget(day()));
const DB=FOODS.foods.map(f=>({n:f[0],c:f[1],code:f[2],pl:f[3],pg:f[4],al:f[5],v:f.slice(6),src:String(f[2]).startsWith('USDA')?'usda':'bls'}));
const DBN=DB.map(f=>norm(f.n+' '+f.al+' '+f.c));
/* altes Eintragsformat (21 Werte, bis Dezember 2026) in das neue übersetzen */
const K1=['kcal','prot','fat','carb','fib','sug','vA','b6','b12','vC','vD','vE','vK','fol','ca','fe','mg','ka','na','zn','se'];
const vecOf=v=>{if(!Array.isArray(v))return K.map(()=>null);const num=x=>x==null||x===''||!isFinite(+x)?null:Math.max(0,+x);if(v.length===K1.length&&NK!==K1.length){const o=K.map(()=>null);K1.forEach((k,i)=>{if(IX[k]!=null)o[IX[k]]=num(v[i])});return o}return K.map((_,i)=>num(v[i]))};

const PROF0=()=>({age:30,kg:75,cm:178,sex:'m',sleep:8,hrmax:'',vo2:'',pal:1.6,goal:0,prot:0.8,obs:0,ba:{},set:0,tdee:1});
let S={prof:PROF0(),days:{},recent:[],favs:[],ages:{},pu:0,body:{log:[],goal:'',u:0},care:{prods:[],fh:[],th:[],u:0}};
const VERSES=/*VERSES*/;
const L={mode:'off',hr:0,hist:[],rr:[],lastT:0,sess:null,last:null,meas:null,br:null,dev:null,tries:0,demo:'rest',dh:70,timer:null,lastZ:-1,lastSay:0,wl:null,raf:0,scr:'heute',dd:{trimp:0,z:[0,0,0,0,0],tk:0,mv:[0,0]},sel:null,chat:[],ctl:null,smp:undefined,img:false,n:0,fd:'',sy:{},day:''};
