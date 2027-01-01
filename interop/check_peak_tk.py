"""Validate the PeakTK example using Grid Evidence Lab's archived Peak Check 1.1."""
import json
from pathlib import Path
import sys
import pandas as pd
import numpy as np

from example_peak_hour_validation import compare

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))
import check_reference_hours as peak_check


def run():
    peak_check.main([])
    html = (ROOT / "api/Peak_Check_Reference_Hours.html").read_text(encoding="utf-8")
    cases, _ = json.JSONDecoder().raw_decode(html.split("const cases=", 1)[1])
    reference = {}
    records = []
    for case in cases:
        key = case["area"], case["day"]
        _, demand, forecast = peak_check.expected(case)
        reference[key] = demand, forecast
        for he, d, f, *_ in case["rows"]:
            records.append((*key, he, d, f))
    frame = pd.DataFrame(records, columns=["area", "day", "he", "demand_mw", "forecast_mw"])
    result, scores = compare(frame)
    for row in result.itertuples():
        pair = (row.demand_he, row.demand_gap_mw), (row.forecast_he, row.forecast_gap_mw)
        peak_check.require(pair == reference[row.area, row.day], f"Mismatch: {row.area} {row.day}")
    matches = int(result.same_hour.sum())
    reversals = int(result.opposite_signs.sum())
    peak_check.require((len(result), len(frame), matches, reversals) == (21, 504, 9, 5),
                       "Unexpected case counts")
    np.testing.assert_allclose(scores[:2], [matches / len(result)] * 2)
    # Ordering should be irrelevant. Ambiguous or incomplete days must be rejected.
    shuffled, _ = compare(frame.sample(frac=1, random_state=10))
    pd.testing.assert_frame_equal(shuffled, result)
    missing = frame.iloc[:23].copy()
    tied = frame.iloc[:24].copy()
    tied.loc[:, "demand_mw"] = 100
    for bad in [missing, tied, pd.concat([missing, missing.iloc[:1]])]:
        try:
            compare(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid day was accepted")
    print(f"{2 * len(result)} hour/gap pairs agree across {len(frame)} hourly observations.")
    print(f"{matches} same peak hours, {len(result)-matches} different, {reversals} sign reversals.")
    print("PeakTK recall %.6f, precision %.6f, balanced accuracy %.6f" % scores)
    print("Reordered, missing, duplicate and tied-hour checks passed.")
    print(result.groupby("area").agg(days=("day", "size"), matches=("same_hour", "sum"),
                                      reversals=("opposite_signs", "sum")).to_string())
    result.to_csv("peak_results.csv", index=False, float_format="%.0f")
    frame.to_csv("paired_hours.csv", index=False)


if __name__ == "__main__":
    run()
