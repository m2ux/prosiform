# Ledger Verification of a Published Set — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E03:W04: the `--verify` option. It holds a published bundle set's `ledger.yaml` to the digest written beside it, re-hashes every source and bundle the ledger names, compares the folder's bundles with the ledger's list in both directions, and reports each path that differs under codes of its own.

A ledger records hashes, but until something reads them back a set whose sources or bundles changed after publication looks unchanged. This is the last task of the Build Ledger epic; once it merges the epic's review pull request can be handed over.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w04.md](w04.md) | The planned work item, populated for this delivery |
| [validation.md](validation.md) | Each test's result at the tested head, `make check`, the cross-family review and its triage, and the change list |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E03 Build Ledger](https://github.com/m2ux/prosiform/issues/868) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w04.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w04.md) |
| Prior tasks | [#904](https://github.com/m2ux/prosiform/pull/904), [#906](https://github.com/m2ux/prosiform/pull/906), [#907](https://github.com/m2ux/prosiform/pull/907), [#908](https://github.com/m2ux/prosiform/pull/908) |
| Task pull request | [#909 Verify a published bundle set against its ledger](https://github.com/m2ux/prosiform/pull/909) |
| Epic review | [#905](https://github.com/m2ux/prosiform/pull/905) |
