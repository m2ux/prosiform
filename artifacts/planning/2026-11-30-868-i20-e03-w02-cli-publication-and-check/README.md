# CLI Publication and Check Mode — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E03:W02: the `--ledger` option. It publishes the projected ledger and its SHA-256 digest inside the bundle-set folder in the same complete-or-refused swap as the bundles, writes the ledger to standard output in check mode, and adds the corpus fixtures and published schema that hold each run's ledger.

It is the first point an operator can request a ledger, so it also reconciles what W00 froze with what the build now emits: the substitution-scope schema field, the W00 controls in the pf 0.38.0 syntax, and the findings the W01 and W05 deliveries recorded.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w02.md](w02.md) | The planned work item, populated for this delivery |
| [validation.md](validation.md) | Each test's result at the tested head, `make check`, the cross-family review, each reconciled finding and the change list |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E03 Build Ledger](https://github.com/m2ux/prosiform/issues/868) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w02.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w02.md) |
| W01 findings | [validation.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-30-868-i20-e03-w01-ledger-projection-and-serialization/validation.md) |
| W05 findings | [validation.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-30-868-i20-e03-w05-link-and-substitution-rows/validation.md) |
| Prior tasks | [#904](https://github.com/m2ux/prosiform/pull/904), [#906](https://github.com/m2ux/prosiform/pull/906) |
| Task pull request | [#907 Build ledger publication and check mode](https://github.com/m2ux/prosiform/pull/907) |
| Epic review | [#905](https://github.com/m2ux/prosiform/pull/905) |
