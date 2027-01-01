# A peak-hour scorer for scikit-learn

**In 8 of 16 held-out region-weeks, the two forecasting methods swapped places when we measured error at peak demand instead of across all hours.** In California ISO on September 17–23, 2025, calibration cut hourly mean absolute error from 1,783.49 to 1,616.64 MW. Across the seven daily demand peaks, mean absolute error rose from 526.57 to 836.02 MW.

[Results by week](results.json) · [Python scorer](score.py) · [Node bridge](bridge.cjs)

## Run locally

Use this folder inside the audit project, with the original `grid-checks.cjs` and `hourly.csv` in its parent. For a separate copy of the inputs, pass `--audit-dir /path/to/inputs`. The two input SHA-256 values in the script must match. Preserve LF endings, including the absence of a terminal newline in the frozen CSV.

Python 3.12.16 and Node.js 24.24.0 were used. A fresh environment needs a one-time installation of the pinned Python dependencies. The computation runs offline without Node packages, API keys or a server.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python score.py > local.json
diff -u results.json local.json
~~~

The script requires unrounded hourly MAE scores to agree within 10⁻⁸ MW. Published JSON rounds to six decimals. Small last-place differences can occur on other numerical libraries and platforms.

## What calls what?

[scikit-learn 1.8 cross_validate](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.cross_validate.html) fits each estimator and calls the supplied `GridScorer` instance with the fitted estimator, held-out predictors and observed demand. The scorer sends UTC interval-end hours, actual MW and predictions to a short-lived local Node process. [bridge.cjs](bridge.cjs) invokes the unchanged toolkit's `inspect` and `audit` functions. Its returned values feed the scorer's dictionary, including negative hourly and peak MAE. The report converts those scores back to positive error magnitudes.

The scorer checks hourly MAE against scikit-learn's built-in negative MAE scorer. It separately checks the two timestamp selections and both signed errors against NumPy for every day. A disagreement, invalid fold or failed subprocess stops the run. There were 32 successful scoring calls, plus four deliberately corrupted test folds.

## Design

- The [EIA-930](https://www.eia.gov/electricity/930-content/about.html) snapshot has 5,784 demand and forecast pairs. ERCO covers January 2–February 28, 2025. CISO, PJM and AECI cover August 1–September 30, 2025. Each UTC date groups 24 hour-ending labels from 00 to 23.
- Each region uses [TimeSeriesSplit](https://scikit-learn.org/1.8/modules/generated/sklearn.model_selection.TimeSeriesSplit.html) with four consecutive 168-hour test blocks ending at the sample's end. The first fit uses 720 earlier hours for ERCO and 792 for each other region. Training expands by a week each time. The 2,688 distinct held-out hours yield 112 region-days, scored once per method.
- **Published** uses the archived EIA forecast unchanged. **Calibrated** uses [ordinary least squares](https://scikit-learn.org/1.8/modules/generated/sklearn.linear_model.LinearRegression.html) with an intercept fitted to earlier observed demand and archived forecasts. The only predictor is the same hour's archived forecast. The timestamp is for scoring only.
- Hourly MAE averages absolute errors over all 168 test hours. Peak MAE uses one error at each day's highest actual demand. The check requires a unique maximum for actuals and forecasts for both methods. All 112 held-out days met this condition. The run stops if that changes.
- A model-ranking change means the two MAEs favor different methods in the same week. A separate `reversals` field counts days when forecast minus demand has strictly opposite signs at the two peak hours. These counts answer different questions.

## Falsification test and limits

In each region's first test week, copy the first timestamp over the second without changing the order or values of either MW vector. Native MAE stayed identical in all four cases. The toolkit rejected all four duplicate hours. This tests the added timestamp validation. A scalar MAE metric has no timestamp input.

This is a local interoperability experiment by Grid Evidence Lab using published software. It establishes no outside adoption or endorsement. The archived records may reflect revisions, and the exercise does not establish which values were available at issuance. Weekly differences are descriptive, with no claims of statistical significance, operational savings or national representativeness. The script and bridge use the audit project's MIT license.
