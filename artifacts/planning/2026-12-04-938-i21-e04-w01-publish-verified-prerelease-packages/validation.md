# Release candidate package validation

The candidate path uses the stable workflow's tested package set, an annotated candidate tag and a Checks receipt for the exact candidate branch and commit. [Task PR #955](https://github.com/m2ux/prosiform/pull/955)

## Candidate package rehearsal

An isolated rehearsal tagged `python/v0.40.3-rc.1` locally. The tag gate verified that the candidate reports `pf 0.40.3rc1 (prosiform-markdown)`. All 988 fixtures passed against that build. The wheel and Debian package both matched the shared checksum manifest and the publisher accepted the exact package set.

| Rehearsal asset | Version | Result |
| --- | --- | --- |
| Python wheel | `0.40.3rc1` | Clean installation and fresh bundled output outside the checkout |
| Debian package | `0.40.3~rc.1-1` | Apt installation, byte-exact guide bundle and removal on Debian 13 and Ubuntu 26.04 |

`dpkg --compare-versions` placed the candidate before `0.40.3-1` and ordered candidate 2 before candidate 10. [Python version specification](https://packaging.python.org/en/latest/specifications/version-specifiers/#pre-releases) · [Debian version ordering](https://www.debian.org/doc/debian-policy/ch-controlfields.html#version)

## Exact Checks and corpus receipt

Focused tests verify the candidate's exact source, branch and workflow-dispatch attempt. They refuse missing, skipped, failed, or mismatched corpus-bearing Checks. A retry rechecks the latest attempt and the candidate receipt stored in the draft or published release. GitHub's run-attempt job response was checked against a live successful Checks run to confirm the recorded commit and successful `Run the checks` step. [GitHub workflow runs API](https://docs.github.com/en/rest/actions/workflow-runs)

## Prerelease gate and stable Latest

The controlled GitHub release fixture promotes a candidate with the tested wheel, Debian package and manifest, sets the prerelease flag and preserves stable Latest. It verifies the lower stable changelog baseline, immutable candidate corpus link and multiline notes from the annotated tag. It also refuses a draft of the wrong release kind and preserves the stable publication path.

All 59 focused tag, packaging and publication tests passed. Full repository lint, formatting, type checks and `git diff --check` passed.

## Hosted stable regression

The exact W01 pull request ran the full Checks suite. Its read-only workflow built the stable 0.40.2 wheel and Debian package and passed both wheel and both apt smoke jobs. An independent download verified both files against the shared manifest. [Checks](https://github.com/m2ux/prosiform/actions/runs/47383417718) · [Release rehearsal](https://github.com/m2ux/prosiform/actions/runs/47383417898)
