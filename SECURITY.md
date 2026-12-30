# Security reporting and research data integrity

Use [GitHub private reporting](https://github.com/hussain2324252-ui/grid-evidence-lab-hourly-audit/security/advisories/new) or open the Security tab and choose **Report a vulnerability**. If the private form is unavailable, use the [researcher’s contact page](https://www.sustainaius.com/contact/index.html) to request a private discussion.

Identify the affected file and commit, describe the impact and include a minimal synthetic example if useful. Keep credentials, private records, identifiers and operational details out of public issues. Avoid attaching raw data. If a credential was exposed, revoke it through its provider before discussing the incident.

## Reproducing a study safely

The checks use local files. Keep private CSVs and exports outside your clone. Review the list of staged files before submitting changes. The ignore rules cover common environment files, private keys and calculator exports, but cannot protect files already tracked by Git.

For a new analysis, use a separate working copy. Verify the input digest documented for that snapshot and stop if the data differ. Record a revised dataset as a new release so earlier results remain reproducible. Checksums show whether bytes match a reference. They do not authenticate the publisher.

For a scientific discrepancy or a change to the metric, use the [contribution guide](CONTRIBUTING.md) and a small public or synthetic example.
