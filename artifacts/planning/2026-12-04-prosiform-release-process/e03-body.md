## Overview

The first stable GitHub Release with a wheel and Debian package is verified from the public downloads.

## Problem

Release rehearsal verifies the artifacts GitHub Actions builds. A public readback establishes which files a caller receives.

## Proposal

Cut an authorized stable release using the reviewed workflow on `main`. Verify both public assets and exercise the downloaded Debian package with apt.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e03/w01.md) | Verify the first release with both packages | AC1 | [E02:W02](https://github.com/m2ux/prosiform/issues/947) | | | |

## Acceptance Criteria

- [ ] **AC1.** The first stable release with both formats serves the checked bytes and its public Debian download installs and bundles a fresh example, as the saved release readback and clean apt receipt show.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — distribution design and goal trace.
