import fs from 'node:fs';
const out={};
for(const t of 'AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN'.split(' ')){
 try{const r=await fetch(`https://cdn.cboe.com/api/global/delayed_quotes/options/${t}.json`,{headers:{'User-Agent':'Mozilla/5.0'}});
 if(!r.ok){out[t]={status:r.status};continue}
 const j=await r.json();const o=j.data.options;
 // soonest expiries within ~2 weeks and ~5 weeks
 let oi=0,vol=0,n=0,oi30=0;const spot=j.data.current_price;
 const ex=s=>{const m=s.match(/(\d{2})(\d{2})(\d{2})([CP])(\d{8})/);return{d:`20${m[1]}-${m[2]}-${m[3]}`,cp:m[4],k:+m[5]/1000}};
 let near=[];
 for(const x of o){const e=ex(x.option.slice(x.option.search(/\d{6}[CP]\d{8}/)));if(e.d<='2026-11-27'&&Math.abs(e.k/spot-1)<0.10){oi+=x.open_interest;vol+=x.volume;n++;
   if(e.d<='2026-11-20'&&Math.abs(e.k/spot-1)<0.03&&x.bid>0)near.push((x.ask-x.bid)/((x.ask+x.bid)/2))}}
 near.sort((a,b)=>a-b);
 out[t]={spot,contractsWithin10pct_to1127:n,oi,vol,medSpreadPctATM:near.length?Math.round(near[Math.floor(near.length/2)]*1000)/10:null,nATMquoted:near.length,asof:j.timestamp};
 }catch(e){out[t]={err:e.message}}
}
fs.writeFileSync('option_liquidity.json',JSON.stringify(out,null,1));console.table(out);
