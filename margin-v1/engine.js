'use strict'
// Margin Lab 1.0. All rows represent one complete UTC hour. Use integers for MW.
const MarginEngine = (() => {
  const sha='3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a'
  const header='region,hour_ending_utc,actual_mw,forecast_mw'
  const areas=['CISO','PJM','AECI']
  const demandPattern=/^(0|[1-9]\d{0,6})$/
  const stamp=/^(19|20)\d{2}-\d\d-\d\dT([01]\d|2[0-3]):00:00Z$/
  function parse(text,publicData=false) {
    const lines=text.replace(/^\uFEFF/,'').trimEnd().split(/\r?\n/)
    if(lines.shift()!==header) throw Error('Use the exact four column names in the sample CSV.')
    if(publicData ? lines.length!==4392 : lines.length<96 || lines.length>1488 || lines.length%24)
      throw Error('Include 4 to 62 complete UTC days, each with 24 hourly rows.')
    const groups=new Map()
    for(const [i,line] of lines.entries()) {
      const fields=line.split(','),[area,end,a,f]=fields
      const fail=msg=>{throw Error('Row '+(i+2)+'. '+msg)}
      if(fields.length!==4 || !/^[A-Z][A-Z0-9_]{0,15}$/.test(area)) fail('Use four plain columns and an uppercase area code.')
      if(publicData ? !areas.includes(area) : groups.size && !groups.has(area)) fail('Select one grid area per file.')
      if(!stamp.test(end) || !Number.isFinite(Date.parse(end)) || new Date(end).toISOString().replace('.000','')!==end) fail('Use a valid UTC hour ending, such as 2025-08-01T00:00:00Z.')
      if(![a,f].every(v=>demandPattern.test(v)&& +v<=1000000)) fail('Demand and forecast must both be whole numbers from 0 to 1,000,000 MW.')
      if(!groups.has(area)) groups.set(area,[])
      const rows=groups.get(area),prev=rows.at(-1)
      if(!prev && !end.endsWith('T00:00:00Z')) fail('Start with hour ending 00 UTC.')
      if(prev && Date.parse(end)-Date.parse(prev.end)!==3600000) fail('Keep consecutive UTC hours in order, without gaps or duplicates.')
      rows.push({end,actual:+a,forecast:+f,gap:Math.max(0,+a-f)})
    }
    if(publicData && (groups.size!==3 || [...groups.values()].some(r=>r.length!==1464 || r[0].end!=='2025-08-01T00:00:00Z'))) throw Error('Unexpected public archive dates or areas.')
    return groups
  }
  function rankBuffer(train,p) {
    if(!train.length || !Number.isInteger(p) || p<50 || p>100) throw Error('Use an integer percentile from 50 to 100.')
    const rank=Math.ceil(p*train.length/100)
    return train.map(r=>r.gap).sort((a,b)=>a-b)[rank-1]
  }
  function score(rows,mw) {
    if(!rows.length || !Number.isInteger(mw) || mw<0 || mw>1000000) throw Error('Enter a whole number from 0 to 1,000,000 MW.')
    let count=0,run=0,longest=0,sum=0,used=0,peak=0,unused=0
    for(const r of rows) {
      const within=Math.min(r.gap,mw),excess=r.gap-within
      used+=within
      sum+=excess
      unused+=mw-within
      if(excess>0){ count++;run++ } else run=0
      longest=Math.max(longest,run)
      peak=Math.max(peak,excess)
    }
    return {buffer_mw:mw,exceeded_hours:count,coverage_pct:100*(rows.length-count)/rows.length,
      residual_mwh:sum,max_residual_mw:peak,unused_mwh:unused,longest_run_hours:longest,absorbed_mwh:used}
  }
  function csv(s) {
    const {rows,cut,mw,area,method,hash,local}=s
    const lines=['version,input_sha256,source,region,hour_ending_utc,actual_mw,forecast_mw,positive_gap_mw,period,rule,buffer_mw,covered_gap_mw,residual_mw,unused_mw,exceeded']
    rows.forEach((r,i)=>{
      const within=Math.min(mw,r.gap)
      lines.push(['1.0',hash,local?'local':'EIA930',area,r.end,r.actual,r.forecast,r.gap,
        ...(i<cut?['calibration',method,'','','','','']:['test',method,mw,within,r.gap-within,mw-within,+(r.gap>mw)])].join(','))
    })
    return lines.join('\r\n')+'\r\n'
  }
  return {parse,rankBuffer,score,areas,sha,header,csv}
})()
if(typeof module!=='undefined') module.exports=MarginEngine
