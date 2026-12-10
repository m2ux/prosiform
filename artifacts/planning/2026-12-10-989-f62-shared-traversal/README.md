# Shared Traversal

[Hot-fix #989](https://github.com/m2ux/prosiform/issues/989) · [PR #993](https://github.com/m2ux/prosiform/pull/993)

The reviewed Prosiform head is [`20b448cfff9f`](https://github.com/m2ux/prosiform/commit/20b448cfff9f575e34d0a7698fd64a0f67f90603), against `main` at [`5c97cfaff980`](https://github.com/m2ux/prosiform/commit/5c97cfaff980019c413959e4cc3118869c630dec).

## Prosiform checks

The build tests (2382), every corpus fixture (992), lint, formatting and type checking over `src/prosiform`, `src/tests`, `checks` and `evals` passed with the branch's `pf`.

- `src/tests/test_shared_reads.py` counts each traversal read of `required` and `dispatches` under an unrecorded mapping, by document, selection, mapping and declarations, over a workflow dispatching ten steps over one shared closure, with its picks given and stopping for entry choices. Each is computed once; with the cache disabled the test fails.

## Benchmark

[`benchmark.py`](benchmark.py) generates a workflow whose entry dispatches twelve steps, each reading one shared closure of a rules document and twelve topics, and builds it with its two picks given and with none, when it stops for entry choices after a trial graph for each pick combination. Least CPU time of three runs per build:

| Mode | v0.44.0 | `main` | Branch | Branch / v0.44.0 |
| --- | --- | --- | --- | --- |
| Picks given | 0.51 s | 0.49 s | 0.41 s | 0.80 |
| Entry choices | 1.62 s | 1.61 s | 1.29 s | 0.80 |

Bundles, ledger and diagnostics of all three builds diff identical in both modes. AC3's halving is not reached. Profiled with picks given, composition (assembly, pruning and candidate validation) takes about two thirds of a branch bundle's CPU and traversal about a quarter; the design holds region reads only, and composition reads under recording mappings, so its work stays per bundle.

## Review fixes

None yet.

## Arising issues

None yet.
