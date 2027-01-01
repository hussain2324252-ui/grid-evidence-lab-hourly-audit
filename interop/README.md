# Do the two daily peaks answer the same question?

This contributor-run comparison uses [UMass PeakTK](https://github.com/umassos/peak-tk/tree/d12f6df9fce825295085198f76c91f50117fdda5) and [Peak Check 1.1](../api/check_reference_hours.py). It tests agreement on the selected hours and signed MW differences. It documents a local application of public research software. It makes no claim of institutional use or endorsement.

## Result on the archived dates

[Day-level results](peak_results.csv) cover 11 ISO New England days and 10 PJM days. Both implementations selected the same 42 hours from the same 504 hourly pairs. The demand and forecast maxima coincided on 9 of 21 days. They occurred at different hours on 12 days. On 5 of those 12, switching hours reversed the sign of demand minus forecast. The examples were selected around published reference hours, so the counts do not estimate how often this happens across the grid.

On June 24, 2025 in PJM, the forecast reached its maximum at hour ending 15, with a gap of −789 MW at that hour. Demand reached its maximum at hour ending 18, with a gap of +4,205 MW there. These are paired errors at two hours, with no inference about lost load, capacity costs or forecast availability. The reported reference hour is a separate criterion.

## Reproduce

Use Python 3.12 and run these commands from the root of this branch. A sparse checkout avoids downloading the example datasets in PeakTK.

```sh
git clone --filter=blob:none --no-checkout https://github.com/umassos/peak-tk.git peak-tk
git -C peak-tk sparse-checkout set peaktk
git -C peak-tk checkout --detach d12f6df9fce825295085198f76c91f50117fdda5
python -m pip install numpy==2.3.5 pandas==2.2.3 scikit-learn==1.8.0
PYTHONPATH=peak-tk python interop/check_peak_tk.py
diff -u interop/peak_results.csv peak_results.csv
PYTHONPATH=peak-tk python interop/example_peak_hour_validation.py paired_hours.csv
```

The example accepts other paired hourly CSVs. It requires exactly 24 local hours ending 1 through 24 and a unique maximum per series. The archived days meet both constraints. Peak Check picks the earliest tie, while this comparison rejects tied maxima to avoid assuming a tie convention in PeakTK. The check also exercises shuffled, duplicate, incomplete and tied inputs.

## Sources and scope

PeakTK supplies `find_peak_hour_gt` and `peak_hour_accuracy`. Peak Check supplies the archive, the reference calculations and the CSV exporter in this example. Ages and revisions of the inputs are those of the [archived cases](../api/reference_hours.csv). The 2026 values come from EIA-930. The 2025 hourly values were adapted to local days from Catalyst Cooperative's [PUDL v2026.12.0](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2026.12.0/core_eia930__hourly_operations.parquet) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The operator reports identify reference hours. No model is trained and no live forecast is requested.
