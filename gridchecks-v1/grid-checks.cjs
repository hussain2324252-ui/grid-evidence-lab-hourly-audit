/* MIT License

Copyright (c) 2027 Grid Evidence Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
Run: node grid-checks.cjs [hourly.csv] [revised.csv]
CSV: region,t,actual,forecast with UTC interval ends (YYYY-MM-DDTHH:00:00Z).
One record per physical line. Use nonnegative MW, leave missing values blank.
No input: run fixtures. With input: run data checks and per-region summaries.
Comparisons use historical lagged demand without proof of availability at issue.
Stress scenario is hypothetical. Hourly deficits are not measured outages.
*/
function GridChecks(){
  const HOUR = 3600000
  const iso = ms => new Date(ms).toISOString().replace('.000Z','Z')
  const valid = n => Number.isFinite(n) && n>=0 && n<=1e9
  const key = row => row.region + '/' + row.t
  const fields = line => {
    const out = []
    let value='', quoted=false, ended=false
    for(let i=0;i<line.length;i++){
      const c=line[i]
      if(quoted && c==='"' && line[i+1]==='"'){value+='"'; i++}
      else if(c==='"' && quoted){quoted=false;ended=true}
      else if(c===',' && !quoted){out.push(value.trim()); value=''; ended=false}
      else if(c==='"' && !value.trim() && !ended){quoted=true; value=''}
      else if(c==='"' || (ended&&c.trim()))return null
      else value+=c
    }
    return quoted?null:out.concat(value.trim())
  }
  function parseCSV(raw){
    if(raw.length>6*1024*1024)throw Error('Use a CSV smaller than 6 MB.')
    const lines=raw.replace(/^\uFEFF/,'').split(/\r\n|\n|\r/)
    if(lines.length>60002)throw Error('Choose a file with at most 60,000 data lines.')
    const headers=fields(lines.shift())?.map(x=>x.toLowerCase())
    const cols=['region','t','actual','forecast'].map(k=>headers?.indexOf(k)??-1)
    if(!headers || cols.includes(-1) || new Set(headers).size!==headers.length)
      throw Error('Use four unique headers: region,t,actual,forecast. Download the example CSV for a template.')
    const number=s=>!s?null:/^\d+(?:\.\d+)?$/.test(s)?Number(s):NaN
    const rows=[]
    lines.forEach((s,i)=>{
      if(!s.trim())return
      const cells=fields(s), line=i+2
      if(!cells || cells.length!==headers.length){ rows.push({line,broken:true});return }
      const [region,t,a,f]=cols.map(n=>cells[n])
      rows.push({region:region.toUpperCase(),t,actual:number(a),forecast:number(f),line})
    })
    if(rows.length>60000)throw Error('Limit the CSV to 60,000 data lines.')
    if(!rows.length)throw Error('No data rows. Use the example CSV to check the file format.')
    return rows
  }
  function inspect(rows){
    const groups=new Map(), issues=[]
    let duplicates=0, malformed=0
    const issue=(r,reason)=>issues.push({line:r.line,region:r.region||null,t:r.t||null,reason})
    rows.forEach((row,i)=>{
      const r={line:i+1,...row}
      if(r.broken || !/^[A-Z][A-Z0-9._-]{0,15}$/.test(r.region||'')){
        malformed++;issue({line:r.line},r.broken?'Invalid CSV row':'Invalid region');return
      }
      const ms=Date.parse(r.t)
      if(!/^\d{4}-\d\d-\d\dT\d\d:00:00Z$/.test(r.t) || !Number.isFinite(ms) || iso(ms)!==r.t){
        malformed++; issue({line:r.line,region:r.region},'Invalid UTC hour ending');return
      }
      for(const field of ['actual','forecast']){
        if(!valid(r[field])){
          issue(r,(r[field]==null?'Missing ':'Invalid ')+field+' MW')
          r[field]=null
        }
      }
      if(!groups.has(r.region))groups.set(r.region,new Map())
      const g=groups.get(r.region)
      if(g.has(r.t)){
        if(g.get(r.t)!==null){issue(g.get(r.t),'Duplicate hour · excluded');duplicates++}
        duplicates++;issue(r,'Duplicate hour · excluded')
        g.set(r.t,null)
      }else g.set(r.t,r)
    })
    let gaps=0
    const byRegion=new Map()
    for(const [region,group] of groups){
      const times=[...group.keys()].sort()
      const series=[]
      let prior
      for(const t of times){
        const d=Date.parse(t)
        if(prior!=null && d-prior>HOUR){
          const n=(d-prior)/HOUR-1
          gaps+=n
          issue({region,t:iso(prior+HOUR),line:null},n+' absent hour'+(n===1?'':'s')+' before '+t)
        }
        prior=d
        if(group.get(t))series.push(group.get(t))
      }
      byRegion.set(region,series)
    }
    return {byRegion,issues,duplicates,malformed,gaps,count:rows.length}
  }
  function revisions(a,b){
    const changes=[]
    for(const region of new Set([...a.byRegion.keys(),...b.byRegion.keys()])){
      const before=new Map((a.byRegion.get(region)||[]).map(r=>[r.t,r]))
      const after=new Map((b.byRegion.get(region)||[]).map(r=>[r.t,r]))
      const times=new Set([...before.keys(),...after.keys()])
      for(const t of [...times].sort()){
        const x=before.get(t), y=after.get(t)
        if(!x || !y || x.actual!==y.actual || x.forecast!==y.forecast)
          changes.push({region,t,status:!x?'Only in B':!y?'Only in A':'Changed',actualA:x?.actual??null,actualB:y?.actual??null,forecastA:x?.forecast??null,forecastB:y?.forecast??null})
      }
    }
    return changes
  }
  function metrics(rows,field='forecast'){
    const n=rows.length
    if(!n)return null
    let total=0, abs=0, sq=0
    for(const r of rows){
      const e=r[field]-r.actual
      total+=e; abs+=Math.abs(e); sq+=e*e
    }
    return {n,mae:abs/n,rmse:Math.sqrt(sq/n),bias:total/n}
  }
  function audit(rows){
    const paired=rows.filter(r=>valid(r.actual)&&valid(r.forecast)).map(r=>({...r,error:r.forecast-r.actual}))
    const peak=field=>paired.reduce((p,r)=>!p || r[field]>p[field]?r:p,null)
    return {metrics:metrics(paired),actualPeak:peak('actual'),forecastPeak:peak('forecast'),rows:paired}
  }
  function compare(rows,history=rows){
    const lookup=new Map(history.map(r=>[key(r),r.actual]))
    const shared=[]
    for(const r of rows){
      const lag=h=>lookup.get(r.region+'/'+iso(Date.parse(r.t)-h*HOUR))
      const day=lag(24),week=lag(168)
      if([day,week,r.forecast,r.actual].every(valid))shared.push({...r,day,week})
    }
    return {forecast:metrics(shared),day:metrics(shared,'day'),week:metrics(shared,'week'),rows:shared}
  }
  function risk(rows,{reserve=10,outage=12,growth=5}={}){
    if(![reserve,outage,growth].every(x=>Number.isFinite(x)&&x>=0&&x<=100))throw Error('Percentages must be between 0 and 100.')
    const available=rows.filter(r=>valid(r.actual))
    const peak=available.reduce((max,r)=>Math.max(max,r.actual),0)
    const capacity=peak*(1+reserve/100)*(1-outage/100)
    let energy=0,shortHours=0,worst=0
    const result=available.map(r=>{
      const load=r.actual*(1+growth/100)
      const shortfall=Math.max(0,load-capacity)
      if(shortfall>1e-7){energy+=shortfall; shortHours++; worst=Math.max(worst,shortfall)}
      return {...r,load,capacity,shortfall}
    })
    return {reserve,outage,growth,peak,capacity,shortHours,energy,worst,rows:result}
  }
  function tests(){
    const sample=(h,a,f)=>({region:'TEST',t:iso(Date.UTC(2025,0,1,h)),actual:a,forecast:f})
    const pair=[sample(0,40,52),sample(1,51,46)]
    const list=[
      ['Signed errors','Forecast minus actual. Positive means overforecast.',()=>audit(pair).metrics.bias===3.5],
      ['Two peaks','Peak demand and peak forecast can occur at different hours.',()=>audit(pair).actualPeak.error===-5&&audit(pair).forecastPeak.error===12],
      ['Tied peaks','The first matching hour in sorted data wins a tie.',()=>audit([pair[0],sample(1,40,22)]).actualPeak.t===pair[0].t],
      ['Missing vs zero','A value of zero is a reading. A blank is missing.',()=>audit([sample(0,0,4),sample(1,null,9)]).metrics.mae===4],
      ['Repeated hour','Both rows with an identical region and timestamp are excluded.',()=>inspect([...pair,pair[0]]).byRegion.get('TEST').length===1],
      ['Skipped hour','A two-hour jump leaves exactly one unobserved hour.',()=>inspect([pair[0],sample(2,32,28)]).gaps===1],
      ['UTC validation','An impossible calendar date must be rejected.',()=>inspect([{...pair[0],t:'2025-02-30T00:00:00Z'}]).malformed===1],
      ['Version change','A revision to one forecast changes exactly one paired record.',()=>revisions(inspect(pair),inspect([pair[0],sample(1,51,47)])).length===1],
      ['Common hours','Missing lagged data removes a row from all three methods.',()=>compare([pair[0],sample(144,70,20),sample(168,72,65)]).week.mae===32&&compare(pair).forecast===null],
      ['Region boundaries','A neighboring region cannot supply a missing lag.',()=>compare([{...pair[0],region:'OTHER'},sample(144,70,20),sample(168,72,65)]).day===null],
      ['Energy units','Two one-hour deficits of 10 MW total 20 MWh.',()=>risk([sample(0,100,95),sample(1,100,98)],{reserve:0,outage:10,growth:0}).energy===20],
      ['CSV import','Empty cells stay missing and quoted numerals parse as MW.',()=>parseCSV('region,t,actual,forecast\nTEST,2025-01-01T00:00:00Z,,"4"')[0].forecast===4]
    ]
    return list.map(([name,rule,test])=>{let pass=false;try{pass=!!test()}catch(e){}return {name,rule,pass}})
  }
  return {parseCSV,inspect,revisions,metrics,audit,compare,risk,tests}
}
const checks = GridChecks()
module.exports = checks
if (require.main === module) {
  const fs = require('node:fs')
  const read = path => checks.inspect(checks.parseCSV(fs.readFileSync(path,'utf8')))
  const tests = checks.tests()
  const report = {tests}
  if (tests.some(x=>!x.pass)) process.exitCode = 1
  if (process.argv[2]) {
    const a=read(process.argv[2])
    report.issues=a.issues
    const summary=({rows,...metrics})=>({...metrics,hours:rows.length})
    report.regions=Array.from(a.byRegion,([region,rows])=>({region,
      audit:summary(checks.audit(rows)), comparison:summary(checks.compare(rows)),
      scenario:summary(checks.risk(rows))}))
    if(process.argv[3]){
      const b=read(process.argv[3])
      report.secondIssues=b.issues
      report.changes=checks.revisions(a,b)
    }
  }
  console.log(JSON.stringify(report,null,2))
}
