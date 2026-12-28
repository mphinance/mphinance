import fs from 'node:fs';
const key=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8').match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0'};
const T="AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN".split(' ');
const seen={};
for(const q of ['earnings?days=120','earnings?from=2026-11-06&to=2027-02-28','earnings?start=2026-11-06&end=2027-02-28','earnings?week=next','earnings?week=2026-11-09','earnings?week=2026-11-16','earnings?days=14&offset=7']){
  const r=await fetch('https://api.traderdaddy.pro/api/v1/'+q,{headers:H});const j=await r.json().catch(()=>null);
  const ev=(j?.events||[]).filter(e=>T.includes(e.symbol));
  console.log(q,r.status,j?.dateFrom,j?.dateTo,j?.totalEvents,j?.source, ev.length, j?.error||'');
  for(const e of ev) seen[e.symbol+e.date]={s:e.symbol,date:e.date,time:e.time,est:e.dateEstimated,src:e.timeSource};
}
console.log(JSON.stringify(Object.values(seen).sort((a,b)=>a.date.localeCompare(b.date))));
