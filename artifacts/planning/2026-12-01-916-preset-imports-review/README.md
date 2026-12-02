# Preset Imports Review — December 2026

> Integration review · Created 2026-12-01

## Executive Summary

This record explains and reviews Prosiform I20 E04, preset imports, as review pull request #916 carries it from the epic base `i20/e04/main` into `main`. A preset's `imports` names other documents' pure presets, whose levels and substitution pairs flatten into it before any rule reads it.

The architecture overview follows the exact integration head `12cfbedee18764106766014566fb7d750422f2f4` and the measured module relationships. The independent review at `c1d778b766ff0172680f211d72123fb2a1aa0ad2` found three nonblocking defects:

- an imported preset warned as unused across bundles;
- the preset listing read import targets whole;
- an imported pair refusal named the wrong chain.

Fix pull request #921 corrects all three against the design at [`aaf5317`](https://github.com/m2ux/prosiform/blob/aaf5317a5014739da27617ee4e9775f9bcba3a16/artifacts/planning/2026-10-17-prosiform-v1/design.md#preset-imports) and the [import contract](../2026-11-26-prosiform-preset-architecture/import-contract.md), and the fix-only re-review at `65fb519b93949013193ba8565fdfc14c8b018a31` confirms each with evidence. Fix pull request #922 then restates the capture docstring and the architecture page, which claimed a run reads a target's frontmatter alone; a second fix-only re-review at `59fd36dd5023b77576307401410557a14cce629d` confirms it. Pull request #925 merges `main` at `cc91bb167a498819309cd7e76b2630c73b7af7c3`, carrying F45's source-folder bundle layout into the base; a third re-review at the head finds no defect where that layout meets imports. The design needs no change.

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [architecture-overview.md](architecture-overview.md) | Measured structure, the run and listing flows, and the reading order for the review head |
| [agent-review.json](agent-review.json) | The integration review record and its three re-reviews, the last authoritative for the head |
| [fix-1/validation.md](fix-1/validation.md) | Each finding's fix, the fixtures that hold it and their results, for fix pull request #921 |
| [fix-3/validation.md](fix-3/validation.md) | The import-target budget diagnostic fix from the further review, and every source crossing `files` reported the same way, with fixtures, sweeps and results, for fix pull request #926 |

## Links

| Resource | Link |
| --- | --- |
| Epic | https://github.com/m2ux/prosiform/issues/869 |
| Review pull request | https://github.com/m2ux/prosiform/pull/916 |
| Fix pull requests | https://github.com/m2ux/prosiform/pull/921, https://github.com/m2ux/prosiform/pull/922, https://github.com/m2ux/prosiform/pull/926 |
| Main merge | https://github.com/m2ux/prosiform/pull/925 |
