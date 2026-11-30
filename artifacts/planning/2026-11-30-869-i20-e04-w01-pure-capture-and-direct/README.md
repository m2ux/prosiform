# Pure Capture and Direct Levels — November 2026

> Task delivery · Created 2026-11-30

## Executive Summary

This record holds the delivery of I20:E04:W01: a pure import-capture service that reads one exact named preset declaration from a real source file, with its source identity, lexical origin and purity, and accounts for that selection without carrying a body or a default. Direct levels exercise the seam end to end.

Role integration and nested substitutions (W02) build on this captured declaration boundary, so it must be trusted and bounded first. The `imports` metadata stays unadmitted publicly until the complete resolver lands, so no partly supported form ships.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [w01.md](w01.md) | The W01 work item: the capture service's design, declared files and tests |
| [validation.md](validation.md) | Each test observing AC2, the matrix rows it carries and the full check at the tested head |
| [review.md](review.md) | The cross-family review passes, the own review and the change list |

## Links

| Resource | Link |
| --- | --- |
| Epic | [I20:E04 Preset Imports](https://github.com/m2ux/prosiform/issues/869) |
| Initiative | [I20 Preset Configuration](https://github.com/m2ux/prosiform/issues/867) |
| Planned work item | [w01.md](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-11-26-prosiform-preset-architecture/scoped-substitution/e04/w01.md) |
| Import contract (W00) | [aaf5317](https://github.com/m2ux/prosiform/commit/aaf5317a5014739da27617ee4e9775f9bcba3a16) |
