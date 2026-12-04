# Release plan

## Scope

MarkSpec turns a tag into a GitHub Release through validation, artifact builds, checksums, and draft promotion. Its runbook covers stable releases, release candidates, and hotfixes. Prosiform can use the same sequence with one Python wheel and keep its corpus-based version decision. [MarkSpec runbook and workflow](README.md#links)

Start with stable GitHub Releases for the current Python `pf` build, then extend the workflow for public candidates and maintenance hotfixes. Start with one wheel tested on the documented Linux and macOS platforms. GitHub Releases is the recommended first distribution channel. PyPI is a separate scope decision.

The completed MVP release initiative established the tagging procedure. Open epic #534 owns distribution of a future Rust build and depends on Rust differential conformance. Track Python distribution as its own small body of work, linked to #534 for reuse when Rust is ready. [Prior planning](README.md#links)

## Stable release flow

1. **Prepare the release PR.** From `main`, run the previous tagged contract’s corpus against the candidate and record the fixture totals, compatibility changes, and version decision. Distinguish a changed compiler result from a failed test harness run. Set the Python version in `src/pyproject.toml` and `src/uv.lock`. Put the user-facing highlights and upgrade notes in the PR.
2. **Check the merge and push the tags.** Verify required CI succeeded on the exact release merge. Validate annotated `contract/vX.Y.Z` and `python/vX.Y.Z` tags locally against the merge, record the release evidence in their annotations, and push them atomically. Pushing the Python tag is the maintainer’s publication decision. A contract tag on its own serves contract history.
3. **Build and verify the wheel.** The workflow checks out the tagged commit. It requires the expected Python tag, its paired contract tag on that commit, and passing merge CI. It builds one wheel and runs the existing installed-command smoke checks against that file on Linux and macOS. The installed `pf -v` must match the Python tag. Generate `SHA256SUMS.txt` from the file that passed.
4. **Publish and verify.** Create a draft on the existing `python/` tag, upload the checked files, verify the tag and asset names and digests, then promote the draft. Read back the published release and verify the download and checksum. Link the release, the merge, and the workflow run in the release record.

### Release notes

- Include highlights, upgrade implications, installation and checksum instructions, the matching `contract/` tag, and links to release validation. Use the release PR’s curated notes as the source for user-facing changes.
- Select the greatest lower published stable Python version for the changelog, across the full release list. For the first GitHub Release, link an explicit comparison with the previous stable Python tag, if available. The previous contract corpus used for versioning is a separate input.

### Failure and retry

- Run validation and packaging with read access. Give release write access to the publication job. Rehearsal runs build and verify the wheel with publication disabled.
- Serialize runs for the same Python tag. A transient upload failure can resume its draft. A rerun of an already-published release verifies the existing tag and assets. A mismatch stops the run for maintainer review. A published tag keeps its commit, and a defective release is corrected with a new version under the existing policy.

## Delivery breakdown

| Work | Depends on | Acceptance evidence |
| --- | --- | --- |
| **1. Release validation and packaging.** Extend `checks/releases.py` with strict validation for a publication, and adapt `checks/smoke.py` to accept the wheel produced by the workflow. Add tag and rehearsal entry points in `.github/workflows/release.yml`. | Existing CI and package | A rehearsal builds one wheel from the selected commit and installs those exact bytes from a clean environment on Linux and macOS. `pf -v` matches package metadata and the smoke example bundles successfully. Missing or mismatched tag, version, and merge CI cases stop publication. |
| **2. GitHub publication and notes.** Add draft upload and promotion, explicit notes base selection, checksums, and readback. | 1 | A rehearsal exercises the release inputs and produces the asset set. Publication tests cover first release notes, a failed upload, and a rerun of an existing release. A failed required check leaves the release unpublished. |
| **3. Runbook and first stable release.** Document the maintainer flow in the versioning guide and the wheel install path in Getting Started. Run a rehearsal from the planned release commit and cut the first authorized stable release after the workflow lands. | 2 | The GitHub Release page has the wheel, checksum, and linked contract tag. A fresh install from the downloaded wheel reports the tagged version and bundles the documented example. |
| **4. Public release candidates.** Extend the release workflow and version checks for candidate tags. | 3 | `python/vX.Y.Z-rc.N` publishes as a GitHub prerelease with normalized Python package version `X.Y.ZrcN`. The candidate records its corpus and compatibility evidence. The stable release retains its own merge, paired tags, and validation. |
| **5. Maintenance hotfixes.** Extend versioning rules and the runbook for a patch released from an older stable line. | 3 | A patch starts from the affected stable tag and passes that line’s corpus. Its notes use the previous patch on the same line, the newer stable remains Latest, and an applicable fix reaches `main` by PR. |

Steps 4 and 5 extend the same stable workflow. For candidates, define how the build points to candidate contract evidence before a stable contract tag exists. For maintenance patches, add an explicit policy for release commits on a maintenance branch and prove the tagged commit passed that branch’s required checks. Both need version-policy amendments before they publish.

## First-release proof

Rehearse the workflow using read-only packaging and verification. Record the rehearsal SHA, both platform smoke results, and the asset digests. Demonstrate that a bad tag pair or failed required check stops publication. For the first real release, download the published assets, verify the digest, install the wheel, and run the same smoke example. The release record links the reviewed previous-corpus result to the release PR and both tags.
