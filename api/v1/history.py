"""10 warm seasons, fixed panel of the seven regions named in EIA's October 2026 article."""
import sys, hashlib, csv, gzip, json
from pathlib import Path
from collections import Counter
import pandas as pd
import numpy as np
root=Path(__file__).parent
inp=root/'seven_regions.csv.gz'
areas=['CISO','ERCO','ISNE','MISO','NYIS','PJM','SWPP']
if len(sys.argv)>1:
 file=Path(sys.argv[1])
 assert hashlib.sha256(file.read_bytes()).hexdigest()=='9db6f3fdaecf19d4b08502eae907352f57c6593d87e530a1df70b23cf7e6533f'
 a=pd.read_parquet(file,columns=['balancing_authority_code_eia','datetime_utc','demand_reported_mwh','demand_forecast_mwh'],filters=[('balancing_authority_code_eia','in',areas)])
 a.columns=['region','end','load','forecast']
 a=a[(a.end.dt.year.between(2017,2026)) & a.end.dt.month.between(6,9)].sort_values(['region','end'])
 assert not a.duplicated(['region','end']).any()
 a.to_csv(inp,index=False,date_format='%Y-%m-%dT%H:%M',compression={'method':'gzip','mtime':0},float_format='%.10g')
a=pd.read_csv(inp,parse_dates=['end']);assert not a.duplicated(['region','end']).any()
a=a[(a.load>0)&(a.forecast>0)].copy()
a['day']=a.end.dt.strftime('%Y-%m-%d')
a['year']=a.end.dt.year
keys=['region','year','day']
sizes=a.groupby(keys).size();ok=a.groupby(keys)['load'].transform('size').eq(24)
a=a[ok].sort_values(['region','end']).reset_index(drop=True)
assert a.groupby(keys).size().eq(24).all()
def peak(col,tag):
 g=a.groupby(keys)[col]
 tied=a[a[col]==g.transform('max')]
 t=tied.sort_values(['end']).drop_duplicates(keys,keep='first').set_index(keys)
 x=t[['end','load','forecast']].copy();x['gap']=x.load-x.forecast
 x['ties']=tied.groupby(keys).size()
 return x.add_prefix(tag)
d=peak('load','load_peak_').join(peak('forecast','fc_peak_'))
d['different']=d.load_peak_end!=d.fc_peak_end
d['reversed']=(d.load_peak_gap*d.fc_peak_gap)<0
d['zero_touch']=(d.load_peak_gap*d.fc_peak_gap)==0
d['unique']=(d.load_peak_ties==1)&(d.fc_peak_ties==1)
d['unique_reversed']=d['unique']&d['reversed']
d['one_hour_miss_mw']=d.load_peak_load-d.fc_peak_load
d.to_csv(root/'days.csv',float_format='%.10g')
assert (d.one_hour_miss_mw>=0).all()
for k in [['region','year'],['region'],['year']]:
 g=d.groupby(k).agg(complete=('different','size'),changed_hour=('different','sum'),opposite=('reversed','sum'),zero_touch=('zero_touch','sum'),no_ties=('unique','sum'),opposite_no_ties=('unique_reversed','sum'))
 g.to_csv(root/('_'.join(k)+'.csv'))
print('Included',len(d),'of 8540. Different hours',d.different.sum(),'strict reversals',d.reversed.sum(),'zeros',d.zero_touch.sum(),'unique peaks',d.unique.sum(),'strict reversals if unique',d.unique_reversed.sum())
print(g)
print('Most recent:',d[d.reversed & d.unique].tail(2).to_string())
