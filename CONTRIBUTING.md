# Contributing

Begin with the owning issue and [governance](GOVERNANCE.md). Define the intended contract, independent evidence and failure cases before implementation. Derive requirements from public sources and synthetic scenarios. Record relevant source URLs, versions, licenses and decisions truthfully; do not import confidential material or unreviewed history.

Run the bootstrap repository checks locally with `python3 scripts/check_repository.py`. Use the required language-specific checks as they are added. A passing bootstrap check is not a payment-runtime or security certification.

Submit scoped PRs with actual validation results, exact revision, remaining limitations and a link to the owning issue. Never include secrets or real payment data. See [security and publication](SECURITY.md).
