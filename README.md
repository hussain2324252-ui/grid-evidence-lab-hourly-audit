# Daily grid checks

2027-01-01 05:38 UTC · [Run log](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/actions/runs/53095628995) · [Tracker](https://www.sustainaius.com/forecast-log/) · [Replay](https://www.sustainaius.com/forecast-replay/)

Automated checks of archived examples and public data. These runs do not establish outside use, publication at issue or forecasting skill.

| Check | Result |
| --- | --- |
| Peak Check reference hours | Passed |
| Clock and prior-hour examples | Passed |
| Hourly auditor and JavaScript | Passed |
| Sensitivity | Passed |
| SQLite cross-check | Passed |
| Snapshot comparisons | Passed with one optional archive case omitted |
| Margin calculation | Passed |
| Margin export | Passed |
| Margin JavaScript | Passed |
| Reporting coverage | Passed |
| Peak Check | Passed for both peaks in three areas |
| Original comparison archive including optional case | Passed |
| Forecast Replay | Page reachable, example values present, recomputed margins +8 and -26 MW |
| Operator comparison to last saved copy | No previous matching copy. Difference withheld. |
| Operator input | [California pairs used for comparison](operator.csv) |
| Tracker copy (UTC) | 2026-12-31 23:48 |
| Feed status | Review eia |
| California operator and forecast | 327 of 408 listed hours paired |
| Latest operator pair, start (UTC) | 2026-12-31 22:00 |
| Previous 24 hours including that start | 24 pairs, mean absolute gap 2,295.09 MW |
| Snapshot SHA-256 | 8f68a0affd25fc8a32e1f4ad9b6d7b185749d5c8ae8708d82ede2888b1425ff7 |
| Public tracker | Parsed |
| EIA Open Data | Unavailable (HTTPError 403). No replacement data used. |

Checks needing attention — calculator checks passed. See source status and warnings above.

The separate rolling EIA check uses hourly period labels in UTC. A difference between downloads does not establish when a forecast was first issued. The operator comparison uses the latest available values and UTC interval starts. Missing data stay missing. A delayed federal feed is separate from the operator series.
