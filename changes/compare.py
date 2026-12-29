"""Audit changes in two hourly demand/forecast tables. Python 3.9+, offline."""
import argparse
import csv
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP, localcontext
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

HEADER = ["region", "hour_ending_utc", "actual_mw", "forecast_mw"]
KIT_SHA = "8ab249eb3549c35c22d3259c7a9ce02e2dcfdb81582b6e19239b2590411c4ce3"


def amount(value):
    # Reject NaN, infinity, missing data and implicit precision changes.
    if not re.fullmatch(r"-?[0-9]{1,12}(?:\.[0-9]{1,9})?", value):
        raise ValueError("Expected plain decimal MW values with up to 9 fractional digits")
    return Decimal(value)


def parse(rows):
    areas = {}
    for number, row in enumerate(rows, 2):
        if len(row) != 4:
            raise ValueError(f"Expected four fields at record {number}")
        area, end, demand, forecast = row
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,62}", area):
            raise ValueError(f"Invalid region at record {number}")
        hour = datetime.strptime(end, "%Y-%m-%dT%H:00:00Z")
        if hour.isoformat() + "Z" != end:
            raise ValueError(f"Expected canonical UTC hour ending at record {number}")
        series = areas.setdefault(area, {})
        if end in series:
            raise ValueError(f"Duplicate region and UTC hour ending at record {number}")
        series[end] = amount(demand), amount(forecast)
    if not areas:
        raise ValueError("Empty snapshot")
    return areas


def snapshot(raw):
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if next(rows, []) != HEADER:
        raise ValueError("Required header is " + ",".join(HEADER))
    return parse(rows)


def archived(raw):
    # Read only two data members of the pinned Lab ZIP. No extraction or execution.
    if hashlib.sha256(raw).hexdigest() != KIT_SHA:
        raise ValueError("Use the original grid-verify-1.0.zip, before extracting or repacking")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        def records(name):
            data = archive.read("grid-verify-1.0/" + name).decode("utf-8")
            return list(csv.DictReader(io.StringIO(data, newline=""), strict=True))
        california = records("california/records.csv")
        new_york = records("timing/nyiso.csv")

    def build(load_key, forecast_key):
        rows = [("CISO", r["end_utc"], r[load_key], r["forecast_mw"])
                for r in california if r[load_key] != ""]
        rows.extend(("NYIS", r["eia_end_utc"], r["eia_load_mw"], r[forecast_key])
                    for r in new_york)
        return parse(rows)

    return build("early_load_mw", "prior_p7_mw"), build("later_load_mw", "target_p7_mw")


def mw(value):
    return str(value.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))


def delta(old, new, left, right):
    """Second minus first. Take differences before rounding."""
    if not left or not right:
        return None

    def mean(series, hours, absolute):
        gaps = [series[h][0] - series[h][1] for h in hours]
        return sum(map(abs, gaps) if absolute else gaps) / len(hours)

    return {key: mw(mean(new, right, absolute) - mean(old, left, absolute))
            for key, absolute in (("mean_gap_mw", False), ("mae_mw", True))}


def stats(series, hours):
    if not hours:
        return None
    gaps = [series[h][0] - series[h][1] for h in hours]
    absolute = sum(map(abs, gaps))
    return dict(n=len(hours), sum_gap_mw=mw(sum(gaps)), sum_abs_mw=mw(absolute),
                mean_gap_mw=mw(sum(gaps) / len(hours)), mae_mw=mw(absolute / len(hours)))


def compare(first, second, detail=False):
    results = {}
    with localcontext() as ctx:
        ctx.prec = 48
        for area in sorted(first.keys() | second.keys()):
            old, new = first.get(area, {}), second.get(area, {})
            common = sorted(old.keys() & new.keys())
            add, drop = sorted(new.keys() - old.keys()), sorted(old.keys() - new.keys())
            loads = [h for h in common if old[h][0] != new[h][0]]
            forecasts = [h for h in common if old[h][1] != new[h][1]]
            reversals = [h for h in common if
                         (old[h][0] - old[h][1]) * (new[h][0] - new[h][1]) < 0]
            groups = dict(added=add, removed=drop, demand_changed=loads,
                          forecast_changed=forecasts, gap_sign_reversed=reversals)
            result = dict(first=stats(old, old), second=stats(new, new),
                          all_hour_change=delta(old, new, old, new),
                          shared_hours=len(common), first_shared=stats(old, common),
                          second_shared=stats(new, common),
                          shared_change=delta(old, new, common, common),
                          added_only=stats(new, add),
                          removed_only=stats(old, drop),
                          counts={name: len(hours) for name, hours in groups.items()})
            if detail:
                result["utc_endings"] = groups
            results[area] = result
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, help="Original Grid Evidence Lab verification ZIP 1.0")
    parser.add_argument("--details", action="store_true", help="List affected UTC hour endings")
    parser.add_argument("files", nargs="*", type=Path, help="Earlier CSV and later CSV")
    args = parser.parse_args()
    if (args.kit is not None and args.files) or (args.kit is None and len(args.files) != 2):
        parser.error("Use --kit FILE or two CSV paths")
    try:
        blobs = [p.read_bytes() for p in ([args.kit] if args.kit else args.files)]
        first, second = archived(blobs[0]) if args.kit else map(snapshot, blobs)
        report = {"input_sha256": [hashlib.sha256(b).hexdigest() for b in blobs],
                  "basis": "region and UTC hour ending, demand minus forecast in MW",
                  "areas": compare(first, second, args.details)}
    except (ValueError, OSError, csv.Error, zipfile.BadZipFile) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
