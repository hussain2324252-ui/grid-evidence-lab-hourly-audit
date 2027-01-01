"""Cross-check the GridStatus proposal in a local source checkout.

Use a separate Node process to exercise the exact published Gridshift module.
The timestamps of forecast issuance and competing versions are artificial.
"""

import csv
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

checkout = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(checkout))
from gridstatus.load_forecast import (
    select_load_forecast_vintages as select,
)

if not Path(sys.modules[select.__module__].__file__).resolve().is_relative_to(checkout):
    raise ValueError("Check the path to the GridStatus proposal")
with open("hourly.csv", newline="") as src:
    data = [
        r
        for r in csv.DictReader(src)
        if r["region"] == "CISO"
        and r["t"] in ("2025-08-22T02:00:00Z", "2025-08-22T03:00:00Z")
    ]
assert len(data) == 2
first, second = [int(r["forecast"]) for r in data]
hour = pd.Timedelta(hours=1)
a, b = [pd.Timestamp(r["t"]) - hour for r in data]
early = a - hour
starts = [b, a, b, a]
frame = pd.DataFrame(
    {
        "Interval Start": starts,
        "Interval End": [t + hour for t in starts],
        "Publish Time": [early, a, a, early],
        "Load Forecast": [41000, 45000, second, first],
    }
)


# ERCOT selects the schema that has a native publication field. The readings
# are California examples. No historical ERCOT release is being asserted.
def replay(rows):
    chosen = select(rows, iso_id="ercot", as_of=a).sort_values("Interval End")
    assert chosen["Vintage Time"].tolist() == [early, a]
    ends = chosen["Interval End"].dt.strftime("%Y-%m-%dT%H:00:00Z").tolist()
    assert ends == [r["t"] for r in data]
    payload = [
        {**r, "forecast": int(f)}
        for r, f in zip(data, chosen["Load Forecast"], strict=True)
    ]
    source = """const g=require('./grid-checks.cjs'), assert=require('node:assert/strict')
const items=JSON.parse(require('fs').readFileSync(0,'utf8'))
const csv='region,t,actual,forecast\\n'+items.map(r=>[r.region,r.t,r.actual,r.forecast].join(',')).join('\\n')
const test=g.inspect(g.parseCSV(csv))
assert.equal(test.issues.length,0)
const out=g.audit(test.byRegion.get('CISO'))
assert.deepEqual(out.rows.map(r=>r.error),[430,-991])
assert.equal(out.actualPeak.error,-991)
assert.equal(out.forecastPeak.error,430)
console.log(JSON.stringify(out.rows))"""
    return json.loads(
        subprocess.run(
            ["node", "-e", source],
            input=json.dumps(payload),
            text=True,
            check=True,
            capture_output=True,
        ).stdout
    )


original = replay(frame)
assert original == replay(frame.iloc[::-1])
print(
    json.dumps(
        {"input_orders_passed": 2, "controlled_fixture": True, "selected": original},
        indent=2,
    )
)
