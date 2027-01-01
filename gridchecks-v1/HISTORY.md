# Grid Evidence Lab • Dated maintenance record

Dates are UTC. The first entries are predecessor tools in the same repository. The log distinguishes software changes from differences in the source files.

| Date | Verifiable change | What to check |
| --- | --- | --- |
| 2026-12-29 | [Hourly alignment study](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/commit/0767939cd75b49633334fa00c92b304afd6a8c65) | Hour matching and weighting |
| 2026-12-30 | [Preserve both editions](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/commit/05db1c1a67c26907f1c23ea11b0dc390399aaffc) | Offline comparison retains values and flags changes of sign |
| 2026-12-30 | [Peak Check 1.1](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/commit/0925719934614ddfa89e4fb1272b8e4cb342f1b6) | 21 reference cases |
| 2027-01-01 | [Data status correction](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/commit/035e1498f6f074abeb09a709b2a8311f5c7394e7) | Missing live inputs are flagged in the separate calculator. Availability is not assumed |
| 2027-01-01 | [Gridshift 1.0 freeze](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/commit/329b01d9dde8a03136b26e3ad95d86b3f9f8e48a) | JavaScript checker, license and identical browser CSV |
| 2027-01-01 | [Forecast release test](https://github.com/hussain2324252-ui/gridstatus/commit/717113e5c6769c1c788f699008c86850e01ae1c6) | One new test proposed for two adjacent intervals. The upstream project controls acceptance |
| 2027-01-01 | [Gridshift 1.1](results.json) | Replay two PUDL editions, check GridStatus alignment and reconstruct both slices. The 65 differences are data observations, not corrections by this lab |

## Sharing one calculation across tools

A Python parser, a JavaScript checker and a standard-library reconstruction can work from the same observation keys. Keep the UTC interval end, the source edition, the units and both original numbers. A new archive can be checked against the preserved file. The base file plus the small delta also recovers the earlier selection when the external archives are offline.

A maintainer with the same files could obtain the same results. This record shows technical portability and repeated maintenance. It does not document cooperation, use by third parties or long-term durability.
