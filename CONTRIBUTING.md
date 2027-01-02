# Contributing

Begin with the owning issue and [governance](GOVERNANCE.md). Define the intended contract, independent evidence and failure cases before implementation. Derive requirements from public sources and synthetic scenarios. Record relevant source URLs, versions, licenses and decisions truthfully; do not import confidential material or unreviewed history.

Run the bootstrap repository checks locally with `python3 scripts/check_repository.py`. On a host with executable `/usr/bin/git` and `/bin/bash`, also run the required advisory scope regression suite with `python3 -I .github/scripts/test_advisory_scope.py`. The hosted Merge Gate requires both checks and fails if those fixture tools are unavailable; unsupported local hosts report an explicit fixture skip while the standalone bootstrap remains supported. Use the required language-specific checks as they are added. Neither check is a payment-runtime or security certification.

Submit scoped PRs with actual validation results, exact revision, remaining limitations and a link to the owning issue. Never include secrets or real payment data. See [security and publication](SECURITY.md).
