"""Recreate complete source days and the full common-holdout scores outside the production model code."""
import argparse
import csv
from collections import defaultdict
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from math import fsum, sqrt
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PANEL = {"CISO":("72494023234","72295023174"), "ERCO":("72254013904","72259003927")}
ZONE = {"CISO":"America/Los_Angeles","ERCO":"America/Chicago"}
CANDIDATE_DAYS = ("2024-11-03", "2024-03-10", "2024-02-29")
RANK = {"FM-15":0,"FM-12":1,"FM-16":2}
UTC = timezone.utc
HOUR = timedelta(hours=1)


def read(path):
    with path.open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader();writer.writerows(rows)


def parse_utc(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:dt=dt.replace(tzinfo=UTC)
    return dt.astimezone(UTC)


def label(dt):
    return dt.isoformat(timespec="seconds").replace("+00:00","Z")


def choose_weather(raw):
    best={}
    for r in raw:
        parts=r["TMP"].split(",")
        if len(parts)!=2: continue
        tmp,qual=parts
        if len(tmp)!=5 or tmp[0] not in ("+", "-") or not tmp[1:].isdigit(): continue
        typ=r["REPORT_TYPE"].strip()
        if qual not in {"1","5"} or typ not in RANK or not -932 <= int(tmp) <= 618:
            continue
        instant=parse_utc(r["DATE"])
        start=instant.replace(minute=0,second=0,microsecond=0)
        k=r["STATION"],start
        rank=(RANK[typ],abs((instant-start-timedelta(minutes=30)).total_seconds()),instant,int(r["source_csv_ordinal"]))
        val=Decimal(int(tmp))/10
        if k not in best or rank<best[k][0]:
            best[k]=(rank,val,r)
    return best


def load_actuals(rows):
    actual={}
    for row in rows:
        if not row["Demand (MW)"].strip(): continue
        end=datetime.strptime(row["UTC Time at End of Hour"],"%m/%d/%Y %I:%M:%S %p").replace(tzinfo=UTC)
        k=row["Balancing Authority"],end-HOUR
        if k in actual:raise ValueError(f"Duplicate original demand {k}")
        actual[k]=(Decimal(row["Demand (MW)"].replace(",","")),row)
    return actual


def clock(ba, day):
    d=date.fromisoformat(day)
    z=ZoneInfo(ZONE[ba])
    start=datetime.combine(d,time.min,z).astimezone(UTC)
    end=datetime.combine(d+timedelta(days=1),time.min,z).astimezone(UTC)
    return [start+i*HOUR for i in range(int((end-start)/HOUR))]


def selected_days(actual, weather):
    points=[]
    for ba, ids in PANEL.items():
        for day in CANDIDATE_DAYS:
            starts=clock(ba,day)
            if not all((ba,t) in actual and all((i,t) in weather for i in ids) for t in starts):
                continue
            for t in starts:
                x,y=(weather[i,t] for i in ids)
                value,raw=actual[ba,t]
                avg=(x[1]+y[1])/2
                local=t.astimezone(ZoneInfo(ZONE[ba]))
                points.append(dict(ba=ba,local_date=day,interval_start_utc=label(t),interval_end_utc=label(t+HOUR),
                                   local_start=local.isoformat(timespec="seconds"),fold=local.fold,station_1_id=ids[0],
                                   station_1_temperature_c=x[1],station_2_id=ids[1],station_2_temperature_c=y[1],
                                   panel_temperature_c=avg,heating_degree_hours=max(Decimal(18)-avg,0),
                                   cooling_degree_hours=max(avg-Decimal(18),0),demand_mw=value,
                                   eia_source_file=raw["source_file"],eia_source_ordinal=raw["source_csv_ordinal"],
                                   station_1_report_time=x[2]["DATE"],station_1_source_ordinal=x[2]["source_csv_ordinal"],
                                   station_2_report_time=y[2]["DATE"],station_2_source_ordinal=y[2]["source_csv_ordinal"]))
            break
        else:raise ValueError(f"No complete prespecified source day for {ba}")
    return points


def day_predict(row, terms):
    local=datetime.fromisoformat(row["local_start"])
    add=[terms["intercept"]]
    if local.hour:add.append(terms[f"hour_{local.hour:02}"])
    if local.weekday():add.append(terms[f"weekday_{local.weekday()}"])
    if local.month!=1:add.append(terms[f"month_{local.month:02}"])
    if "heating_degree_hours" in terms:
        add.extend([float(row["heating_degree_hours"])*terms["heating_degree_hours"],
                    float(row["cooling_degree_hours"])*terms["cooling_degree_hours"]])
    return fsum(add)


def stats(residual):
    n=len(residual)
    if not n:raise ValueError("Expected nonempty paired population")
    return n,fsum(map(abs,residual))/n,sqrt(fsum(x*x for x in residual)/n),fsum(residual)/n


def source_points():
    actual = load_actuals(read(HERE/"source_rows/eia_days.csv"))
    weather = choose_weather(read(HERE/"source_rows/noaa_days.csv"))
    return selected_days(actual,weather), actual, weather


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inspect",action="store_true",help="Inspect predeclared raw days before model outputs arrive")
    args=parser.parse_args()
    if args.inspect:
        points,actual,weather=source_points()
        for ba in PANEL:
            pp=[p for p in points if p['ba']==ba]
            print(ba,pp[0]['local_date'],len(pp),pp[0])
    else:
        from evaluate import run
        run()
