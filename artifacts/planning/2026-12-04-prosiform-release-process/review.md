# Goal trace and review

## Decisions

- The user confirmed GitHub Releases for stable wheels, public candidates, and maintenance hotfixes. The scope covers the current Python build. [Related Rust epic](https://github.com/m2ux/prosiform/issues/534)
- The user chose unlaned work. The stable rollout follows the workflow reaching `main`. Candidates and maintenance patches both change the release workflow, checks, and versioning guide.
- The user confirmed epic priorities of E00 at 4, E01 at 3, E02 at 2, and E03 at 1, published as Backlog to the Prosiform Python board.

## Goal trace

| Confirmed outcome | Initiative criterion | Epic evidence | Requirement source |
| --- | --- | --- | --- |
| A stable GitHub Release holds the installable Python build governed by Prosiform’s paired tags. | AC1 | E00 AC1–AC6 bind the wheel and publication to the merge and tag pair. E01 AC1–AC3 read back the release and install its wheel. | [Prosiform versioning](https://github.com/m2ux/prosiform/blob/e81c58d226ea774404b2a408b4ce47fc76b51bd0/docs/maintaining/versioning.md) and [0.40.0 release record](../2026-12-04-release-0.40.0/README.md) |
| A public candidate has its own version, evidence, and prerelease status. | AC2 | E02 AC1–AC4 verify package identity, source-bound checks, prerelease publication and the maintainer procedure. | [MarkSpec release runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE.md) |
| A maintenance patch serves its older line while the newer stable release remains Latest. | AC3 | E03 AC1–AC4 verify lineage, checks, changelog base, Latest, and the forward-port procedure. | [MarkSpec hotfix runbook](https://github.com/m2ux/markspec/blob/b271e3e0d2c4c512306a121f95d44744c532a4d1/packages/website/content/docs/dev/RELEASE_HOTFIX.md) |

## Review

- **Proof starts with the package that ships.** The release passes the same wheel from the build to the smoke jobs and publication. A healthy checkout build alone cannot satisfy the distribution criteria.
- **CI names the exact tagged revision.** The stable gate reads Checks for the tagged merge. Preview and maintenance paths carry their own exact-SHA Checks and corpus evidence. A maintenance branch cut before the workflow exists takes the release-specific tooling it needs.
- **The workflow lands before the first release cut.** The stable verification belongs to the subsequent rollout epic. Its maintainer authorizes the release and writes the independent download receipt. Candidate and hotfix changes rehearse publication through controlled endpoints.
- **Dependency check.** `deps.py` found no structure, numbering or join findings. Both seven-step chains go through E00 W01–W03 and E01 W01–W02 before ending in either E02 W01–W02 or E03 W01–W02.
- **Shared files.** Earlier overlap with E00 is ordered by the stable rollout. E02 W01 and E03 W01 share the release workflow, tag and publication checks, and tests. E02 W02 and E03 W02 share the versioning guide. Epic priority assigns them separate delivery slots.
- **Saved issues.** Readback of [I21 #935](https://github.com/m2ux/prosiform/issues/935) and epics [#936](https://github.com/m2ux/prosiform/issues/936), [#937](https://github.com/m2ux/prosiform/issues/937), [#938](https://github.com/m2ux/prosiform/issues/938), and [#939](https://github.com/m2ux/prosiform/issues/939) matched the intended titles, bodies, and labels. Work Planner’s format and dependency checks passed on the saved bodies.
