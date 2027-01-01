# Can an incorrect hourly pairing produce a lower error score?

Grid Evidence Lab • Internal reproducibility study 1.0 • 29 December 2026

**Yes, in this fixed extract.** Holding the same 4,248 demand rows constant, replacing each archived forecast with the preceding hour’s forecast reduced pooled mean absolute error from 1,943.67 MW to 1,531.90 MW. The source labels still put those observations in different delivery intervals. Selecting a time convention because it produces the lowest error can therefore be misleading. Preserve both timestamps and their meanings when joining two series.

The study deliberately alters the pairing. It does not identify a real source error. See SOURCES.md for data credit, reuse terms and exact input digests.

## Reproduce the result

Extract all files into a fresh folder. Review the code before running it. Run from that folder with Python 3.9 or later and its standard library. No network, packages, accounts or credentials are required.

    python3 -B verify.py

To run the bundled browser rule engine as well, use Node.js 18 or later with the following command.

    python3 -B verify.py --engine

On Windows, replace python3 with py -3 if needed. The first command checks the manifest, verifies the archived timestamp grid and regenerates the area-day results and summary in a temporary directory. The optional switch adds seven JavaScript scenarios and compares the scores against the Python calculations. The supplied SHA-256 manifest detects local changes relative to the bundle. It cannot authenticate the publisher.

For your own copies of the output, choose unused output filenames.

    python3 -B check.py energy.csv recomputed.csv > recomputed-summary.json
    node clock_probe.cjs energy.csv engine.js > recomputed-engine.json

## Same dates, two day boundaries

The input contains one row per area and UTC hour ending from 1 August through 30 September 2025. It covers CISO, PJM and AECI. Each row has demand and a day-ahead forecast in megawatts. Restrict both substitutions to 2 August through 29 September inclusive. All 24 hours of each date must have a previous and a next forecast. This yields 59 dates per area, or 177 area-days.

Within each area-day, hold demand fixed at its earliest maximum. For each of the three possible pairings subtract the forecast from that same demand. A sign reversal means the baseline and substituted gaps have opposite, nonzero signs. Zero gaps stay in the denominator. The shared input timestamp cannot independently confirm the original forecast clock.

| Definition of UTC day | Previous forecast | Next forecast | Both reverse | At least one reverses |
| --- | ---: | ---: | ---: | ---: |
| Date of interval end | 35 | 41 | 5 | 71 of 177 (40.1%) |
| Date of interval start | 36 | 40 | 6 | 70 of 177 (39.5%) |

The end-date group includes hour endings 00:00 through 23:00 UTC. The start-date group includes hour endings 01:00 through midnight at the beginning of the next date. Only the day boundary changes. The two definitions use the same date labels with different endpoint observations. The tests overlap and do not provide independent samples. Count a reversal in either direction once per area-day by subtracting the overlap.

| Area, UTC end-date group | Previous | Next | Both | At least one |
| --- | ---: | ---: | ---: | ---: |
| CISO | 10 | 16 | 0 | 26 of 59 |
| PJM | 10 | 10 | 0 | 20 of 59 |
| AECI | 15 | 15 | 5 | 25 of 59 |

## What survives a join?

The engine probe uses 4,248 rows per scenario, the same 177 UTC end-date area-days multiplied by 24. It generates both timestamp fields from the archived labels under controlled assumptions. The bundled auditor 1.1 also reports whether it received a single timestamp. Shared timestamps trigger a warning in the web interface even when the numeric score is available. The bundled engine runs the same calculations locally for each set of inputs.

| Input scenario | One-hour shifts detected | Rows scored | Pooled MAE in MW |
| --- | ---: | ---: | ---: |
| Same interval, both labels at end | 0 | 4,248 | 1,943.67 |
| Same interval, end and equivalent start labels | 0 | 4,248 | 1,943.67 |
| Forecast boundary unspecified | 0 | 0 | Withheld |
| Previous forecast, both times retained | 4,248 | 0 | Withheld |
| Previous forecast, only demand time retained | 0 | 4,248 | 1,531.90 |
| Next forecast, both times retained | 4,248 | 0 | Withheld |
| Next forecast, only demand time retained | 0 | 4,248 | 2,966.88 |

The last four scenarios impose a shift before scoring. The paired scenarios differ only in which time fields reach the engine. With both labels preserved, every deliberately mismatched pair is flagged. With a single shared label, the engine cannot see that the wrong forecast was joined. Absence of flags under that condition gives no assurance of alignment.

Mean absolute error (MAE) uses all scored hours, not only peaks. It pools absolute gaps in MW with equal weight per observation. Large systems can dominate. A lower pooled score need not mean improvement in every area. For example, among the same interior hours, substituting the preceding forecast raises AECI MAE from 35.32 MW to 147.75 MW.

## Why other published counts differ

- A separate comparison at two valid peak choices produces 48 reversals among all 183 area-days. That comparison uses the correctly labeled demand and forecast at the hour of peak demand and again at the hour of peak forecast. It never substitutes a neighboring forecast.
- Checking only one shift direction at a time admits one additional boundary date per area. Earlier forecasts give 37 of 180 on 2 August through 30 September. Later forecasts give 42 of 180 on 1 August through 29 September. These windows overlap.
- records.csv lists overlapping windows separately. Filter group to end_date, end_date_interior or start_date_interior before aggregating. A blank shift cell means the entire date lacked a complete neighboring series for that direction. There are 183 + 177 + 177 analysis rows. Do not treat these as 537 distinct area-days.
- summary.json contains counts, paired examples and hourly mean absolute errors. clock_probe.json records the seven engine scenarios.

This internal analysis is limited to the specified archival extract and controlled comparisons. It cannot establish the historical incidence of bad joins, original release times, operational reliability, economic savings, third-party participation or institutional use.

**Documentation update, 1 January 2027.** Only this study README and its entry in the local manifest have changed since the [earlier copy](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/tree/a8c48498bfdcbcccf017769d904d1437deed524e/study-v1.0). The study data, calculations and results are unchanged.
