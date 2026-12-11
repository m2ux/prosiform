# Prosiform 0.46.0 release

Published as the latest stable release on 11 December 2026. The annotated tags `contract/v0.46.0` and `python/v0.46.0` both point to release merge `9daaccdabb99b7c8d488d5a1657b08efdf517625`. This release ships grouped preset imports and links to Prosiform Studio from the README. [Release](https://github.com/m2ux/prosiform/releases/tag/python/v0.46.0) · [Release PR](https://github.com/m2ux/prosiform/pull/1000) · [Grouped imports](https://github.com/m2ux/prosiform/pull/998) · [Studio link](https://github.com/m2ux/prosiform/pull/999)

## Validation

All 1,003 current fixtures passed. The v0.45.0 corpus passed all 993 fixtures against its own tagged build. It passed 951 against the v0.46.0 build, with 42 expected failures. Those fixtures are exactly the ones using the retired import syntax, which confirms the pre-1.0 minor bump. The local `make check` passed, and `make releases` validated both tags on the release merge. [Post-merge Checks](https://github.com/m2ux/prosiform/actions/runs/48784691773)

The release PR and the tagged workflow both tested the wheel on Linux and macOS and the Debian package on Debian 13 and Ubuntu 26.04. The published notes identify the contract tag and exact release merge. Both independently downloaded packages match the published `SHA256SUMS.txt`. [Package rehearsal](https://github.com/m2ux/prosiform/actions/runs/48783803605) · [Publication workflow](https://github.com/m2ux/prosiform/actions/runs/48785241617)

## Verified downloads

| File | SHA-256 |
| --- | --- |
| `prosiform-0.46.0-py3-none-any.whl` | `b3665f264780d007547603b80958eb771f00f3f49a05b1a4eb73d54e81d7f6a1` |
| `prosiform_0.46.0-1_all.deb` | `5597ab6c9f291bb3b0d13b969b8f8ababcac06a79263fc84073727887b5130b8` |
| `SHA256SUMS.txt` | `c42c140a7be0bdf3a51726ce89f19b5547db6d6c6f22f3705e0831592764e052` |
