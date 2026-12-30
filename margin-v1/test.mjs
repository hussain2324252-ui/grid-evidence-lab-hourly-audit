// Run with node margin-v1/test.mjs. Requires Python 3 and the frozen CSV.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {mkdirSync, copyFileSync, mkdtempSync, readFileSync, rmSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {runInNewContext} from 'node:vm'

const here = path => new URL(path, import.meta.url)
const mod = {exports:{}}
runInNewContext(readFileSync(here('engine.js'), 'utf8'), {module:mod}, {filename:'engine.js'})
const engine = mod.exports
const csvFile = here('../study-v1.0/energy.csv')
const raw = readFileSync(csvFile)
const hash = input => createHash('sha256').update(input).digest('hex')
assert.equal(hash(raw), engine.sha)
const grids = engine.parse(raw.toString('utf8'), true)
assert.deepEqual([...grids.keys()].sort(), ['AECI','CISO','PJM'])

// Run the downloadable checker against the very same archive, without reading JS results.
function reference() {
  const dir = mkdtempSync(join(tmpdir(), 'margin-test-'))
  try {
    mkdirSync(join(dir,'margin-v1'))
    mkdirSync(join(dir,'study-v1.0'))
    copyFileSync(here('check.py'), join(dir,'margin-v1','check.py'))
    copyFileSync(csvFile, join(dir,'study-v1.0','energy.csv'))
    const run = (...args) => JSON.parse(execFileSync('python3', ['-B', ...args], {cwd:join(dir,"margin-v1"), encoding:'utf8'}))
    const all = run('-c', [
      'import json, check',
      'data = check.read_archive()',
      'print(json.dumps([check.evaluate(data, p, 500) for p in range(50,101)]))'
    ].join('\n'))
    assert.deepEqual(run('check.py','--custom-mw','500','--json'), all[40])
    return all
  } finally { rmSync(dir, {recursive:true, force:true}) }
}

function verifyScore(rows, mw, expected, label) {
  const got = engine.score(rows, mw)
  assert.deepEqual(Object.keys(got).sort(), Object.keys(expected).sort(), label)
  for(const [key, value] of Object.entries(expected)) {
    if(key === 'coverage_pct') assert.ok(Math.abs(got[key] - value) < 1e-10, label + ' coverage')
    else assert.equal(got[key], value, label + ' ' + key)
  }
  assert.equal(got.absorbed_mwh + got.residual_mwh, rows.reduce((v,r) => v + r.gap, 0), label)
  assert.equal(got.absorbed_mwh + got.unused_mwh, mw * rows.length, label)
}

function verifyExport(s) {
  const lines = engine.csv(s).split('\r\n')
  assert.equal(lines.pop(),'')
  assert.equal(lines.shift(),'version,input_sha256,source,region,hour_ending_utc,actual_mw,forecast_mw,positive_gap_mw,period,rule,buffer_mw,covered_gap_mw,residual_mw,unused_mw,exceeded')
  assert.equal(lines.length, s.rows.length)
  lines.forEach((line,i) => {
    const row = s.rows[i]
    const g = Math.max(row.actual - row.forecast, 0)
    const detail = i < s.cut ? ['calibration', s.method, '', '', '', '', ''] :
      ['test', s.method, s.mw, Math.min(g,s.mw), Math.max(g-s.mw,0), Math.max(s.mw-g,0), Number(g>s.mw)]
    assert.equal(line, ['1.0', s.hash, s.local ? 'local' : 'EIA930', s.area, row.end, row.actual, row.forecast, g, ...detail].join(','), 'export line '+(i+2))
  })
}

