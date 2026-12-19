# Portable Execution and Recovery Policy (EG-AI-001 v2)

- **Policy ID:** EG-AI-001 (v2)
- **Adoption provenance:** `engineering-governance/main@c55f012c7590814df2a90dd1f431ae3b889caba7` (EG PR #63 + #64; provenance only, zero cross-repository runtime dependency).
- **Authority:** This self-contained local policy defines the execution and recovery contract for this repository. A candidate PR is not accepted adoption.

## 1. Three-layer governance, authorization, and work units

Execution governance separates concerns into three layers:
- **Layer 1 (Core Governance):** EG-AI-001 (v2) invariants defined in this local policy.
- **Layer 2 (Operational Contracts):** Optional lifecycle and review-provider contracts — **no local Layer 2 contract is currently adopted**; Layer 1 and Layer 3 govern execution alone with zero external runtime dependency.
- **Layer 3 (Target Contracts):** Repository-owned `AGENTS.md`, [governance](../../GOVERNANCE.md), [dependency maintenance](dependencies.md), [security](../../SECURITY.md), and native CI.

1. **Authorization and live reconciliation:** Act only within current user authorization, accepted repository contracts, security boundaries, and live enforcement rules. Reconcile live owning Issue, refs, open PRs, native checks, working tree, and local instructions before consequential action. Live GitHub state records what happened, not permission; desired-state policy governs after explicit local adoption.
2. **Coarse-grained bounded work units:** One authorization cycle permits **exactly one** bounded work unit across four canonical units:
   - **Audit & Consolidated Build:** Reconcile contracts and impact surface, establish the full in-scope requirement set, implement one logically complete candidate, and verify locally before remote publication.
   - **Publication & Independent Review:** Publish or update the PR, take one bounded native CI observation, and invoke selected independent advisory reviewers without triggering premature final-gate execution.
   - **Root-Cause Consolidation & Candidate Freeze:** Deduplicate and cluster CI and advisory findings, audit adjacent surfaces for sibling defects, apply justified fixes in one consolidated batch, freeze candidate HEAD, and observe acceptance native CI once.
   - **Final Quality Gate, Merge & Post-Merge Verification:** Verify the mandatory final quality gate and live merge preconditions on the frozen candidate, merge when satisfied, and complete authoritative post-merge `main` verification and closure.
   - *Unit flexibility & boundaries:* Small, low-risk changes may combine adjacent units when explicitly authorized, never crossing a `PENDING`, `FAIL`, or `UNVERIFIED` mandatory evidence boundary.
3. **Audit before edit & fail-closed STOP:** Inspect the complete relevant surface before editing; never micro-loop single fixes through remote CI. Internal calls, delegates, retries, and subagents never mint authority. Perform precondition check, bounded mutation, and authoritative read-back before advancing; `STOP` halts dependent mutations, remediation, and merges, permitting only bounded read-only diagnosis, evidence preservation, and checkpoint updates.

## 2. Review isolation and single-writer integrity

1. **Three-tier review separation:** Separate (a) **Local Incremental Verification** pre-push, (b) **Independent Parallel Advisory Review** on a coherent candidate, and (c) **Mandatory Final Quality Gate** on the frozen, acceptance-verified candidate prior to merge (any scoped exception requires accepted local contract, explicit owner decision, and substitute evidence, recorded under Section 3 as `UNVERIFIED` or scoped `N/A` with rationale, never `PASS`). Avoid consuming final-gate capacity on unconverged intermediate commits.
2. **Read-only advisory & single-writer enforcement:** External review tools and bots must operate strictly read-only (comments, status feedback, or structured findings only); automated branch writes, auto-commits, auto-rebases, or auto-merges are prohibited unless explicitly isolated and authorized. Only the designated single-writer execution agent may mutate the working branch.
3. **Trigger and stale-review isolation:** Prevent overlapping triggers, duplicate runs, and command collisions without hardcoding specific provider or bot names. When candidate HEAD advances, treat unfinished advisory runs and prior-HEAD advisory outputs whose affected files or underlying evidence changed (or all prior-HEAD outputs unless targeted verification is permitted by accepted Layer 3 contract) as `STALE` (`UNVERIFIED` until re-verified).
4. **Structured finding consolidation:** Treat advisory feedback as unverified input. Normalize, deduplicate, and classify by validity, root cause, and scope before editing—fixing root causes and siblings in one batch, rejecting false positives with explicit technical rationale, and deferring out-of-scope improvements to a separate work item.

## 3. Durable checkpoint, state reconciliation, and evidence vocabulary

1. **Single authoritative snapshot:** Maintain **one canonical mutable checkpoint comment** on the owning Issue using marker `<!-- agent-resume-checkpoint:v1 -->`, updated in place by one designated writer (never maintain competing GitHub and local authorities for the same work item). Record owning work item, current unit/phase, branch/base/candidate refs and provenance, verified outcomes, per-obligation statuses, blockers, last mutation/read-back, next safe unit, and `STOP` condition. Replace superseded snapshot state while preserving immutable Git history, Issue timelines, and human decisions; never publish secrets or private prompts. Protect concurrent updates with locking or version-checked atomic persistence; on conflict, re-read, reconcile, and `STOP` (no last-writer-wins).
2. **Strict evidence vocabulary:** Classify every obligation strictly as `PASS`, `FAIL`, `PENDING`, `UNVERIFIED`, `BLOCKED`, or `NOT STARTED`.
   - `PASS` requires affirmative, current evidence for the exact claim; `PENDING` and `UNVERIFIED` are never success, and materially unknown evidence fails closed.
   - `N/A` requires explicit scoped justification (naming the obligation, why it does not apply or the approved exception rationale, and substitute evidence) and is never `PASS`.
   - An owner-approved omitted final full review is recorded as `UNVERIFIED` (or scoped `N/A` with explicit rationale and substitute evidence), never `PASS`.
   - `STALE` is a review-provenance label for prior-HEAD advisory outputs invalidated under Section 2.3; stale findings count as `UNVERIFIED` until re-verified.
3. **Mandatory resume protocol:** On resume, read live repository, Issue, and PR state, reconcile mismatches against the checkpoint without guessing, and derive one safe next unit.

## 4. Native CI observation and honest evidence (EG #52 aligned)

1. **Project-owned native checks:** Validation readiness is determined by this repository's native CI checks, project-owned test scopes, relevant review, and live merge requirements. Mandatory cross-repository exact-HEAD composition certificates, replay attestations, and blanket revalidation are retired and must not be reintroduced.
2. **Single bounded observation (no CI polling):** Observe applicable native checks and merge requirements once per observation step (query additional endpoints only to resolve a specific material uncertainty). Record queued or running checks as `PENDING` and `STOP`; record missing checks or unconfirmed provenance as `UNVERIFIED` or `BLOCKED` and `STOP`. Waiting loops, status polling, implicit retries, speculative passes, and wait-to-green loops are prohibited. A later user-authorized observation or merge-precondition unit may take one new authoritative snapshot.
3. **Failure handling & no evidence laundering:** On `FAIL`, capture the complete observed failure set and `STOP`. Never rerun a failing job to conceal a failure, relabel outdated, superseded, or omitted checks as fresh, bypass live branch rules, or weaken required tests.

## 5. Engineering integrity, replacement-first, and CI-shard discipline

1. **No hardcoding, fake success, or secret leakage:** Derive mutable or environment-dependent facts from authoritative configuration, contracts, discovery, or validated input with one owner per fact. Never embed machine paths, hostnames, endpoints, credentials, keys, mutable Git refs, unexplained magic numbers, fixture-special-cased success, implementation-derived test oracles, or silent fallbacks. Protocol constants, accepted domain invariants, reproducible fixtures, and reviewed immutable pins are legitimate. Missing mandatory input fails closed. Use independent test oracles; mocks and simulators are labeled test instruments, not proof of production or financial-network behavior. Never commit or publish secrets.
2. **Replacement-first engineering:** Establish the desired-state contract first; replace obsolete or conflicting structures directly rather than layering compatibility adapters, dual authorities, or speculative shims. Update affected callers, config, dependencies, tests, and documentation in one coherent candidate. Genuine temporary exceptions require explicit evidence, bounded scope, a named owner, and a removal condition. Never delete unrelated work or mutate unauthorized surfaces.
3. **CI-shard discipline:** Before adding CI shards or job fan-out for latency, measure the critical path and duplicated setup, compare unsharded or reuse-based alternatives, and prove equivalent coverage and net benefit.

## 6. Self-contained adoption, runtime loading, and enforcement

1. **Repository-owned adoption:** Adopt changes through this repository's own authorized Issue/PR lifecycle without cross-repository auto-propagation or runtime dependency on `engineering-governance`.
2. **Verified runtime loading:** Do not assume an agent or subagent automatically loads `AGENTS.md` or inherits parent context; verify installed tool version, instruction-file precedence, `RULES.md` bridge mechanics where applicable, and subagent inheritance before claiming coverage.
3. **Enforcement and separated lifecycle tracking:** Combine native branch protections and narrowly scoped mechanical checks with independent review and negative testing (do not claim all policy rules are linter-detectable). Track lifecycle status (`NOT STARTED`, `IN PROGRESS`, `SOURCE ADOPTED`, `ACCEPTED`) separately from Section 3.2 evidence statuses (`SOURCE ADOPTED` requires merge to `main` and independent read-back; `ACCEPTED` requires source adoption, runtime loading, live enforcement, and target obligations verified; follow-up Issues do not waive residual gaps).

See [governance](../../GOVERNANCE.md), [dependency maintenance](dependencies.md), and [security](../../SECURITY.md).
