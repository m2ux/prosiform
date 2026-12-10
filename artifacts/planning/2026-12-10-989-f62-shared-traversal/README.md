# Shared Traversal

[Hot-fix #989](https://github.com/m2ux/prosiform/issues/989) · [PR #993](https://github.com/m2ux/prosiform/pull/993)

The reviewed Prosiform head is [`1d7421dbf5df`](https://github.com/m2ux/prosiform/commit/1d7421dbf5df441df3ea943b09aba10e65b4884c), against `main` at [`5c97cfaff980`](https://github.com/m2ux/prosiform/commit/5c97cfaff980019c413959e4cc3118869c630dec).

## Prosiform checks

The build tests (2382), every corpus fixture (993, one new), lint, formatting and type checking over `src/prosiform`, `src/tests`, `checks` and `evals` passed with the branch's `pf`.

- `src/tests/test_shared_reads.py` counts each traversal region read under an unrecorded mapping, by document, selection and mapping, over a workflow dispatching ten steps over one shared closure, with its picks given and stopping for entry choices. Each is computed once; with the cache disabled the test fails.
- [`agent-review.json`](agent-review.json) records four review passes and the findings each fixed.

## Benchmark

[`benchmark.py`](benchmark.py) generates a workflow whose entry dispatches twelve steps, each reading one shared closure of a rules document and twelve topics, and builds it with its two picks given and with none, when it stops for entry choices after a trial graph for each pick combination. Least CPU time of three runs per build, at the reviewed head:

| Mode | v0.44.0 | `main` | Branch | Branch / v0.44.0 |
| --- | --- | --- | --- | --- |
| Picks given | 0.51 s | 0.48 s | 0.41 s | 0.80 |
| Entry choices | 1.59 s | 1.60 s | 1.31 s | 0.82 |

Bundles, ledger and diagnostics of all three builds diff identical in both modes. AC3's halving is not reached. Profiled with picks given, composition (assembly, pruning and candidate validation) takes about two thirds of a branch bundle's CPU and traversal about a quarter. The design holds traversal region reads only, and composition reads under recording mappings, so its work stays per bundle.

## Review fixes

Four review passes, each by a fresh reviewer given the diff and none of the author's conclusions; the fourth found nothing.

- **Per-bundle declarations.** One `Declarations` per invocation, keyed by path and redirection, served one bundle's probe answer to another reaching the path along a different walk, and changed the first error some runs raise. Each bundle keeps its own path-keyed `Declarations`; a held read records the answers it was given and serves a call only when replaying them through that call's `Declarations` agrees, else it reads afresh. Probe answers are memoised by path, walk and redirection. A fixture pins a dispatched bundle probing along its own walk.
- **Replay invariant.** `agreeing` states why replaying answers fills a bundle's declarations as the read itself would, and the condition traverse keeps for it.
- **Fuller AC1 test.** The build test counts every held read: reference, withheld, dispatch, self-composition and link refusals.
- **Smaller fixes.** `Reads` is required wherever traverse runs; passed checks are held apart from reads; the construct check is keyed without a mapping; the unrecorded-mapping rule is stated once, by `Reads.key`; held results are typed as the reads' result types.
- **Declined.** A code guard rejecting a recording mapping in `Reads.key`: a mapping's record carries no marker telling an unrecorded record from the run's, and every keyed caller passes the round's unrecorded mapping. A generic `rerouted`: mypy narrows a constrained type variable to an intersection under `isinstance`, so one cast stays.

## Arising issues

- **Composition and validation stay per bundle.** Composition reads under recording mappings, so held reads would skip the run's substitution record; sharing it needs the record's writes replayed too. It is now about two thirds of a dispatched bundle's CPU, and the remaining cost behind AC3.
- **A bundle's text is parsed twice.** `candidate.validate` and `cli.resourced` each parse the emitted bundle, about a tenth of a bundle's CPU on the benchmark.
- **Directive refusals read under the recording mapping.** In `traverse`, `refusals_of_directives` reads under the run's mapping while every sibling read uses the round's unrecorded `reading`, so a directive's target can be recorded in the run's substitution record during traversal.
