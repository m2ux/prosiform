# Prosiform release process — December 2026

> Release engineering plan · Created 2026-12-04

## Executive Summary

Give each Prosiform Python release a GitHub Release page with an installable wheel, checksums, release notes, and the contract revision it implements. Start with the existing release PR and paired tags. Use MarkSpec’s tag-triggered build and publication workflow as the model.

Prosiform 0.40.0 already records a version decision, a tested wheel, and two published tags. GitHub currently lists zero Prosiform Releases. Automating distribution makes the installable build and the evidence for it available from the same release page. [0.40.0 release record](../2026-12-04-release-0.40.0/README.md) · [Prosiform Releases](https://github.com/m2ux/prosiform/releases)

## Artifacts

| Artifact | What it holds |
| --- | --- |
| [Release plan](plan.md) | Stable release flow, delivery work, rehearsal, and candidate and hotfix follow-ons |

## Links

| Resource | Link |
| --- | --- |
| MarkSpec workflow and operator instructions | [Workflow](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/.github/workflows/release.yml) · [Release runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE.md) · [Hotfix runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE_HOTFIX.md) · [Published release](https://github.com/m2ux/markspec/releases/tag/v0.7.0) |
| Prosiform’s release rules and checks | [Versioning](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/docs/maintaining/versioning.md) · [CI](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/.github/workflows/checks.yml) · [Release tag check](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/checks/releases.py) · [Install smoke test](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/checks/smoke.py) |
| Prior Prosiform planning | [MVP release #524](https://github.com/m2ux/prosiform/issues/524) · [Rust distribution epic #534](https://github.com/m2ux/prosiform/issues/534) |
