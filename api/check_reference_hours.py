"""Recompute the archived Peak Check 1.1 examples locally. No network or third-party packages."""
import csv
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent

def require(test, message):
    if not test:
        raise ValueError(message)

def expected(case):
    rows = sorted(case["rows"])
    require([r[0] for r in rows] == list(range(1, 25)), "Incomplete local day")
    require(all(r[1] > 0 and r[2] > 0 for r in rows), "Missing positive pair")
    chosen = [rows[case["hour"] - 1]]
    for col in (1, 2):
        peak = max(row[col] for row in rows)
        chosen.append(next(row for row in rows if row[col] == peak))
    return [(row[0], row[1] - row[2]) for row in chosen]

def main(paths):
    body = (root / "Peak_Check_Reference_Hours.html").read_text(encoding="utf-8")
    cases, _ = json.JSONDecoder().raw_decode(body.split("const cases=", 1)[1])
    index = {(case["area"], case["day"]): case for case in cases}
    require(len(index) == len(cases) == 21, "Unexpected example set")
    # ISO-NE System & Market Operations Report, December 2026.
    # Slide 9 covers demand through Nov 23. Nov 29 on slide 8 refers to weather.
    november = index[("ISNE", "2026-11-16")]
    require(november["label"] == "ISO New England RQM • Through Nov 23 subject to available settled days",
            "Check the November demand coverage on slide 9")
    with (root / "reference_hours.csv").open(encoding="utf-8", newline="") as src:
        seen = set()
        for row in csv.DictReader(src):
            key = row["area"], row["day"]
            require(key not in seen and key in index, f"Unexpected example {key}")
            seen.add(key)
            saved = [(int(row[tag + "_he"]), int(row[tag + "_gap_mw"]))
                     for tag in ("requested", "demand", "forecast")]
            require(index[key]["source"] == row["report"], f"Different source {key}")
            require(saved == expected(index[key]), f"Different hour or gap {key}")
        require(seen == set(index), "Missing examples")
    print("21 archived cases and 63 hour/gap pairs agree.")
    for path in paths:
        report = json.loads(Path(path).read_text(encoding="utf-8"))
        require(report["tool"] == "Peak Check Reference Hours 1.1" and
                report["source_kind"] == "archived example", "Expected an archived 1.1 example")
        key = report["grid"], report["local_date"]
        case = index[key]
        require(report["reference_source"] == case["source"], "Check the source URL")
        require(report.get("scope") == case["label"], "Check the demand coverage label")
        require([r.get("criterion") for r in report["results"]] ==
                ["Published hour", "Demand peak", "Forecast peak"], "Check the hour definitions")
        pairs = [(r["local_hour_ending"], r["gap_mw"]) for r in report["results"]]
        require(pairs == expected(case), "Check the hours and signed gaps")
        for r in report["results"]:
            row = case["rows"][r["local_hour_ending"] - 1]
            require([r["demand_mw"], r["forecast_mw"], r["utc_end"], r["source_row"]] == row[1:],
                    "Check the reported inputs")
        print(*key, "matches on hours, gaps, inputs and reference URL.")

if __name__ == "__main__":
    main(sys.argv[1:])
