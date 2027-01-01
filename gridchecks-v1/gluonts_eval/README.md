# Which forecast would you choose for next week?

**Two criteria selected different methods in six of twelve historical decisions.** Each method had lower peak error three times in those six weeks. The magnitude of the differences varied sharply by region.

[Every decision](decisions.json) · [GluonTS results](results.json) · [scikit-learn results](../framework/results.json) · [Upstream PUDL example](https://github.com/catalyst-cooperative/pudl-knowledge/pull/1)

## Run the evaluation

From this directory use Python 3.12 and Node 24. Use a separate environment for the adjacent scikit-learn example. Neither calculation uses a hosted inference service. On Windows use the appropriate environment activation command.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python replay.py > local.json
diff -u results.json local.json
python decisions.py > local-decisions.json
diff -u decisions.json local-decisions.json
~~~

[replay.py](replay.py) uses the [GluonTS evaluator](https://ts.gluon.ai/stable/api/gluonts/gluonts.evaluation.html) from [awslabs/gluonts](https://github.com/awslabs/gluonts). Its custom metric calls Gridshift through the same [local bridge](../framework/bridge.cjs) used in the [scikit-learn implementation](../framework/). We supplied the original UTC hour labels because the callback receives value vectors. Each deterministic prediction is passed as one sample. This tests point estimates only.

Both runs use the same frozen EIA-930 input and JavaScript checker. The GluonTS run fits the calibration with NumPy least squares, then compares each hourly and peak error with the separately fitted scikit-learn run, allowing 0.000002 MW for rounding. The [full sample definition](../README.md) and [time split](../framework/README.md) are fixed. Four areas, four non-overlapping evaluation weeks per area and two methods give 32 successful metric calls per framework on 2,688 distinct region-hours. These are repeat runs by the same lab.

Four extra controls deliberately duplicate one timestamp per area. Each preserves the numeric forecast and load vectors. The unchanged native mean absolute errors illustrate why a separate label check is useful. GluonTS catches metric exceptions and returns NaN. The script checks the rejection record and NaN in the four controls. Four intentional warnings about GridshiftPeakMAE are expected. Any missing metric in an ordinary run fails the script.

## Results and limitations

Eight of 16 region-weeks had different retrospective winners for all-hour mean absolute error (MAE) and error at each day's highest demand. At CISO for September 17–23, 2025, calibration reduced hourly MAE from 1,783.49 to 1,616.64 MW but increased daily peak MAE from 526.57 to 836.02 MW.

[decisions.py](decisions.py) tests a separate question. For each area, either select the method with the lowest hourly MAE last week, or select the one with the lowest daily peak MAE last week. Use the chosen method for the following week's score. Ties favor the published series. In each area the first week sets the initial choice, leaving three evaluation weeks. Each has 168 hours and seven unique daily peaks. All twelve weeks receive equal weight.

| Selection rule | Following week's hourly MAE | Following week's peak MAE |
| --- | ---: | ---: |
| Lowest prior hourly MAE | 1,674.04 MW | 1,758.71 MW |
| Lowest prior peak MAE | 1,699.39 MW | 1,679.75 MW |

The peak-based rule reduced average peak error by 78.95 MW but raised average hourly error by 25.35 MW in this sample. Excluding ERCO reduces that 78.95 MW difference to **1.64 MW**. All four leave-one-area-out checks are in the [decision file](decisions.json). The decision script reads the published results file, which should be compared to the fresh output first.

These are exploratory comparisons of archived values. Historical release times were not established and later revisions could affect both training and scoring. There is no claim of operational savings, real dispatch decisions, independent adoption or a nationwide effect.

## Related release check

The [PUDL Knowledge contribution at a fixed commit](https://github.com/catalyst-cooperative/pudl-knowledge/tree/8e04225932d4bc43c77cae32b6180549de75f4e2/eia930) includes the original MIT comparison function in a self-contained example. Its [output](pudl-comparison.json) shows that the number of exact demand forecasts fell from 12 to 8 across two releases even though all forecasts were unchanged. The function compares 720 stored September 2025 UTC timestamps for AECI. These hours overlap the larger example. The example uses reported hourly energy in MWh. See the [source credits](../README.md#sources-and-reuse) for Catalyst Cooperative and EIA.

The lab ran the submitted code from the public pull request. The upstream project controls merging. This records neither an endorsement nor an upstream run.
