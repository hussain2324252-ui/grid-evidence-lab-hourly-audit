# What changed after the first score?

A read-only Gridshift check for the public [grid-demand-forecasting](https://github.com/bradleyboehmke/grid-demand-forecasting) example. The example deliberately [keeps the first observed demand used to score each prediction](https://github.com/bradleyboehmke/grid-demand-forecasting/blob/bec651f1877953284ef8d605aadf81b2a14738bc/src/grid_forecast/batch.py#L13-L16). This exercise asks whether a later copy of the demand series would change the comparison with the operator forecast.

## Try it on one saved version

Use a local copy of the project's [December 29 state](https://github.com/bradleyboehmke/grid-demand-forecasting/tree/ce54296789dd25b07c1a5aa08bd9016984632b38) or a more recent state with the same schema. Keep [check_scores.py](check_scores.py) and [grid-checks.cjs](grid-checks.cjs) together. With Python 3.10+, pandas 2+, pyarrow and Node.js 20+ available, run

```sh
python check_scores.py /path/to/state
```

The state directory should contain both `predictions/prediction_log.parquet` and `data/live/eia930_demand.parquet`. Both files should come from the same commit. The program writes JSON to standard output. It does not fetch files, change scores, send data or start a schedule.

## A comparison with fixed coverage

The [December 19 state](https://github.com/bradleyboehmke/grid-demand-forecasting/tree/e18a74a7b9ac0829bb4a355d1b983846e9e1cd9c) and the [December 20 state](https://github.com/bradleyboehmke/grid-demand-forecasting/tree/75de1a6775d93daf74ec44f7a5988d2e7d0d954f) contain exactly the same 288 scored log entries, including the forecasts and the actuals used for scoring. The December 19 raw file agrees on all 288 hours. The December 20 file changes four demand values. Two of those four change which forecast is closer. No additional scored hours enter this comparison.

## Two example hours

In the December 29 state, 1,439 of 1,584 predictions had scores. All 1,439 matched a usable demand value by operator and UTC hour ending. The other 145 are outside this comparison. The raw series differed from the logged actual in 19 matched hours, all NEVP. In two of those hours the operator forecast became closer than the served forecast. Both forecasts stay fixed.

| NEVP · UTC end | Logged MW | Snapshot MW | Served MW | Operator MW | Closer with logged demand | Closer with snapshot demand |
|---|---:|---:|---:|---:|---|---|
| Dec 19, 2026 · 07:00 | 4,446 | 4,473 | 4,439.39 | 4,458 | Served | Operator |
| Dec 19, 2026 · 08:00 | 4,307 | 4,383 | 4,351.39 | 4,376 | Served | Operator |

Reported values are rounded here. The code compares unrounded absolute errors and treats ties separately. Over the same 240 NEVP hours, the mean absolute error of the served forecast changed from **173.32 MW to 174.23 MW**. The served forecast still had a lower mean absolute error than the operator overall on those hours. The hourly reversals do not establish an overall model ranking change or an operational loss.

## Repeat the exercise

1. Save each run’s input commit ID with its output. Compare the number of scored hours, changed demand readings and winner switches separately.
2. Check the two timestamps above in `delta`. Look for genuinely new operator-hour pairs before adding counts across runs.
3. If the number of scored hours grows, use a fixed intersection of keys to compare errors across versions. Keep the original first-score record intact.

[history.csv](history.csv) records a retrospective replay of 12 public commits spanning 11 run dates, including two commits for December 27. The first two had no scored hours. The same two reversals first appear in the [December 20 state](https://github.com/bradleyboehmke/grid-demand-forecasting/tree/75de1a6775d93daf74ec44f7a5988d2e7d0d954f) and persist in later states. Count them once. The date labels refer to the upstream examples. Grid Evidence Lab ran this replay separately. It establishes no upstream use or endorsement.

## Method and provenance

The adapter uses the [project’s operator mapping](https://github.com/bradleyboehmke/grid-demand-forecasting/blob/bec651f1877953284ef8d605aadf81b2a14738bc/config/operators.yaml) and preserves the logged served and operator forecasts. It checks unique UTC keys, discards unscored predictions, reports excluded scored rows, and uses the same paired rows on both sides. Absent intervals are never filled. The bundled [Gridshift module](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/cf8425f696023eac0e8acba2ed4a35bfa87d48f7/gridchecks-v1/grid-checks.cjs) computes demand revisions and forecast errors. It is unchanged from the linked version. Source data are from the upstream public example based on [U.S. EIA-930](https://www.eia.gov/electricity/930-content/about.html). No upstream raw data or prediction logs are included in this branch.
