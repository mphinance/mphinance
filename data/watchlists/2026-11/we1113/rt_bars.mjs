import fs from 'node:fs';
const out={};
for(const t of ['TSLA','TSM','INTC','SPY','XLY','SMH']){
 const r=await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${t}?range=2y&interval=1d`,{headers:{'User-Agent':'Mozilla/5.0'}});
 const j=await r.json();const x=j.chart?.result?.[0];if(!x){out[t]={error:1};continue}
 const q=x.indicators.quote[0];
 out[t]=x.timestamp.map((ts,i)=>({d:new Date(ts*1000).toLocaleDateString('en-CA',{timeZone:'America/New_York'}),h:q.high[i],l:q.low[i],c:q.close[i],v:q.volume[i]})).filter(r=>r.c!=null);
}
fs.writeFileSync('rt_bars.json',JSON.stringify(out));
function atr(r,n=14){const tr=r.map((x,i)=>i?Math.max(x.h-x.l,Math.abs(x.h-r[i-1].c),Math.abs(x.l-r[i-1].c)):x.h-x.l);let a=tr.slice(1,n+1).reduce((s,x)=>s+x)/n;for(let i=n+1;i<tr.length;i++)a=(a*(n-1)+tr[i])/n;return a}
const ret=r=>{const m=new Map();for(let i=1;i<r.length;i++)m.set(r[i].d,r[i].c/r[i-1].c-1);return m};
function corr(a,b){const ma=ret(a),mb=ret(b);const ds=[...ma.keys()].filter(d=>mb.has(d)).slice(-126);const x=ds.map(d=>ma.get(d)),y=ds.map(d=>mb.get(d));const n=x.length,mx=x.reduce((s,v)=>s+v)/n,my=y.reduce((s,v)=>s+v)/n;let c=0,vx=0,vy=0;for(let i=0;i<n;i++){c+=(x[i]-mx)*(y[i]-my);vx+=(x[i]-mx)**2;vy+=(y[i]-my)**2}return c/Math.sqrt(vx*vy)}
for(const t of ['TSLA','TSM','INTC']){const r=out[t];console.log(t,r.length,'ATR',atr(r).toFixed(2),'pct',(atr(r)/r.at(-1).c*100).toFixed(2));console.log(JSON.stringify(r.slice(-12)));
 const c=r.map(x=>x.c);console.log(' 20d low/high',Math.min(...r.slice(-20).map(x=>x.l)),Math.max(...r.slice(-20).map(x=>x.h)),'60d hi',Math.max(...r.slice(-60).map(x=>x.h)))}
console.log('corr TSM-INTC',corr(out.TSM,out.INTC).toFixed(2),'TSLA-TSM',corr(out.TSLA,out.TSM).toFixed(2),'TSLA-INTC',corr(out.TSLA,out.INTC).toFixed(2),'TSM-SMH',corr(out.TSM,out.SMH).toFixed(2));
