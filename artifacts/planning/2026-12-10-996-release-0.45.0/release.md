# Prosiform 0.45.0 release

Published as the latest stable release on 10 December 2026. Both annotated tags, `contract/v0.45.0` and `python/v0.45.0`, identify merge `1c6c6f5ea37318e16a2fa5d5ff06e6c1f71e571b`. [Release](https://github.com/m2ux/prosiform/releases/tag/python/v0.45.0) · [Release PR](https://github.com/m2ux/prosiform/pull/996) · [Region index and one ledger parse](https://github.com/m2ux/prosiform/pull/990) · [Runner command depth](https://github.com/m2ux/prosiform/pull/991) · [Hand-over without a trace rule](https://github.com/m2ux/prosiform/pull/992) · [Shared traversal](https://github.com/m2ux/prosiform/pull/993)

## Validation

All 993 current fixtures passed, and all 992 fixtures of the 0.44.0 corpus passed against this build. The one fixture added makes this a minor release. `make releases` held both tags to the build on the tagged merge. [Post-merge Checks](https://github.com/m2ux/prosiform/actions/runs/48591223771)

The pull request run rehearsed the wheel on Linux and macOS and the Debian package on Debian 13 and Ubuntu 26.04, and the tagged workflow published. The published notes name the contract tag and the merge commit. Both public downloads match the published `SHA256SUMS.txt`. [Package rehearsal](https://github.com/m2ux/prosiform/actions/runs/48589089498) · [Publication workflow](https://github.com/m2ux/prosiform/actions/runs/48591914547)

## Verified downloads

| File | SHA-256 |
| --- | --- |
| `prosiform-0.45.0-py3-none-any.whl` | `67ef5e858c32a57b7a260e943aaf088ac25fa40058103285a2ca7fdff7832add` |
| `prosiform_0.45.0-1_all.deb` | `11d0d22fa7fe11a0c7319facfe1494708b0a1a31909576e11c96da6e748b8efe` |
| `SHA256SUMS.txt` | `be579700225286f44f11a9463772f860e38b797700df7758792d4d9514282bd2` |
