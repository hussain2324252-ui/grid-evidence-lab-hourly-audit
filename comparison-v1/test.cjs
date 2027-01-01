const assert = require('node:assert/strict');
const fs = require('node:fs');
const {peak,compare,daily} = require('./engine.cjs');
const states = require('./states/states.json');
const areas = require('./forecast/areas.json');
const data = fs.readFileSync(__dirname+'/forecast/example.csv','utf8');
for(const [year,floor,expected] of [[2025,0,[220,106,84,812,3]],[2025,90,[16,13,3,88,0]],[2024,0,[207,66,112,839,1]],[2024,90,[26,4,9,97,0]]]){
 const A=states.filter(x=>x.year===year&&(!floor||x.coverage>=floor&&x.coverage<=100));
 const count=[0,0,0,0,0];
 for(const a of A)for(const b of A)if(a.code<b.code){
  const k=compare(a,b);assert.deepEqual(k,compare(b,a));
  count[['Duration only','Frequency only','Both','Neither','Tie'].indexOf(k.joint)]++;
 }
 assert.deepEqual(count,expected);
}
assert.equal(areas.length,55);
assert.deepEqual(['days','missed','caught'].map(k=>areas.reduce((s,a)=>s+a[k],0)),[24513,1828,1102]);
for(const {area,example:t} of areas){
 const p=peak(t.demand,t.forecast);
 assert.ok(p.gaps[0]<0&&p.gaps[2]>0,area);
 for(let i=0;i<24;i++){
  const q=peak(t.demand,t.forecast,i);
  const x=t.demand.filter((_,k)=>Math.abs(p.h-k)<=i);
  assert.equal(q.gaps[1],Math.max(...x)-p.F);
 }
 if(area==='DUK')assert.deepEqual(p.gaps,[-725,-425,2502]);
 if(area==='TVA')assert.deepEqual(p.gaps,[-937,334,494]);
}
const d=daily(data);assert.equal(d.length,12);assert.equal(d.filter(x=>x[3]==='Hold').length,1);
assert.deepEqual(d.find(t=>t[1]==='CISO').slice(3),['02','−194','−194','+553']);
assert.throws(()=>daily(data+data.split('\n')[1]+'\n'));
assert.throws(()=>peak(Array(24).fill(1),Array(24).fill(2)));
assert.throws(()=>peak([0],[]));
console.log('PASS 2,450 state pair-years, 90–100% coverage screens, 1,320 area/window tests, UTC results and rejection tests');
