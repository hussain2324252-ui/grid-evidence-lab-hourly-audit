## Forecast peak window · UTC hour endings

Each UTC date groups hour endings 00 through 23. These boundaries differ from the balancing authority’s local reporting day.

F is the highest forecast in MW. The three gaps subtract F from demand at its forecast peak hour, the maximum within one hour on either side, and the maximum for that UTC date. The window stops at the date boundary.

A strict reversal requires a negative fixed gap and a positive daily gap. The ±1 window catches it only when its gap is positive.

| Area | UTC date | HE | F (MW) | Fixed | ±1 | Day | Result |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| AECI | 2026-12-31 | 15 | 3,182 | -56 | 0 | 0 | No strict reversal |
| DUK | 2026-12-31 | 13 | 16,607 | +543 | +543 | +543 | No strict reversal |
| CPLE | 2026-12-31 | 13 | 10,507 | +166 | +166 | +166 | No strict reversal |
| CPLW | 2026-12-31 | 14 | 918 | +52 | +52 | +52 | No strict reversal |
| CISO | 2026-12-31 | 02 | 28,997 | -194 | -194 | +553 | Outside ±1 |
| PJM | 2026-12-31 | 12 | 116,394 | -9,121 | -5,686 | -5,686 | No strict reversal |
| AECI | 2026-12-30 | 15 | 3,470 | -30 | +59 | +59 | Caught in ±1 |
| DUK | 2026-12-30 | — | — | — | — | — | Hold · 23/24 hours |
| CPLE | 2026-12-30 | 13 | 9,603 | -252 | -252 | -252 | No strict reversal |
| CPLW | 2026-12-30 | 14 | 880 | -5 | -5 | -5 | No strict reversal |
| CISO | 2026-12-30 | 02 | 28,750 | +603 | +603 | +1,808 | No strict reversal |
| PJM | 2026-12-30 | 23 | 111,147 | -2,798 | -2,798 | -2,798 | No strict reversal |

This retrospective check uses the two latest UTC dates present for the selected areas. Forecast availability at issue is unverified.

[Source observations](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/blob/d8f67ba7f9daee83bb854f685e7570d3d0c237b7/days/2027-01-01-53099539756-1.csv)
