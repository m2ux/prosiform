# Prosiform 0.44.0 release

Published as the latest stable release on 9 December 2026. Both annotated tags, `contract/v0.44.0` and `python/v0.44.0`, identify merge `a61c115222adcf053927f8fb3ac11355efec0228`. [Release](https://github.com/m2ux/prosiform/releases/tag/python/v0.44.0) · [Release PR](https://github.com/m2ux/prosiform/pull/987) · [Retire the parallel mark](https://github.com/m2ux/prosiform/pull/977) · [Dispatch hand-over](https://github.com/m2ux/prosiform/pull/982) · [Fork-dispatch eval](https://github.com/m2ux/prosiform/pull/981)

## Validation

All 992 current fixtures passed. The 0.43.0 corpus recorded 450 passes and 572 expected differences: 514 in bundle text from the run-pf line, 33 in streams (19 ledgers following that line, and the guide dropping `⫽` and gaining the hand-over line), and 25 exit statuses where a `⫽` set is now refused. `make releases` held both tags to the build on the tagged merge. [Post-merge Checks](https://github.com/m2ux/prosiform/actions/runs/48330054918)

The tagged workflow passed wheel smoke tests on Linux and macOS and Debian package smoke tests on Debian 13 and Ubuntu 26.04, then published. Both public downloads match the published `SHA256SUMS.txt`. The Debian package was installed locally with apt, and `pf -v` reports `pf 0.44.0 (prosiform-markdown)`. [Package rehearsal](https://github.com/m2ux/prosiform/actions/runs/48329172403) · [Publication workflow](https://github.com/m2ux/prosiform/actions/runs/48330785210)

## Verified downloads

| File | SHA-256 |
| --- | --- |
| `prosiform-0.44.0-py3-none-any.whl` | `622579b85bd0fcce1cd0643ee74e121cea5cd4876ccddcca362c40bfa65b6366` |
| `prosiform_0.44.0-1_all.deb` | `fb25fb2e543facead86c0e3a3288dccc4dda8eb90b23c636e3147dd5a9a81dbc` |
| `SHA256SUMS.txt` | `6759041faf1a2b5d2374c3f11b5fd74f0a0833dcf46980d17ce88c005e2b03dc` |
