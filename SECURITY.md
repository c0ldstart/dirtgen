# Security policy

Security fixes are maintained on the current `main` branch and latest release.

## Reporting a vulnerability

Use [GitHub private vulnerability reporting](https://github.com/c0ldstart/dirtgen/security/advisories/new) if available. If private reporting is unavailable, open an issue requesting a private contact channel without including exploit details or sensitive data.

Include the affected version, steps to reproduce with synthetic data, and the expected and actual behavior. Do not include credentials, real datasets, or private mutation reports.

## Protecting your data

Dirtgen works locally and requires no network service or API credentials. Input files, schemas, profiles, and generated datasets may contain private data. Keep them outside version control. The default `.gitignore` excludes common local data, credentials, and configuration files, but cannot recognize secrets in tracked source or arbitrary filenames.

CLI previews and mutation manifests redact cell values by default when using `--in` or `--schema`. Use `--redact-values` to redact preset runs as well. Use `--include-values` only when you explicitly need the unredacted mutation ground truth. Redaction does not hide column names, anonymize generated datasets, or change values in output files.

Never open untrusted CSV/TSV output in a spreadsheet with formula execution enabled; Dirtgen preserves data, including formula-like strings, for testing.

If a real credential has been committed, revoke or rotate it promptly. Removing a file from the current branch does not remove it from Git history.
