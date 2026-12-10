# Dependency and toolchain maintenance

Adoption target: EG-DEP-001. Every active dependency, runtime, toolchain, Action and external source pin needs a supported update mechanism or reviewed bounded freeze. Use newest stable releases and newest LTS where applicable; compatibility floors are separate from maintenance targets. Resolve upstream targets when auditing; do not hardcode global version tables.

Use native Dependabot first when it preserves trust and update semantics, then supported production channels, then ordinary reviewed update PRs based on authoritative metadata. A freeze needs evidence, owner, exact scope, review deadline or milestone, and unfreeze trigger. Preserve immutable release/test provenance. No new updater service or credentials without separate authorization.

Maintain the machine-readable [inventory](../../.github/dependency-update-policy.json) from actual tracked manifests and workflow declarations. Verify updater execution and exact-revision tests; configuration presence is not proof of operation. Add ecosystem-specific entries when actual manifests arrive, not speculative dependencies.

Use immutable Action commit SHA pins with release annotations and native GitHub Actions Dependabot. The bootstrap hosted runner uses the provider's supported `ubuntu-latest` channel for architecture-independent repository validation only. Record the actual runner and Python version in CI; add explicitly qualified native ARM64 lanes and language toolchain policies with implementation. No production build or host-qualification claim follows from this check.
