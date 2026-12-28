import fs from 'node:fs';
const key=fs.readFileSync('/home/mph/mphinance/.env_td_api','utf8').match(/td_live_[A-Za-z0-9]+/)[0];
const H={'X-API-Key':key,'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) Chrome/124.0'};
const T="AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN".split(' ');
const out={};
for(const q of ['earnings?days=120','earnings?days=60']){
  const r=await fetch('https://api.traderdaddy.pro/api/v1/'+q,{headers:H});const j=await r.json().catch(()=>null);
  const arr=Array.isArray(j)?j:(j?.events||j?.earnings||[]);
  console.log(q,r.status,Array.isArray(j),Object.keys(j||{}).slice(0,6),arr.length,arr[0]&&JSON.stringify(arr[0]));
  out[q]=arr.filter(e=>T.includes(e.s||e.symbol));
}
fs.writeFileSync('earnings.json',JSON.stringify(out,null,1));
for(const e of out['earnings?days=120']) console.log(JSON.stringify(e));
