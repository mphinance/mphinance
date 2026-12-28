import fs from 'node:fs';
const B=JSON.parse(fs.readFileSync('bars.json'));
const T=['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA'];
const f=(x,n=2)=>Math.round(x*10**n)/10**n;
function rsi(c,n=14){let g=0,l=0;for(let i=1;i<=n;i++){const d=c[i]-c[i-1];d>0?g+=d:l-=d}g/=n;l/=n;for(let i=n+1;i<c.length;i++){const d=c[i]-c[i-1];g=(g*(n-1)+Math.max(d,0))/n;l=(l*(n-1)+Math.max(-d,0))/n}return l===0?100:100-100/(1+g/l)}
function atr(r,n=14){const tr=r.map((x,i)=>i?Math.max(x.h-x.l,Math.abs(x.h-r[i-1].c),Math.abs(x.l-r[i-1].c)):x.h-x.l);let a=tr.slice(1,n+1).reduce((s,x)=>s+x)/n;for(let i=n+1;i<tr.length;i++)a=(a*(n-1)+tr[i])/n;return a}
function ema(c,n){const k=2/(n+1);let e=c.slice(0,n).reduce((s,x)=>s+x)/n;for(let i=n;i<c.length;i++)e=c[i]*k+e*(1-k);return e}
const ret=r=>{const m=new Map();for(let i=1;i<r.length;i++)m.set(r[i].d,r[i].c/r[i-1].c-1);return m};
const spyR=ret(B.SPY.rows);
function series(t){const m=ret(B[t].rows);const ds=[...m.keys()].slice(-126);return ds}
function cov(a,b){const n=a.length,ma=a.reduce((s,x)=>s+x)/n,mb=b.reduce((s,x)=>s+x)/n;let c=0,va=0,vb=0;for(let i=0;i<n;i++){c+=(a[i]-ma)*(b[i]-mb);va+=(a[i]-ma)**2;vb+=(b[i]-mb)**2}return{c,va,vb,n}}
const out={};
for(const t of T){const r=B[t].rows,c=r.map(x=>x.c),L=c.at(-1);
 const ds=[...ret(r).keys()].slice(-126);const m=ret(r);
 const a=ds.map(d=>m.get(d)),s=ds.map(d=>spyR.get(d));const cv=cov(a,s);
 const sma200=c.length>=200?c.slice(-200).reduce((s,x)=>s+x)/200:null;const e21=ema(c,21);
 const adv=r.slice(-20).reduce((s,x)=>s+x.v*x.c,0)/20;
 out[t]={asof:r.at(-1).d,close:f(L),atr14:f(atr(r)),atrPct:f(atr(r)/L*100),rsi14:f(rsi(c),1),ema21:f(e21),pctFrom21ema:f((L/e21-1)*100,1),sma200:sma200&&f(sma200),pctFrom200sma:sma200&&f((L/sma200-1)*100,1),pct1m:f((L/c.at(-22)-1)*100,1),pct1w:f((L/c.at(-6)-1)*100,1),beta126:f(cv.c/cv.vb),betaN:cv.n,bars:c.length,adv20usdM:f(adv/1e6,0),hi52:f(Math.max(...c.slice(-252))),pctFromHi:f((L/Math.max(...c.slice(-252))-1)*100,1)}}
fs.writeFileSync('metrics.json',JSON.stringify(out,null,1));
console.table(out);
