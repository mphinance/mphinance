import fs from 'node:fs';
const raw=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8');const key=raw.match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0',Accept:'application/json'};
const T=['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA'];
const res={};
for(const q of ['earnings?days=14','earnings?days=45']){
  const r=await fetch('https://api.traderdaddy.pro/api/v1/'+q,{headers:H});
  const j=await r.json().catch(()=>null);
  console.log(q,r.status,j&&j.dateFrom,j&&j.dateTo,j&&j.events&&j.events.length);
  if(j&&j.events){res[q]=j.events.filter(e=>T.includes(e.symbol)).map(e=>({s:e.symbol,date:e.date,time:e.time,est:e.dateEstimated,src:e.timeSource}));}
}
fs.writeFileSync('earnings.json',JSON.stringify(res,null,1));
console.log(JSON.stringify(res));
