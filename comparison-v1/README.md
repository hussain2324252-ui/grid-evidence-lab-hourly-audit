# Grid Evidence Lab · Window and state comparisons 1.0

Muhammad Aamir Mahmood · 1 January 2027

[Peak window](https://lab.sustainaius.com/peak-window/) · [State outages](https://lab.sustainaius.com/state-check/) · [Published observations](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/tree/calculator-results)

Open Peak_Window.html or State_Outages.html from disk to calculate without an account or a network. Keep both files together for the navigation links. Each file includes its own inputs and code. The online peak page reads the existing six-area observation file when opened. Offline, the daily panel labels its saved snapshot. The historical samples are fixed to preserve their original measures and dates. The five-round game and the question guide use local calculations. They send no questions or scores.

The [forecast study](forecast/README.md) holds the daily maximum forecast fixed across three different windows. The [state study](states/README.md) holds the pair of states fixed and varies the measure and event convention. Both describe historical data. Neither establishes a cause or demonstrates use by a particular organization.

## Quick checks

Use Node.js 18+ and Python 3.10+ in this directory. No dependency installation or credential is needed.

    node test.cjs
    python3 -B states/study.py
    python3 -B states/check_sql.py
    python3 -B forecast/test_daily.py
    python3 -B forecast/daily.py forecast/example.csv

The daily example comes from the [January 1 file](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/d8f67ba7f9daee83bb854f685e7570d3d0c237b7/days/2027-01-01-53099539756-1.csv). The [saved results](forecast/daily.md) identify 11 complete area-days and an incomplete DUK date. UTC end dates differ from balancing-authority data dates, so the two samples must remain separate. The online reader rejects a duplicated hour before displaying a stored example. The daily Python report flags that area-day and retains the other groups.

For the full area-day count, follow the archived-input instructions in forecast/README.md. The compact examples show one hand-checkable date per qualifying area. The numbers in the national panel use all eligible area-days. Neither these data nor the scripts reconstruct forecasts as they were known at issue.
