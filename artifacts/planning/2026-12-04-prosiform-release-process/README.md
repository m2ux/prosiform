# Prosiform release process — December 2026

> Work Planner initiative · Created 2026-12-04

## Executive Summary

Give each Prosiform Python release a GitHub Release page with an installable wheel, checksums, release notes, and the contract revision it implements. Start with the existing release PR and paired tags. Use MarkSpec’s tag-triggered build and publication workflow as the model, including public candidates and maintenance hotfixes.

Prosiform 0.40.0 already records a version decision, a tested wheel, and two published tags. GitHub currently lists zero Prosiform Releases. Automating distribution makes the installable build and the evidence for it available from the same release page. [0.40.0 release record](../2026-12-04-release-0.40.0/README.md) · [Prosiform Releases](https://github.com/m2ux/prosiform/releases)

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Release design](plan.md) | Release flow, publication rules, and first-release proof |
| [Initiative body](initiative-body.md) | Scope, epic dependencies, and acceptance criteria |
| [E00 Stable Release Workflow](e00-body.md) | Tag validation, wheel verification, draft publication, and the maintainer runbook |
| [E00 W01](e00/w01.md) · [W02](e00/w02.md) · [W03](e00/w03.md) | Stable workflow work items |
| [E01 First Stable Release](e01-body.md) | The first release cut and its user-facing install path |
| [E01 W01](e01/w01.md) · [W02](e01/w02.md) | Stable rollout work items |
| [E02 Release Candidates](e02-body.md) | Candidate identity, evidence, publication, and operator instructions |
| [E02 W01](e02/w01.md) · [W02](e02/w02.md) | Release candidate work items |
| [E03 Maintenance Hotfixes](e03-body.md) | An older line’s patch, release notes, Latest selection, and forward-port |
| [E03 W01](e03/w01.md) · [W02](e03/w02.md) | Maintenance hotfix work items |
| [Goal trace and review](review.md) | User decisions, coverage, dependency checks, and sequencing constraints |

## Links

| Resource | Link |
| --- | --- |
| Work Planner | [I21 Python Releases](https://github.com/m2ux/prosiform/issues/935) · [E00 Stable Release Workflow](https://github.com/m2ux/prosiform/issues/936) · [E01 First Stable Release](https://github.com/m2ux/prosiform/issues/937) · [E02 Release Candidates](https://github.com/m2ux/prosiform/issues/938) · [E03 Maintenance Hotfixes](https://github.com/m2ux/prosiform/issues/939) |
| Prosiform Python board | [Project 18](https://github.com/users/m2ux/projects/18) |
| MarkSpec workflow and operator instructions | [Workflow](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/.github/workflows/release.yml) · [Release runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE.md) · [Hotfix runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE_HOTFIX.md) · [Published release](https://github.com/m2ux/markspec/releases/tag/v0.7.0) |
| Prosiform’s release rules and checks | [Versioning](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/docs/maintaining/versioning.md) · [CI](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/.github/workflows/checks.yml) · [Release tag check](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/checks/releases.py) · [Install smoke test](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/checks/smoke.py) |
| Prior Prosiform planning | [MVP release #524](https://github.com/m2ux/prosiform/issues/524) · [Rust distribution epic #534](https://github.com/m2ux/prosiform/issues/534) |
