## Overview

An author can select, place and substitute static YAML and JSON values with relative Markdown links. A reviewer can verify exactly which inputs supplied the bundle. JSON Schema contributes literal data under the same rules.

Branch: `i23/main`

## Problem

Authors who need one field from a structured file must maintain a second copy or extract it separately.

- **A successful build can omit required data.**
  Both [Work Package selections](https://github.com/m2ux/prosiform/issues/1024) stayed as resource text on the baseline compiler. The [baseline contract](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/docs/design.md#L615-L617) also permits a missing Markdown file to pass silently.
- **A replacement can change the meaning of a link.**
  The [substitution check](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/cli.py#L792-L802) requires Markdown targets. A data link can pull an instruction tree into a dispatched child.
- **A reviewer cannot identify every contribution by line.**
  Two selected keys can share a single JSON source line. The [ledger](https://github.com/m2ux/prosiform/blob/f87f033036fc658aa692dd3bb1e0495b6e2a4d26/src/prosiform/ledger.py#L1044-L1068) identifies content by line range.

## Proposal

- **Declare data sources.**
  Select a declared value with `[Cap](policy.json#/review/rating_cap)`. Use `[↳ Cap](policy.json#/review/rating_cap)` for inline placement.
- **Resolve local targets by default.**
  Settle the selected presets before checking existence in `pf -c` and normal builds. A link may name an absent file, section or key when its effective replacement resolves. Preserve ordinary links to existing non-declaring documents, remote links, images and bare resources.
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
- [ ] **AC3.** Only intended contributions change in the placement and substitution matrix, including when a selected preset supplies an absent file, section or key.
- [ ] **AC4.** Each contribution is traceable to its original inputs in the ledger verification replay.
- [ ] **AC5.** Both check mode and normal builds report a located error and exit nonzero for an unresolved local compilation target after substitution.

## Non-Goals

- Execute instructions from data or bind live values.
- Evaluate queries, index arrays, follow schema references or validate instances.
- Fetch remote data or support TOML.
- Deliver the downstream skills or publish a release.

## References

- **R1.** **Source.** [Approved requirements](https://github.com/m2ux/prosiform/blob/6a3b8bfb4a12eaae14654ec05bf2b72d723daff6/artifacts/planning/2026-12-19-structured-key-selection/proposal.md) — Outcomes and boundaries.
- **R2.** [P10](https://github.com/m2ux/prosiform/issues/1024) — Proposal and downstream blockers.
- **R3.** [Planning record](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/README.md) — Decisions, work items, inventories and review.
- **R4.** [Acceptance replay](https://github.com/m2ux/prosiform/blob/engineering/artifacts/planning/2026-12-19-i23-structured-keys/replay.md) — Evidence required for the Work Package migration.
