import fs from 'node:fs';
const R='/home/mph/mphinance/.claude/skills/stock-recap/';
const T="AMD CRWV MU NVDA RIOT APP ALAB DELL GLXY INTC LRCX SMCI TSLA TSM WOLF IONQ SPCX MRNA APLD CHPT IREN KOD RGTI RIVN".split(' ');
const med=a=>{a=a.filter(Number.isFinite).sort((x,y)=>x-y);if(!a.length)return null;const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2};
const r2=x=>x==null?null:Math.round(x*100)/100;
const all=[];
for(const d of fs.readdirSync(R+'runs')){const p=R+'runs/'+d+'/scored.json';if(!fs.existsSync(p))continue;const j=JSON.parse(fs.readFileSync(p));for(const k of j.picks||[])all.push(k)}
// dedupe same run+ticker
console.log('scored picks',all.length);
for(const L of [2,3,4]){const s=all.filter(k=>L===4?k.legCount>=4:k.legCount===L);console.log(`legs ${L}${L===4?'+':''}: n=${s.length} beatSPY=${r2(s.filter(k=>k.excessPct>0).length/s.length*100)}% medExcess=${r2(med(s.map(k=>k.excessPct)))} medFwd=${r2(med(s.map(k=>k.fwdPct)))}`)}
const s=all;console.log(`all: n=${s.length} beatSPY=${r2(s.filter(k=>k.excessPct>0).length/s.length*100)}% medExcess=${r2(med(s.map(k=>k.excessPct)))}`);
const hist={};
for(const f of fs.readdirSync(R+'history').filter(x=>/^\d{4}.*\.json$/.test(x))){const j=JSON.parse(fs.readFileSync(R+'history/'+f));for(const t of j.shortlist||[]){const n=typeof t==='string'?t:t.ticker;if(T.includes(n))(hist[n]??=[]).push(j.date)}}
const out={};
for(const t of T){const p=all.filter(k=>k.ticker===t);const ex=p.map(k=>k.excessPct);
 out[t]={shortlistDays:(hist[t]||[]).length,lastSeen:(hist[t]||[]).slice(-3),scored:p.length,beatSpy:ex.filter(x=>x>0).length,medExcess:r2(med(ex)),medFwd:r2(med(p.map(k=>k.fwdPct))),picks:p.map(k=>`${k.entryDate}:${r2(k.fwdPct)}/spy${r2(k.spyPct)}/ex${r2(k.excessPct)}`)}}
fs.writeFileSync('prior.json',JSON.stringify(out,null,1));
for(const t of T)console.log(t,out[t].shortlistDays,'scored',out[t].scored,'beat',out[t].beatSpy,'medEx',out[t].medExcess,out[t].picks.slice(-5).join(' | '));
