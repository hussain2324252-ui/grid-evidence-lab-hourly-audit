"""Write the full Margin Lab 1.0 percentile comparison to standard output."""
import argparse
import csv
from io import StringIO
from pathlib import Path
import sys
import check


def export():
    source = check.read_archive()
    buffer = StringIO()
    table = csv.writer(buffer, lineterminator="\n")
    table.writerow(["region", "august_2025_percentile", "rank_of_744", "buffer_mw",
                    "september_2025_hours", "covered_hours", "exceeded_hours", "coverage_pct",
                    "max_residual_mw", "residual_mwh", "longest_run_hours", "unused_mwh"])
    for percentile in range(50, 101):
        run = check.evaluate(source, percentile, 0)
        for area in check.AREAS:
            r = run["areas"][area]["calibrated"]
            covered = check.TEST - r["exceeded_hours"]
            table.writerow([area, percentile, run["rank"], r["buffer_mw"], check.TEST,
                            covered, r["exceeded_hours"], f'{r["coverage_pct"]:.6f}',
                            r["max_residual_mw"], r["residual_mwh"], r["longest_run_hours"],
                            r["unused_mwh"]])
    return buffer.getvalue().encode("ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Compare bytes with the published CSV")
    args = parser.parse_args()
    output = export()
    if args.verify:
        if output != Path(__file__).with_name("percentiles-v1.csv").read_bytes():
            sys.exit("Mismatch between regenerated and published CSV.")
        print("Verified 153 area and percentile combinations against the frozen CSV.")
    else:
        sys.stdout.buffer.write(output)
