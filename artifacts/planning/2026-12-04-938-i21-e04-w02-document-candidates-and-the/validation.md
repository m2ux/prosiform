# Release candidate guide validation

The [guide change](https://github.com/m2ux/prosiform/pull/957) adds the release candidate procedure beside the stable cut.

## Candidate walkthrough

The documented candidate ref and Checks dispatch match the source branch, commit and successful attempt required by the publication gate. The isolated `python/v0.40.3-rc.1` rehearsal produced a wheel reporting `0.40.3rc1` and a Debian package with apt version `0.40.3~rc.1-1`. Both files passed the shared checksum check, and apt orders the candidate before `0.40.3-1`.

The controlled publisher promoted the candidate with a prerelease flag, source-pinned fixtures and its Checks receipt. It kept the stable release Latest and chose the greatest lower stable comparison tag. The guide sends the final build through the separate reviewed release PR and paired tags. [Candidate rehearsal](../2026-12-04-938-i21-e04-w01-publish-verified-prerelease-packages/validation.md)

## Documentation checks

Layout, tables, vocabulary, prose, invocation and `git diff --check` passed. The online link check resolved every reference across 487 documents. The 59 focused tag, package and publication tests passed on the guide checkout.
