## Overview

A stable Python tag publishes the wheel it names after the release merge and artifacts pass validation. The maintainer can rehearse the same build and smoke checks without publishing.

## Problem

The paired tags identify the source and contract. Prosiform builds and tests a wheel during a release cut, but the release record holds the checksum without a wheel users can download.

## Proposal

- **Validate the release before packaging.**
  Check the annotated pair, reported build version, and required CI on the tagged merge. Use the existing installed-command checks on the wheel built by the release run.
- **Complete the release while it is a draft.**
  Attach the tested wheel and checksums, compose notes with an explicit baseline, and verify the saved assets before promotion. A repeat run verifies the same public release or resumes its draft.
- **Give maintainers one release procedure.**
  Document the corpus result, version PR, tag cut, rehearsal, and recovery in the versioning guide.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e00/w01.md) | Validate release tags and smoke the wheel | AC1, AC2 |  | | | |
| [W02](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e00/w02.md) | Build and publish verified GitHub release assets | AC3, AC4, AC5 | W01 | | | |
| [W03](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e00/w03.md) | Document the maintainer’s stable release procedure | AC6 | W02 | | | |

## Acceptance Criteria

- [ ] **AC1.** The publication gate refuses a missing or mismatched annotated tag pair or package version, as the release-gate tests show.
- [ ] **AC2.** The smoke check installs the exact wheel produced by the release run and checks `pf` outside the checkout, as the wheel smoke test shows.
- [ ] **AC3.** The publication job starts only after CI for the tagged merge and the Linux and macOS wheel checks pass, as the release workflow tests show.
- [ ] **AC4.** A successful publication exposes the verified wheel, checksum file, and notes naming an explicit changelog baseline where one exists, as the release publication tests show.
- [ ] **AC5.** A retry resumes a partial draft or verifies the existing published release, as the interrupted-upload and repeat-run tests show.
- [ ] **AC6.** The maintainer guide describes the stable tag cut, rehearsal, publication evidence, and failure recovery, as a review against the workflow and tag rules shows.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
