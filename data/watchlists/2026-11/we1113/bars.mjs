import fs from 'node:fs';
const T=['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA','SPY'];
const out={};
for(const t of T){
  const r=await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${t}?range=2y&interval=1d`,{headers:{'User-Agent':'Mozilla/5.0'}});
  const j=await r.json(); const x=j.chart?.result?.[0];
  if(!x){out[t]={error:JSON.stringify(j.chart?.error)};continue;}
  const q=x.indicators.quote[0];
  out[t]={rows:x.timestamp.map((ts,i)=>({d:new Date(ts*1000).toLocaleDateString('en-CA',{timeZone:'America/New_York'}),h:q.high[i],l:q.low[i],c:q.close[i],v:q.volume[i]})).filter(r=>r.c!=null)};
}
fs.writeFileSync('bars.json',JSON.stringify(out));
for(const t of T) console.log(t,out[t].error||out[t].rows.length, out[t].rows?.slice(-1)[0]?.d, out[t].rows?.slice(-1)[0]?.c);
