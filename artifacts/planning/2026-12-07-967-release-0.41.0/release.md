# Prosiform 0.41.0 release

Published as the latest stable release on 7 December 2026. The annotated `contract/v0.41.0` and `python/v0.41.0` tags both identify merge `004c835f7e753edf126cc83e419c6e52e6c6a6c9`. [Release](https://github.com/m2ux/prosiform/releases/tag/python/v0.41.0) · [Release PR](https://github.com/m2ux/prosiform/pull/967)

## Validation

All 995 current fixtures passed. The 0.40.2 corpus recorded 976 passes and 12 expected differences in preset listing, missing-choice diagnostics, and the empty-section warning. [Post-merge Checks](https://github.com/m2ux/prosiform/actions/runs/47908962808)

The release workflow passed Linux and macOS wheel smoke and Debian package installation, bundling and removal on Debian 13 and Ubuntu 26.04. An independent download matched both package hashes. The public wheel installed in an isolated environment, reported `pf 0.41.0 (prosiform-markdown)`, printed the direct-open guide instruction, and passed four focused preset discovery and same-agent bundle fixtures. [Publication workflow](https://github.com/m2ux/prosiform/actions/runs/47909896290)

## Verified downloads

| Package | SHA-256 |
| --- | --- |
| `prosiform-0.41.0-py3-none-any.whl` | `911a50a88b4f57335718864aa995ae3678ae519829e64dddf0ca77e56929c5ae` |
| `prosiform_0.41.0-1_all.deb` | `de9c077f7085c8a787651436cc65d17009e16acd6d06af1f7c75ab00797d50e5` |
