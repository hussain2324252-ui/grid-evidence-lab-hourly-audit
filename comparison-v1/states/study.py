"""Rebuild states.json from the archived IEEE data. Python 3.9+, stdlib only."""
import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES = sorted("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split())
YEARS = (2024, 2025)
PAIRS = list(itertools.combinations(CODES, 2))
SHA = hashlib.sha256((HERE / "reliability.csv").read_bytes()).hexdigest()


def number(s):
    if not s.strip():
        return None
    d = Decimal(s)
    if not d.is_finite() or d < 0:
        raise ValueError(f"Unexpected field {s}")
    return float(d)


def load():
    source = {}
    with (HERE / "reliability.csv").open(newline="", encoding="utf-8") as file:
        for r in csv.DictReader(file):
            code, year = r["state"], int(r["year"])
            if code not in CODES or year not in YEARS:
                continue
            key = code, year, r["treatment"]
            if r["method"] != "IEEE" or key in source or key[2] not in ("with_med", "without_med"):
                raise ValueError(f"Invalid record {key}")
            source[key] = r
    rows = {}
    for year in YEARS:
        for code in CODES:
            a = source[code, year, "with_med"]
            b = source[code, year, "without_med"]
            if number(a["coverage_pct"]) != number(b["coverage_pct"]):
                raise ValueError(f"Inconsistent coverage {code} {year}")
            rows[code, year] = dict(
                code=code, year=year, coverage=number(a["coverage_pct"]),
                minutesAll=number(a["saidi"]), minutesNormal=number(b["saidi"]),
                countAll=number(a["saifi"]), countNormal=number(b["saifi"]))
    return rows


def classify(a, b, key):
    values = [r[key + suffix] for suffix in ("All", "Normal") for r in (a, b)]
    if None in values:
        return "missing"
    x, y, z, w = values
    if x == y or z == w:
        return "tie"
    return "flip" if (x > y) != (z > w) else "same"


def eligible(a, b, floor):
    return floor is None or all(
        r["coverage"] is not None and floor <= r["coverage"] <= 100 for r in (a, b))


def compare(rows, year, floor=None):
    results = {}
    for pair in PAIRS:
        a, b = [rows[code, year] for code in pair]
        if eligible(a, b, floor):
            results[pair] = tuple(classify(a, b, key) for key in ("minutes", "count"))
    return results


def describe(rows):
    for floor in (None, 50, 75, 90):
        print("Coverage", "all values" if floor is None else f"{floor} to 100%")
        earlier, later = [compare(rows, year, floor) for year in YEARS]
        for year, results in zip(YEARS, (earlier, later)):
            counts = Counter(results.values())
            totals = [sum(k[i] == "flip" for k in results.values()) for i in (0, 1)]
            print(year, "pairs", len(results), "SAIDI flips", totals[0],
                  "SAIFI flips", totals[1], "joint counts (SAIDI, SAIFI)", dict(sorted(counts.items())))
        common = set(earlier) & set(later)
        repeated = Counter(later[p] for p in common if later[p] == earlier[p])
        print("Eligible in both years", len(common), "repeated joint counts", dict(sorted(repeated.items())))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="regenerate states.json")
    args = parser.parse_args()
    data = load()
    dest = HERE / "states.json"
    payload = (json.dumps(list(data.values()), separators=(",", ":"), allow_nan=False) + "\n").encode()
    if args.write:
        dest.write_bytes(payload)
    if dest.read_bytes() != payload:
        raise ValueError("states.json differs from the archived CSV")
    print("Source SHA-256", SHA)
    print("Data SHA-256", hashlib.sha256(payload).hexdigest())
    describe(data)
