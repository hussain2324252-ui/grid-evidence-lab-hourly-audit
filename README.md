# A three-day refresh can leave an older ISNE hour unresolved

This small offline Gridshift example keeps a list of unresolved New England hours alongside a rolling refresh. It also distinguishes the two local 1 a.m. readings when clocks go back. It reads files supplied by the user. Nothing is uploaded or scheduled.

## Two useful test cases

**A reading outside the window.** At the December 19, 2026 hour ending 07:00 UTC, the December 23 EIA-930 Balance capture has a blank reported net generation value. The December 30 capture shows 10,287 MW. The first capture was taken more than 107 hours after this hour ended. A 72-hour lookback starting at the first capture already excludes this record. Keep the UTC key on an unresolved list until a reading appears or the case is explicitly closed.

| UTC end | Dec 23 CSV line | Dec 30 CSV line | Reported net generation | Reported gas |
|---|---:|---:|---:|---:|
| Dec 19 · 07:00 | 113235 | 118227 | blank → 10,287 MW | 0 → 3,957 MW |

The six individual fuel entries that changed from zero are separate from the missing net value. A zero denominator should leave a share unavailable. This comparison concerns archived Balance files. The API may have a different publication schedule, and the snapshots do not establish when the reading first appeared.

**Two hours with the same clock reading.** On November 1, 2026 the following row keys both display 01:00 in New York. In a map keyed by the local time alone one can overwrite the other. Retain the UTC key, with the local time as a label.

| UTC end | Local end | Gas MW | Sum of reported non-storage fuel MW |
|---|---|---:|---:|
| 05:00 | 01:00 EDT | 6,207 | 10,241 |
| 06:00 | 01:00 EST | 6,076 | 10,253 |

Those sums cover only the nonblank fuel cells. They exclude BAT, PS, OES and UES and can differ from the separately reported net generation total. The checker retains signed storage observations for comparison. Missing data, zeros and negative numbers have different meanings.

## Run locally

Use Node.js 20 or later. No package installation, API key or network connection is needed.

    node test.cjs
    node check.cjs > comparison.json

The example uses five deliberately selected local data dates in 2026, November 1 and December 19–22. There are 121 matched UTC hours. Reported net generation became available in 25 hours. Twenty-four are from December 22. One is from December 19. These selected days do not give a population frequency.

## Compare two saved API responses

    node check.cjs previous.json refreshed.json > comparison.json

Each input can be a single EIA API v2 JSON response, or a JSON array containing all pages for one saved ISNE hourly fuel-type query. Use the same boundaries and fuel scope for both requests. Supply UTC hourly periods, respondent ISNE, fueltype, value and value-units in megawatthours. Never share credentials or full request URLs. The reader needs only the response object. API-shaped test fixtures are synthetic. No API results were used to produce the two historical findings.

* Save worklist.nextKeys for the next comparison. A previously unresolved key that disappears from the new input stays on this list. Query those keys again even if they fall outside your usual three-day refresh. Keep a separate check on new gaps and absent fuel categories.
* For dated Balance captures, worklist.recoveredOutsideInitial72h identifies previously incomplete hours already older than 72 hours at capture A. It contains the December 19 example. API files have no trusted download date here, so the 72-hour fields are omitted for API inputs.
* Inspect A.unresolved and B.unresolved, gaps, repeatedClocks, onlyA and onlyB before interpreting the changes. Gaps between nonconsecutive demonstration dates are intentional.
* The tool rejects repeated series keys, inconsistent page totals, partial row counts and unknown fuel types. The counts cannot establish completeness when a provider omits a whole series or a time interval. Inspect the requested coverage separately.
* The netFilled field applies only to Balance extracts. The fuel endpoint does not supply a separate net reading. A missing or nonpositive sum of reported non-storage generation is a reason to check coverage before computing shares.
* Use the original dated file for audit. Check unresolved older keys on a later pull even if a recent window looks complete. This tool cannot tell which file was used for a real-time decision.

## Source and software

Source: U.S. Energy Information Administration, Form EIA-930, Hourly Electric Grid Monitor, accessed December 2026. [Source documentation](https://www.eia.gov/electricity/930-content/about.html) · [Capture hashes and URLs](sources.json). The live source may have since been replaced. The line field counts the header as line 1.

[Gridshift 1.1](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/cf8425f696023eac0e8acba2ed4a35bfa87d48f7/gridchecks-v1/grid-checks.cjs) provides the unchanged revisions function. A standalone adapter validates signed generation by fuel and UTC ending hour. No demand-forecast error measure is applied to generation. No affiliation, adoption or institutional endorsement is claimed.
