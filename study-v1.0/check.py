"""Recompute the original peak comparisons and adjacent forecast substitutions.
Python 3.9+. Run with python3 check.py energy.csv. No installed packages, API or network needed.
The end-date and start-date comparisons use one common set of complete interior UTC dates.
"""
import csv, hashlib, io, json, sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

DIGEST = '3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a'
HOUR = timedelta(hours=1)
start = datetime(2025, 8, 1, tzinfo=timezone.utc)
days = [start + timedelta(days=n) for n in range(61)]
areas = ('CISO','PJM','AECI')

def require(test, message):
    if not test: raise ValueError(message)

def load(path):
    raw = Path(path).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==DIGEST, 'The CSV does not match the frozen input.')
    reader=csv.reader(io.StringIO(raw.decode('utf-8')))
    require(next(reader)==['region','hour_ending_utc','actual_mw','forecast_mw'],'Unexpected columns')
    rows={a:{} for a in areas}
    for a,t,d,f in reader:
        utc=datetime.fromisoformat(t.replace('Z','+00:00'))
        require(utc not in rows[a], 'Duplicate area and timestamp')
        rows[a][utc]=(int(d), int(f))
    full={day+i*HOUR for day in days for i in range(24)}
    require(all(set(r)==full for r in rows.values()),'Missing or extra timestamps')
    return rows

def compare(m,day,offset=0):
    # A day defined by interval END contains endings 00–23. A day defined by
    # interval START contains endings 01–23 plus next-day midnight.
    keys = [day + i*HOUR for i in range(offset,24+offset)]
    def maximum(index):
        highest=max(m[t][index] for t in keys)
        when=[t for t in keys if m[t][index]==highest]
        return min(when),len(when)
    demand,nd=maximum(0)
    forecast,nf=maximum(1)
    actual=m[demand][0]
    base=actual-m[demand][1]
    alt=m[forecast][0]-m[forecast][1]
    out=dict(demand_peak_end=demand.isoformat(),forecast_peak_end=forecast.isoformat(),demand_peak_ties=nd-1,forecast_peak_ties=nf-1,
             same_hour=int(demand==forecast),gap_at_demand_peak=base,gap_at_forecast_peak=alt,peak_flip=int(base*alt<0))
    for label,dt in [('earlier',-HOUR),('later',HOUR)]:
        # Keep a day only if all 24 rows could be shifted, irrespective of where the peak falls.
        if all(t+dt in m for t in keys):
            error=actual-m[demand+dt][1]
            out[label+'_gap']=error
            out[label+'_flip']=int(base*error<0)
            out[label+'_zero']=int(error==0 or base==0)
            out[label+'_sum_abs']=sum(abs(m[t][0]-m[t+dt][1]) for t in keys)
    out['base_sum_abs']=sum(abs(m[t][0]-m[t][1]) for t in keys)
    if 'earlier_flip' in out and 'later_flip' in out:
        out['either']=int(bool(out['earlier_flip'] or out['later_flip']))
        out['both']=out['earlier_flip']*out['later_flip']
    return out

def stats(dayrows):
    result={'n':len(dayrows)}
    for k in ['demand_peak_ties','forecast_peak_ties','same_hour','peak_flip','earlier_flip','later_flip','earlier_zero','later_zero','either','both']:
        n=[r[k] for r in dayrows if k in r]
        result[k]=sum(n)
        if k.endswith('flip') or k=='either': result[k+'_n']=len(n)
    for k in ['base','earlier','later']:
        counts=[r[k+'_sum_abs'] for r in dayrows if k+'_sum_abs' in r]
        result[k+'_mae']=sum(counts)/(24*len(counts))
    return result

def run(raw, destination=None):
    rows=load(raw)
    table={}
    detailed=[]
    for group,dates,offset in [('end_date',days,0), ('end_date_interior',days[1:-1],0),('start_date_interior',days[1:-1],1)]:
        records={a:[dict(area=a,day=d.date().isoformat(),group=group,**compare(rows[a],d,offset)) for d in dates] for a in areas}
        allrows=[d for group_rows in records.values() for d in group_rows]
        detailed+=allrows
        table[group]={a:stats(v) for a,v in {**records,'ALL':allrows}.items()}
    report=table['end_date']['ALL']
    require((report['n'],report['peak_flip'],report['earlier_flip'],report['later_flip'])==(183,48,37,42),'Failed reproduction')
    require((report['earlier_flip_n'],report['later_flip_n'])==(180,180),'Unexpected boundaries')
    for day,a in [('2025-08-22','CISO'),('2025-08-09','AECI'),('2025-08-05','PJM')]:
        case=next(r for r in detailed if r['day']==day and r['area']==a)
        t=datetime.fromisoformat(case['demand_peak_end'])
        f=datetime.fromisoformat(case['forecast_peak_end'])
        table[a+'_example']=dict(day=day,peak=t.hour,peak_pair=rows[a][t],forecast_peak=f.hour,forecast_peak_pair=rows[a][f],prev_forecast=rows[a][t-HOUR][1],next_forecast=rows[a][t+HOUR][1])
    if destination:
        with Path(destination).open('w',newline='') as dest:
            w=csv.DictWriter(dest,fieldnames=list(dict.fromkeys(k for r in detailed for k in r)))
            w.writeheader();w.writerows(detailed)
    return table

if __name__=='__main__':
    print(json.dumps(run(sys.argv[1] if len(sys.argv)>1 else 'energy.csv',sys.argv[2] if len(sys.argv)>2 else None),indent=2))
