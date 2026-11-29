# I20 E01 W01 + W02 — Local Group Resolution And Wiring

> Product delivery unit · Created 2026-11-29

## Executive Summary

Deliver the local group-resolution service and its compiler wiring under [E01 #870](https://github.com/m2ux/prosiform/issues/870). The admitted [contract](../2026-11-26-prosiform-preset-architecture/choice-groups-contract.md) and [matrix](../2026-11-26-prosiform-preset-architecture/choice-groups-matrix.md) fix its semantics. The same task pull request observes AC2–AC6 through real builds and focused service checks.

The [task pull request](https://github.com/m2ux/prosiform/pull/895) is merged into i20/e01/main at e4cefefb2927c02788922c67817c14c94e26c3e6, whose tree matches the checked head. The product base is current main cbcfd090ae48b4df6e62edd5913aada151c1cd2a. The unit has its own isolated task checkout and pull request into i20/e01/main. Native behavioral trials and later scope/ledger/import code are outside this unit.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w01.md](w01.md) | Resolver scope, declared files and checks |
| [w02.md](w02.md) | Compiler integration scope, declared files and checks |
| [join.md](join.md) | Joined-unit reason and scope allowance |
| [todos.md](todos.md) | Unit progress |
| [delivery.json](delivery.json) | Confirmed task merge and criterion delivery |
| [coverage-map.md](coverage-map.md) | Matrix cases, service evidence and explicit gaps |
| [change-list.md](change-list.md) | Applied scope changes |
| [existing-corpus-review.md](existing-corpus-review.md) | Existing corpus observations and review boundaries |
| [validation.md](validation.md) | Exact-head required checks and retained failures |
| [validation.json](validation.json) | Structured counts, identities and receipt hashes |
| [check-summary.txt](check-summary.txt) | Observed required target output |
| [scope-audit.json](scope-audit.json) | Declared-path, whitespace and symlink audit |
| [changed-files.txt](changed-files.txt) | Complete product file inventory |
| [review.md](review.md) | Independent-review scope and current approval gate |
| [review-approval-01.json](review-approval-01.json) | Pre-execution rejection receipt |
| [public-source-proof.json](public-source-proof.json) | Anonymous public-source availability and byte equality |
| [review-inputs.json](review-inputs.json) | Complete complementary immutable review scopes |
| [review-closure-proof.json](review-closure-proof.json) | Anonymous immutable closure source proof |
| [review-closure.json](review-closure.json) | Bounded final delta review receipt |
| [review-core-equivalence.json](review-core-equivalence.json) | Unchanged compiler and test bytes across review closure |
| [review-B-low.json](review-B-low.json) | Complete corpus and guide review receipt |
| [review-A-low.json](review-A-low.json) | Complete compiler review receipt |
| [review-attempts.json](review-attempts.json) | Actual review attempts and receipt limits |
| [review-client-health.json](review-client-health.json) | Source-free service diagnostic |
| [ci-checks.json](ci-checks.json) | GitHub Checks at the exact product head |

## Links

| Resource | Link |
| --- | --- |
| Task Pull Request | https://github.com/m2ux/prosiform/pull/895 |
| Epic | https://github.com/m2ux/prosiform/issues/870 |
| Task PR | https://github.com/m2ux/prosiform/pull/895 |
| Initiative | https://github.com/m2ux/prosiform/issues/867 |
