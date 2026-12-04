## Overview

A maintainer cuts the first authorized stable GitHub Release after the workflow reaches `main`. The published wheel can be verified and installed using the user guide.

## Problem

Package and workflow checks establish what their inputs can produce. The release needs a GitHub readback and a clean install from the public download to prove what a caller receives.

## Proposal

- **Rehearse and record the release cut.**
  Run the read-only workflow, then capture the maintainer-authorized tag pair, the release result, and the asset digests for the first version cut with the workflow.
- **Verify the public install.**
  Download from the GitHub Release page, check its checksum, install it in a clean Python environment and run the guide’s example.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e01/w01.md) | Record the first stable distribution | AC1, AC2 | [E00:W03](https://github.com/m2ux/prosiform/issues/936) | | | |
| [W02](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e01/w02.md) | Document installation from the released wheel | AC3 | W01 | | | |

## Acceptance Criteria

- [ ] **AC1.** The first stable GitHub Release names the matching contract and carries the checked asset set, as the saved release and workflow readback show.
- [ ] **AC2.** The downloaded wheel installs and runs the supported command from outside a checkout, as the clean-install transcript shows.
- [ ] **AC3.** The Getting Started page leads through the public wheel install, as a fresh run of its documented steps shows.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
