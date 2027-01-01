# When the forecast peak hour misses a higher load

Should a retrospective check of a day’s highest forecast stop after looking one hour either side of the forecast peak? In this historical sample, that window revealed 1,102 of 1,828 strict reversals (60.3%). It still missed 726. For a check of whether load ever exceeded the forecast peak, use the whole day.

## What stays fixed

Let F be the largest hourly forecast in MW on a balancing authority’s local Data Date. Let h be its Hour Number. Compare F with three reported demand values, each in MW.

- The demand at h.
- The highest demand in h − 1 through h + 1, clipped to that same date.
- The highest demand for that date.

A **miss** requires demand at h strictly below F and the daily maximum strictly above F. A **catch** requires a miss plus a window maximum strictly above F. The forecast threshold stays at F even if the selected hour changes. This tests a daily peak level. An hourly error calculation uses a different threshold at each hour.

The screen found 14,533 dates with demand above F somewhere in the day. Among these, demand at h already exceeded F in 12,636, exactly matched F in 69 and fell below F in 1,828. Equal values are outside the strict reversal count.

| Window about h | Misses detected | Still outside |
| --- | ---: | ---: |
| Fixed hour | 0 | 1,828 |
| ±1 hour | 1,102 | 726 |
| ±2 hours | 1,340 | 488 |
| ±3 hours | 1,434 | 394 |
| Whole day | 1,828 | 0 |

## Eligibility and sensitivity

The archived July 1, 2025 through November 30, 2026 records contained 748,179 rows for 31,172 observed area-date combinations across 63 codes. Each area-date counts once. Entirely absent dates are outside this denominator. The first failed check determines the exclusion.

| Exclusion | Area-days |
| --- | ---: |
| Hour labels differ from 1 through 24 exactly once | 151 |
| Consecutive UTC endings differ by anything other than one hour | 0 |
| Missing or nonpositive forecast or reported demand | 4,557 |
| A demand imputation flag remains | 52 |
| Tied daily maximum in either series | 1,899 |
| **Retained** | **24,513** |

Of the 63 codes, 55 qualified. AVRN, DEAA, GRID, GWA, SEPA, SIKE, WWA and YAD contributed no eligible days. The previous clock comparison covered AZPS, PSCO, FPL, IPCO, NWMT, NEVP, PNM, NYIS, PGE, SC, ERCO and SCL. The 43 other qualifying codes contributed 18,558 days, 1,335 misses and 792 catches at ±1 hour. A balancing authority’s footprint can span multiple states.

Requiring both the fixed-hour shortfall and the daily excess to reach at least 1% of F leaves 784 misses, of which 363 are caught at ±1 hour. Separately, requiring every hourly forecast-to-demand ratio to fall in [0.5, 2] retains 24,045 days with 1,791 misses and 1,085 catches. These are descriptive screens chosen for this comparison.

## Examples to reproduce

Every example below comes from the January–June 2026 source, counting its header as line 1. Each value after F gives the reported load minus F in MW. The three source lines correspond to the three gaps.

| Code | Local date | F (MW) | Fixed | ±1 | Day | Source lines |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| DUK | Jan 26 | 15,891 | −725 | −425 | +2,502 | 54911, 54912, 54924 |
| MISO | Mar 26 | 78,568 | −622 | −216 | +339 | 130172, 130171, 130170 |
| TVA | Apr 8 | 17,649 | −937 | +334 | +494 | 245577, 245576, 245589 |

For TVA, 17,983 MW at hour 7 crossed F. The highest load of 18,143 MW came at hour 20. A positive window result can therefore identify an exceedance without identifying the true peak.

The examples were selected after analysis. For each area, prefer strict reversals, then days meeting the ratio screen, then the largest smaller margin across the two sides of F. The first encountered breaks a tie. These selected examples cannot estimate prevalence. All aggregated counts use every eligible day.

## Reproduction

Use Python 3.10+ and its standard library. The programs require no network connection. In this directory run the following command for a quick check of the published examples and totals.

    python3 -B check.py

For the full historical calculation, pass the path to the archived extract. The first program regenerates results in memory and compares them with areas.json. The second matches the 1,320 example hours to source lines and recomputes all 55 sets of area counts in SQLite.

    python3 -B study.py /path/to/f14.csv.gz
    python3 -B check.py /path/to/f14.csv.gz

The compact release contains one complete example per area. Obtain the three original EIA Balance CSVs from the links below for a new calculation using the full source schema. Place them together in a folder named balance. The archive was captured December 23, 2026. Historical EIA data can change. The study checks the original file hashes in files.json by default. For a revised edition, check the changed source first and write a separate new file.

    python3 -B study.py balance
    python3 -B study.py balance --revised --out new-areas.json

The published counts were verified using the archived extract. The full-file reader was tested with the 1,320 example hours reconstructed in the corresponding CSV field layout. Source editions, column labels and file ordering can change. The reader stops on unknown required fields or split area-date groups.

Each areas.json object contains the code, eligible days, missed and caught counts and a single example. Its date is the source Data Date. Part refers to files.json. Array positions 0 through 23 correspond to Hour Numbers 1 through 24. Lines are original row numbers, UTC timestamps are hour endings and both numeric series are MW. The SHA-256 of the historical gzip extract is b73c8c0f10455df4a44681a6567a79adbbc0aa2530edeb59c695d9bf4017b202.

## Sources and scope

U.S. Energy Information Administration, [About the EIA-930 data](https://www.eia.gov/electricity/930-content/about.html) and Form EIA-930 Balance files.

1. [July–December 2025](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jul_Dec.csv)
2. [January–June 2026](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jan_Jun.csv)
3. [July–December 2026](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2026_Jul_Dec.csv)

This retrospective check uses reported records and does not establish which forecast was available at issue. The one-hour rule is a test scenario. No use by a particular operator, operational error, outage, avoided loss or institutional endorsement is inferred.
