# Entry-Owned Profile Substitution

> I20 E02 W01–W03 · Created 2026-11-29

Implement canonical nested substitution metadata, convert maintained sources and carry entry-owned profile mappings through child bundles as one atomic unit. W00 supplies source-bound syntax and transport scrutiny; production validation, scope guards and diagnostic provenance belong here.

## Artifacts

| Artifact | What It Holds |
| --- | --- |
| [w01.md](w01.md) | Metadata scope and checks |
| [w02.md](w02.md) | Maintained source inventory and preserved outcomes |
| [w03.md](w03.md) | Entry capture, transport, refusals and contract |
| [todos.md](todos.md) | Delivery steps |
| [analysis.md](analysis.md) | Scope, implementation ownership and fit |
| [change-list.md](change-list.md) | Applied and held scope decisions |
| [source-inventory.json](source-inventory.json) | Pre-change source and expected-bundle hashes |
| [additional-source-inventory.json](additional-source-inventory.json) | Exact further active input paths and pre-change hashes |
| [fit-checkpoint/README.md](fit-checkpoint/README.md) | Held candidate, focused checks, exact source/bundle hashes and failed observations |
| [resume-independent-controls/README.md](resume-independent-controls/README.md) | Historical metadata and diagnostic-order controls while profile validity was pending |
| [production-validation/README.md](production-validation/README.md) | Complete production matrix and full repository checks |
| [production-validation/results.md](production-validation/results.md) | Published task head, observing criterion checks and source-bound final results |
| [agent-review.json](agent-review.json) | Complete independent review and fixed finding at the integrated task head |
| [handoff.md](handoff.md) | Confirmed task merge, exact revisions and coordinator synchronization boundary |
| [delivery/readiness.json](delivery/readiness.json) | Actual pre-merge gates and matching merge/readback result |

## Links

- [Epic](https://github.com/m2ux/prosiform/issues/894)
- [Accepted scrutiny](../2026-11-26-prosiform-preset-architecture/scoped-substitution/scrutiny.md)
- [Source and bundle observations](../2026-11-29-894-i20-e02-w00-scope-specimens-and-contract/observations.md)

## Current Decision

[Profile validity](profile-validity-decision.md) records the operator-approved unused-profile warning policy and resumed atomic implementation. Earlier checkpoints retain their historical observations.
