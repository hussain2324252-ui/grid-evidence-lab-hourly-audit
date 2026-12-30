#!/usr/bin/env python3
"""Replay the Grid Evidence Lab one-sided forecast margin test offline."""

import argparse
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import io
from itertools import groupby
import json
from pathlib import Path
import re
import sys

DIGEST = "3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a"
AREAS = ("CISO", "PJM", "AECI")
START = datetime(2025, 8, 1, tzinfo=timezone.utc)
FIT = 31 * 24
TEST = 30 * 24
ENDINGS = tuple(
    (START + timedelta(hours=h)).strftime("%Y-%m-%dT%H:00:00Z")
    for h in range(FIT + TEST)
)


def parse_bytes(raw):
    """Match by area and UTC hour ending, independently of physical row order."""
    rows = csv.reader(io.StringIO(raw.decode("ascii")), strict=True)
    if next(rows, []) != ["region", "hour_ending_utc", "actual_mw", "forecast_mw"]:
        raise ValueError("Unexpected column header.")
    required = set(ENDINGS)
    gaps = {area: {} for area in AREAS}
    for line, row in enumerate(rows, 2):
        if len(row) != 4:
            raise ValueError(f"Row {line} needs four fields.")
        area, ending, actual, forecast = row
        if area not in gaps or ending not in required:
            raise ValueError(f"Unexpected grid area or UTC hour on row {line}.")
        if ending in gaps[area]:
            raise ValueError(f"Duplicate {area} {ending}.")
        if not (actual.isdigit() and forecast.isdigit() and int(actual) > 0):
            raise ValueError(f"Invalid MW reading on row {line}.")
        gaps[area][ending] = max(int(actual) - int(forecast), 0)
    for area in AREAS:
        missing = required.difference(gaps[area])
        if missing:
            raise ValueError(f"Missing {area} {min(missing)}.")
    return {area: [gaps[area][t] for t in ENDINGS] for area in AREAS}


def read_archive():
    with (Path(__file__).resolve().parents[1] / "study-v1.0" / "energy.csv").open("rb") as source:
        raw = source.read(163624)
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("energy.csv differs from the frozen archive. Extract the original file again.")
    return parse_bytes(raw)


def score(gaps, buffer):
    """One MW averaged over each one-hour interval contributes one MWh."""
    residuals = [max(0, gap - buffer) for gap in gaps]
    absorbed = sum(min(gap, buffer) for gap in gaps)
    unused = sum(max(0, buffer - gap) for gap in gaps)
    if sum(gaps) != absorbed + sum(residuals) or buffer * len(gaps) != absorbed + unused:
        raise ArithmeticError("Hourly accounting check failed.")
    exceeded = sum(value > 0 for value in residuals)
    runs = (sum(1 for _ in group) for high, group in groupby(residuals, bool) if high)
    return {
        "buffer_mw": buffer,
        "exceeded_hours": exceeded,
        "coverage_pct": 100 * (len(gaps) - exceeded) / len(gaps),
        "residual_mwh": sum(residuals),
        "max_residual_mw": max(residuals),
        "unused_mwh": unused,
        "longest_run_hours": max(runs, default=0),
        "absorbed_mwh": absorbed,
    }


def evaluate(data, percentile, custom_mw):
    rank = (FIT * percentile + 99) // 100
    results = {
        "method_version": "1.0",
        "sha256": DIGEST,
        "percentile": percentile,
        "rank": rank,
        "custom_mw": custom_mw,
        "calibration": {"first_utc": ENDINGS[0], "last_utc": ENDINGS[FIT - 1], "hours": FIT},
        "evaluation": {"first_utc": ENDINGS[FIT], "last_utc": ENDINGS[-1], "hours": TEST},
        "areas": {},
    }
    for area in AREAS:
        august = sorted(data[area][:FIT])
        september = data[area][FIT:]
        results["areas"][area] = {
            "calibrated": score(september, august[rank - 1]),
            "fixed": score(september, custom_mw),
            "zero": score(september, 0),
        }
    return results


def whole_number(low, high):
    def validate(value):
        if re.fullmatch(r"[0-9]+", value) and low <= int(value) <= high:
            return int(value)
        raise argparse.ArgumentTypeError(f"Use an integer from {low} to {high}.")
    return validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--percentile", type=whole_number(50, 100), default=90,
                        help="August percentile, 50 to 100 (default 90)")
    parser.add_argument("--custom-mw", type=whole_number(0, 1000000), default=0,
                        help="Fixed comparison margin in MW, 0 to 1000000 (default 0)")
    parser.add_argument("--json", action="store_true", help="Print all results as JSON")
    args = parser.parse_args()
    try:
        results = evaluate(read_archive(), args.percentile, args.custom_mw)
    except (OSError, ValueError, csv.Error, ArithmeticError) as error:
        print(f"Verification stopped. {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(results, indent=2, allow_nan=False))
        return 0
    print("Verified energy.csv  SHA-256", results["sha256"])
    print(f"August 2025  P{args.percentile}  rank {results['rank']}/{FIT}  |  September 2025  {TEST} hours per grid  |  UTC endings")
    print("Grid  Rule          MW   Exceeded  Coverage   Residual MWh   Max MW   Unused MWh   Run h   Absorbed MWh")
    for area, metrics in results["areas"].items():
        for rule, m in metrics.items():
            if rule == "fixed" and not args.custom_mw:
                continue
            print(f"{area:4}  {rule:10} {m['buffer_mw']:7} {m['exceeded_hours']:10}"
                  f" {m['coverage_pct']:8.2f}% {m['residual_mwh']:14} {m['max_residual_mw']:8}"
                  f" {m['unused_mwh']:12} {m['longest_run_hours']:7} {m['absorbed_mwh']:14}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
