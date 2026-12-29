# How to challenge a result

Pick one narrow claim. A discrepancy, a reproduced result, an objection to a metric or a limitation of the data are all useful. You may leave a short comment without running code.

- Identify the calculation and, if applicable, the commit, region and UTC hour ending.
- State what you expected, what you observed and why the difference matters.
- Explain the choice of denominator and whether your time label means interval start or end. A forecast’s delivery hour and its publication time answer different questions.
- Link to a public source or a minimal synthetic example. Avoid addresses, names of customers, account details, private data and credentials. Do not post confidential records or speak for an organization without its permission.

For a separate implementation, use [energy.csv](study-v1.0/energy.csv) directly. Hold demand at time t fixed and retrieve the forecast at t minus one hour for the same area. Use August 2, 2025 at 00:00 UTC through September 29 at 23:00 UTC inclusive. The August 1 boundary must remain available for the first lookup. Compare unrounded scores.

## Checking a report

1. Preserve the reported input, version and public evidence. Try to reproduce the result with a small example and then the full window.
2. Distinguish a calculation defect from a different evaluation rule or a new source revision. Report an unresolved result as unresolved.
3. For a confirmed defect, add a regression case, document the affected rows and show both the old and corrected results. Publish the correction separately and link it to the issue. Keep the original snapshot available.
4. For a defensible alternative rule, show both comparisons and explain which decision each supports. Do not select an hour label by its error score.
5. Seek permission before quoting a participant or using their identity outside the discussion. A comment describes its author's observations. It carries no presumption of institutional endorsement.

## Related upstream work

These are separate software proposals. This study uses its own EIA extract and does not rely on any of them being merged.

- [PUDL #5940](https://github.com/catalyst-cooperative/pudl/pull/5940) addresses interval labels.
- [PUDL #5941](https://github.com/catalyst-cooperative/pudl/pull/5941) addresses midnight cases and a seasonal diagnostic.
- [GridStatus #1053](https://github.com/gridstatus/gridstatus/pull/1053) concerns the selection of forecast versions.

Please keep comments about this experiment here so that unrelated projects do not receive review requests.
