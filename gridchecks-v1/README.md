# Gridshift 1.1 • What can a stable score conceal?

On 1 January 2027 the Lab compared **5,784 matched region-hours**. Two public editions of Catalyst Cooperative's PUDL data give **63 sign reversals in 240 eligible region-days** in both runs. Yet 65 hourly demand values differ. Four exact forecast matches become 1 MW underforecasts. The sign convention throughout this directory is **forecast minus demand**.

[Check a single day](https://www.sustainaius.com/grid-simulation/verify/) · [Results](results.json) · [All 65 changes](delta.csv) · [Release history](HISTORY.md) · [Voluntary learning exercise](https://www.sustainaius.com/grid-simulation/study/)

## Model selection experiment • 1 January 2027

[Run the GluonTS metric and next-week comparison](gluonts_eval/) or [run the scikit-learn scorer](framework/). Across 16 area-weeks, eight ranked two forecast methods differently at peak demand and across all hours. The [12 following-week decisions](gluonts_eval/decisions.json) include sensitivity to excluding each area. A [reproducible PUDL example](https://github.com/catalyst-cooperative/pudl-knowledge/pull/1) examines how revisions alone can affect the count of exact forecasts.

## Rerun offline

Run commands in this directory with LF line endings. Node.js 24 and Python 3.12 were used. No keys, registration, scheduler or paid service are needed.

~~~sh
node run.cjs
python3 restore.py
~~~

The first command runs all 12 toolkit tests and the peak benchmark. The second uses the Python standard library, the frozen EIA pairs and the 65-row change log. It reconstructs the **selected four columns and hours** of both PUDL versions in memory, checks their sorted CSV hashes and recomputes the benchmark with separate Python logic. It does not reconstruct the full Parquet archives. These are two implementations run by the lab. Neither establishes third-party use.

For each region, group the hour-ending timestamps by UTC date. Require 24 paired hours and a unique maximum for each series. Exclude one tied AECI day. Count a reversal only if the two signed errors have a strictly negative product. CISO 23/61, ERCO 15/58, PJM 20/61, AECI 5/60. These retrospective results cover the selected sample only. No issuance timestamps or historical availability are inferred.

## Compare the original archives and the released GridStatus parser

The optional full run downloads two versioned source files (about 187 MB total). Use an isolated environment. The requirements pin the directly tested packages. Transitive packages may change.

~~~sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
base=https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop
curl -fL "$base/v2026.12.0/core_eia930__hourly_operations.parquet" -o new.parquet
curl -fL "$base/v2025.11.0/core_eia930__hourly_operations.parquet" -o old.parquet
python extract.py new.parquet old.parquet
node run.cjs --full > replay.json
diff -u results.json replay.json
~~~

The script verifies both Parquet digests before extraction. It selects the reported demand and forecast fields for exactly the same four areas and times. The 2026.12 edition agrees with all frozen EIA pairs. In the 65 differing hours the later reported demand is 1 MW higher, all in AECI, with unchanged forecasts. At 05:00 UTC on 15 September 2025 the reported demand changes from 2,374 to 2,375 MW against a forecast of 2,374 MW. We cannot infer the reason for the difference or assign it to any publisher.

The other check reshapes the frozen EIA records into 11,568 D/DF entries locally. It passes them through the unmodified internal region adapter in [GridStatus 0.38.0](https://pypi.org/project/gridstatus/0.38.0/). The 5,784 output pairs match by interval end. A deliberate start-time substitution changes 5,780 overlapping pairs and leaves four keys on each side unmatched. It is a sensitivity test. Realigning the labels restores agreement. The lab did not find a GridStatus defect or independently measure demand.

## Forecast selection cross-check

[GridStatus proposal 1053](https://github.com/gridstatus/gridstatus/pull/1053) contains a native Python regression test. The additional checker here runs that proposed selector in both row orders and passes the selected hours into the original JavaScript toolkit. No JavaScript dependency is added to GridStatus. These checks are distinct from the test above on released software.

~~~sh
git clone --no-checkout https://github.com/hussain2324252-ui/gridstatus.git proposal
git -C proposal checkout --detach 717113e5c6769c1c788f699008c86850e01ae1c6
python check_selector.py ./proposal > selector-local.json
diff -u selector-result.json selector-local.json
(cd proposal && python -m pytest -q gridstatus/tests/test_load_forecast_vintages.py gridstatus/tests/test_load_forecast_provider.py)
~~~

One release sits precisely at the first delivery start. With the cutoff at that instant the release should be excluded for the first hour and eligible for the second. The selected values and actuals come from CISO at 02:00 and 03:00 UTC on 22 August 2025. The other versions and publication times are synthetic. The test uses the ERCOT schema for its publication field only. Expected errors are +430 MW and −991 MW. Both input orders matched and the two focused Python files passed 24 tests locally. No claim is made about hosted checks, acceptance or adoption.

## Sources and reuse

- [U.S. EIA, EIA-930 Balance, first half of 2025](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jan_Jun.csv), SHA-256 fac4bb991dfa1dab3b4b35300ccab54ac99be13a40ce91954db8ddafb2816242. ERCO, January 2 through February 28 UTC.
- [Second half of 2025](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jul_Dec.csv), SHA-256 1146158b972439db7c7f4cc7d0491e07644ddbf244d03b8ecb44cb2c833d10f1. CISO, PJM and AECI, August 1 through September 30 UTC. Both source files were retrieved on January 1, 2027 and may be revised later. We selected Demand (MW) and Demand Forecast (MW) at UTC Time at End of Hour without filling gaps.
- [Catalyst Cooperative, PUDL](https://catalyst.coop/pudl/), [2025.11](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2025.11.0/core_eia930__hourly_operations.parquet) and [2026.12](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2026.12.0/core_eia930__hourly_operations.parquet). PUDL-derived values in delta.csv are adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected, aligned and differenced hourly reported energy, expressed numerically as average MW over one hour. All paths share EIA as the original source.
- Original lab code in this directory is MIT licensed. No participating institution or external user is implied by these tests.

## How to share a replication

Use the [local receipt checker](https://www.sustainaius.com/grid-simulation/verify/#receipt) or repeat the steps above. Optionally [open a public issue](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/issues/new) with the revision, environment, commands, actual counts and any discrepancy. Report identical and differing outcomes alike. Do not include private data, learning records, tokens, or machine paths. A receipt can establish arithmetic agreement only. Please label practice runs.
