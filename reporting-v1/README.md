# Which hours are in the score?

Grid Evidence Lab · 30 December 2026 · AI-assisted internal analysis

Run `python3 reporting-v1/reproduce.py` from the repository root with Python 3.9 or later. On Windows, use `py -3 reporting-v1/reproduce.py`. The script checks both input files and runs offline using the standard library.

## Did the forecast improve?

Two snapshots from the [Forecast Publication Tracker](https://www.sustainaius.com/forecast-log/) cover the same 72 California ISO hours, December 27–29, 2026 Pacific time. The tracker saved A at 02:03:09 UTC and B at 23:51:20 UTC on December 29. B included 22 additional demand readings. These are archive times. The underlying reports are California ISO OASIS SLD_FCST day-ahead and actual values.

| Hours included | Earlier snapshot A | Later snapshot B |
|---|---:|---:|
| All available pairs | 41 | 63 |
| Mean absolute error on available pairs | 3,082.62 MW | 2,636.53 MW |
| Mean absolute error on the same 41 pairs | 3,082.62 MW | 3,082.62 MW |

**Reporting decision.** Show both samples. The 446.09 MW decrease (14.47%) came entirely from adding hours with a lower mean absolute error of 1,805.19 MW. All 41 common pairs were unchanged. Nine hours still lacked readings in B. These results do not demonstrate improved forecasting skill.

The [derived CSV](california.csv) uses UTC interval boundaries and one forecast column because the 72 forecast values matched across snapshots. Blank operator readings are missing. Average the absolute differences between forecast and operator readings before rounding. This extract supports numerical comparison only. It cannot establish when a forecast first became public.

## Did all three areas meet their margins together?

For each area, take the August 2025 hourly demand minus forecast, setting negative gaps to zero. Keep all 744 hours. Select the 670th ordered gap for P90 and the 707th for P95. Count September gaps at or below each fixed margin using [the archived EIA-930 extract](../study-v1.0/energy.csv) and matching UTC hour endings.

| September measure | P90 | P95 sensitivity |
|---|---:|---:|
| California ISO | 654/720 · 90.83% | 697/720 · 96.81% |
| PJM | 678/720 · 94.17% | 712/720 · 98.89% |
| Associated Electric Cooperative | 617/720 · 85.69% | 679/720 · 94.31% |
| Pooled area-hours | 1,949/2,160 · 90.23% | 2,088/2,160 · 96.67% |
| Hours when all three met their margins | 535/720 · 74.31% | 654/720 · 90.83% |

**December 30 review.** Recalculation confirmed the [Margin Lab](https://lab.sustainaius.com/buffer/) area figures. They require no correction. Report the two additional measures separately. A pooled figure above 90% can coexist with lower coverage for one area. Simultaneous coverage requires each area to meet its own margin in the same hour.

These historical checks describe reporting choices. Reserve requirements and operational effects remain outside their scope. P95 is an exploratory sensitivity check. The [method](https://lab.sustainaius.com/buffer/method/) and [EIA data notes](https://www.eia.gov/electricity/930-content/about.html) explain the scope and limits of the inputs.
