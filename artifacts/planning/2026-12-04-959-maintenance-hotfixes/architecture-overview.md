# Maintenance hotfix architecture

[Prosiform PR #959](https://github.com/m2ux/prosiform/pull/959) · 2026-12-04

## Review and evidence

- **Release PR.** The tag resolves to a merged `release/vX.Y.Z` PR from the repository. A maintenance merge targets `maintenance/vX.Y` for the tag's major and minor. The workflow reads that PR and the tagged commit when it checks the release. [PR binding](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/checks/release_publication.py#L174) · [Release workflow](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/.github/workflows/release.yml)
- **Maintenance baseline.** The gate selects the preceding stable version on the same line. It checks that the annotated tag is on the first-parent history, the fixture tree matches, and the merge inherits no newer stable line. [Baseline verification](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/checks/release_publication.py#L196)
- **Checks dispatch.** The latest Checks dispatch for the maintenance ref and exact merge must complete successfully. Its job attempt must contain the successful corpus-bearing step. The recorded dispatch is checked again when a draft resumes. [Checks evidence](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/checks/release_publication.py#L61) · [Receipt readback](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/checks/release_publication.py#L392)

### Baseline verification path

GitNexus resolves this path through the `Main → Gh` flow. The release check calls `maintenance_baseline`, which checks the remote tag object through `verify_refs` before using its corpus.

```mermaid
sequenceDiagram
    participant Gate as check_publication
    participant Base as maintenance_baseline
    participant Tag as verify_refs
    Gate->>Base: Verify the preceding stable tag and lineage
    Base->>Tag: Match local and remote annotated tags
    Tag-->>Base: Confirm the baseline tag object
    Base-->>Gate: Return the baseline after checking history and fixtures
```

Relative to `364ea1b7d063e7f31d6d69b5d2acc6d5d1787da6`, the index reports four changed files, 35 changed symbols and 12 affected processes.

## Package promotion

- **Published assets.** One manifest covers the wheel and Debian package. The publisher verifies the draft's asset digests and publishes with the same-line comparison, exact Checks receipt and immutable fixture link. The maintenance release preserves the newer stable Latest. [Publisher](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/checks/release_publication.py#L488)
- **Maintainer guide.** The procedure covers the older branch's release tooling, the exact merge check, paired tags and the forward-port record. [Versioning guide](https://github.com/m2ux/prosiform/blob/c16b3b947ef431085bdc460996ab0ae54718d653/docs/maintaining/versioning.md#L62)
