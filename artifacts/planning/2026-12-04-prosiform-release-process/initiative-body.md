## Overview

Prosiform publishes installable Python builds from reviewed release commits. Users can verify stable wheels, choose a public preview, or install a patch for an older stable line from GitHub Releases. Each distribution names the build and its contract evidence.

## Problem

Prosiform’s release tags identify the build and its contract, but the tested Python wheel is not published.

- **Installation requires the source tree.**
  The 0.40.0 cut records a checked wheel and paired tags. GitHub Releases has no downloadable package.
- **A preview or older-line patch lacks a defined publication path.**
  The stable release procedure expects a merge on `main` and a final version.

## Proposal

- **Publish a checked wheel for a stable tag.**
  Reuse the versioning rules and installed-command checks. Publish the exact wheel that passed, with SHA-256 checksums and notes naming the release and contract evidence.
- **Verify the first published distribution.**
  Rehearse the release and install the published wheel from GitHub using the documented route.
- **Use the same workflow for previews and maintenance patches.**
  Give previews their own version and evidence. Keep older maintenance lines and the current stable download clear through explicit changelog and Latest selection.

## Work Breakdown

| Epic | Description | Coverage | Depends on | Done |
| --- | --- | --- | --- | --- |
| [E00](https://github.com/m2ux/prosiform/issues/936) | Stable Release Workflow | AC1 | | |
| [E01](https://github.com/m2ux/prosiform/issues/937) | First Stable Release | AC1 | [E00](https://github.com/m2ux/prosiform/issues/936) | |
| [E02](https://github.com/m2ux/prosiform/issues/938) | Release Candidates | AC2 | [E01](https://github.com/m2ux/prosiform/issues/937) | |
| [E03](https://github.com/m2ux/prosiform/issues/939) | Maintenance Hotfixes | AC3 | [E01](https://github.com/m2ux/prosiform/issues/937) | |

## Acceptance Criteria

- [ ] **AC1.** The first stable wheel published by the release workflow installs from GitHub Releases and reports the version declared by the tagged build, as the clean-install record shows.
- [ ] **AC2.** A versioned preview can be published with candidate-specific contract evidence while the current stable release remains Latest, as the candidate release rehearsal shows.
- [ ] **AC3.** A verified patch can be published for an older stable line while the newer release remains Latest, as the maintenance release rehearsal shows.

## Non-Goals

- Distribution scope is the Python wheel on GitHub Releases.
- The versioning policy governs the contract revision carried by the released build.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
- **R2.** **Source.** [Prosiform versioning](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/docs/maintaining/versioning.md) — the existing corpus-based version decision and tag cut that govern stable publication.
- **R3.** [MarkSpec runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE.md) — the reference for tag-driven builds, prereleases, and publication.
- **R4.** [Rust distribution epic](https://github.com/m2ux/prosiform/issues/534) — the related distribution work for a future implementation.
