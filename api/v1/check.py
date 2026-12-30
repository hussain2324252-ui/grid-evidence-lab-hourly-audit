"""Offline checks for a static public research release. Python 3.9 or later."""
from pathlib import Path
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP
import csv,json
p=Path(__file__).parent
def read(k):return json.loads((p/(k+'.json')).read_text(encoding='utf8'))
def require(b):
    if not b: raise ValueError('Check published data and source versions')
a=read('index')
require(all((p/k).is_file() for k in a['files']+a['checks']))
rows=list(csv.DictReader((p/'examples.csv').open()))
def time(s):return datetime.strptime(s,'%Y-%m-%dT%H:%M:%SZ')
require(len(rows)==48)
for rec in read('clock')['examples']:
    sub=[r for r in rows if r['area']==rec['area']]
    require(len(sub)==len({r['target_utc'] for r in sub})==24)
    for r in sub:
        for field,h in [('ordinal_utc',25),('utc24_utc',24)]:
            require((time(r['target_utc'])-time(r[field])).total_seconds()==h*3600)
    scores=[]
    for field in ('forecast','ordinal','utc24'):
        s=sum(abs(int(x['target_mw'])-int(x[field+'_mw'])) for x in sub)
        require(s==rec[field+'_abs_sum'])
        scores.append(s)
    require(scores[1]>scores[0]>scores[2])
    print(rec['area'],'MAE for forecast, ordinal and 24 elapsed hours',*[f'{s/24:.2f}' for s in scores])
h=read('history')
for dimension in ('by_year','by_area'):
    for field in ('opposite','complete'):
        require(sum(x[field] for x in h[dimension])==h[field])
b=read('peaks')
require(b['matched']==len(b['rows'])==7)
for r in b['rows']:
    require(r['reported_day']==r['peak_date'])
    require((D(r['peak_obs_mw'])/1000).quantize(D('0.1'),rounding=ROUND_HALF_UP)==D(r['reported_gw']))
require(read('prior')['rows']==504)
print('Two worked comparisons, seven rounded peak labels and aggregate totals agree.')
