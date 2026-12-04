# Release design

## Scope

MarkSpec turns a tag into a GitHub Release through validation, artifact builds, checksums, and draft promotion. Its runbook covers stable releases, release candidates, and hotfixes. Prosiform can use the same sequence with one Python wheel and keep its corpus-based version decision. [MarkSpec runbook and workflow](README.md#links)

The distribution channel is GitHub Releases. Start with one Python wheel tested on the documented Linux and macOS platforms. The [initiative](initiative-body.md) carries the delivery breakdown for stable releases, public candidates, and maintenance hotfixes.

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

- Run validation and packaging with read access. Give release write access to the tag-triggered publication job. Pull request runs for workflow changes and manual rehearsals build and verify the wheel with publication disabled.
- Serialize runs for the same Python tag. A transient upload failure can resume its draft. A rerun of an already-published release verifies the existing tag and assets. A mismatch stops the run for maintainer review. A published tag keeps its commit, and a defective release is corrected with a new version under the existing policy.

## Preview and maintenance releases

- A candidate tag `python/vX.Y.Z-rc.N` maps to Python package version `X.Y.ZrcN`. The release identifies the candidate commit’s corpus evidence and uses GitHub’s prerelease flag. The stable release is cut using its own merge and paired tags.
- A maintenance patch begins at the affected stable tag. The patch merge passes the affected line’s corpus. The notes compare against the preceding release on that line. The public release keeps Latest on the newer stable line and records an applicable forward-port to `main`.
- A tag-triggered workflow runs the definition available at the tagged revision. If the maintenance base predates required release machinery, include the minimum release tooling changes in the reviewed patch branch and verify the final tag’s exact SHA.
- Candidate and maintenance rehearsals exercise the respective gate, build, and publication payload with a controlled release endpoint. This covers the mode-specific changes without requiring an artificial public preview or hotfix.

## First-release proof

Rehearse the workflow using read-only packaging and verification. Record the rehearsal SHA, both platform smoke results, and the asset digests. Demonstrate that a bad tag pair or failed required check stops publication. For the first real release, download the published assets, verify the digest, install the wheel, and run the same smoke example. The release record links the reviewed previous-corpus result to the release PR and both tags.
