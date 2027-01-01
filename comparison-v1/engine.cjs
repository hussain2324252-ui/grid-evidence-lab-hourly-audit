'use strict';
const $=id=>document.getElementById(id);
function el(tag,txt){let e=document.createElement(tag);if(txt!=null)e.textContent=txt;return e}
function svg(tag,attrs={},txt){let node=document.createElementNS('http://www.w3.org/2000/svg',tag);for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);if(txt!=null)node.textContent=txt;return node}
function options(id,choices,selected){let s=$(id);s.replaceChildren();for(const [k,v] of choices){const n=el('option',v);n.value=k;s.append(n)}s.value=selected}
function rows(id,data){const target=$(id);target.replaceChildren();for(const record of data){const tr=el('tr');for(const v of record)tr.append(el('td',v));target.append(tr)}}
function fmt(v,d=0){return v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})}
const signed=(v,d=0)=>(v>0?'+':v<0?'−':'')+fmt(Math.abs(v),d);
function dl(name,records){const link=el('a');link.download=name;link.href=URL.createObjectURL(new Blob([records.map(row=>row.join(',')).join('\r\n')+'\r\n'],{type:'text/csv'}));document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(link.href),1000)}
function explain(suggestions,answer){
 const go=()=>{const q=$('query').value.toLowerCase().trim();$('answer').textContent=answer(q)};
 $('ask').onclick=go;$('query').onkeydown=e=>{if(e.key==='Enter')go()};
 for(const q of suggestions){let b=el('button',q);b.onclick=()=>{$('query').value=q;go()};$('prompts').append(b)}
}
function peak(d,f,r=1){
 if(d.length!==24||f.length!==24||[...d,...f].some(v=>!Number.isFinite(v)||v<=0)||!Number.isInteger(r)||r<0||r>23)throw Error('Use 24 positive pairs.');
 const F=Math.max(...f),D=Math.max(...d),h=f.indexOf(F),k=d.indexOf(D);
 if(f.lastIndexOf(F)!==h||d.lastIndexOf(D)!==k)throw Error('Tied maximum');
 const lo=Math.max(0,h-r),hi=Math.min(23,h+r),w=Math.max(...d.slice(lo,hi+1)),j=d.indexOf(w,lo);
 return {F,h,j,k,lo,hi,gaps:[d[h]-F,w-F,D-F]};
}
function daily(raw){
 const lines=raw.trim().split(/\r?\n/),a=new Map(),codes=['AECI','CISO','CPLE','CPLW','DUK','PJM'];
 if(lines.shift()!=='area,period_utc,demand,forecast'||!lines.length||lines.length>288)throw Error('Unknown file');
 for(const line of lines){
  const [code,time,y,z,...ex]=line.split(',');
  if(!codes.includes(code)||!/^20\d\d-\d\d-\d\dT(?:[01]\d|2[0-3])$/.test(time)||ex.length||new Date(time+':00:00Z').toISOString().slice(0,13)!==time)throw Error('Unknown observation');
  const date=time.slice(0,10),h=Number(time.slice(-2));
  if(!a.has(date))a.set(date,new Map());const group=a.get(date);
  if(!group.has(code))group.set(code,new Map());const b=group.get(code);
  if(b.has(h))throw Error('Duplicate');
  b.set(h,[y,z].map(v=>/^\d+(?:\.\d+)?$/.test(v)&&Number(v)>0&&Number(v)<1e8?Number(v):null));
 }
 if(a.size>2)throw Error('Unexpected date count');
 const res=[];
 for(const date of [...a.keys()].sort().reverse())for(const code of codes){
  const b=a.get(date).get(code)||new Map(),pairs=Array.from({length:24},(_,i)=>b.get(i)).filter(t=>t&&t.every(v=>v!=null));
  let p=null;if(pairs.length===24){try{p=peak(pairs.map(t=>t[0]),pairs.map(t=>t[1]),1)}catch{}}
  res.push([date,code,pairs.length,...(p?[String(p.h).padStart(2,'0'),...p.gaps.map(v=>signed(v,Number.isInteger(v)?0:2))]:['Hold','—','—',pairs.length<24?'Incomplete':'Tied peak'])]);
 }
 return res;
}
function compare(a,b){
 const label=(x,y)=>x===0||y===0?'Tie':Math.sign(x)===Math.sign(y)?'Same order':'Reversal';
 const m=label(a.minutesAll-b.minutesAll,a.minutesNormal-b.minutesNormal);
 const f=label(a.countAll-b.countAll,a.countNormal-b.countNormal);
 let joint=m==='Tie'||f==='Tie'?'Tie':m==='Reversal'?(f==='Reversal'?'Both':'Duration only'):(f==='Reversal'?'Frequency only':'Neither');
 return {m,f,joint};
}
if(typeof module!=='undefined')module.exports={peak,compare,daily};
