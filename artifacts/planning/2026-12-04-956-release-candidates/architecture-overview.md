# Release candidate architecture

[Prosiform PR #956](https://github.com/m2ux/prosiform/pull/956) · 2026-12-04

## Tag and package identity

The annotated `python/vX.Y.Z-rc.N` tag binds the source commit to wheel version `X.Y.ZrcN`. The Debian builder verifies that wheel and gives its archive the apt version `X.Y.Z~rc.N-1`. Release Python builds and smoke-tests the wheel and Debian package with one checksum manifest. [Tag mapping](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/checks/releases.py#L38) · [Debian version mapping](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/checks/debian_package.py#L34) · [Release Python workflow](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/.github/workflows/release.yml)

## Publication and retry

The publisher matches the latest Checks dispatch for the exact candidate branch and commit, then verifies the successful corpus-bearing step in that run attempt. The release notes retain the Checks receipt, a link to the fixtures at the candidate commit and the annotated tag message. A retry revalidates the receipt. Promotion verifies the saved package digests, sets the prerelease flag and preserves stable Latest. [Checks dispatch gate](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/checks/release_publication.py#L61) · [Release notes](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/checks/release_publication.py#L240) · [Publisher](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/checks/release_publication.py#L399)

### Checks verification path

GitNexus resolves the calls from `publish` to `checked_run` and from `checked_run` to `require_candidate_corpus`. The integration diff spans eight files, 48 changed symbols and nine affected processes relative to `492bbe24b2c6481eaeb23406546f2bb8a61f5ecf`.

```mermaid
sequenceDiagram
    participant Publisher as publish
    participant Checks as checked_run
    participant Corpus as require_candidate_corpus
    Publisher->>Checks: Verify candidate commit and Checks receipt
    Checks->>Corpus: Verify Checks job and corpus step for the run attempt
    Corpus-->>Checks: Confirm successful step on the candidate commit
    Checks-->>Publisher: Return verified Checks run
```

## Maintainer procedure

The runbook covers the candidate branch, Checks dispatch, annotated tag and asset verification. The final release follows the reviewed stable PR and paired tags. [Versioning guide](https://github.com/m2ux/prosiform/blob/634a81b05d76ed3fe1d2093c930051ca88f09191/docs/maintaining/versioning.md#L52)
