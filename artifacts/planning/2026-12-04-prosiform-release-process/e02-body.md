## Overview

GitHub Releases publishes a Debian package alongside the Python wheel. Callers on Debian 13 and Ubuntu 26.04 can verify the download and install `pf` with apt.

## Problem

The stable release distributes a verified wheel. Debian and Ubuntu users who want apt to own installation and removal need a Debian package that carries the same Prosiform build.

## Proposal

- **Package the reviewed build for apt.**
  Use the exact release wheel and locked runtime libraries in a private installation. Use the distribution's Python 3.13 or newer.
- **Publish a verified package set.**
  Build the wheel and Debian package together, verify both against the checksum manifest, and require an apt installation check on each supported distribution before promotion.
- **Exercise the first public download.**
  Document the checks and apt command, then verify both formats on the first release that carries the package set.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e02/w01.md) | Build and test an apt-installable Debian package | AC1 | [E01:W02](https://github.com/m2ux/prosiform/issues/937) | | | |
| [W02](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e02/w02.md) | Publish the checked wheel and Debian package together | AC2, AC3 | W01 | | | |
| [W03](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e02/w03.md) | Verify the first public wheel and Debian package release | AC4 | W02 | | | |

## Acceptance Criteria

- [ ] **AC1.** The Debian package built from the reviewed wheel installs through apt, reports the wheel's version, passes the contract corpus and removes its installed files on Debian 13 and Ubuntu 26.04, as clean distribution runs show.
- [ ] **AC2.** Stable publication requires the same wheel and Debian package that passed their install checks and a matching shared checksum manifest, as the hosted rehearsal and publication gate tests show.
- [ ] **AC3.** Release notes and Getting Started lead to both verified formats, as a walkthrough of the wheel and apt procedures shows.
- [ ] **AC4.** The first stable release with both formats serves the checked bytes and its public Debian download installs and bundles a fresh example, as the saved release readback and clean apt receipt show.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — scope, package design and goal trace.
