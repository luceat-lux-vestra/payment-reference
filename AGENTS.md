# AGENTS.md

Read the repository-local [governance](GOVERNANCE.md), [execution and recovery policy](docs/engineering/execution.md) (EG-AI-001 v2 — 3-layer governance with no local Layer 2 contract, bounded work units, review isolation, replacement-first design, native CI observation, and anti-hardcoding), [dependency policy](docs/engineering/dependencies.md), and [security policy](SECURITY.md) before consequential work. These are proposed during bootstrap and become the adopted baseline only after merge and verification.

Read the live owning issue, current refs, applicable contracts and open PRs. Follow one bounded authorized work unit at a time. No blind retries, fake success, hardcoded mutable facts, CI polling, unauthorized publication, or weakening required tests. Reconcile current evidence and persist one rolling checkpoint. Use independent test oracles; do not confuse a simulator with proof of actual financial-network behavior.

Never infer permission from old chat, a portfolio item, a checkpoint or a green CI badge. Keep secrets, private prompts and confidential materials out of all public surfaces.
