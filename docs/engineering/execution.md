# Portable execution and recovery

Adoption target: EG-AI-001 and the associated recovery discipline; this local text defines the initial applicable contract without requiring access to a private central repository. A candidate is not accepted adoption.

## Authorization and work units

One user authorization permits one coherent unit: comprehensive audit and consolidated candidate; PR creation and one exact-revision CI observation; comprehensive remediation; final exact-candidate review and merge; or post-merge verification and housekeeping. A bounded read-only investigation may itself be a unit. Audit the complete relevant surface before edits. Internal calls, delegates and retries do not grant additional authority. Scheduled work needs separate authorization.

Read live local instructions, owning issue, canonical checkpoint, open PRs, refs, accepted contracts and decision-relevant rules/checks. Authority is user authorization plus applicable policy and external obligations. GitHub state proves what happened, not permission. Classify discrepancies; reconcile stale checkpoints without guessing. Material uncertainty, conflict, pending evidence or failure stops dependent action. Do not blindly repeat an uncertain mutation.

## Mutation and durable checkpoint

Fresh precondition -> bounded mutation -> authoritative read-back -> classify -> checkpoint. Verify each consequential change before advancing. On interrupted responses reconcile actual state. No last-writer-wins on concurrent changes.

Maintain one owning-issue comment with marker `<!-- agent-resume-checkpoint:v1 -->`, updated in place by a designated writer. Record owner, work unit/phase, branch, exact HEAD/base/PR, verified outcomes, per-obligation statuses, blockers, last mutation/read-back, next safe unit and STOP condition. Replace superseded snapshot state; preserve immutable evidence, history and human decisions. Never publish private prompts or secrets.

PASS requires affirmative evidence; FAIL is an observed failure; PENDING, UNVERIFIED, BLOCKED and NOT STARTED are distinct. N/A requires justification. STOP permits bounded diagnostic reads and checkpoint preservation, not dependent mutation or repeat CI polling.

## CI, composition and completion

One logical CI observation of required exact-revision check/workflow/status provenance per authorized observation unit; no waiting loops, rerun-to-green or speculative success. A changed HEAD invalidates prior HEAD evidence. If base advances, record old/new base, check provenance, actual mergeability and inspected semantic interaction of source, dependencies, tests, contracts and configuration. Reuse only if all required checks and current-composition obligations remain demonstrably satisfied; a stale synthetic merge result is not a new composition. Revalidate when the rules or proof scope require it. Unknown blocks merge.

Verify main after merge and complete post-merge obligations before closure. Report candidate, source adoption, actual agent instruction loading, mechanical enforcement and full acceptance separately. Verify tool version/config/subagent propagation before claiming coverage. Do not claim all policy violations are detectable by a linter.

## Engineering integrity

Derive mutable values from authoritative configuration, contracts or discovery; do not embed environment-dependent values, magic thresholds, fabricated output, fixture-specific success or silent fallback. Protocol constants, documented domain invariants, reproducible fixtures and reviewed immutable pins are legitimate. Missing required data fails closed.

Define the authorized target contract first; replace obsolete structures rather than add parallel implementations or compatibility shims without a proven requirement. Update affected callers, tests and documentation together. Diagnose root causes. Do not weaken safety, tests or independent evidence to get green CI. Verify behavior, persistence, concurrency, security, performance and recovery where applicable. Test oracles must be independent of the implementation result. Mocks are labeled test instruments, not production behavior.

Prefer measured critical-path optimization over speculative CI fan-out; prove equivalent coverage and net benefit. Scope changes to authorized work. No destruction of unrelated work, secret disclosure, manipulation of historical evidence or third-party mutation without authority.

See [governance](../../GOVERNANCE.md), [dependency maintenance](dependencies.md), and [security](../../SECURITY.md).
