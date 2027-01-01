"""Reproduce the Grid Evidence Lab scorer demonstration. MIT license."""

import argparse
import csv
import hashlib
import json
import subprocess
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sklearn
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import LinearRegression
from sklearn.metrics import get_scorer
from sklearn.model_selection import TimeSeriesSplit, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer

HERE = Path(__file__).resolve().parent
DIGESTS = {
    "grid-checks.cjs": "b591d550a799fa21d1620f755e4bfcad0300f3b9c2c2cebdc0288a1b5799f9f5",
    "hourly.csv": "dd73165a219822a59050492df94b4db2c692b478b42ad573609401907ade6a9b",
}
FOLDS, WEEK = 4, 7 * 24


def require(condition, message):
    if not condition:
        raise ValueError(message)


def utc(hour):
    return datetime.fromtimestamp(int(hour) * 3600, timezone.utc).strftime("%Y-%m-%dT%H:00:00Z")


def data(folder):
    for name, digest in DIGESTS.items():
        require(hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest,
                f"Unexpected bytes in {name}")
    groups = defaultdict(list)
    with (folder / "hourly.csv").open(newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            hour = int(datetime.fromisoformat(row["t"]).timestamp()) // 3600
            groups[row["region"]].append([hour, int(row["forecast"]), int(row["actual"])])
    for region, rows in groups.items():
        matrix = np.array(rows, dtype=np.int64)
        require(np.all(np.diff(matrix[:, 0]) == 1), f"Invalid hour sequence for {region}")
        yield region, matrix[:, :2], matrix[:, 2]


def feature(X):
    """The model sees the archived forecast only. Column zero carries UTC time."""
    return X[:, 1:2]


class Published(RegressorMixin, BaseEstimator):
    """Pass the archived EIA forecast through with no statistical fitting."""

    def fit(self, X, y):
        self.n_features_in_ = X.shape[1]
        return self

    def predict(self, X):
        return feature(X).ravel()


class GridScorer:
    """scikit-learn scoring callable. Return a dictionary of numeric fold results."""

    def __init__(self, checker, region):
        self.checker, self.region = checker, region

    def __call__(self, estimator, X, y):
        predictions = estimator.predict(X)
        payload = {"region": self.region, "samples": [
            [int(t), float(a), float(p)] for t, a, p in zip(X[:, 0], y, predictions, strict=True)
        ]}
        run = subprocess.run(
            ["node", str(HERE / "bridge.cjs"), str(self.checker)],
            input=json.dumps(payload, allow_nan=False), text=True, capture_output=True,
            check=True, timeout=15,
        )
        result = json.loads(run.stdout)
        if "rejected" in result:
            raise ValueError("Grid checks rejected fold: " + result["rejected"][0])
        metrics, peaks = result["metrics"], result["peaks"]
        native = get_scorer("neg_mean_absolute_error")(estimator, X, y)
        require(metrics["n"] == len(y) and abs(metrics["mae"] + native) < 1e-8,
                "JavaScript and native scikit-learn hourly MAE differ")

        # Separate NumPy pass compares timestamps and both signed errors, including ties.
        require(len(peaks) * 24 == len(y), "Wrong day count")
        for d, pair in enumerate(peaks):
            start = 24 * d
            a, f = y[start:start+24], predictions[start:start+24]
            i, j = int(a.argmax()), int(f.argmax())
            tied = (a == a[i]).sum() > 1 or (f == f[j]).sum() > 1
            if tied:
                require(pair is None, "Tied day was retained")
            else:
                require(pair is not None and pair[::2] == [utc(X[start+i, 0]), utc(X[start+j, 0])]
                        and np.allclose(pair[1::2], [f[i]-a[i], f[j]-a[j]], atol=1e-8, rtol=0),
                        "Peak hours or errors disagree")
        unique = [pair for pair in peaks if pair is not None]
        require(unique, "No uniquely peaked days")
        return {
            "neg_grid_mae": -metrics["mae"], "neg_native_mae": native,
            "neg_peak_mae": -float(np.mean([abs(pair[1]) for pair in unique])),
            "eligible_days": len(unique),
            "reversals": sum(pair[1] * pair[3] < 0 for pair in unique),
        }


def evaluate(model, X, y, scorer, splits):
    scores = cross_validate(model, X, y, scoring=scorer, cv=splits, n_jobs=1, error_score="raise")
    return [{
        "week_start_utc": utc(X[test[0], 0]),
        "grid_mae_mw": round(float(-scores["test_neg_grid_mae"][i]), 6),
        "native_mae_mw": round(float(-scores["test_neg_native_mae"][i]), 6),
        "peak_mae_mw": round(float(-scores["test_neg_peak_mae"][i]), 6),
        "eligible_days": int(scores["test_eligible_days"][i]),
        "reversals": int(scores["test_reversals"][i]),
    } for i, (_, test) in enumerate(splits)]


def negative_control(X, y, scorer, split):
    """Replace the second held-out timestamp while leaving both MW vectors fixed."""
    moved = X.copy()
    idx = split[1]
    moved[idx[1], 0] = moved[idx[0], 0]

    def native(values):
        return cross_validate(Published(), values, y, cv=[split], error_score="raise",
                              scoring="neg_mean_absolute_error")["test_score"][0]

    require(native(X) == native(moved), "MW-only score unexpectedly changed")
    try:
        cross_validate(Published(), moved, y, scoring=scorer, cv=[split], error_score="raise")
    except ValueError as exc:
        if str(exc).startswith("Grid checks rejected fold: Duplicate hour"):
            return {"duplicate_at": utc(moved[idx[1], 0]), "native_mae_unchanged": True,
                    "grid_rejected": True}
        raise
    raise ValueError("Deliberately duplicated timestamp escaped detection")


def run(folder):
    results = {}
    reversals = []
    for region, X, y in data(folder):
        scorer = GridScorer(folder / "grid-checks.cjs", region)
        splits = list(TimeSeriesSplit(n_splits=FOLDS, test_size=WEEK).split(X))
        base = evaluate(Published(), X, y, scorer, splits)
        fitted = evaluate(make_pipeline(FunctionTransformer(feature), LinearRegression()),
                          X, y, scorer, splits)
        for b, m in zip(base, fitted, strict=True):
            require(b["eligible_days"] == m["eligible_days"] == 7, "Unmatched evaluation days")
            if (b["grid_mae_mw"] - m["grid_mae_mw"]) * (b["peak_mae_mw"] - m["peak_mae_mw"]) < 0:
                reversals.append([region, b["week_start_utc"]])
        results[region] = {
            "initial_training_hours": len(splits[0][0]),
            "published": base, "calibrated": fitted,
            "control": negative_control(X, y, scorer, splits[0]),
        }
    return {
        "scikit_learn": sklearn.__version__, "sha256": DIGESTS,
        "distinct_test_hours": len(results) * FOLDS * WEEK,
        "valid_scorer_calls": len(results) * FOLDS * 2,
        "opposite_model_rankings": reversals,
        "regions": results,
    }


if __name__ == "__main__":
    default = HERE.parent if (HERE.parent / "grid-checks.cjs").exists() else HERE.parent / "audit"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit-dir", type=Path, default=default)
    print(json.dumps(run(parser.parse_args().audit_dir.resolve()), indent=2, allow_nan=False))
