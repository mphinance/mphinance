import fs from 'node:fs';
const key=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8').match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0'};
const T="AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN".split(' ');
const r=await fetch('https://api.traderdaddy.pro/api/v1/earnings?date_from=2026-09-01&date_to=2027-02-28',{headers:H});const j=await r.json().catch(()=>null);
console.log(r.status,j?.dateFrom,j?.dateTo,j?.totalEvents,j?.source,j?.error||'');
const ev=(j?.events||[]).filter(e=>T.includes(e.symbol)).map(e=>({s:e.symbol,date:e.date,time:e.time,est:e.dateEstimated,src:e.timeSource}));
fs.writeFileSync('earnings.json',JSON.stringify(ev,null,1));
for(const t of T) console.log(t,JSON.stringify(ev.filter(e=>e.s===t).map(e=>e.date+' '+e.time+(e.est?' est':''))));
