/* Grid Evidence Lab • MIT • Standalone ISNE comparison. Node.js 20+. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const gz = require('node:zlib');
const grid = require('./grid-checks.cjs');
const storage = new Set(['BAT','PS','OES','UES']);
const known = new Set('COL NG NUC OIL WAT PS SUN SNB WND WNB BAT OES UES GEO OTH UNK'.split(' '));
const timeFmt = new Intl.DateTimeFormat('sv-SE',{
  timeZone:'America/New_York',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23'
});
function demand(condition,why){if(!condition)throw Error(why)}
function local(t){return timeFmt.format(new Date(t))}
function hour(t){
  const n=Date.parse(t);
  demand(/^\d{4}-\d\d-\d\dT\d\d:00:00Z$/.test(t)&&Number.isFinite(n)&&new Date(n).toISOString()===t.replace('Z','.000Z'),'Bad UTC hour');
  return n;
}
function numeric(v){
  if(v===null)return null;
  demand(typeof v==='number'||(typeof v==='string'&&/^-?\d+(?:\.\d+)?$/.test(v)),'Expected a numeric reading or a null');
  demand(Number.isFinite(Number(v)),'Nonfinite number');return Number(v);
}
function series(){
  const byRegion=new Map(), at=new Map();
  function add(code,t,v){
    if(!byRegion.has(code))byRegion.set(code,[]);
    if(!at.has(t))at.set(t,new Map());
    demand(!at.get(t).has(code),'Duplicate hour and series');
    const actual=numeric(v);
    at.get(t).set(code,actual);
    // Signed generation is valid. Feed validated data to the generic revision comparator.
    byRegion.get(code).push({region:code,t,actual,forecast:null});
  }
  return {byRegion,at,add};
}
function parse(d){
  const out=series();
  if(d.format==='EIA930-Balance'){
    demand(d.area==='ISNE'&&Array.isArray(d.rows)&&d.rows.length,'Expected an ISNE extract');
    for(const row of d.rows){
      const h=hour(row.t);
      demand(local(h-1).slice(0,10)===row.day,'Inconsistent EIA data date');
      out.add('NET',row.t,row.net);
      for(const [code,val] of Object.entries(row.fuels)){
        demand(known.has(code),'Unknown fuel code '+code);out.add(code,row.t,val);
      }
    }
    demand(typeof d.capture==='string' && d.capture.endsWith('Z') && Number.isFinite(Date.parse(d.capture)),'Expected a dated UTC capture');
    out.capture=d.capture;out.format=d.format;return out;
  }
  // An array contains every page from one fixed EIA API v2 hourly query.
  const pages=Array.isArray(d)?d:[d];
  demand(pages.length&&pages[0]?.response,'No API pages');
  const expected=Number(pages[0].response.total);
  demand(Number.isSafeInteger(expected)&&expected>0,'Missing or empty API total');
  let count=0;
  for(const p of pages){
    const r=p.response;
    demand(r&&Number(r.total)===expected&&Array.isArray(r.data)&&r.data.length,'Inconsistent or empty page');
    if(r.frequency!==undefined)demand(r.frequency==='hourly','UTC hourly data required');
    for(const row of r.data){
      demand(row.respondent==='ISNE'&&known.has(row.fueltype),'Expected ISNE and a known fuel');
      demand(/^(megawatthours|mwh)$/i.test(row['value-units']||''),'Expected megawatthours');
      const t=row.period+':00:00Z';hour(t);
      out.add(row.fueltype,t,row.value);count++;
    }
  }
  demand(count===expected,'Partial or repeated API response');
  out.format='EIA-v2-fuel';return out;
}
function fuelTotal(values){
  let sum=0,n=0;
  for(const [k,v] of values)if(!storage.has(k)&&k!=='NET'&&v!==null){sum+=v;n++}
  return n?sum:null;
}
function inspect(src){
  const clocks=new Map(),unresolved=[],gaps=[];
  const ends=Array.from(src.at.keys()).sort();
  for(let i=0;i<ends.length;i++){
    const t=ends[i],v=src.at.get(t),label=local(t);
    if(i&&hour(t)-hour(ends[i-1])>3600000)gaps.push([ends[i-1],t]);
    if(!clocks.has(label))clocks.set(label,[]);
    clocks.get(label).push({utc:t,nonStorageReported:fuelTotal(v),gas:v.get('NG')??null});
    if((src.format==='EIA930-Balance'&&v.get('NET')===null)||!(fuelTotal(v)>0)||[...v.values()].includes(null))unresolved.push(t);
  }
  return {hours:ends.length,unresolved,gaps,repeatedClocks:[...clocks].filter(([,v])=>v.length>1)};
}
function worklist(a,b,A,B){
  const prev=new Set(A.unresolved), pending=new Set(B.unresolved);
  // A disappearing key stays unresolved. Its absence is never a resolution.
  const carry=A.unresolved.filter(t=>!b.at.has(t));
  const recovered=[...prev].filter(t=>b.at.has(t)&&!pending.has(t));
  const work={carryFromMissingKeys:carry,stillUnresolved:[...prev].filter(t=>pending.has(t)),
    resolvedOnSharedHours:recovered,newlyUnresolved:[...pending].filter(t=>!prev.has(t)),
    nextKeys:[...new Set([...pending,...carry])].sort()};
  if(a.capture&&b.capture){
    demand(Date.parse(a.capture)<=Date.parse(b.capture),'Put the earlier capture first');
    const old=(t,end)=>Date.parse(end)-hour(t)>72*3600000;
    work.initialOlderThan72h=A.unresolved.filter(t=>old(t,a.capture));
    work.recoveredOutsideInitial72h=recovered.filter(t=>old(t,a.capture));
    work.nextOlderThan72h=work.nextKeys.filter(t=>old(t,b.capture));
  }
  return work;
}
function compare(left,right){
  const a=parse(left),b=parse(right);
  demand(a.format===b.format,'Use the same product and unit on both sides');
  const common=[...a.at.keys()].filter(t=>b.at.has(t));
  demand(common.length>0,'No common hours');
  const changed=grid.revisions(a,b).filter(r=>a.at.has(r.t)&&b.at.has(r.t)).map(r=>({
    utc:r.t,series:r.region,before:r.actualA,after:r.actualB,
    type:r.actualA===null&&r.actualB===null?'missing marker changed':r.actualA===null?'newly reported':r.actualB===null?'no longer reported':'revised'
  }));
  const netFilled=changed.filter(r=>r.series==='NET'&&r.before===null&&r.after!==null);
  const A=inspect(a),B=inspect(b);
  return {product:a.format,units:a.format==='EIA930-Balance'?'MW':'MWh',common:common.length,
    onlyA:a.at.size-common.length,onlyB:b.at.size-common.length,netFilled,
    changedCommonHours:new Set(changed.map(r=>r.utc)).size,changed,A,B,worklist:worklist(a,b,A,B)};
}
function read(f){
  const b=fs.readFileSync(f);return JSON.parse((f.endsWith('.gz')?gz.gunzipSync(b):b).toString('utf8'));
}
module.exports={read,compare,parse,inspect,fuelTotal};
if(require.main===module){
  const args=process.argv.slice(2);
  demand(args.length===0||args.length===2,'Supply two saved files, or no arguments for the example');
  const pair=args.length?args:['A.json','B.json'].map(n=>path.join(__dirname,n));
  console.log(JSON.stringify(compare(...pair.map(read)),null,2));
}
