# Pure Import Contract and Controls — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E04:W00: the contract for pure preset imports. It states imports as a list of path and preset references resolved by exact preset name, admitting only levels, substitutions and recursive pure imports, with equal values coalescing and incompatible ones refused with both origins, and the receiver keeping ownership of its substitution scope. A matrix of fixture cases fixes lexical origins, cycles, missing and impure targets, scope, entry maps, stubs, dispatch and deferral.

Every later task of the Preset Imports epic implements against this contract, so its boundary — what an import may carry and what it may never widen — has to be settled, reviewed and frozen against controls before any code is written.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w00.md](w00.md) | Work item for W00 |
| [review.md](review.md) | Frozen-control results, validation and each cross-family review finding with its disposition |
| [controls/](controls/) | The frozen control trees, their runner [run.sh](controls/run.sh) and the pf 0.39.0 [results](controls/results.txt) |
| [Import contract](../2026-11-26-prosiform-preset-architecture/import-contract.md) | Coverage of each import clause, conflict pair, origin, scope and code |
| [Import matrix](../2026-11-26-prosiform-preset-architecture/import-matrix.md) | Each import fixture case with its expected outcome and code |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E04 Preset Imports](https://github.com/m2ux/prosiform/issues/869) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w00.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e04/w00.md) |
| Precedent contract task | [I20:E03:W00](https://github.com/m2ux/prosiform/commit/fbe054d280ca3eed4b535442a20937707439c5ce) |
