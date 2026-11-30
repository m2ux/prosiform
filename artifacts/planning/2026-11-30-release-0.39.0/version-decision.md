# Release Number

The user selects 0.39.0. No tag or release branch on origin carries 0.39.0; the latest published paired tags are contract/v0.38.0 and python/v0.38.0 on main merge 0b3747946077cedfa195f2af6207c388122985bb.

## Evidence

- **Previous corpus.** The contract/v0.38.0 corpus, run from a worktree of that tag with `PROSIFORM_BUILD` naming the release build, passes 914 of 914 fixtures with no failure ([previous-corpus.log](previous-corpus.log)).
- **Added fixtures.** Main c772dadbf209e118f7657b78b3c4fb9867b44cb0 adds 327 fixture files for the I20:E03 build ledger (`--ledger`, check-mode ledger, `--verify`) and extends `fixtures/manifest.schema.json` with the ledger expectation.

## Decision

Every previous fixture passing and fixtures added is a minor change under [What the numbers mean](https://github.com/m2ux/prosiform/blob/c772dadbf209e118f7657b78b3c4fb9867b44cb0/docs/versioning.md#what-the-numbers-mean). Below 1.0.0 that moves the minor, so the evidence gives 0.39.0, the version the user selected.
