# Prosiform 0.47.0

- [Release PR #1013](https://github.com/m2ux/prosiform/pull/1013)
- [Source merge](https://github.com/m2ux/prosiform/commit/f3df36b63e9fa07f889291181790d5b1b5e2c481)
- [Contract tag](https://github.com/m2ux/prosiform/tree/contract/v0.47.0)
- [Python release](https://github.com/m2ux/prosiform/releases/tag/python/v0.47.0)

## Compatibility and checks

The tagged 0.46.0 build passed all 1,003 previous fixtures. The 0.47.0 candidate passed 930 of the same fixtures. Forty-six fixtures migrated from the former import syntax, six former role refusals gave way to supported composition, and 21 ledgers gained the import-steps budget. All 1,004 current fixtures passed, along with 2,481 product tests and 1,689 check harness tests.

The [release rehearsal](https://github.com/m2ux/prosiform/actions/runs/48996407691) passed the Linux and macOS wheel checks and the Debian package checks on Debian 13 and Ubuntu 26.04. The [merge commit Checks](https://github.com/m2ux/prosiform/actions/runs/48996849886) covered the source carrying both release tags.

## Publication

The [tag-triggered release workflow](https://github.com/m2ux/prosiform/actions/runs/48997228334) passed the package build, four smoke tests and publication. GitHub lists 0.47.0 as the latest stable release, and the published notes name the source merge and contract tag.

Both published packages matched SHA256SUMS.txt and the corresponding artifacts from the tag-triggered workflow. The published wheel installed in a clean virtual environment, reported 0.47.0 with the prosiform-markdown profile, and explained the nested preset fixture. The Debian package identifies itself as prosiform 0.47.0-1 with architecture all.

| Asset | SHA-256 |
| --- | --- |
| prosiform-0.47.0-py3-none-any.whl | c12fcf9020e30f44a064eb495b8c124c1510cb5aa3a49d12ae9b9b60ffe9f33a |
| prosiform_0.47.0-1_all.deb | 6e320ba604439571a8810644ca5f3bd3c442cc418548fc185ee25fe5a8b317a2 |
| SHA256SUMS.txt | 0d837e03a824c185f176a80d8f6de91645130963c04c54c078ebcf0b8ef6ad51 |
