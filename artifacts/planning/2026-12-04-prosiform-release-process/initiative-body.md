## Overview

Prosiform distributes installable Python builds from reviewed release commits. Users can verify stable wheels and Debian packages, choose a public preview, or install a patch for an older stable line from GitHub Releases. Each release names the build and its contract evidence.

## Problem

Installing a published build requires a verified download that suits the caller's system.

- **Apt users need an installable package.**
  GitHub Releases serves a verified wheel. Debian and Ubuntu users who install through apt need the same build in a Debian package.
- **A preview or older-line patch lacks a defined publication path.**
  The stable release procedure expects a merge on `main` and a final version.

## Proposal

- **Publish a checked wheel for a stable tag.**
  Reuse the versioning rules and installed-command checks. Publish the exact wheel that passed, with SHA-256 checksums and notes naming the release and contract evidence.
- **Verify the first published distribution.**
  Rehearse the release and install the published wheel from GitHub using the documented route.
- **Publish a verified Debian package beside the wheel.**
  Use the same release build, verify both downloads with one checksum manifest and exercise apt installation on Debian 13 and Ubuntu 26.04.
- **Use the same workflow for previews and maintenance patches.**
  Give previews their own version and evidence. Keep older maintenance lines and the current stable download clear through explicit changelog and Latest selection.

## Work Breakdown

| Epic | Description | Coverage | Depends on | Done |
| --- | --- | --- | --- | --- |
| [E00](https://github.com/m2ux/prosiform/issues/936) | Stable Release Workflow | AC1 | | ✓ |
| [E01](https://github.com/m2ux/prosiform/issues/937) | First Stable Release | AC1 | [E00](https://github.com/m2ux/prosiform/issues/936) | ✓ |
| [E02](https://github.com/m2ux/prosiform/issues/947) | Debian Package | AC4 | [E01](https://github.com/m2ux/prosiform/issues/937) | |
| [E03](https://github.com/m2ux/prosiform/issues/951) | First Debian Release | AC4 | [E02](https://github.com/m2ux/prosiform/issues/947) | |
| [E04](https://github.com/m2ux/prosiform/issues/938) | Release Candidates | AC2 | [E03](https://github.com/m2ux/prosiform/issues/951) | |
| [E05](https://github.com/m2ux/prosiform/issues/939) | Maintenance Hotfixes | AC3 | [E03](https://github.com/m2ux/prosiform/issues/951) | |

## Acceptance Criteria

- [x] **AC1.** The first stable wheel published by the release workflow installs from GitHub Releases and reports the version declared by the tagged build, as the clean-install record shows.
- [ ] **AC2.** A versioned preview can be published with candidate-specific contract evidence while the current stable release remains Latest, as the candidate release rehearsal shows.
- [ ] **AC3.** A verified patch can be published for an older stable line while the newer release remains Latest, as the maintenance release rehearsal shows.
- [ ] **AC4.** A stable GitHub Release serves a checked wheel and Debian package from the same tagged build, and the Debian package installs through apt on the supported distributions, as the package checks and public download receipt show.

## Non-Goals

- Hosting an apt repository or distributing a private Python interpreter.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
- **R2.** **Source.** [Prosiform versioning](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/docs/maintaining/versioning.md) — the existing corpus-based version decision and tag cut that govern stable publication.
- **R3.** [MarkSpec runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE.md) — the reference for tag-driven builds, prereleases, and publication.
- **R4.** [Rust distribution epic](https://github.com/m2ux/prosiform/issues/534) — the related distribution work for a future implementation.
