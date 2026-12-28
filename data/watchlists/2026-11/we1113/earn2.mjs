import fs from 'node:fs';
const key=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8').match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0',Accept:'application/json'};
const T=['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA'];
for(const q of ['earnings?week=next','earnings?from=2026-11-09&to=2026-11-13','earnings?dateFrom=2026-11-09&dateTo=2026-11-13','earnings?date=2026-11-09']){
  const r=await fetch('https://api.traderdaddy.pro/api/v1/'+q,{headers:H});
  const j=await r.json().catch(()=>null);
  console.log(q,r.status,j&&j.dateFrom,j&&j.dateTo,j&&j.events&&j.events.length, JSON.stringify(j&&j.events&&j.events.filter(e=>T.includes(e.symbol)).map(e=>[e.symbol,e.date,e.time])));
}
