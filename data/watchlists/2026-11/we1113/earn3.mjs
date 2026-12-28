import fs from 'node:fs';
const UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0'};
let r=await fetch('https://fc.yahoo.com',{headers:UA});
const ck=(r.headers.getSetCookie?.()||[]).map(c=>c.split(';')[0]).join('; ');
const crumb=await (await fetch('https://query1.finance.yahoo.com/v1/test/getcrumb',{headers:{...UA,Cookie:ck}})).text();
console.log('crumb',crumb.slice(0,20));
const out={};
for(const t of ['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA']){
  const j=await (await fetch(`https://query1.finance.yahoo.com/v10/finance/quoteSummary/${t}?modules=calendarEvents&crumb=${encodeURIComponent(crumb)}`,{headers:{...UA,Cookie:ck}})).json();
  const ce=j.quoteSummary?.result?.[0]?.calendarEvents;
  out[t]=ce?{earn:ce.earnings?.earningsDate?.map(x=>new Date(x.raw*1000).toISOString().slice(0,10)),}:{err:JSON.stringify(j.quoteSummary?.error)};
}
fs.writeFileSync('yahoo_earnings.json',JSON.stringify(out,null,1));console.log(JSON.stringify(out));
