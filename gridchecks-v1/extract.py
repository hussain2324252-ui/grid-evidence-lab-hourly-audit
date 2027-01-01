"""Reproduce the two offline interchange checks. Run from this directory."""

import hashlib
import sys
from importlib.metadata import version
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq
from gridstatus.eia import _handle_region_data

if version("gridstatus") != "0.38.0":
    raise ValueError("This test pins the internal GridStatus adapter to 0.38.0")
raw = pd.read_csv("hourly.csv", dtype={"t": str})
if len(raw) != 5784 or raw.duplicated(["region", "t"]).any():
    raise ValueError("Unexpected archive")


def output(df, path):
    df[["region", "t", "actual", "forecast"]].sort_values(["region", "t"]).to_csv(
        path, index=False, float_format="%.12g", lineterminator="\n"
    )


# Reshape the raw EIA fields locally. This is not a request to an EIA or ISO service.
x = raw.melt(id_vars=["region", "t"], var_name="type", value_name="value")
x = x.rename(columns={"region": "respondent"})
x["respondent-name"] = x.respondent.map(
    {
        "CISO": "California ISO",
        "PJM": "PJM Interconnection",
        "ERCO": "Electric Reliability Council of Texas",
        "AECI": "Associated Electric Cooperative",
    }
)
x["period"] = x.pop("t").str[:13]
x["type"] = x.type.map({"actual": "D", "forecast": "DF"})
y = _handle_region_data(x)
if not (y["Interval End"] - y["Interval Start"]).eq(pd.Timedelta(hours=1)).all():
    raise ValueError("Unexpected duration")
y = y.rename(
    columns={"Respondent": "region", "Load": "actual", "Load Forecast": "forecast"}
)
for which in ("End", "Start"):
    y["t"] = (
        y["Interval " + which].dt.tz_convert("UTC").dt.strftime("%Y-%m-%dT%H:00:00Z")
    )
    output(y, "gridstatus-" + which.lower() + ".csv")


# Original reported quantities from Catalyst Cooperative PUDL (CC BY 4.0).
def extract(path, sha, output_csv):
    p = Path(path)
    if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
        raise ValueError("Unexpected PUDL edition")
    fields = {
        "balancing_authority_code_eia": "region",
        "datetime_utc": "t",
        "demand_reported_mwh": "actual",
        "demand_forecast_mwh": "forecast",
    }
    ranges = raw.groupby("region").t.agg(["min", "max"])
    bounds = [
        [
            ("balancing_authority_code_eia", "=", r),
            ("datetime_utc", ">=", pd.Timestamp(v["min"]).tz_localize(None)),
            ("datetime_utc", "<=", pd.Timestamp(v["max"]).tz_localize(None)),
        ]
        for r, v in ranges.iterrows()
    ]
    z = (
        pq.read_table(p, columns=list(fields), filters=bounds)
        .to_pandas()
        .rename(columns=fields)
    )
    z["t"] = pd.to_datetime(z.t, utc=True).dt.strftime("%Y-%m-%dT%H:00:00Z")
    output(z, output_csv)
    print(output_csv, len(z))


extract(
    sys.argv[1],
    "9db6f3fdaecf19d4b08502eae907352f57c6593d87e530a1df70b23cf7e6533f",
    "pudl.csv",
)
extract(
    sys.argv[2],
    "77e9908b426a0bcda309b55f2052f5e4f3fe2243bb1369b1e3357fbdcc3e3f3e",
    "pudl-old.csv",
)
