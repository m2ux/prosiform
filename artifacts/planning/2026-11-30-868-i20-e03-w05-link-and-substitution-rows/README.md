# Link and Substitution Rows — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E03:W05: the ledger's link and substitution facts. Each written link to a dispatched bundle becomes its own dispatch row, briefs and deferrals are recorded with their targets, and each bundle records the substitutions it used with their declared and effective scope.

These facts are dropped before the ledger can read them today: dispatch hops are deduplicated by target, redirects are one run-wide record, briefs keep only headings and the deferral link is not retained. W02's ledger option publishes whatever the projection states, so the ledger is incomplete until this lands.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w05.md](w05.md) | The task's scope, design, declared files, review and checks |
| [validation.md](validation.md) | Each test's result at the tested head, `make check`, and the findings W02 reconciles |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E03 Build Ledger](https://github.com/m2ux/prosiform/issues/868) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w05.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e03/w05.md) |
| W01 checkpoint replan | [replan.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-30-868-i20-e03-w01-ledger-projection-and-serialization/replan.md) |
| Prior task | [#904 Ledger bundle core](https://github.com/m2ux/prosiform/pull/904) |
| Task pull request | [#906 Ledger link and substitution rows](https://github.com/m2ux/prosiform/pull/906) |
| Epic review | [#905](https://github.com/m2ux/prosiform/pull/905) |
