## Overview

An author can select, place and substitute static YAML and JSON values with relative Markdown links. A reviewer can verify exactly which inputs supplied the bundle. JSON Schema contributes literal data under the same rules.

Branch: `i23/main`

## Problem

Authors who need one field from a structured file must maintain a second copy or extract it separately.

- **A successful build can omit required data.**
  Both [Work Package selections](https://github.com/m2ux/prosiform/issues/1024) stayed as resource text on the baseline compiler.
- **A replacement can change the meaning of a link.**
  The [substitution check](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) requires Markdown targets. A data link can pull an instruction tree into a dispatched child.
- **A reviewer cannot identify every contribution by line.**
  Two selected keys can share a single JSON source line. The [ledger](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/ledger.py#L1044-L1068) identifies content by line range.

## Proposal

- **Declare data sources.**
  Give presets a scoped list of eligible local files. A relative pointer selects a key or subtree. Use `[! Cap](policy.json#/review/rating_cap)` for required reuse and `[!↳ Cap](policy.json#/review/rating_cap)` for inline placement.
- **Combine required references with existing operators.**
  Prefix any valid operator sequence with `!`. Preserve the operation and its target rules, including dispatch and deferred composition.
- **Compose literal values.**
  Share repeated targets and place inline copies at their callers. Apply exact overrides before file swaps. Report contradictory overlaps at both references.
- **Make the result verifiable.**
  Trace each contribution through its substitution to the captured bytes. Replay the workflow routes and schema enum with the installed compiler.

## Work Breakdown

| Epic | Description | Coverage | Depends on | Done |
| --- | --- | --- | --- | --- |
| [E00](https://github.com/m2ux/prosiform/issues/1026) | Structured Values | AC1, AC2, AC5 |  |  |
| [E01](https://github.com/m2ux/prosiform/issues/1027) | Source Declarations | AC1, AC5 |  |  |
| [E02](https://github.com/m2ux/prosiform/issues/1028) | Data Composition | AC1, AC2, AC3, AC4, AC5 | [E00](https://github.com/m2ux/prosiform/issues/1026), [E01](https://github.com/m2ux/prosiform/issues/1027) |  |
| [E03](https://github.com/m2ux/prosiform/issues/1029) | Selection Evidence | AC2, AC3, AC4, AC5 | [E02](https://github.com/m2ux/prosiform/issues/1028) |  |
| [E04](https://github.com/m2ux/prosiform/issues/1030) | Author Verification | AC1, AC2, AC3, AC4, AC5 | [E03](https://github.com/m2ux/prosiform/issues/1029) |  |

## Acceptance Criteria

- [ ] **AC1.** The reader receives precisely the selected subtree in the source-to-bundle comparison.
- [ ] **AC2.** Every emitted selection preserves its typed value as literal data in the independent round-trip checks.
- [ ] **AC3.** A preset change affects only the intended contributions in the placement and substitution matrix.
- [ ] **AC4.** Each contribution is traceable to its original inputs in the ledger verification replay.
- [ ] **AC5.** A required selection that cannot be satisfied leaves the prior output intact in the refusal and publication tests.

## Non-Goals

- Execute instructions from data or bind live values.
- Evaluate queries, index arrays, follow schema references or validate instances.
- Fetch remote data or support TOML.
- Deliver the downstream skills or publish a release.

## References

- **R1.** **Source.** [Approved requirements](https://github.com/m2ux/prosiform/blob/c2f8fd43feb127bea15c5bca653449a43e6cbae2/artifacts/planning/2026-12-19-structured-key-selection/proposal.md) — Outcomes and boundaries.
- **R2.** [P10](https://github.com/m2ux/prosiform/issues/1024) — Proposal and downstream blockers.
- **R3.** [Planning record](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/README.md) — Decisions, work items, inventories and review.
- **R4.** [Acceptance replay](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/replay.md) — Evidence required for the Work Package migration.
