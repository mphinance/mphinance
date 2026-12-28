import fs from 'node:fs';
const B=JSON.parse(fs.readFileSync('bars.json'));
const T="AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN".split(' ');
const f=(x,n=2)=>x==null?null:Math.round(x*10**n)/10**n;
const rsi=(c,n=14)=>{let g=0,l=0;for(let i=1;i<=n;i++){const d=c[i]-c[i-1];d>0?g+=d:l-=d}g/=n;l/=n;for(let i=n+1;i<c.length;i++){const d=c[i]-c[i-1];g=(g*(n-1)+Math.max(d,0))/n;l=(l*(n-1)+Math.max(-d,0))/n}return l===0?100:100-100/(1+g/l)};
const atr=(r,n=14)=>{const tr=r.map((x,i)=>i?Math.max(x.h-x.l,Math.abs(x.h-r[i-1].c),Math.abs(x.l-r[i-1].c)):x.h-x.l);let a=tr.slice(1,n+1).reduce((s,x)=>s+x)/n;for(let i=n+1;i<tr.length;i++)a=(a*(n-1)+tr[i])/n;return a};
const ema=(c,n)=>{const k=2/(n+1);let e=c.slice(0,n).reduce((s,x)=>s+x)/n;for(let i=n;i<c.length;i++)e=c[i]*k+e*(1-k);return e};
const ret=r=>{const m=new Map();for(let i=1;i<r.length;i++)m.set(r[i].d,r[i].c/r[i-1].c-1);return m};
const spy=ret(B.SPY.rows);
const stat=(a,b)=>{const n=a.length,ma=a.reduce((s,x)=>s+x)/n,mb=b.reduce((s,x)=>s+x)/n;let c=0,va=0,vb=0;for(let i=0;i<n;i++){c+=(a[i]-ma)*(b[i]-mb);va+=(a[i]-ma)**2;vb+=(b[i]-mb)**2}return{beta:c/vb,corr:c/Math.sqrt(va*vb),n}};
const R={},M={};
for(const t of T){const r=B[t].rows,c=r.map(x=>x.c),L=c.at(-1),m=ret(r);R[t]=m;
 const ds=[...m.keys()].slice(-126),s=stat(ds.map(d=>m.get(d)),ds.map(d=>spy.get(d)));
 const e21=ema(c,21),sma=c.length>=200?c.slice(-200).reduce((a,b)=>a+b)/200:null;
 const a=atr(r),adv=r.slice(-20).reduce((s,x)=>s+x.v*x.c,0)/20;
 M[t]={close:f(L),atr14:f(a),atrPct:f(a/L*100),rsi14:f(rsi(c),1),pctFrom21ema:f((L/e21-1)*100,1),pctFrom200sma:sma&&f((L/sma-1)*100,1),pct1m:f((L/c.at(-22)-1)*100,1),pct1w:f((L/c.at(-6)-1)*100,1),beta:f(s.beta),betaN:s.n,bars:c.length,adv20usdM:f(adv/1e6,0)}}
fs.writeFileSync('metrics.json',JSON.stringify(M,null,1));
console.table(M);
// correlations on common 126 dates for pairs; passers decided later via argv
const pass=process.argv[2]?.split(',')||T;
const pairs=[];
for(let i=0;i<pass.length;i++)for(let j=i+1;j<pass.length;j++){const a=pass[i],b=pass[j];
 const ds=[...R[a].keys()].filter(d=>R[b].has(d)).slice(-126);
 const s=stat(ds.map(d=>R[a].get(d)),ds.map(d=>R[b].get(d)));
 if(s.corr>0.7)pairs.push(`${a}-${b} ${f(s.corr)} (n=${s.n})`)}
console.log('PAIRS>0.7',pairs.length);console.log(pairs.join('\n'));
fs.writeFileSync('corr.txt',pairs.join('\n'));
