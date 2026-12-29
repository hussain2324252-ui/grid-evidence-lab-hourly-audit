# Data and code provenance

Grid Evidence Lab, hourly alignment sensitivity study, release 1.0, 29 December 2026.

- Data credit: U.S. Energy Information Administration, Form EIA-930. Grid Evidence Lab captured the 4,392-row G1 classroom extract used here. The exact CSV is bundled unchanged as energy.csv.
- [Archived lab extract](https://lab.sustainaius.com/verify/day/energy.csv) and [lab source definitions](https://lab.sustainaius.com/methods/#hourly-data)
- [EIA-930 balance file for July through December 2025](https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_BALANCE_2025_Jul_Dec.csv) as identified in the lab source metadata
- [U.S. EIA copyright and reuse terms](https://www.eia.gov/about/copyrights_reuse.php) for the EIA data and [EIA reporting conventions](https://www.eia.gov/electricity/930-content/about.html)
- Input SHA-256: 3e2607fc4f82d62f3dc4fd8b83572020218d4aeca21b1b4c73c5bdf3fbd78d3a
- [Browser rule engine](https://lab.sustainaius.com/auditor/engine.js) from [Grid Evidence Lab](https://lab.sustainaius.com/auditor/), bundled unchanged as engine.js. Engine SHA-256: 73a3a213ff2bb0acbfbbe8c29baea4bd0281cd851cd63c629e1259e2e74c1cc9
- The source CSV is frozen. This release reruns the archived arithmetic. It does not retrieve the current EIA file, reconcile retrospective revisions or establish original forecast issue times.

## Separate software context

[Catalyst Cooperative's Public Utility Data Liberation project](https://github.com/catalyst-cooperative/pudl) is relevant to the distinction between hour starts and hour ends. The separate [PUDL issue on interval conventions](https://github.com/catalyst-cooperative/pudl/issues/5906) is supplied for context only. A copy of the project’s MIT software license, PUDL-LICENSE.txt, accompanies this reference as in the lab's [verification kit 1.1](https://lab.sustainaius.com/grid-assistant/verification-kit-v1.1.zip). The calculation here uses the lab's direct EIA extract and its own analysis scripts. It uses no PUDL data or code. PUDL's software license applies to that project only. This study makes no claim of endorsement or third-party verification.
