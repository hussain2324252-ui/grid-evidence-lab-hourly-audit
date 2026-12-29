"""Recompute the effect of weighting for the frozen alignment experiment.

Python 3.9+, standard library. Run from any directory. The CSV output goes
to stdout. Only the counts, errors and comparison with the saved table go
to stderr. No network access or changes to the archive.
"""
import csv
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
import io
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / "study-v1.0" / "energy.csv"
HASH = "3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a"
AREAS = ("CISO", "PJM", "AECI")
HOUR = timedelta(hours=1)
START = datetime(2025, 8, 2, tzinfo=timezone.utc)


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != HASH:
        raise ValueError("Unexpected input. Check energy.csv against the published file.")
    records = {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        end = datetime.fromisoformat(row["hour_ending_utc"].replace("Z", "+00:00"))
        key = row["region"], end
        if key in records or key[0] not in AREAS:
            raise ValueError(f"Unexpected or repeated key {key}")
        records[key] = int(row["actual_mw"]), int(row["forecast_mw"])
    expected = {(area, START + i * HOUR) for area in AREAS for i in range(-24, 60 * 24)}
    if set(records) != expected:
        raise ValueError("Missing or unexpected hour endings")
    return records


def measure(records, ends):
    # Hour labels are UTC interval ends. Substitution stays in the same area.
    loads, aligned, shifted = [], [], []
    better = tied = worse = 0
    for area in AREAS:
        demand = base_gap = moved_gap = 0
        for end in ends:
            d, f = records[area, end]
            previous = records[area, end - HOUR][1]
            before, after = abs(d - f), abs(d - previous)
            demand += d
            base_gap += before
            moved_gap += after
            better += after < before
            tied += after == before
            worse += after > before
        if demand <= 0:
            raise ValueError("WAPE requires a positive demand denominator")
        loads.append(demand)
        aligned.append(base_gap)
        shifted.append(moved_gap)

    def scores(gaps):
        n = len(ends) * len(AREAS)
        mae = Fraction(sum(gaps), n)
        wape = Fraction(100 * sum(gaps), sum(loads))
        equal = sum(Fraction(100 * g, d) for g, d in zip(gaps, loads)) / len(AREAS)
        return mae, wape, equal

    a, b = scores(aligned), scores(shifted)
    pattern = a[0] > b[0] and a[2] < b[2]  # Compare before rounding.
    return a, b, (better, tied, worse), pattern


def results(records):
    out = io.StringIO()
    write = csv.writer(out, lineterminator="\n").writerow
    write(["utc_end_date", "archive_mae_mw", "preceding_mae_mw", "archive_pooled_wape_pct",
           "preceding_pooled_wape_pct", "archive_mean_area_wape_pct", "preceding_mean_area_wape_pct",
           "lower_absolute_error_rows", "tied_rows", "higher_absolute_error_rows", "lower_mae_higher_mean_area_wape"])
    dates = [START + timedelta(days=i) for i in range(59)]
    hours = [day + i * HOUR for day in dates for i in range(24)]
    exceptions = []
    for i, day in enumerate(dates):
        a, b, counts, pattern = measure(records, hours[i*24:(i+1)*24])
        if not pattern:
            exceptions.append(str(day.date()))
        metrics = [f"{float(value):.4f}" for pair in zip(a, b) for value in pair]
        write([day.date(), *metrics, *counts, int(pattern)])
    a, b, counts, _ = measure(records, hours)
    for name, old, new in zip(("Pooled MAE (MW)", "Pooled WAPE (%)", "Mean area WAPE (%)"), a, b):
        print(f"{name}   {float(old):.4f} to {float(new):.4f}", file=sys.stderr)
    print("Smaller, equal, larger absolute gaps", *counts, file=sys.stderr)
    print(f"Lower pooled MAE and higher mean area WAPE on {59-len(exceptions)}/59 dates.",
          "Exceptions", *exceptions, file=sys.stderr)
    return out.getvalue()


if __name__ == "__main__":
    table = results(load(ARCHIVE))
    expected = HERE / "daily.csv"
    # Do not redirect output to daily.csv itself. Keep the saved reference intact.
    if expected.exists() and table != expected.read_text(encoding="utf-8"):
        raise SystemExit("Daily results differ from daily.csv")
    if expected.exists():
        print("All 59 rows agree with daily.csv.", file=sys.stderr)
    sys.stdout.write(table)