// The released CSV must also agree with the JS engine, including its rounding and row order.
const table = readFileSync(here('percentiles-v1.csv'), 'ascii').split('\n')
assert.equal(table.pop(),'')
assert.equal(table.shift(),'region,august_2025_percentile,rank_of_744,buffer_mw,september_2025_hours,covered_hours,exceeded_hours,coverage_pct,max_residual_mw,residual_mwh,longest_run_hours,unused_mwh')
assert.equal(table.length,153)
const oracle = reference()
assert.equal(oracle.length,51)
for(const [area,rows] of grids) {
  assert.equal(rows.length,1464)
  const train = rows.slice(0,744), test = rows.slice(744)
  assert.equal(train.at(-1).end, '2025-08-31T23:00:00Z')
  assert.equal(test[0].end, '2025-09-01T00:00:00Z')
  let previous = -1
  for(let p=50;p<=100;p++) {
    const ref = oracle[p-50]
    assert.equal(ref.sha256, engine.sha)
    assert.equal(ref.percentile,p)
    const expected = ref.areas[area]
    const mw = engine.rankBuffer(train, p)
    assert.ok(mw >= previous)
    const index = (p-50)*3+['CISO','PJM','AECI'].indexOf(area)
    const result = engine.score(test,mw)
    assert.equal(table[index], [area,p,Math.ceil(train.length*p/100),mw,test.length,
      test.length-result.exceeded_hours,result.exceeded_hours,result.coverage_pct.toFixed(6),
      result.max_residual_mw,result.residual_mwh,result.longest_run_hours,result.unused_mwh].join(','))
    previous = mw
    for(const [rule, buffer] of [['calibrated',mw],['fixed',500],['zero',0]]) {
      verifyScore(test, buffer, expected[rule], [area,p,rule].join(' '))
    }
    if(p===90) verifyExport({rows, cut:744, area, mw, local:false, hash:engine.sha, method:'P90'})
  }
}

// Four complete days across leap day. The test begins with a tie and includes a run across midnight.
const header = 'region,hour_ending_utc,actual_mw,forecast_mw'
function fixture(hours=96) {
  return [header, ...Array.from({length:hours}, (_,i) => {
    const end = new Date(Date.UTC(2024,1,28,i)).toISOString().replace('.000Z','Z')
    const actual = i===0 ? 0 : i===1 ? 1000000 : i===70 ? 11 : i===71 ? 13 : i===72 ? 12 : 10
    return ['LAB_1',end,actual,i===0 ? 1000000 : 0].join(',')
  })].join('\r\n')+'\r\n'
}
const csv = fixture()
const sample = engine.parse('\uFEFF'+csv).get('LAB_1')
assert.equal(sample.length,96)
assert.equal(sample[0].gap,0)
assert.equal(engine.rankBuffer(sample.slice(0,48), 90), 10)
assert.equal(engine.rankBuffer(sample.slice(0,48), 100), 1000000)
assert.equal(engine.rankBuffer(sample.slice(0,2), 50), 0)
assert.equal(engine.rankBuffer(sample.slice(0,2), 51), 1000000)
verifyScore(sample.slice(48),10,{buffer_mw:10, exceeded_hours:3, coverage_pct:93.75,
  residual_mwh:6,max_residual_mw:3,unused_mwh:0,longest_run_hours:3,absorbed_mwh:480},'local')
assert.equal(engine.score(sample,1000000).longest_run_hours,0)
assert.equal(engine.score(sample.slice(1),0).longest_run_hours,95)
assert.equal(engine.parse(fixture(1488)).get('LAB_1').length,1488)
verifyExport({rows:sample, cut:48, area:'LAB_1', mw:10, method:'fixed', local:true, hash:hash(csv)})
for(const val of [-1,0.5,1000001,NaN,Infinity,'10']) assert.throws(() => engine.score(sample,val))
for(const val of [49,101,50.5,NaN,Infinity,'90']) assert.throws(() => engine.rankBuffer(sample,val))
assert.throws(() => engine.rankBuffer([],90))
assert.throws(() => engine.score([],0))
assert.throws(() => engine.parse(csv,true))
for(const invalid of ['', fixture(72), fixture(95), fixture(97), fixture(1512),
  csv.replace(header,header.toUpperCase()), csv.replace('LAB_1','OTHER'),
  csv.replace('LAB_1','=1+2'), csv.replace('LAB_1','lab'), csv.replace('LAB_1','A'.repeat(17)),
  csv.replace('T00:', 'T01:'), csv.replace('T01:', 'T00:'), csv.replace('T02:', 'T03:'),
  csv.replace('T02:', 'T01:'), csv.replace('T02:', 'T02:30:'), csv.replace('Z,','+00:00,'),
  csv.replace('02-29','02-30'), csv.replace('T02:', 'T24:'),
  ...['-1','1.25','1e2','1000001','','=1+2','1,0','NaN'].map(v => csv.replace(',0,1000000',','+v+',1000000'))
]) assert.throws(() => engine.parse(invalid))
console.log('Margin Lab passed 153 grid × percentile comparisons against Python, fixed and zero baselines, CSV imports, boundaries, and hourly exports.')
