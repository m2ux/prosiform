## Overview

A maintainer can publish a Python prerelease with candidate-specific package metadata and corpus evidence. Callers can identify it as a preview while the current stable release remains Latest.

## Problem

The stable tag and version checks know only final versions. Preview artifacts need an independent identity and a stable changelog baseline.

## Proposal

- **Give candidate builds a prerelease identity.**
  Bind a Python candidate tag to its normalized package version and to corpus evidence from that candidate. Run Checks on the exact candidate commit; the stable path keeps its own pair and verification.
- **Publish the preview with clear release notes.**
  Use GitHub’s prerelease flag and the lower stable baseline. Document the candidate branch and how a final release is cut.

## Work Breakdown

| Task | Description | Coverage | Depends on | Joins | Lane | Done |
| --- | --- | --- | --- | --- | --- | --- |
| [W01](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e03/w01.md) | Publish verified prerelease packages from candidate tags | AC1, AC2, AC3 | [E02:W03](https://github.com/m2ux/prosiform/issues/947) | | | |
| [W02](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process/e03/w02.md) | Document candidates and the stable follow-up | AC4 | W01 | | | |

## Acceptance Criteria

- [ ] **AC1.** A candidate tag resolves to a wheel and Debian package reporting the same normalized prerelease build version, as the version mapping and install tests show.
- [ ] **AC2.** The publication gate ties the candidate to its own passing Checks run and contract evidence, as the candidate-gate tests show.
- [ ] **AC3.** The workflow marks the candidate as a prerelease and leaves Latest on the stable line, as the candidate publication tests show.
- [ ] **AC4.** The versioning guide gives the candidate cut, evidence, and stable follow-up procedure, as a walkthrough against the candidate rehearsal shows.

## References

- **R1.** [Planning record](https://github.com/m2ux/prosiform/tree/engineering/artifacts/planning/2026-12-04-prosiform-release-process) — the release design, work items, and goal trace.
