import fs from 'node:fs';
const B=JSON.parse(fs.readFileSync('bars.json'));
const P=['AMD','IWM','META','MSTR','MU','SMH','SNDK','SPCX','GLW'];
const ret=t=>{const r=B[t].rows,m=new Map();for(let i=1;i<r.length;i++)m.set(r[i].d,r[i].c/r[i-1].c-1);return m};
const R=Object.fromEntries(P.map(t=>[t,ret(t)]));
const corr=(a,b)=>{const ds=[...R[a].keys()].filter(d=>R[b].has(d)).slice(-126);const x=ds.map(d=>R[a].get(d)),y=ds.map(d=>R[b].get(d));const n=x.length,mx=x.reduce((s,v)=>s+v)/n,my=y.reduce((s,v)=>s+v)/n;let c=0,vx=0,vy=0;for(let i=0;i<n;i++){c+=(x[i]-mx)*(y[i]-my);vx+=(x[i]-mx)**2;vy+=(y[i]-my)**2}return [c/Math.sqrt(vx*vy),n]};
const hits=[],all=[];
for(let i=0;i<P.length;i++)for(let j=i+1;j<P.length;j++){const [c,n]=corr(P[i],P[j]);all.push([P[i],P[j],+c.toFixed(2),n]);if(c>0.7)hits.push(`${P[i]}-${P[j]} ${c.toFixed(2)} (n=${n})`)}
fs.writeFileSync('corr.json',JSON.stringify({all,hits},null,1));console.log(hits.join('\n'));console.log(all.filter(a=>a[2]>0.6).map(a=>a.join(' ')).join('\n'));
