# Prosiform 0.43.0 release

Published as the latest stable release on 8 December 2026. Both annotated tags, `contract/v0.43.0` and `python/v0.43.0`, identify merge `d97fa82edbdd0b76350e1a9bf17953d679740dc3`. [Release](https://github.com/m2ux/prosiform/releases/tag/python/v0.43.0) · [Release PR](https://github.com/m2ux/prosiform/pull/975) · [Hotfix PR](https://github.com/m2ux/prosiform/pull/974)

## Validation

All 1,022 current fixtures passed. The 0.42.0 corpus recorded 1,019 passes and three expected differences for a command link, a shortcut reference, and a composition mark inside inline backticks. The release merge carries the rehearsed build, corpus, and workflow. [Post-merge Checks](https://github.com/m2ux/prosiform/actions/runs/48099960906)

The tagged workflow passed wheel smoke tests on Linux and macOS and Debian package installation, bundling, and removal on Debian 13 and Ubuntu 26.04. Both public downloads and the checksum manifest match the tested workflow artifact byte for byte. The manifest also matches the published asset's SHA-256 digest. [Package rehearsal](https://github.com/m2ux/prosiform/actions/runs/48076269454) · [Publication workflow](https://github.com/m2ux/prosiform/actions/runs/48100576899)

## Verified downloads

| File | SHA-256 |
| --- | --- |
| `prosiform-0.43.0-py3-none-any.whl` | `9111dd3aab7634e646798dbb0a9dc8ac9c22f4d42f9fb6cf60366e336768cdee` |
| `prosiform_0.43.0-1_all.deb` | `cc9c287c58351555df6f462a0cb6496ba8d1d888528cdecccdc3c7654eee2c53` |
| `SHA256SUMS.txt` | `e8ddb4a041f346e05cfedb746cc2c936058cb197af2a17f4e2b74690056d130a` |
