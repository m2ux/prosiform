# Nested Origins, Refusals and Ledger — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E04:W02: the complete pure import resolver. It extends the W01 capture service into a bounded import graph — key-relative substitutions, equal values coalescing and conflicting ones refused with both origins, cycles refused, each import identity resolved once — admits the `imports` metadata publicly, feeds the resulting settings into the existing role resolution, traces imported settings in the build ledger and lists imported declarations with their origins without bundling.

This is the point at which authors can use imports, so every refusal the contract states has to hold before the field is admitted, and no second substitution engine or inheritance path may appear.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w02.md](w02.md) | The W02 work item: the resolver's design, declared files and tests |
| [validation.md](validation.md) | Each fixture and test observing AC3, AC4 and AC6, the matrix rows it carries and the full check at the tested head |
| [review.md](review.md) | The cross-family review passes, the own review and the change list |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E04 Preset Imports](https://github.com/m2ux/prosiform/issues/869) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w02.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e04/w02.md) |
| Prior task | [#915 Pure import capture](https://github.com/m2ux/prosiform/pull/915) |
| Epic review | [#916](https://github.com/m2ux/prosiform/pull/916) |
