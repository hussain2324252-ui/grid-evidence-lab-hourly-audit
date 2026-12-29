# Why did the forecast score change?

**Grid Evidence Lab · 29 December 2026 · Offline comparison**

When error rises after a data refresh, ask whether the two scores covered the same hours. Then check which readings changed on the hours shared by both files. This tool reports both comparisons separately for each region. It runs locally on two CSVs or on two archived examples.

## Two checks with known answers

| Series | Hours, first to second | Shared hours | First MAE | Second MAE | Change in MAE on shared hours |
| --- | ---: | ---: | ---: | ---: | ---: |
| California ISO, Dec 26, 2026 | 5 → 14 | 5 | 449.2440 | 4,031.1979 | 0.0000 |
| New York ISO, Dec 20, 2026 | 24 → 24 | 24 | 164.7083 | 222.0833 | +57.3750 |

All errors are in megawatts (MW). MAE averages the absolute difference between demand and forecast. The signed gap equals demand minus forecast. Changes use the second value less the first, before rounding.

- **California.** The same saved day-ahead forecast was paired with two successive operator load extracts. The five common pairs stayed identical. Nine additional readings changed the average signed gap from −369.6640 to +3,738.7307 MW. Ten hours had no measured load in either extract. This is a partial day.
- **New York.** Compare P-7 forecasts from files dated December 19 and 20 for delivery on December 20, using the same 24 EIA-930 load readings. All 24 forecasts changed. At 18:00 UTC on December 20 the gap moved from −153 to +141 MW. The other strict reversal was at 04:00 UTC on December 21.

These are two short archived comparisons. They do not measure a change in model skill, establish first publication times or support a ranking of regions.

## Reproduce both cases

Download [the Lab's December 27 verification kit](https://lab.sustainaius.com/verify/grid-verify-1.0.zip). Keep that ZIP intact and put it in the root of the extracted GitHub project. From the project root, run the following with Python 3.9 or later. Windows users can substitute `py -3` for `python3`.

```sh
python3 -B changes/compare.py --kit grid-verify-1.0.zip --details
python3 -B changes/test_changes.py grid-verify-1.0.zip
```

The program verifies SHA-256 `8ab249eb3549c35c22d3259c7a9ce02e2dcfdb81582b6e19239b2590411c4ce3` before reading the two CSV members. It runs no code from the ZIP. Inspect the [California table](https://lab.sustainaius.com/verify/release/california/records.csv) and [source receipts](https://lab.sustainaius.com/verify/release/california/sources.json), or the [New York table](https://lab.sustainaius.com/verify/release/timing/nyiso.csv) and [report references](https://lab.sustainaius.com/verify/release/timing/reports.json). This check reuses the Lab's saved extracts. The 2025 alignment study in this repository is a different dataset.

## Compare two local files

Supply two CSV files with this exact header and one complete pair per region and UTC hour ending. The two example rows below are synthetic.

```csv
region,hour_ending_utc,actual_mw,forecast_mw
A,2026-01-01T01:00:00Z,90,100
A,2026-01-01T02:00:00Z,150,100
```

```sh
python3 -B changes/compare.py earlier.csv later.csv --details
```

Use the same load boundary, units and product in both files. Convert interval starts and local times to UTC hour endings first. Keep a separate record of source versions, extraction times and any excluded incomplete pairs. A missing pair is an absent row. A zero is a reading. The program rejects duplicate keys, blank values, non-hourly times and ambiguous time labels. It cannot detect incorrectly labeled intervals, revisions that cancel out between snapshots or hours absent from both files without a separate calendar.

The JSON output identifies both inputs by SHA-256. Compare `all_hour_change` with `shared_change`, then inspect additions, removals and changed columns. If there are no shared hours, the shared comparison is null. A changed demand value and a changed forecast can occur together. A strict sign reversal excludes a zero in either file. Output is rounded to four decimal places, with half ties away from zero. The program sends no data and writes no files. The optional details may identify individual hours. Keep sensitive output local.

**Review question.** Can you produce a pair of small synthetic CSVs for which the reported distinction between coverage and changed values breaks down? Please include the expected result and the exact revision in a [technical issue](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/issues/new/choose). Share only public or synthetic inputs.

The Lab used AI assistance for programming, tests and documentation. These are internal checks. No independent review or use by the named organizations is implied.
