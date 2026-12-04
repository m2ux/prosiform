# E00 integration validation

The first review covered [57f644738](https://github.com/m2ux/prosiform/commit/57f644738a55bf22511019f3c66bd25d9e814765), reviewed against [main c10892632](https://github.com/m2ux/prosiform/commit/c1089263254e100797478aaf6057faee523ae355). The follow-up review below covers the current integration head.

## Delivery evidence

| Criteria | Completed tasks | Verification |
| --- | --- | --- |
| AC1 and AC2 | [W01 #940](https://github.com/m2ux/prosiform/pull/940) | [Strict tag gate and exact-wheel installation](../2026-12-04-936-i21-e00-w01-validate-release-tags-and/validation.md) |
| AC3 to AC5 | [W02 #942](https://github.com/m2ux/prosiform/pull/942) | [Read-only rehearsal and draft publication tests](../2026-12-04-936-i21-e00-w02-build-and-publish-verified/validation.md) |
| AC6 | [W03 #943](https://github.com/m2ux/prosiform/pull/943) | [Runbook and documentation checks](../2026-12-04-936-i21-e00-w03-document-the-maintainer-s/validation.md) |

## Review regression checks

The initial review reproduced two failures using the controlled GitHub endpoint. A retry abandoned a valid partial draft after the merged PR notes changed. A draft edited during asset uploads could be published without the changelog link. The review also identified a race between two stable tag jobs marking Latest from separate snapshots.

- **AC5 draft retry.** The regression now interrupts upload, updates the merged PR and available release baseline, then verifies the retry uses the frozen notes and uploads the missing wheel.
- **AC4 draft promotion.** The regression edits the draft body during upload, then verifies promotion saves the checked notes body and reads back the same content.
- **Release order.** The workflow test requires one publication queue across versions. The promotion test inserts a newer release during upload and verifies the older release does not become Latest.

The independent re-review passed 49 focused tag, publication, and smoke tests. `git diff --check` on the correction passed. [Regression tests](https://github.com/m2ux/prosiform/blob/57f644738a55bf22511019f3c66bd25d9e814765/checks/tests/test_release_publication.py#L230) · [Fix commit](https://github.com/m2ux/prosiform/commit/57f644738a55bf22511019f3c66bd25d9e814765)

## Final integration checks

Full `make check` passed with 2,397 compiler tests, 1,637 checker tests, all 988 fixtures, installed smoke, and online documentation link checks. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47351825148)

The final hosted rehearsal built the wheel and passed the Linux and macOS 15 Intel smoke jobs. Publication was skipped. An independent download verified `prosiform-0.40.0-py3-none-any.whl` at SHA-256 `48e37136da103c4f797fc695557d6a60ac36d155ab688d4c8d32b6b581342c1a`, matching the earlier rehearsal. [Release Python](https://github.com/m2ux/prosiform/actions/runs/47351824998)

## Delivery decisions

- The scoped request placed I21 in the active queue at priority 1. Its three dependent epics stay in Backlog during the E00 integration review.
- W03 also updated the stale release-check reference in `checks.md`. The versioning guide owns the maintainer procedure.
- The release workflow pins macOS 15 Intel for its mandatory macOS smoke job. GitHub left the original `macos-latest` job queued, and the pinned runner completed the revised rehearsal.

## Review handoff

[PR #941](https://github.com/m2ux/prosiform/pull/941) is ready for human review against `main`. GitHub reports an approving review is required. All three E00 task rows and all six acceptance criteria are complete on the epic base. The live board shows I21 In Progress, E00 In Review, and E01 through E03 in Backlog. E01 can begin after the E00 integration merge is recorded. [Prosiform Python board](https://github.com/users/m2ux/projects/18)

## Follow-up review

The three additional findings reproduced against the original publisher through its controlled GitHub endpoint. The fixes are on the integration branch at [a9bdcc6d6](https://github.com/m2ux/prosiform/commit/a9bdcc6d6fdaac8fd49eb5e92a278881269f2edd), against the same main target.

### Fenced release notes

The release notes regression preserves a shell comment and its enclosing fence, and the generated install and changelog text renders outside the authored example. A second case checks that a sample heading inside a fenced block cannot select the notes section.

### Current Checks at promotion

A failed Checks attempt appears after the wheel uploads. Promotion refuses the draft, and a later passing attempt can publish the same verified assets without uploading them again. The workflow grants the publisher read access to Actions to perform this check.

### Out-of-order publication

With a higher GitHub Release already published, the lower version publishes using its lower Git tag as the changelog base and leaves the higher release marked Latest.

### Follow-up validation

All 53 focused release tag, publication, and wheel smoke tests passed. Full `make check` passed with 2,397 compiler tests, 1,641 checker tests and 988 corpus fixtures. [GitHub Checks](https://github.com/m2ux/prosiform/actions/runs/47356120843)

The corrected hosted rehearsal passed smoke on Linux and macOS 15 Intel. An independent download verified the wheel against the published rehearsal checksum, which matches the earlier rehearsal. [Release Python](https://github.com/m2ux/prosiform/actions/runs/47356121880)
