"""Cross-check published examples offline and optionally rebuild counts with SQLite."""
from datetime import datetime
import argparse, csv, gzip, json, sqlite3
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('extract', nargs='?', type=Path, help='Optional path to archived f14.csv.gz')
args = p.parse_args()
areas = json.loads(Path(__file__).with_name('areas.json').read_text(encoding='utf-8'))
expected, cases = {}, {}
for row in areas:
    a = row['area']
    x = row['example']
    if a in expected or any(len(x[k]) != 24 for k in ('utc','lines','demand','forecast')):
        raise ValueError(f'Bad example for {a}')
    expected[a] = (row['days'], row['missed'], row['caught'])
    for h,(t,line,d,f) in enumerate(zip(x['utc'],x['lines'],x['demand'],x['forecast']),1):
        instant = datetime.strptime(t,'%Y-%m-%dT%H:%M:%SZ')
        if h>1 and (instant-prev).total_seconds() != 3600:
            raise ValueError(f'Non-consecutive hour in {a}')
        prev = instant
        cases[(x['part'],line)] = (a,x['date'],h,instant,d,f,0)
    d, f = x['demand'], x['forecast']
    if not (min(d+f)>0 and d.count(max(d))==f.count(max(f))==1 and d[f.index(max(f))]<max(f)<max(d)):
        raise ValueError(f'Example lacks a strict reversal in {a}')
if len(cases) != 24*len(areas) or tuple(sum(v[i] for v in expected.values()) for i in range(3)) != (24513,1828,1102):
    raise ValueError('Check example lines or published totals.')
print('Verified', len(areas),'examples,',len(cases),'distinct lines, and the sums of all three columns.')
if not args.extract:
    raise SystemExit
def raw():
    with gzip.open(args.extract,'rt',encoding='utf-8-sig',newline='') as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            mdy,time,ap = r['utc'].split()
            m,d,y = map(int,mdy.split('/'))
            hr,mi,s = map(int,time.split(':'))
            if ap not in ('AM','PM') or mi or s:
                raise ValueError('Bad timestamp')
            at = datetime(y,m,d,hr%12+12*(ap=='PM'))
            row = (r['area'],r['date'],int(r['hour']),at,int(r['demand'] or 0),int(r['forecast'] or 0),int(r['imputed']))
            key = (int(r['part']),int(r['source_line']))
            if key in cases and cases.pop(key) != row:
                raise ValueError(f'Source mismatch at {key}')
            yield (*row[:3],at.toordinal()*24 + at.hour,*row[4:])
db = sqlite3.connect(':memory:')
db.execute('CREATE TABLE inputs(a TEXT, dt TEXT, h INT, u INT, d INT, f INT, flagged INT)')
db.executemany('INSERT INTO inputs VALUES(?,?,?,?,?,?,?)',raw())
if cases:
    raise ValueError('Source rows absent')
print('Source rows agreed. Recomputing counts with SQL.')
db.execute('CREATE INDEX by_day ON inputs(a,dt,h)')
query = """
WITH eligible AS (
  SELECT a,dt,MAX(d) AS top,MAX(f) AS threshold
  FROM inputs
  GROUP BY a,dt
  HAVING COUNT(*)=24 AND COUNT(DISTINCT h)=24 AND MIN(h)=1 AND MAX(h)=24
   AND MIN(u-h)=MAX(u-h) AND MIN(d)>0 AND MIN(f)>0 AND MAX(flagged)=0
), peaks AS (
  SELECT a,dt,top,threshold,
         MAX(CASE WHEN f=threshold THEN h END) AS center,
         MAX(CASE WHEN f=threshold THEN d END) AS fixed
  FROM inputs JOIN eligible USING(a,dt)
  GROUP BY a,dt
  HAVING SUM(f=threshold)=1 AND SUM(d=top)=1
), windows AS (
  SELECT a,dt,top,threshold,fixed,MAX(d) AS surrounding
  FROM inputs JOIN peaks USING(a,dt)
  WHERE h BETWEEN center-1 AND center+1
  GROUP BY a,dt
)
SELECT a,COUNT(*),SUM(fixed<threshold AND top>threshold),
       SUM(fixed<threshold AND surrounding>threshold)
FROM windows GROUP BY a
"""
observed = {a:(days,misses,caught) for a,days,misses,caught in db.execute(query)}
db.close()
if expected != observed:
    raise ValueError('SQLite did not reproduce area results')
print('Every area count agrees with the separate SQL calculation.')
