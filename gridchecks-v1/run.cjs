'use strict'
const fs = require('node:fs')
const assert = require('node:assert/strict')
const crypto = require('node:crypto')
const G = require('./grid-checks.cjs')
const sha = path => crypto.createHash('sha256').update(fs.readFileSync(path)).digest('hex')
const tests = G.tests()
assert.equal(tests.length, 12)
assert(tests.every(t => t.pass))
assert.equal(sha('grid-checks.cjs'), 'b591d550a799fa21d1620f755e4bfcad0300f3b9c2c2cebdc0288a1b5799f9f5')
assert.equal(sha('hourly.csv'), 'dd73165a219822a59050492df94b4db2c692b478b42ad573609401907ade6a9b')
function read(name) {
  const x = G.inspect(G.parseCSV(fs.readFileSync(name,'utf8')))
  assert.equal(x.count,5784)
  assert.equal(x.issues.length,0)
  return x
}
function daily(data) {
  const result = {days:0,tied:0,eligible:0,reversed:0,regions:{}}
  for (const [region, rows] of [...data.byRegion.entries()].sort(([a],[b])=>a.localeCompare(b))) {
    const group = result.regions[region] = {eligible:0,reversed:0}
    const days = new Map()
    for (const r of rows) {
      const day = r.t.slice(0,10)
      if(!days.has(day)) days.set(day,[])
      days.get(day).push(r)
    }
    for (const records of days.values()) {
      assert.equal(records.length,24)
      const {actualPeak:a,forecastPeak:f,rows:valid} = G.audit(records)
      assert.equal(valid.length,24)
      result.days++
      if (valid.filter(r=>r.actual===a.actual).length>1 || valid.filter(r=>r.forecast===f.forecast).length>1) {
        result.tied++
        continue
      }
      group.eligible++
      result.eligible++
      if (a.error * f.error < 0) { group.reversed++; result.reversed++ }
    }
  }
  return result
}
const original = read('hourly.csv')
const benchmark = daily(original)
assert.deepEqual([benchmark.days,benchmark.tied,benchmark.eligible,benchmark.reversed],[241,1,240,63])
const report={schema:'gridshift-audit-1.1',localSelfTests:tests.length,inputs:{'hourly.csv':sha('hourly.csv'),'grid-checks.cjs':sha('grid-checks.cjs')},benchmark}
if (process.argv.includes('--full')) {
  const names = ['gridstatus-end.csv','gridstatus-start.csv','pudl-old.csv','pudl.csv']
  const [end,start,old,latest] = names.map(name=>{report.inputs[name]=sha(name); return read(name)})
  assert.deepEqual(G.revisions(original,end),[])
  assert.deepEqual(G.revisions(original,latest),[])
  assert.deepEqual(daily(latest), benchmark)
  assert.deepEqual(daily(end), benchmark)
  const control = G.revisions(original,start)
  const count = status=>control.filter(r=>r.status===status).length
  assert.deepEqual([count('Changed'),count('Only in A'),count('Only in B')],[5780,4,4])
  report.gridstatus = {version:'0.38.0',endLabelMismatches:0,deliberateStartLabel:{overlapChanged:5780,missing:4,extra:4}}
  const delta = G.revisions(old,latest)
  assert.equal(delta.length,65)
  assert(delta.every(x=>x.status==='Changed'&&x.region==='AECI'&&x.actualB===x.actualA+1&&x.forecastB===x.forecastA))
  const zeros=delta.filter(x=>x.actualA===x.forecastA).map(x=>x.t)
  assert.equal(zeros.length,4)
  const historic = daily(old)
  const lines=delta.map(x=>[x.region,x.t,x.actualA,x.actualB,x.forecastA,x.forecastA-x.actualA,x.forecastB-x.actualB].join(','))
  const changes = ['region,utc_hour_end,old_demand_MW,new_demand_MW,forecast_MW,old_error_MW,new_error_MW',...lines].join('\n')+'\n'
  if(process.argv.includes('--write-diff')) fs.writeFileSync('delta.csv',changes)
  else assert.equal(fs.readFileSync('delta.csv','utf8'),changes)
  report.pudl={older:'v2025.11.0',newer:'v2026.12.0',newerVsEiaMismatches:0,changedHours:delta.length,
    changedForecasts:0,region:'AECI',changeMW:1,exactToUnderforecast:zeros,olderBenchmark:historic,deltaSHA256:sha('delta.csv')}
}
console.log(JSON.stringify(report,null,2))
