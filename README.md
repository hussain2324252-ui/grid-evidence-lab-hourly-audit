# U.S. electricity demand forecast verification with EIA-930

Grid Evidence Lab offers offline Python, JavaScript and SQLite checks for hourly forecast alignment, revised data and one-sided forecast errors. Use the same archived observations for California ISO, PJM and Associated Electric Cooperative.

[Muhammad Aamir Mahmood](https://www.sustainaius.com/about/index.html) · [ORCID](https://orcid.org/0009-0007-4452-2627) · [Cite this software](CITATION.cff) · [Report a security concern privately](SECURITY.md)

| Research question | Reproduce it | Inspect the results |
| --- | --- | --- |
| What changes when we widen the peak window or exclude major event days? | [Two comparison studies with standalone tools](comparison-v1/README.md) | [Peak window](https://lab.sustainaius.com/peak-window/) · [State outages](https://lab.sustainaius.com/state-check/) |
| Can an unchanged peak count hide hourly revisions? | [Gridshift 1.1 • 5,784 pairs, two PUDL editions and a GridStatus check](gridchecks-v1/README.md) | [Replicate a day](https://www.sustainaius.com/grid-simulation/verify/) · [Before and after the game](https://www.sustainaius.com/grid-simulation/study/) |
| Did either peak match the published hour? | [Peak Check Reference Hours 1.1](https://lab.sustainaius.com/peak-check/reference/) | [All 21 answers and source reports](api/reference_hours.csv) |
| Did more readings lower the average, and do all three areas meet their margins together? | [Two reporting checks](reporting-v1/README.md) | [California pair data](reporting-v1/california.csv) |
| How often does a margin set in August cover demand in September? | [Forecast buffer test](margin-v1/README.md) | [Margin Lab](https://lab.sustainaius.com/buffer/) |
| Did the source values change, or did the sample grow? | [Snapshot comparison](changes/README.md) | [Forecast verification](https://lab.sustainaius.com/verify/) |
| Does shifting delivery hours affect the reported error? | [Hourly pairing study](study-v1.0/README.md) | [Interactive auditor](https://lab.sustainaius.com/auditor/) |

## Peak Check Reference Hours 1.1

[Open an ISO New England case](https://lab.sustainaius.com/peak-check/reference/#ISNE-2026-09-10) or [a PJM case](https://lab.sustainaius.com/peak-check/reference/#PJM-2026-09-01). To work offline, download [the standalone HTML](api/Peak_Check_Reference_Hours.html) using **Download raw file** and open it locally. No account is needed.

1. Choose a report and identify the interval it asks about. Hour ending 18 covers 17:00–18:00 local time. Each report supplies the reference time only.
2. Compare demand minus forecast in the same EIA row at the reference hour, demand peak and forecast peak. The earliest maximum wins a tie. On September 10 in New England, the reference gap is +82 MW and both peak gaps are −54 MW.
3. Save a JSON result locally with the source date, version and interval. For your own data, keep the 24-hour input separately. Only the built-in public examples have case links. No result is sent back to the Lab.

For a reproducible check, keep the HTML, [comparison file](api/reference_hours.csv) and [Python checker](api/check_reference_hours.py) in the same folder. Run `python3 check_reference_hours.py` with Python 3.10 or later. This checks all 63 hour and gap pairs. To check a built-in JSON export too, append its filename to the command. The check establishes numerical agreement only.

The 16 examples for 2026 use [EIA-930](https://www.eia.gov/electricity/930-content/about.html) Balance files archived on December 23, 2026. The five 2025 cases use selected hourly records from [Catalyst Cooperative, PUDL v2026.12.0](https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/v2026.12.0/core_eia930__hourly_operations.parquet), adapted into local operating days under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The one-hour energy values are expressed as average MW. Each row of the comparison file links to the original PJM or ISO New England report. This comparison does not reconstruct capacity charges or an operator’s unrestricted load.

## Forecast buffer comparison

The August 2025 90th percentile of positive gaps, counting zero gaps, yielded September coverage of **90.83% for CISO, 94.17% for PJM and 85.69% for AECI**. Each test includes 720 hours. The [calculation method](https://lab.sustainaius.com/buffer/method/) explains why this historical comparison cannot determine operational reserve needs. The Python and JavaScript implementations use the same CSV and can be compared on 153 area and percentile combinations.

[Inspect all 153 results](margin-v1/percentiles-v1.csv) · [Verify the CSV with Python](margin-v1/README.md#download-or-regenerate-the-complete-results)

### Reproduce a specific version

Use the [December 30 research snapshot](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/tree/89f008af5d7dd5db6ab63707a3422386fd198cec) for the published comparison. Its [153 results](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/89f008af5d7dd5db6ab63707a3422386fd198cec/margin-v1/percentiles-v1.csv) and [input records](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/89f008af5d7dd5db6ab63707a3422386fd198cec/study-v1.0/energy.csv) belong together. Run these commands in the repository root with Python 3.9 or later and Node.js 22 or later.

    python3 -B margin-v1/export.py --verify
    node margin-v1/test.mjs

The first command rebuilds the results from the hourly data. The second checks every result with a separate JavaScript implementation. For a citation, include the study folder, commit and test period. Download the calculator reference in [RIS](https://lab.sustainaius.com/buffer/margin-v1.ris) or [BibTeX](https://lab.sustainaius.com/buffer/margin-v1.bib).

## Can the wrong hour make a forecast look better?

**Grid Evidence Lab** · U.S. electricity demand · December 29, 2026

[Review the result on GitHub](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/issues) · [Run the five browser checks](https://lab.sustainaius.com/auditor/#alignment) · [Inspect the source data](study-v1.0/energy.csv) · [Check a single PJM example](https://lab.sustainaius.com/review/#peak)

We deliberately paired each demand reading with the forecast for the preceding delivery hour. The average absolute error fell **21.2%**, yet **2,336 of 4,248** individual errors grew. Another 1,907 shrank and 5 stayed the same. A few large changes can outweigh many smaller ones.

**Question for reviewers.** If your team compared U.S. grid areas of different sizes, which metric would you publish first, and what decision would it support? A counterexample or a correction to the matching rule is especially useful.

## Check the reasoning in two minutes

On August 5, 2025, the PJM demand for the hour ending at 22:00 UTC was 124,851 MW. You can [read the three adjacent rows](study-v1.0/energy.csv#L1583-L1585) and subtract each forecast from the **same** demand.

| Forecast delivery hour ending | Forecast (MW) | Demand minus forecast (MW) |
| --- | ---: | ---: |
| 21:00 · preceding | 127,817 | −2,966 |
| 22:00 · archived match | 126,651 | −1,800 |
| 23:00 · following | 123,704 | +1,147 |

The following hour gives the smallest absolute error here, but covers another interval. The table illustrates both directions. The comparison below always shifts to the preceding hour, even where that makes the error larger.

## What changes when each area gets equal weight?

Each area contributes 1,416 hourly observations from August 2 through September 29, 2025. All dates use the UTC date of the hour ending. We used one fixed sample of California ISO (CISO), PJM and Associated Electric Cooperative (AECI). The 4,392-row archive includes the boundary dates needed to test both neighboring hours.

| Score over the same 4,248 pairs | Archive | Preceding hour |
| --- | ---: | ---: |
| Mean absolute error (MW) | 1,943.67 | 1,531.90 |
| Pooled weighted absolute percentage error (WAPE) | 4.5017% | 3.5480% |
| Mean of the three area WAPEs | 4.1326% | 4.9821% |

Pooled WAPE divides the sum of absolute errors by the sum of demand and multiplies by 100. Giving each area equal weight means computing that percentage separately in each area and averaging the three results. The smaller AECI system then has more influence. Its own WAPE rises from 1.3988% to 5.8513%.

As a separate check, we recalculated the metrics within each UTC date. On [56 of 59 dates](sensitivity/daily.csv), pooled MW error fell while the mean of area WAPEs rose. August 31, September 5 and September 28 were exceptions. Dates may be dependent. These are descriptive counts from this sample.

## Reproduce locally

Download the repository using **Code → Download ZIP**, extract it and open the extracted folder. Review the scripts before running them. Python 3.9 or later and its standard library are enough. On Windows, replace `python3` with `py -3` if needed.

```sh
python3 -B study-v1.0/verify.py
python3 -B sensitivity/compare.py
python3 -B sensitivity/verify_sql.py
python3 -B changes/test_changes.py
python3 -B margin-v1/check.py
```

The first command verifies the [original study](study-v1.0/README.md) and its 11-file manifest. Add `--engine` to that command for seven extra checks using Node.js 18 or later. The second command reproduces the daily table and prints summary values. The third uses [SQLite](sensitivity/check.sql) to recompute the full-window result in memory. The last two commands check snapshot comparisons and replay the forecast buffer test. All run offline.

**Scope.** These internal checks use an [archived EIA-930 extract](study-v1.0/SOURCES.md). The shifts are intentional. The single shared timestamp cannot establish the original source pairing or when a forecast first became available. This exercise cannot show how often anyone misaligns data or determine actual forecast quality in operations. See [the original ZIP](https://lab.sustainaius.com/auditor/hourly-alignment-study-v1.0.zip) for the frozen files. The weighting analysis is a separate extension in this repository.

## Did the data change, or did the sample grow?

[Compare two local snapshots](changes/README.md) using the same region and UTC hour ending. In two archived examples, California gained nine readings while New York kept the same 24 hours and changed its forecast version. The offline tool separates changes on common hours from changes in coverage. It also works with two CSVs in the format of this study.

## Give critical feedback

[Open an issue](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/issues/new/choose) or comment on the existing review question. A date, area, expected result and observed result are enough. Methodological objections are welcome even if you have no code to share. GitHub comments are public. Please use public or synthetic inputs only. The [Lab review worksheet](https://lab.sustainaius.com/review/) also lets you prepare a private note without posting to GitHub.

See [how findings are handled](CONTRIBUTING.md). The Lab prepared both implementations. Agreement between them does not establish independent review.
