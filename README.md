# Grid calculator checks

2027-01-01 06:17 UTC · [Run log](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/actions/runs/53099539756) · [Tracker](https://www.sustainaius.com/forecast-log/) · [Replay](https://www.sustainaius.com/forecast-replay/)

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
| Operator comparison to last saved copy | 327 shared, 0 revised, 7 added, 0 absent, mean absolute gap change +0.00 MW on shared hours |
| Operator input | [California pairs used for comparison](operator.csv) |
| Tracker copy (UTC) | 2027-01-01 06:16 |
| Feed status | Ready |
| California operator and forecast | 334 of 408 listed hours paired |
| Latest operator pair, start (UTC) | 2027-01-01 05:00 |
| Previous 24 hours including that start | 24 pairs, mean absolute gap 2,327.13 MW |
| Snapshot SHA-256 | 17d1988cef541fbb904ac44a5be9c3e9e2c5e4f83793dd1832b3a1f7d0964555 |
| Public tracker | Parsed |
| EIA API request | HTTP 200 |
| EIA Open Data · fresh response | Selected rows SHA-256 9e9b21943e3dc016f660f931db4d5c50ef02075683c8850079e6c48332c879a4 |
| Delayed EIA-930 archive | [Catalyst Cooperative PUDL](https://docs.catalyst.coop/pudl/en/stable/data_sources/eia930.html) · [Archived hours](secondary.csv) · [Receipt](secondary.json) |
| Most recent paired UTC end in this archive | 2026-12-06T08:00 · kept separate from direct data |
| Archived CISO · 2026-12-05 | 24/24 · mean absolute gap 3,070.83 MW · historical only |
| Archived PJM · 2026-12-05 | 24/24 · mean absolute gap 3,187.54 MW · historical only |
| Archived AECI · 2026-12-05 | 24/24 · mean absolute gap 39.79 MW · historical only |
| Archived DUK · 2026-12-05 | 24/24 · mean absolute gap 88.04 MW · historical only |
| Archived CPLE · 2026-12-05 | 24/24 · mean absolute gap 92.38 MW · historical only |
| Archived CPLW · 2026-12-05 | 24/24 · mean absolute gap 7.54 MW · historical only |
| Archive availability | Archive unchanged since the last saved copy |
| EIA source | EIA Open Data v2 · 287 of 288 pairs, UTC hour endings |
| 2026-12-30 · CISO | 24/24 · mean absolute gap 1,618.33 MW · 0 changed on 24 shared hours |
| 2026-12-30 · PJM | 24/24 · mean absolute gap 2,921.50 MW · 0 changed on 24 shared hours |
| 2026-12-30 · AECI | 24/24 · mean absolute gap 101.17 MW · 0 changed on 24 shared hours |
| 2026-12-30 · DUK | 23/24 · mean withheld · 0 changed on 23 shared hours |
| 2026-12-30 · CPLE | 24/24 · mean absolute gap 466.42 MW · 0 changed on 24 shared hours |
| 2026-12-30 · CPLW | 24/24 · mean absolute gap 20.12 MW · 0 changed on 24 shared hours |
| 2026-12-31 · CISO | 24/24 · mean absolute gap 2,300.25 MW · 0 changed on 24 shared hours |
| 2026-12-31 · PJM | 24/24 · mean absolute gap 3,286.29 MW · 0 changed on 24 shared hours |
| 2026-12-31 · AECI | 24/24 · mean absolute gap 67.96 MW · 0 changed on 24 shared hours |
| 2026-12-31 · DUK | 24/24 · mean absolute gap 250.50 MW · 0 changed on 24 shared hours |
| 2026-12-31 · CPLE | 24/24 · mean absolute gap 128.50 MW · 0 changed on 24 shared hours |
| 2026-12-31 · CPLW | 24/24 · mean absolute gap 20.29 MW · 0 changed on 24 shared hours |
| Source | [EIA hourly region data](https://www.eia.gov/electricity/gridmonitor/) · [Saved input pairs](observations.csv) |

Checks needing attention — calculator checks passed. See source status and warnings above.

EIA observations use UTC hour endings. Every dated output is a separate retrieval. No score for a partial day. A difference between downloads does not establish when a forecast was first issued. The separate archive uses reported demand and forecast in MWh over one hour, numerically equal to mean MW. The operator comparison uses the latest available values and UTC interval starts. Missing data stay missing. A delayed federal feed is separate from the operator series.
