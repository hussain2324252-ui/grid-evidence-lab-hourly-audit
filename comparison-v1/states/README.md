# Comparing annual electricity interruptions across U.S. states

An electricity analyst can check two claims separately. Which state had more minutes of interruptions per customer? Which had more interruptions per customer? Removing major event days can change the answer to one question while leaving the other unchanged.

## Kentucky and Michigan

| Year and state | Reported coverage | Minutes, all | Minutes, excluding major event days | Interruptions, all | Interruptions, excluding major event days |
|---|---:|---:|---:|---:|---:|
| 2025 Kentucky | 93.9% | 396.3 | 171.1 | 1.862 | 1.415 |
| 2025 Michigan | 94.4% | 608.6 | 161.0 | 1.418 | 1.038 |
| 2024 Kentucky | 93.8% | 537.7 | 145.7 | 1.783 | 1.216 |
| 2024 Michigan | 94.3% | 481.7 | 161.3 | 1.365 | 0.983 |

In 2025, Kentucky recorded 212.3 fewer minutes per customer with all days included and 10.1 more after excluding major event days. It recorded more interruptions under both conventions. In 2024, the minutes comparison reversed in the opposite direction. A repeated sensitivity can coexist with a change in which state has the larger value.

For a reproducible report, name the year, measure, customer coverage and event convention. Where the order reverses, show both comparisons. The annual indices describe non-momentary interruptions for the reported population. They cannot establish a cause, forecast performance or conditions for a particular customer.

## Pair results

Each unordered pair of states appears once per year. For each measure, compare the state values with all days included and again without major event days. Count a reversal only if the two differences have strictly opposite signs. Separate a tie in either measure before assigning the other four categories below. The data used here have no missing fields. A missing measurement would be reported separately.

| Year | Coverage in each state | Pairs | Duration alone reverses | Frequency alone reverses | Both reverse | Neither reverses | Any tie |
|---|---|---:|---:|---:|---:|---:|---:|
| 2025 | Unscreened | 1,225 | 220 | 106 | 84 | 812 | 3 |
| 2024 | Unscreened | 1,225 | 207 | 66 | 112 | 839 | 1 |
| 2025 | 90% to 100% | 120 | 16 | 13 | 3 | 88 | 0 |
| 2024 | 90% to 100% | 136 | 26 | 4 | 9 | 97 | 0 |

In 2025, exactly one measure reversed for 326 of 1,222 untied pairs. Of 120 pairs meeting the 90% to 100% screen in both years, three repeated a duration-only reversal (IL and MA, IL and RI, KY and MI). One repeated a frequency-only reversal (CA and CO). Screens are study choices. Each pair gets equal weight and shares states with other pairs, so these counts do not estimate the percentage of customers affected.

For separate measure totals, a tie in one measure need not exclude the other. Nebraska and New Hampshire tied in duration in 2025 while frequency reversed. This gives 191 frequency reversals across all pairs, including one excluded by the joint tie rule. The other 2025 ties involved frequency for Montana and South Dakota, and for New Hampshire and New Jersey.

## Reproduce the results

Use Python 3.9 or later and its standard library. Run these commands in this directory.

```sh
python3 -B study.py
python3 -B check_sql.py
```

The first command verifies the JSON extract against the archived CSV, then prints the full joint counts with and without coverage restrictions. The second verifies the CSV digest and checks each pair with SQLite directly from the CSV. Use `python3 -B study.py --write` to recreate the JSON extract. No network connection or API credentials are required.

In `states.json`, `minutes` denotes SAIDI and `count` denotes SAIFI, both annual per-customer averages. `All` includes all events and `Normal` excludes major event days as defined for IEEE reporting. Coverage is a percentage. The estimate uses different schedules for its numerator and denominator, so it can exceed 100%. The extract preserves such values. Applying a screen excludes values above 100% as well as those below the chosen floor. The district, territories and regional aggregates are excluded.

## Data

The U.S. Energy Information Administration publishes the IEEE figures from Form EIA-861 in the *Electric Power Annual*. The 100 state-year records agree with [Table 11.2](https://www.eia.gov/electricity/annual/table.php?t=epa_11_02.html) for 2024 and 2025. The measures also agree with the corresponding IEEE columns in [Table 11.4 for SAIDI](https://www.eia.gov/electricity/annual/table.php?t=epa_11_04.html) and [Table 11.5 for SAIFI](https://www.eia.gov/electricity/annual/table.php?t=epa_11_05.html). Online tables can change.

[Archived project CSV](https://github.com/hussain2324252-ui/sustainai-us-grid-resilience/blob/fd9c70cc9231d6840d4704abe0f14fbc0eb6c964/data/reliability.csv), SHA-256 `3f822c0ae27c2ff10a1fe57067f03dc24eb68bac4e3f82819e042e105c3c348d`. For Kentucky and Michigan, see rows 250–253 and 320–323, counting the header. The pair calculations are the project's own analysis.
