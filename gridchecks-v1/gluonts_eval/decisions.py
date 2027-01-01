"""Descriptive replay using only the preceding week's scores to select a method."""

import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
METHODS = ("published", "calibrated")
METRICS = ("hourly_mae_mw", "peak_mae_mw")


def replay(results):
    pairs = []
    for region in sorted({w["region"] for w in results["windows"]}):
        rows = sorted(
            (w for w in results["windows"] if w["region"] == region),
            key=lambda row: row["start"],
        )
        for before, after in zip(rows, rows[1:]):
            # Only the previous week determines each choice. Ties favor published.
            first, second = [
                min(METHODS, key=lambda method: before[method][metric])
                for metric in METRICS
            ]
            pairs.append(
                {
                    "region": region,
                    "selection_week": before["start"],
                    "scored_week": after["start"],
                    "hourly_choice": first,
                    "peak_choice": second,
                    "hourly_policy": after[first],
                    "peak_policy": after[second],
                }
            )
    return pairs


def summarize(rows):
    changed = [r for r in rows if r["hourly_choice"] != r["peak_choice"]]
    return {
        "weeks": len(rows),
        "changed_choices": len(changed),
        "peak_policy_lower_peak_error": sum(
            r["peak_policy"]["peak_mae_mw"] < r["hourly_policy"]["peak_mae_mw"]
            for r in changed
        ),
        "peak_policy_higher_peak_error": sum(
            r["peak_policy"]["peak_mae_mw"] > r["hourly_policy"]["peak_mae_mw"]
            for r in changed
        ),
        **{
            policy: {
                metric: round(mean(row[policy][metric] for row in rows), 6)
                for metric in METRICS
            }
            for policy in ("hourly_policy", "peak_policy")
        },
    }


rows = replay(json.loads((HERE / "results.json").read_text()))
print(
    json.dumps(
        {
            "all": summarize(rows),
            "leave_one_area_out": {
                region: summarize([r for r in rows if r["region"] != region])
                for region in sorted({r["region"] for r in rows})
            },
            "comparisons": rows,
        },
        indent=2,
    )
)
