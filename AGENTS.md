# AGENTS.md

## Shared policy reference

The common policy authority is EG-AI-001. For owner-authorized agent work governed by that policy, the approved runtime must resolve and load the verified shared policy revision and applicable shared contracts before consequential work, preserving the selected revision for that work unit. Re-resolve the current authority for a new authorized work unit. If required loading or provenance cannot be verified, stop the governed work rather than infer a policy.

This is a stable policy reference, not a copy of the shared policy. Public contributors prepare contributions under [CONTRIBUTING.md](CONTRIBUTING.md) and the local target rules below; review-only tools assess those target contracts. Neither is the owner-authorized execution runtime or gains authority over its checkpoints, managed branch mutations, final merge or financial-network/deployment decisions. No private access is required or granted to contribute or review; governed maintainer actions require the approved shared-policy load.

## Repository-local authorities

Read [governance](GOVERNANCE.md), [local execution boundary](docs/engineering/execution.md), [dependency policy](docs/engineering/dependencies.md), and [security policy](SECURITY.md) before consequential work. A candidate does not establish accepted adoption until merged and verified.

Keep capability definition, architecture, migration and implementation independently authorized. Use independent test oracles; a simulator is not proof of actual financial-network behavior. No product implementation, deployment, financial-network or external publication authorization follows from a governance-only task. Never include secrets, private prompts or confidential materials in public artifacts.
