import fs from 'node:fs';
const key=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8').match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0',Accept:'application/json'};
const r=await fetch('https://api.traderdaddy.pro/api/v1/earnings?days=45',{headers:H});const j=await r.json().catch(()=>null);
console.log(r.status,j&&j.events&&j.events.length);
for(const e of (j?.events||[]).filter(e=>['TSLA','TSM','INTC'].includes(e.symbol)))console.log(JSON.stringify({s:e.symbol,date:e.date,time:e.time,est:e.dateEstimated}));
