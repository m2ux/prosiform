# Versioning

This repository holds a contract and the builds that implement it. They change at different rates, so they carry their own version numbers, and a build's number says which contract revision it implements.

## What carries a version

| Thing | Tag | What it covers |
| --- | --- | --- |
| The contract | `contract/vX.Y.Z` | the [fixture corpus](../../fixtures/README.md) the tagged commit holds and the design it encodes — the behaviour any implementation is held to |
| A build | `<build>/vX.Y.Z` | one implementation's tree, such as `python/v0.15.0` for [`src/`](../../src/README.md) |
| The design | `design` | the `engineering` commit whose design `main` implements; every link to the design names this tag, and it moves rather than versions |

The `design` tag moves once a change implementing a design revision merges to `main`: `git tag -f design <engineering-commit>`, then `git push -f origin refs/tags/design`. Moving it changes no document. A clone holding the old tag takes the new one with `git fetch --force --tags`.

The contract is the product and a build answers to it. A production build names a contract revision as the target it implements, so that revision is tagged in its own right rather than read off whichever build shipped beside it.

The Python build declares its version in `src/pyproject.toml`, and `pf -v` reports that version beside the [profile identifier](#the-profile-identifier), as `pf 0.16.0 (prosiform-markdown)`. A change the contract's numbers move may declare the build's next version there as it lands, so `main` can report a version no tag carries yet.

## What the numbers mean

The contract's public surface is the behaviour a corpus fixture can observe: the command-line grammar the [documented invocation](../../invocation.md) states, the bytes a run emits, and the diagnostic codes and exit statuses it reports.

- **Major** is a change that makes a conforming build stop conforming: an option removed, an exit status changed, different bytes emitted for an unchanged source. A build changes to keep passing the corpus.
- **Minor** is new observable behaviour that leaves every existing fixture passing: a new option, a new diagnostic code, a case the corpus states no outcome for.
- **Patch** is a change no fixture can observe: wording in the design, a reason string in a report, prose in a guide.

The distinction is settled by running the previous revision's corpus against the new build rather than by judgement. A fixture that fails is a major change, a fixture added is a minor one, and neither is a patch.

## A build and the contract it implements

A build's major and minor are the contract revision it implements. Its patch is its own.

- Two builds carrying the same major and minor implement one contract revision and are expected to agree on every fixture. That is what makes a divergence between them a defect in one of them rather than a difference of version.
- A build that does not meet the current contract keeps the earlier minor, so the gap is visible in the version rather than implied by a failing run.
- A build's patch moves for a defect fix or a change no fixture observes.

## Cutting a release

A stable release is one merge on `main` carrying both tags and a GitHub Release for the Python tag.

1. **Cut.** `release/vX.Y.Z` is cut from `main`.
2. **Declare.** One commit on it, `Declare Python build version X.Y.Z`, sets the version in `src/pyproject.toml` and the `prosiform` entry of `src/uv.lock`.
3. **Choose the number.** The previous contract tag's corpus runs against the new build, from a worktree of that tag with `PROSIFORM_BUILD` naming the new build. Review its passes and failures against [What the numbers mean](#what-the-numbers-mean) and confirm the version.
4. **Rehearse.** Open a pull request from `release/vX.Y.Z` to `main` with a nonempty `## Release notes` section in its body. [Release Python](../../.github/workflows/release.yml) uses that section in the published notes. The read-only pull request run builds the wheel and its Debian package, verifies both against one checksum manifest, then smoke-tests the wheel on Linux and macOS and the Debian package on Debian 13 and Ubuntu 26.04. To rehearse the pushed ref manually, run `gh workflow run release.yml --ref release/vX.Y.Z`.
5. **Merge.** Merge the release pull request and wait for the latest `Checks` run triggered by the push of that merge commit to `main` to pass. `release/vX.Y.Z` stays after the merge.
6. **Tag.** Create the annotated `contract/vX.Y.Z` and `python/vX.Y.Z` tags on that exact merge. The contract tag's message records what the revision adds, the current corpus's fixture count, and the previous corpus's passes and failures against this build. The build tag's message records the contract it implements, the profile, and the validation that passed. Run [`make releases`](../../checks.md#release-tags) on the tagged merge. Push the pair with `git push --atomic origin refs/tags/contract/vX.Y.Z refs/tags/python/vX.Y.Z`.
7. **Publish and read back.** The Python tag starts Release Python. Before promoting the draft, the workflow checks the latest `Checks` run on the tagged merge and the complete set of tested assets. After Release Python passes, open the published release for the Python tag. Confirm its notes name the contract tag and merge commit. Download both packages and `SHA256SUMS.txt`, then verify both package digests using [Getting Started](../getting-started.md#install). Record the verified digests and link the release page and workflow run in the release record.

A published tag never moves. Work that merges after a release is tagged ships in the next one.

### Retry publication

If publication fails, rerun the failed jobs in the original Release Python run to reuse its checked packages and checksum manifest. If GitHub left an empty upload in the draft with state `starter`, remove that asset from the draft before rerunning. Stop on a digest mismatch and inspect the release assets and original artifact.

## Cutting a release candidate

A candidate targets the final version `X.Y.Z`. Candidate number `N` gives the wheel and `pf -v` the version `X.Y.ZrcN`. The Debian package has version `X.Y.Z~rc.N-1`, which apt orders before the final package version `X.Y.Z-1`.

1. **Prepare.** Cut `release/vX.Y.Z-rc.N` from `main`. Set the Python version in `src/pyproject.toml` and the `prosiform` entry of `src/uv.lock`, then commit and push the ref. For a read-only build and package smoke run, dispatch `gh workflow run release.yml --ref release/vX.Y.Z-rc.N`.
2. **Check.** Dispatch `gh workflow run checks.yml --ref release/vX.Y.Z-rc.N -f eval-harness=false`. Wait for the latest dispatch on that ref and exact commit to pass with a successful `Run the checks` step.
3. **Tag.** Create the annotated `python/vX.Y.Z-rc.N` tag on that exact checked commit. Write the release notes in the tag message. The candidate commit carries a single release tag. Push it with `git push origin refs/tags/python/vX.Y.Z-rc.N` to start Release Python.
4. **Verify.** Release Python publishes a GitHub prerelease and leaves Latest on the stable line. Its notes link the successful Checks run and the fixtures at the exact candidate commit. The changelog compares with the greatest lower published stable version, or with the greatest lower stable tag when no published release supplies that baseline. Download the wheel, Debian package, and `SHA256SUMS.txt`, then verify the packages and check the installed version using [Getting Started](../getting-started.md#install).
5. **Follow through.** Cut the final version with the separate reviewed pull request and paired tags in [Cutting a release](#cutting-a-release).

## Cutting a maintenance hotfix

Use a maintenance hotfix to ship a patch on `X.Y` while a newer stable line is published. The release keeps Latest on the newer line.

1. **Choose the base.** Find the greatest lower published stable Python version on `X.Y`, or the greatest lower stable Python tag on that line if none has a published release. Create `maintenance/vX.Y` from that annotated tag when starting maintenance on the line. The tagged merge keeps the base on its first-parent history, inherits no newer stable line, and carries the same `fixtures/` tree as the base.
2. **Prepare the patch.** Cut `release/vX.Y.Z` from `maintenance/vX.Y` and declare the patch version as in [Cutting a release](#cutting-a-release). Carry the fix and any release tooling the line needs. Backport `.github/workflows/release.yml`, `checks/releases.py`, `checks/release_publication.py`, `checks/debian_package.py`, and the install guide where needed. If the line's `checks/smoke.py` needs wheel inputs, add `--wheel` and `--expected-version` and preserve its bundle assertions. Keep the line's contract and fixtures.
3. **Review and rehearse.** Open a pull request from the same repository's `release/vX.Y.Z` to `maintenance/vX.Y` with a nonempty `## Release notes` section. Run the read-only package build and smoke checks with `gh workflow run release.yml --ref release/vX.Y.Z`. Keep `release/vX.Y.Z` after merging.
4. **Forward the fix.** If the fix applies to `main`, open a separate pull request there for the fix and link it in the maintenance PR's `## Release notes` before Release Python creates its draft. Publication uses that draft's notes. If the forward-port opens later, link it in the release record and link back to the maintenance PR from the forward-port PR.
5. **Check and tag.** After merging, run `gh workflow run checks.yml --ref maintenance/vX.Y -f eval-harness=false`. Wait for the latest dispatch on that ref and exact merge commit to pass with a successful `Run the checks` step. On the checked merge, create and push the annotated contract and Python tag pair as in [Cutting a release](#cutting-a-release).
6. **Verify.** Confirm the published notes link the release PR, Checks run, exact merge fixtures, and same-line comparison tag. Download the wheel, Debian package, and `SHA256SUMS.txt`, then verify both digests using [Getting Started](../getting-started.md#install). Check that Latest still points to the newer stable release and record the verification as in [Cutting a release](#cutting-a-release).

## The profile identifier

`prosiform-markdown` names the Markdown grammar the parser accepts, and `-v` reports it beside the version. It carries no version of its own: a change to the accepted grammar is a change of contract major, and the contract's number is what states it. What Markdown is read and what contract is implemented are separate statements, and one identifier states each.

## Below 1.0.0

`1.0.0` asserts a settled contract, and the contract is settled by use rather than by implementation. Until the design and the corpus carry the revision that use has settled, versions stay below `1.0.0`, where the convention already states that anything may change.

Below `1.0.0` the minor carries what the major would: a release whose previous corpus fails against it, and one that only adds fixtures, each move the minor, and the patch keeps its meaning.

The settled revision is `contract/v1.0.0`, and a build meeting it carries `1.0.0`.
