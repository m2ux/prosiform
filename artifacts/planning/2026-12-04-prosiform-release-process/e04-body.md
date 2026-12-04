## Overview

A maintainer can publish a verified patch for an older stable line and carry the applicable fix to `main`. The newer stable release stays Latest.

## Problem

The stable procedure expects a tagged merge on `main`. An older stable line needs a maintenance release merge whose inputs exclude unrelated product changes and whose notes compare with the patch line it serves.

## Proposal

- **Check a maintenance release against its own line.**
  Start from the affected stable tag and validate ancestry, required Checks on the tagged patch merge, and conformance to the line’s contract. Bring release workflow changes onto the branch when its starting tag predates the current workflow.
- **Publish a patch with the right baseline.**
  Compare with the latest lower stable release from the same line and keep the current Latest. Record the applicable forward-port to main.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e04/w01.md) | Validate and publish an older-line maintenance patch | AC1, AC2, AC3 | [E02:W03](https://github.com/m2ux/prosiform/issues/947) | | | |
| [W02](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e04/w02.md) | Document the hotfix cut and forward-port | AC4 | W01 | | | |

## Acceptance Criteria

- [ ] **AC1.** The gate accepts a maintenance merge carrying the affected line’s tag and passing CI and corpus evidence, as the maintenance lineage and gate tests show.
- [ ] **AC2.** A maintenance release’s notes compare with the preceding stable version in its line, as the hotfix notes tests show.
- [ ] **AC3.** Publishing an older maintenance patch leaves Latest on the newer stable line, as the hotfix publication tests show.
- [ ] **AC4.** The versioning guide specifies the maintenance branch, automation on that branch, and the forward-port record, as a walkthrough against the hotfix rehearsal shows.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
