"""Reproduce the daily forecast peak window study, using Python 3.10+ without dependencies."""
import argparse
import csv
import gzip
import hashlib
import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from functools import lru_cache
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = json.loads((HERE / 'files.json').read_text(encoding='utf-8'))
EXTRACT_HASH = 'b73c8c0f10455df4a44681a6567a79adbbc0aa2530edeb59c695d9bf4017b202'
PREVIOUS = set('AZPS PSCO FPL IPCO NWMT NEVP PNM NYIS PGE SC ERCO SCL'.split())
FIRST = '2025-07-01'
LAST = '2026-11-30'

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()

@lru_cache(maxsize=32768)
def stamp(s):
    if s.endswith('Z'):
        return datetime.fromisoformat(s[:-1])
    return datetime.strptime(s, '%m/%d/%Y %I:%M:%S %p')

@lru_cache(maxsize=2048)
def local_date(value):
    return datetime.strptime(value,'%m/%d/%Y').date().isoformat() if '/' in value else value

def number(s):
    return int((s or '0').replace(',', ''))

def source_rows(path, revised):
    if path.is_file():
        if digest(path) != EXTRACT_HASH and not revised:
            raise ValueError('Extract differs. Inspect the edition before using --revised.')
        with gzip.open(path, 'rt', newline='', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            if next(reader) != 'part,source_line,area,date,hour,utc,forecast,demand,imputed'.split(','):
                raise ValueError('Unexpected extract fields')
            yield from reader
        return
    for part in SOURCES:
        p = path / part['file']
        if digest(p) != part['sha256'] and not revised:
            raise ValueError(f'{p} differs. Inspect the edition before using --revised.')
        with p.open(encoding='utf-8-sig', newline='') as f:
            data = csv.DictReader(f)
            def norm(s):
                return re.sub('[^a-z0-9]+','',s.lower())
            columns = {norm(s):s for s in data.fieldnames}
            def key(*names):
                for name in names:
                    if norm(name) in columns:
                        return columns[norm(name)]
                raise ValueError(f'Check {p} for a change in {names}')
            area = key('balancing authority','balancing authority code')
            date = key('data date')
            hour = key('hour number','hour','hour ending')
            utc = key('utc time at end of hour','utc time at end of hour (utc)')
            forecast = key('demand forecast (mw)')
            demand = key('demand (mw)')
            flag = key('imputed demand (mw)','demand (mw) (imputed)','demand imputed (mw)')
            for line,r in enumerate(data, 2):
                value = r[date].strip()
                local = local_date(value)
                if FIRST <= local <= LAST:
                    yield (part['id'],line,r[area],local,r[hour],r[utc],r[forecast],r[demand],int(bool(r[flag].strip())))

def classify(d, f):
    threshold = max(f)
    h = f.index(threshold)
    top = max(d)
    missed = d[h] < threshold < top
    nearest = min((abs(i-h) for i,x in enumerate(d) if x > threshold),default=None)
    caught = missed and nearest <= 1
    return h, threshold, missed, caught, nearest

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,help='Frozen f14.csv.gz or folder of three EIA Balance CSVs')
    parser.add_argument('--revised',action='store_true',help='Permit different hashes and write a separate result')
    parser.add_argument('--out',type=Path,help='Write area array to a new file')
    opts=parser.parse_args()
    seen=set()
    counts=defaultdict(Counter)
    examples={}
    summary=Counter()
    for (area,date), group in groupby(source_rows(opts.source,opts.revised),key=lambda r:(r[2],r[3])):
        if not FIRST <= date <= LAST:
            continue
        if (area,date) in seen:
            raise ValueError('Split area-day group. Regroup records by area and local date.')
        seen.add((area,date))
        rows=sorted(group,key=lambda r:int(r[4]))
        tally=counts[area]
        summary['rows']+=len(rows)
        if [int(r[4]) for r in rows] != list(range(1,25)):
            summary['clock']+=1
            continue
        times=[stamp(r[5]) for r in rows]
        if any(b-a!=timedelta(hours=1) for a,b in zip(times,times[1:])):
            summary['interval']+=1
            continue
        f=[number(r[6]) for r in rows]
        d=[number(r[7]) for r in rows]
        if min(d+f)<=0:
            summary['values']+=1
            continue
        if any(int(r[8])!=0 for r in rows):
            summary['flags']+=1
            continue
        if d.count(max(d))!=1 or f.count(max(f))!=1:
            summary['ties']+=1
            continue
        if len(set(r[0] for r in rows))!=1:
            raise ValueError('Mixed source parts for one date')
        h,peak,missed,caught,nearest=classify(d,f)
        bounded=all(y<=2*x and x<=2*y for x,y in zip(f,d))
        tally.update(days=1,missed=int(missed),caught=int(caught))
        summary.update(days=1,missed=int(missed),caught=int(caught),exceeded=int(max(d)>peak),
                       equal_then_exceeded=int(d[h]==peak<max(d)))
        if bounded:
            summary.update(bounded=1,bounded_missed=int(missed),bounded_caught=int(caught))
        if missed:
            summary['within_two']+=int(nearest<=2)
            summary['within_three']+=int(nearest<=3)
            if min(peak-d[h],max(d)-peak)*100>=peak:
                summary['both_1pct']+=1
                summary['both_1pct_caught']+=int(caught)
        # One illustrative miss per area, favoring a large minimum margin on both sides.
        score=(int(missed),int(bounded),min(peak-d[h],max(d)-peak))
        if area not in examples or score>examples[area][0]:
            examples[area]=(score,dict(date=date,part=int(rows[0][0]),lines=[int(r[1]) for r in rows],
                                  utc=[t.isoformat()+'Z' for t in times],demand=d,forecast=f))
    result=[dict(area=a,**counts[a],example=examples[a][1]) for a in sorted(examples)]
    summary=dict(summary)
    summary.update(candidates=len(seen),codes=len(counts),retained_codes=len(result),
                   no_eligible_days=sorted(set(counts)-set(examples)))
    for k in ('days','missed','caught'):
        summary['outside_12_'+k]=sum(r[k] for r in result if r['area'] not in PREVIOUS)
    print(json.dumps(dict(summary),indent=2,sort_keys=True))
    if opts.out:
        with opts.out.open('x',encoding='utf-8') as fh:
            fh.write(json.dumps(result,separators=(',',':'))+'\n')
    elif not opts.revised:
        if result != json.loads((HERE/'areas.json').read_text(encoding='utf-8')):
            raise ValueError('Result differs from areas.json')
        print('All counts and illustrative hours agree with areas.json.')

if __name__=='__main__':
    main()
