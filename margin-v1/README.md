# Grid Evidence Lab · Forecast margin verification, version 1.0

This kit reproduces a historical test in three U.S. balancing areas. It checks how often a fixed margin above the day-ahead forecast would have covered the reported demand in September 2025. Each area uses its own August data to set the margin. The program runs offline using only the Python standard library.

## Run the comparison

From the repository root, run the following command using Python 3.9 or later. Leave [the original CSV](../study-v1.0/energy.csv) in its study folder. On Windows, use `py -3` if needed.

    python3 margin-v1/check.py

For a 95th-percentile test and a separate 500 MW comparison, run

    python3 margin-v1/check.py --percentile 95 --custom-mw 500

For full numeric output, use

    python3 margin-v1/check.py --percentile 90 --custom-mw 500 --json > results.json

The program accepts whole percentiles from 50 through 100 and whole MW from 0 through 1,000,000. Defaults are 90 and 0. The readable table omits a duplicate fixed row when the comparison is zero. JSON always includes `calibrated`, `fixed` and `zero` under each grid in `areas`. A failed archive check or invalid setting produces an error and a nonzero exit status.

[Open the forecast buffer calculator](https://lab.sustainaius.com/buffer/) · [Method and worked example](https://lab.sustainaius.com/buffer/method/) · [Data and standalone ZIP](https://lab.sustainaius.com/buffer/data/)

To compare the browser engine with Python for all 51 percentiles and three grid areas, run `node margin-v1/test.mjs` with Node.js 22+ and Python 3 on your path. This also checks fixed margins, missing or repeated hours and the hourly export. The standalone ZIP places the CSV beside its script. The GitHub copy reads the same bytes from the original study directory.

## Download or regenerate the complete results

The [153-row comparison CSV](percentiles-v1.csv) contains all 51 percentile settings for each of the three grid areas. These are calculated results from the [hourly input](../study-v1.0/energy.csv). The [public data page](https://lab.sustainaius.com/buffer/data/#percentiles) provides the matching download.

From the repository root, verify the released file or write a new copy with Python 3.9 or later.

    python3 -B margin-v1/export.py --verify
    python3 -B margin-v1/export.py > comparison.csv

Rows run from P50 through P100, with CISO, PJM and AECI in that order. The rank counts from one. The margin and maximum remaining gap use MW. The sum of remaining gaps and the unused margin over the hourly intervals use MWh. Counts, including the longest consecutive run above the margin, use hours. Coverage is 100 times the covered hours divided by 720, rounded to six decimal places. UTC hour endings determine the months. Every row uses the same September observations for its area, so the comparisons share a test set.

The result file uses ASCII with LF line endings and has SHA-256 digest `15afb21313da7e5b94235227e3c6ce60bcec2299102576bc7cefd997af505f1a`. The two implementations compare the screen calculation with every published row.

## Reproduce the arithmetic

1. Match the area and UTC hour ending. Use all hour endings from 00 through 23 UTC on each date. For each hour compute the positive gap in MW as the larger of zero and actual demand minus the forecast. This keeps hours when the forecast met or exceeded demand.
2. Sort all 744 August gaps in ascending order. For percentile *p*, select the value at position *ceil(744 × p / 100)*, counting from one. The 90th percentile uses position 670. Keep this margin fixed throughout September.
3. For each of the 720 September hours, an exceedance occurs only when the positive gap is strictly larger than the margin. A tie is covered. Coverage is 100 × (720 − exceeded hours) / 720. The longest run counts consecutive exceedances, including those spanning midnight.
4. Calculate the residual as the positive part of gap minus margin, the unused allowance as the positive part of margin minus gap, and the absorbed amount as the smaller of gap and margin. Each interval lasts one hour. Summing these MW quantities multiplied by one hour gives MWh. The maximum hourly residual is in MW.
5. The program checks two identities for every comparison. Absorbed plus residual must equal the total positive gap. Absorbed plus unused must equal the margin multiplied by 720 hours.

For example, gaps of 10, 15, 20 and 3 MW against a 10 MW margin give 2 exceeded hours, 50% coverage, 15 MWh residual, a 10 MW maximum residual, 7 MWh unused and a longest run of 2 hours.

## Expected default results

| Grid | August P90 (MW) | Hours exceeded | Coverage | Residual (MWh) | Max residual (MW) | Unused (MWh) | Longest run (h) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| CISO | 5,857 | 66 | 90.83% | 64,668 | 3,275 | 2,893,250 | 4 |
| PJM | 7,266 | 42 | 94.17% | 35,528 | 2,809 | 3,443,737 | 8 |
| AECI | 47 | 103 | 85.69% | 2,798 | 151 | 22,008 | 8 |

The historical percentile does not promise the same coverage next month. Repeatedly choosing settings after observing September makes any resulting choice exploratory. These calculations describe archived forecast differences. They cannot establish original issue times, reserve requirements, realized costs, outages or unserved energy.

## Data

The included [Grid Evidence Lab snapshot](https://lab.sustainaius.com/verify/day/energy.csv) has 4,392 rows across CISO, PJM and AECI. See the [archive methods](https://lab.sustainaius.com/methods/#hourly-data) and [U.S. Energy Information Administration EIA-930 definitions](https://www.eia.gov/electricity/930-content/about.html).

The SHA-256 digest of the original CSV bytes is `3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a`. Saving the file from a spreadsheet or changing its line endings may alter that digest. The checker verifies the exact bytes and checks each expected area and hour before producing results.
