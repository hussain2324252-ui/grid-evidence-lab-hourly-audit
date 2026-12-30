# Grid Evidence Lab regional checks

30 December 2026 · Static JSON API, version 1 · AI-assisted research

Use HTTP GET on [index.json](https://raw.githubusercontent.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/main/api/v1/index.json). Replace the last filename with any endpoint below. Use the commit ID in place of main to retain a particular edition. Files are snapshots without live alerts, user inputs or an uptime guarantee.

| File | Question | Scope |
|---|---|---|
| clock.json | Does the previous date's same Hour Number identify a value 24 hours earlier? | Three U.S. clock transitions, two worked reversals in examples.csv |
| peaks.json | Can the summer peak labels in the EIA October 15 article be recovered? | EIA Data Date and positive reported demand, rounded only at the end |
| history.json | How often does the direction of error depend on the hour selected? | Ten June–September periods, UTC hour-ending dates, complete positive pairs only |
| prior.json | Which forecast rules and file fingerprints were specified in advance? | Separate exercise for January 2–8, 2027. Outcomes pending |

## Use the two examples as software tests

Download the folder and run `python3 -B check.py` with Python 3.9 or later. Compare absolute differences in MW against the demand for the target hour. The archived forecast, the previous local date's same ordinal and the value exactly 24 UTC hours earlier give three different error sums. Divide each by the same number of matched intervals. Row references count the CSV header as one. LDWP uses the July–December 2025 file. BPAT uses July–December 2026. The test only addresses the case where the intended lag is exactly 24 hours.

Three dates contribute 180 area-days. Of 151 with a preceding local day of 23 or 25 hours, 93 have positive values at all common positions, 23 in spring and 24 in autumn. Among those, 91 retain the same ranking and two reverse it. The two examples are selected because their ranking changes. Other dates and systems may differ. The checks do not establish an error by any grid operator.

## Scope of verification

The offline check recomputes both examples and checks the published peak labels and aggregate totals for consistency. For a new calculation of the ten-season table, download the source in history.json, then run `python3 history.py path/to/core_eia930__hourly_operations.parquet` in a working copy with pandas, NumPy and PyArrow. That script checks the exact source digest, writes the selected hours and tables locally, and keeps zero transitions separate. Peak ties retain the earliest UTC ending. The UTC date convention differs from the EIA Data Date in the seven-peak test.

EIA Form 930 and [reporting notes](https://www.eia.gov/electricity/930-content/about.html) supply the operator records. The sources and fingerprints in index.json identify historical versions. The current URLs may contain newer records. Historical counts and history.py use the data source identified in history.json. Credit to Catalyst Cooperative, Public Utility Data Liberation, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Selection, grouping, calculations and interpretation are project work. No outside review, adoption, agency sponsorship or operational effect is claimed.
