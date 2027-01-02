# Grid calculator checks

2027-01-02 11:45 UTC · [Run log](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/actions/runs/53292772903) · [Tracker](https://www.sustainaius.com/forecast-log/) · [Replay](https://www.sustainaius.com/forecast-replay/)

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
| Operator comparison to last saved copy | 334 shared, 0 revised, 17 added, 0 absent, mean absolute gap change +0.00 MW on shared hours |
| Operator input | [California pairs used for comparison](operator.csv) |
| Tracker copy (UTC) | 2027-01-01 23:56 |
| Feed status | Ready |
| California operator and forecast | 351 of 432 listed hours paired |
| Latest operator pair, start (UTC) | 2027-01-01 22:00 |
| Previous 24 hours including that start | 24 pairs, mean absolute gap 1,371.71 MW |
| Snapshot SHA-256 | 85810ebb4811e8155e4f1d72f7e4305994ea9b905eed265e480e206772cd5877 |
| Public tracker | Parsed |
| EIA API request | HTTP 200 |
| EIA Open Data · fresh response | Selected rows SHA-256 8e897704d0d8144922e6682ff41991940034064a2c43d7437d7cd76fec789933 |
| Delayed EIA-930 archive | [Catalyst Cooperative PUDL](https://docs.catalyst.coop/pudl/en/stable/data_sources/eia930.html) · [Archived hours](secondary.csv) · [Receipt](secondary.json) |
| Most recent paired UTC end in this archive | 2026-12-06T08:00 · kept separate from direct data |
| Archived CISO · 2026-12-05 | 24/24 · mean absolute gap 3,070.83 MW · historical only |
| Archived PJM · 2026-12-05 | 24/24 · mean absolute gap 3,187.54 MW · historical only |
| Archived AECI · 2026-12-05 | 24/24 · mean absolute gap 39.79 MW · historical only |
| Archived DUK · 2026-12-05 | 24/24 · mean absolute gap 88.04 MW · historical only |
| Archived CPLE · 2026-12-05 | 24/24 · mean absolute gap 92.38 MW · historical only |
| Archived CPLW · 2026-12-05 | 24/24 · mean absolute gap 7.54 MW · historical only |
| Archive availability | Archive unchanged since the last saved copy |
| EIA source | EIA Open Data v2 · 266 of 288 pairs, UTC hour endings |
| 2026-12-31 · CISO | 24/24 · mean absolute gap 2,300.25 MW · 0 changed on 24 shared hours |
| 2026-12-31 · PJM | 24/24 · mean absolute gap 3,286.29 MW · 0 changed on 24 shared hours |
| 2026-12-31 · AECI | 24/24 · mean absolute gap 79.21 MW · 0 changed on 24 shared hours |
| 2026-12-31 · DUK | 24/24 · mean absolute gap 258.54 MW · 0 changed on 24 shared hours |
| 2026-12-31 · CPLE | 24/24 · mean absolute gap 155.92 MW · 0 changed on 24 shared hours |
| 2026-12-31 · CPLW | 24/24 · mean absolute gap 17.25 MW · 0 changed on 24 shared hours |
| 2027-01-01 · CISO | 24/24 · mean absolute gap 1,398.62 MW · no shared hours |
| 2027-01-01 · PJM | 24/24 · mean absolute gap 2,634.08 MW · no shared hours |
| 2027-01-01 · AECI | 24/24 · mean absolute gap 45.46 MW · no shared hours |
| 2027-01-01 · DUK | 24/24 · mean absolute gap 228.00 MW · no shared hours |
| 2027-01-01 · CPLE | 13/24 · mean withheld · no shared hours |
| 2027-01-01 · CPLW | 13/24 · mean withheld · no shared hours |
| Source | [EIA hourly region data](https://www.eia.gov/electricity/gridmonitor/) · [Saved input pairs](observations.csv) |

Checks needing attention — calculator checks passed. See source status and warnings above.

EIA observations use UTC hour endings. Every dated output is a separate retrieval. No score for a partial day. A difference between downloads does not establish when a forecast was first issued. The separate archive uses reported demand and forecast in MWh over one hour, numerically equal to mean MW. The operator comparison uses the latest available values and UTC interval starts. Missing data stay missing. A delayed federal feed is separate from the operator series.

## Forecast peak window · UTC hour endings

Each UTC date groups hour endings 00 through 23. These boundaries differ from the balancing authority’s local reporting day.

F is the highest forecast in MW. The three gaps subtract F from demand at its forecast peak hour, the maximum within one hour on either side, and the maximum for that UTC date. The window stops at the date boundary.

A strict reversal requires a negative fixed gap and a positive daily gap. The ±1 window catches it only when its gap is positive.

| Area | UTC date | HE | F (MW) | Fixed | ±1 | Day | Result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| AECI | 2027-01-01 | 01 | 2,628 | -19 | -18 | -18 | No strict reversal |
| DUK | 2027-01-01 | 13 | 15,934 | +317 | +332 | +332 | No strict reversal |
| CPLE | 2027-01-01 | — | — | — | — | — | Hold · 13/24 hours |
| CPLW | 2027-01-01 | — | — | — | — | — | Hold · 13/24 hours |
| CISO | 2027-01-01 | 02 | 27,203 | +496 | +496 | +496 | No strict reversal |
| PJM | 2027-01-01 | 00 | 111,906 | -4,930 | -4,930 | -4,930 | No strict reversal |
| AECI | 2026-12-31 | 15 | 3,136 | -10 | +46 | +46 | Caught in ±1 |
| DUK | 2026-12-31 | 13 | 16,607 | +541 | +541 | +541 | No strict reversal |
| CPLE | 2026-12-31 | 13 | 10,507 | +72 | +72 | +72 | No strict reversal |
| CPLW | 2026-12-31 | 14 | 918 | +46 | +46 | +46 | No strict reversal |
| CISO | 2026-12-31 | 02 | 28,997 | -194 | -194 | +553 | Outside ±1 |
| PJM | 2026-12-31 | 12 | 116,394 | -9,121 | -5,686 | -5,686 | No strict reversal |

This retrospective check uses the two latest UTC dates present for the selected areas. Forecast availability at issue is unverified.

[Try a local-day case](https://lab.sustainaius.com/peak-window/) · [State outage comparisons](https://lab.sustainaius.com/state-check/)
