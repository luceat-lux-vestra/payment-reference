# Repository governance

## Ownership and lifecycle

GitHub Issues own actionable work; PRs own proposed changes; the Engineering Portfolio is a coordination registry, not execution authority. Use native sub-issues for real independently completable work and dependencies only for true hard blockers. Milestones represent bounded releases; no invented dates. Each release identifies its exact source, artifacts, dependency versions and verified claims.

The project intends executable coverage of the major payment capability families. Capability definition, architecture, migration and implementation are separately tracked work. Keep existing external validation repositories and historical evidence independent. No automatic import of legacy history or private material.

## Merge and verification

- Use a separate branch and PR for changes to the default branch; squash merge only.
- Native default-branch rules must require the verified Actions **Merge Gate**, resolved review threads, no force pushes or deletion, and current-composition proof. No bypass by an agent.
- Reconcile required checks, their producer identity, exact HEAD and base, and review evidence. A check on a synthetic merge commit proves only that composition. HEAD change invalidates HEAD-specific proof; base movement requires re-evaluation of composition and revalidation when affected or required.
- CI green is necessary, not sufficient. Merge only in the authorized final-review unit; verify returned squash SHA against main, then complete the owning issue only after post-merge obligations.
- Keep Actions read-only by default, avoid untrusted PR code on privileged triggers, and never expose credentials to public workflows. Code review automation complements, not replaces, actual tests.
- The **Merge Gate** requires bootstrap validation of repository documents and dependency inventory, followed by the advisory scope regression suite. The suite verifies the classifier and CodeQL/OSV-Scanner workflow routing with synthetic Git fixtures; it does not certify payment-runtime behavior or security. Add mandatory language-specific build, test and security checks when implementation is introduced. Do not claim native enforcement until live settings and a real PR demonstrate it.

See [local execution boundary](docs/engineering/execution.md) and [dependency maintenance](docs/engineering/dependencies.md).
