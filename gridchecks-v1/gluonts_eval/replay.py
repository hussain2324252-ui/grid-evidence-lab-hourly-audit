"""Use unmodified GluonTS to score two forecast series with Gridshift."""

import hashlib
import json
import subprocess
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from gluonts.evaluation import Evaluator
from gluonts.model.forecast import SampleForecast

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "grid-checks.cjs"
BRIDGE = ROOT / "framework" / "bridge.cjs"
WEEK = 168


def check(ok, label):
    if not ok:
        raise ValueError(label)


class PeakScore:
    """One GluonTS metric instance per forecast window, with explicit timestamps."""

    def __init__(self, area, times):
        self.area, self.times, self.calls = area, times, 0
        self.details = None

    def __call__(self, target, forecast):
        self.calls += 1
        check(not np.ma.getmaskarray(target).any(), "Masked observation")
        samples = [
            [int(t), float(a), float(f)]
            for t, a, f in zip(self.times, target, forecast, strict=True)
        ]
        run = subprocess.run(
            ["node", str(BRIDGE), str(KIT)],
            input=json.dumps(
                {"region": self.area, "samples": samples}, allow_nan=False
            ),
            text=True,
            capture_output=True,
            timeout=15,
            check=True,
        )
        self.details = json.loads(run.stdout)
        check("rejected" not in self.details, "Invalid timestamps or observations")
        peaks = self.details["peaks"]
        check(len(peaks) == 7 and all(peaks), "Incomplete or tied day")
        return float(np.mean([abs(day[1]) for day in peaks]))


def evaluate(area, frame, start, prediction, duplicate=False):
    window = frame.iloc[start : start + WEEK]
    times = np.asarray([int(t.timestamp()) // 3600 for t in window.t], dtype=np.int64)
    if duplicate:
        times[1] = times[0]
    metric = PeakScore(area, times)
    periods = pd.PeriodIndex(frame.t.dt.tz_localize(None), freq="h")
    target = pd.Series(frame.actual.to_numpy(float), index=periods).iloc[: start + WEEK]
    forecast = SampleForecast(
        samples=np.array([prediction], dtype=float),
        start_date=periods[start],
        item_id=area,
    )
    evaluator = Evaluator(
        quantiles=[0.5],
        seasonality=24,
        num_workers=0,
        custom_eval_fn={"GridshiftPeakMAE": (metric, "mean", "mean")},
    )
    summary, items = evaluator(iter([target]), iter([forecast]), num_series=1)
    check(metric.calls == 1 and metric.details is not None, "Missing callback")
    peak = float(items.iloc[0]["GridshiftPeakMAE"])
    mae = float(items.iloc[0]["abs_error"]) / WEEK
    if duplicate:
        # GluonTS turns callback exceptions into NaN. Enforce rejection explicitly.
        check(
            "rejected" in metric.details and np.isnan(peak),
            "Duplicate escaped validation",
        )
        return {"flagged": True, "native_mae_mw": round(mae, 6)}
    check(
        np.isfinite(peak) and abs(summary["GridshiftPeakMAE"] - peak) < 1e-8,
        "Missing score",
    )
    check(abs(metric.details["metrics"]["mae"] - mae) < 1e-8, "MAE mismatch")
    return {"hourly_mae_mw": round(mae, 6), "peak_mae_mw": round(peak, 6)}


def run():
    reference = json.loads((ROOT / "framework" / "results.json").read_text())
    for name in ("hourly.csv", "grid-checks.cjs"):
        digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        check(digest == reference["sha256"][name], "Input mismatch")
    data = pd.read_csv(ROOT / "hourly.csv")
    data["t"] = pd.to_datetime(data["t"], utc=True)
    windows, reversed_ranks, controls = [], [], {}
    for region, frame in data.groupby("region", sort=False):
        frame = frame.sort_values("t").reset_index(drop=True)
        check(frame.t.diff().iloc[1:].eq(pd.Timedelta("1h")).all(), "Irregular hours")
        x, y = frame.forecast.to_numpy(float), frame.actual.to_numpy(float)
        for i in range(4):
            start = len(frame) - (4 - i) * WEEK
            # Refit a simple calibration by least squares on strictly earlier rows.
            design = np.column_stack((x[:start], np.ones(start)))
            slope, offset = np.linalg.lstsq(design, y[:start], rcond=None)[0]
            raw = x[start : start + WEEK]
            stamp = frame.t.iloc[start].strftime("%Y-%m-%dT%H:%M:%SZ")
            result = {"region": region, "start": stamp}
            for k, values in (("published", raw), ("calibrated", raw * slope + offset)):
                scores = evaluate(region, frame, start, values)
                prior = reference["regions"][region][k][i]
                check(stamp == prior["week_start_utc"], "Unmatched week")
                for a, b in (
                    ("peak_mae_mw", "peak_mae_mw"),
                    ("hourly_mae_mw", "grid_mae_mw"),
                ):
                    check(
                        abs(scores[a] - prior[b]) <= 0.000002,
                        "Cross-framework mismatch",
                    )
                result[k] = scores
            a, b = result["published"], result["calibrated"]
            if (a["hourly_mae_mw"] - b["hourly_mae_mw"]) * (
                a["peak_mae_mw"] - b["peak_mae_mw"]
            ) < 0:
                reversed_ranks.append([region, stamp])
            windows.append(result)
            if i == 0:
                control = evaluate(region, frame, start, raw, duplicate=True)
                check(
                    control["native_mae_mw"] == a["hourly_mae_mw"], "MW values changed"
                )
                controls[region] = control
    check(reversed_ranks == reference["opposite_model_rankings"], "Rank mismatch")
    return {
        "gluonts": version("gluonts"),
        "metric": "GridshiftPeakMAE",
        "matched_calls": len(windows) * 2,
        "distinct_hours": len(windows) * WEEK,
        "opposite_model_rankings": reversed_ranks,
        "duplicate_controls": controls,
        "windows": windows,
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
