/*
Audit the frozen fixed-window sensitivity and exercise the lab's own browser engine offline.
Run under Node >=18 as node clock_probe.cjs energy.csv engine.js. Both inputs are local.
Run only with the verified source file, never with an arbitrary script.
*/
'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),assert=require('node:assert/strict'),vm=require('node:vm');
const source=fs.readFileSync(process.argv[2]||'energy.csv'),engine=fs.readFileSync(process.argv[3]||'engine.js');
const digest=buf=>crypto.createHash('sha256').update(buf).digest('hex');
assert.equal(digest(source),'3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a');
assert.equal(digest(engine),'73a3a213ff2bb0acbfbbe8c29baea4bd0281cd851cd63c629e1259e2e74c1cc9');
const context={TextEncoder};
vm.runInNewContext(engine.toString(),context);
const H=3600000, endConfig={actualBasis:'end',forecastBasis:'end'}, startConfig={actualBasis:'end',forecastBasis:'start'};
const map=new Map();
for(const line of source.toString().trimEnd().split(/\r?\n/).slice(1)){
 const [area,stamp,d,f]=line.split(','),time=Date.parse(stamp);
 map.set(area+'|'+time,{area,time,demand:+d,forecast:+f});
}
const subset=[...map.values()].filter(r=>r.time>=Date.UTC(2025,7,2)&&r.time<Date.UTC(2025,8,30));
assert.equal(subset.length,4248);
const input=(offset,mask=false,start=false)=>{
 const header='region,actual_time,forecast_time,actual_mw,forecast_mw';
 const shared='region,hour_ending_utc,actual_mw,forecast_mw';
 const rows=subset.map(({area,time,demand})=>{
  const orig=map.get(area+'|'+(time+offset*H));
  return [area,new Date(time).toISOString(),...(mask?[]:[new Date(orig.time-(start?H:0)).toISOString()]),demand,orig.forecast].join(',');
 });
 return [mask?shared:header,...rows].join('\n');
};
const result=[];
function test(description,data,conf,aligned,flags,unknown=0){
 const resultForInput=context.GridAudit.audit(data,conf);
 assert.equal(resultForInput.shared,data.startsWith('region,hour_ending_utc,'));
 const r=resultForInput.summary;
 assert.equal(r.rows,4248);
 assert.equal(r.aligned,aligned);
 assert.equal(r.oneHourShifts,flags);
 assert.equal(r.unknownBasis,unknown);
 if(!aligned)assert.equal(r.mae,null);
 assert.equal(r.invalidTimes+r.missingHours+r.duplicates+r.invalidValues+r.missingValues,0);
 result.push({test:description,rows:r.rows,aligned,oneHourShifts:flags,unknown,mae:r.mae});
}
test('same_utc_end',input(0),endConfig,4248,0);
test('same_interval_different_basis',input(0,false,true),startConfig,4248,0);
test('basis_unknown',input(0),{actualBasis:'end',forecastBasis:'unknown'},0,0,4248);
for(const shift of [-1,1]){
 test('separate_labels_'+shift,input(shift),endConfig,0,4248);
 test('shared_label_'+shift,input(shift,true),endConfig,4248,0);
}
console.log(JSON.stringify(result,null,2))
