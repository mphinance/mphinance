import fs from 'node:fs';
const R='/home/mph/mphinance/.claude/skills/stock-recap/';
const T=['AMD','IWM','META','MSTR','MU','RGA','SMH','SNDK','URBN','SPCX','GLW','MRNA'];
const med=a=>{a=a.filter(Number.isFinite).sort((x,y)=>x-y);if(!a.length)return null;const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2};
const sc={};const unscored={};
for(const d of fs.readdirSync(R+'runs')){const p=R+'runs/'+d+'/scored.json';if(!fs.existsSync(p))continue;const j=JSON.parse(fs.readFileSync(p));
 for(const k of j.picks||[]) if(T.includes(k.ticker)) (sc[k.ticker]??=[]).push({run:d,legs:k.legCount,fwd:k.fwdPct,spy:k.spyPct,ex:k.excessPct,entry:k.entryDate,exit:k.exitDate});}
const hist={};
for(const f of fs.readdirSync(R+'history').filter(x=>/^\d{4}.*\.json$/.test(x))){const j=JSON.parse(fs.readFileSync(R+'history/'+f));
 for(const t of j.shortlist||[]) if(T.includes(t)) (hist[t]??=[]).push(j.date);}
const res={};
for(const t of T){const s=sc[t]||[];const ex=s.map(x=>x.ex);
 res[t]={shortlistDates:(hist[t]||[]).length,datesList:hist[t]||[],scored:s.length,beatSpy:ex.filter(x=>x>0).length,medExcess:med(ex)==null?null:Math.round(med(ex)*100)/100,medFwd:med(s.map(x=>x.fwd))==null?null:Math.round(med(s.map(x=>x.fwd))*100)/100,last3:s.slice(-3).map(x=>`${x.entry}:${x.fwd?.toFixed(1)}%/spy${x.spy?.toFixed(1)}%/ex${x.ex?.toFixed(1)}`)}}
fs.writeFileSync('prior.json',JSON.stringify({res,scored:sc},null,1));
for(const t of T)console.log(t,JSON.stringify({...res[t],datesList:res[t].datesList.slice(-4)}));
