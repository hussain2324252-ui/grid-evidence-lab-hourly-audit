# Grid calculator checks

2027-01-01 06:13 UTC · [Run log](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/actions/runs/53099034489) · [Tracker](https://www.sustainaius.com/forecast-log/) · [Replay](https://www.sustainaius.com/forecast-replay/)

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
| Operator comparison to last saved copy | 327 shared, 0 revised, 0 added, 0 absent, mean absolute gap change +0.00 MW on shared hours |
| Operator input | [California pairs used for comparison](operator.csv) |
| Tracker copy (UTC) | 2026-12-31 23:48 |
| Feed status | Review eia |
| California operator and forecast | 327 of 408 listed hours paired |
| Latest operator pair, start (UTC) | 2026-12-31 22:00 |
| Previous 24 hours including that start | 24 pairs, mean absolute gap 2,295.09 MW |
| Snapshot SHA-256 | 8f68a0affd25fc8a32e1f4ad9b6d7b185749d5c8ae8708d82ede2888b1425ff7 |
| Public tracker | Parsed |
| EIA API request | Request or validation failed |
| [EIA balance file](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv) | 2026_Jul_Dec · 183 pairs · SHA-256 a25c9c7d575cdf822ba7bd4045e29a46f991f114cf9a2dd6d39d90b9ac750841 |
| Delayed EIA-930 archive | [Catalyst Cooperative PUDL](https://docs.catalyst.coop/pudl/en/stable/data_sources/eia930.html) · [Archived hours](secondary.csv) · [Receipt](secondary.json) |
| Most recent paired UTC end in this archive | 2026-12-06T08:00 · kept separate from direct data |
| Archived CISO · 2026-12-05 | 24/24 · mean absolute gap 3,070.83 MW · historical only |
| Archived PJM · 2026-12-05 | 24/24 · mean absolute gap 3,187.54 MW · historical only |
| Archived AECI · 2026-12-05 | 24/24 · mean absolute gap 39.79 MW · historical only |
| Archived DUK · 2026-12-05 | 24/24 · mean absolute gap 88.04 MW · historical only |
| Archived CPLE · 2026-12-05 | 24/24 · mean absolute gap 92.38 MW · historical only |
| Archived CPLW · 2026-12-05 | 24/24 · mean absolute gap 7.54 MW · historical only |
| Archive availability | Archive unchanged since the last saved copy |
| EIA source | EIA-930 Balance CSV · 183 of 288 pairs, UTC hour endings |
| 2026-12-30 · CISO | 24/24 · mean absolute gap 1,618.33 MW · no shared hours |
| 2026-12-30 · PJM | 24/24 · mean absolute gap 2,921.50 MW · no shared hours |
| 2026-12-30 · AECI | 24/24 · mean absolute gap 101.17 MW · no shared hours |
| 2026-12-30 · DUK | 23/24 · mean withheld · no shared hours |
| 2026-12-30 · CPLE | 24/24 · mean absolute gap 466.42 MW · no shared hours |
| 2026-12-30 · CPLW | 24/24 · mean absolute gap 20.12 MW · no shared hours |
| 2026-12-31 · CISO | 9/24 · mean withheld · no shared hours |
| 2026-12-31 · PJM | 6/24 · mean withheld · no shared hours |
| 2026-12-31 · AECI | 7/24 · mean withheld · no shared hours |
| 2026-12-31 · DUK | 6/24 · mean withheld · no shared hours |
| 2026-12-31 · CPLE | 6/24 · mean withheld · no shared hours |
| 2026-12-31 · CPLW | 6/24 · mean withheld · no shared hours |
| Source | [EIA hourly region data](https://www.eia.gov/electricity/gridmonitor/) · [Saved input pairs](observations.csv) |

Checks needing attention — calculator checks passed. See source status and warnings above.

EIA observations use UTC hour endings. Every dated output is a separate retrieval. No score for a partial day. A difference between downloads does not establish when a forecast was first issued. The separate archive uses reported demand and forecast in MWh over one hour, numerically equal to mean MW. The operator comparison uses the latest available values and UTC interval starts. Missing data stay missing. A delayed federal feed is separate from the operator series.
