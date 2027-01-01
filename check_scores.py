"""Read-only Gridshift comparison for a grid-demand-forecasting state directory.
Use python check_scores.py /path/to/live and optionally redirect stdout to JSON.
Requires Python 3.10+, pandas 2+, pyarrow and Node.js 20+. No network requests.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import pandas as pd

GRID = Path(__file__).with_name("grid-checks.cjs").resolve()
EXPECTED = "b591d550a799fa21d1620f755e4bfcad0300f3b9c2c2cebdc0288a1b5799f9f5"
CODES = {"CISO":"CAISO", "ERCO":"ERCOT", "NEVP":"NEVP", "PJM":"PJM", "PSCO":"PSCO", "SRP":"SRP"}
KEY = ["operator","time_utc"]
ENGINE = r"""
const g = require(process.argv[1]);
const raw = JSON.parse(require("node:fs").readFileSync(0,'utf8'));
const [a,b] = raw.map(rows => g.inspect(rows));
if (g.tests().some(t=>!t.pass)) throw Error('Gridshift fixture failed');
for (const v of [a,b]) {
  if(v.duplicates || v.malformed || v.issues.some(r=>!r.reason.includes('absent hour')))
    throw Error('Invalid paired input');
}
const summary = {};
for (const [region, rows] of a.byRegion){
  const fresh=b.byRegion.get(region);
  const x=g.audit(rows).metrics, y=g.audit(fresh).metrics;
  if (x.n!==y.n || x.n!==rows.length) throw Error('Metric support mismatch');
  summary[region]={n:x.n,as_scored_mae_mw:x.mae,snapshot_mae_mw:y.mae};
}
const delta=g.revisions(a,b);
process.stdout.write(JSON.stringify({summary,delta}));
"""
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def validate_keys(x):
    if x[KEY].isna().any().any() or x.duplicated(KEY).any():
        raise ValueError("Null, unknown or duplicate operator / UTC key")
    if not x.operator.isin(CODES.values()).all():
        raise ValueError("Operator outside the six-operator configuration")
    if not (x.time_utc==x.time_utc.dt.floor("h")).all():
        raise ValueError("Expected exact UTC hour endings")

def winner(s,o,a):
    diff=abs(s-a)-abs(o-a)
    return 'served' if diff<0 else 'operator' if diff>0 else 'tie'

def compare(log,demand):
    x=log[KEY+["actual","served_forecast","operator_forecast","scored_on"]].copy()
    if getattr(x.time_utc.dtype,"tz",None) is None:
        raise ValueError("Log time_utc should be timezone-aware")
    x["time_utc"]=x.time_utc.dt.tz_convert("UTC")
    if not x.actual.notna().equals(x.scored_on.notna()):
        raise ValueError("Inconsistent scoring markers")
    y=pd.DataFrame({"operator":demand["Balancing Authority"].map(CODES),
       "time_utc":pd.to_datetime(demand["UTC Time at End of Hour"],format="%m/%d/%Y %I:%M:%S %p",utc=True),
       "snapshot":demand["Demand (MW)"],"raw_op":demand["Demand Forecast (MW)"]})
    for f in (x,y):validate_keys(f)
    z=x.merge(y,on=KEY,how="left",validate="1:1",indicator=True).sort_values(KEY)
    scored=z.actual.notna()
    fields=["actual","snapshot","served_forecast","operator_forecast"]
    ok=z[fields].apply(lambda s:s.between(0,1e9).fillna(False)).all(axis=1)
    pairs=z.loc[scored & ok]
    # Keep both forecasts fixed on both sides. Only demand may differ.
    records=[[],[]]
    lookup={}
    for v in pairs.itertuples():
        t=v.time_utc.strftime("%Y-%m-%dT%H:00:00Z")
        lookup[v.operator,t]=v.operator_forecast
        for rows,actual in zip(records,(v.actual,v.snapshot)):
            rows.append(dict(region=v.operator,t=t,actual=actual,forecast=v.served_forecast))
    if digest(GRID)!=EXPECTED:
        raise ValueError("Use the pinned Gridshift module from this directory")
    proc=subprocess.run(["node","-e",ENGINE,str(GRID)],input=json.dumps(records,allow_nan=False),
                        text=True,capture_output=True,timeout=60)
    if proc.returncode:raise ValueError(proc.stderr[:500])
    out=json.loads(proc.stdout)
    for row in out["summary"].values():
        row.update(changed=0,winner_switches=0,sign_reversals=0)
    for change in out['delta']:
        region,t=change["region"],change["t"]
        a,b=change["actualA"],change["actualB"]
        s,o=change["forecastA"],lookup[region,t]
        if change["status"]!="Changed" or s!=change["forecastB"]:
            raise ValueError("Expected fixed forecasts on matched keys")
        w1,w2=winner(s,o,a),winner(s,o,b)
        switch={w1,w2}=={"served","operator"}
        flip=(a-s)*(b-s)<0
        change.update(operator_forecast=o,first_closer=w1,snapshot_closer=w2,
                      winner_switch=switch,served_sign_reversal=flip)
        summary=out["summary"][region]
        summary["changed"]+=1
        summary["winner_switches"]+=int(switch)
        summary["sign_reversals"]+=int(flip)
    out["coverage"]=dict(logged=len(x),raw=len(y),unscored=int((~scored).sum()),
            unscored_with_raw=int((~scored&z.snapshot.notna()).sum()),matched=len(pairs),
            scored_excluded=int((scored&~ok).sum()),
            scored_without_raw=int((scored&z.snapshot.isna()).sum()),
            different_operator_forecast=int((pairs.raw_op.notna()&(pairs.operator_forecast!=pairs.raw_op)).sum()),
            missing_raw_operator_forecast=int(pairs.raw_op.isna().sum()))
    return out

def run(logfile,datafile):
    before=[digest(p) for p in (logfile,datafile)]
    r=compare(pd.read_parquet(logfile),pd.read_parquet(datafile))
    if before!=[digest(p) for p in (logfile,datafile)]:
        raise ValueError("Input changed during the comparison")
    r['sha256']=dict(log=before[0],demand=before[1],gridshift=EXPECTED)
    return r
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state",type=Path,help="Local directory containing predictions and data/live")
    args=parser.parse_args()
    print(json.dumps(run(args.state/"predictions/prediction_log.parquet",
                         args.state/"data/live/eia930_demand.parquet"),indent=2,allow_nan=False))
