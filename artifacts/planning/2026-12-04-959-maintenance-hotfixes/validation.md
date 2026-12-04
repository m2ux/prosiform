# Integration validation

[PR #959](https://github.com/m2ux/prosiform/pull/959) head `c16b3b947ef431085bdc460996ab0ae54718d653` targets `main` at `364ea1b7d063e7f31d6d69b5d2acc6d5d1787da6`. The integration code and guide match the reviewed task trees.

| Criterion | Evidence |
| --- | --- |
| AC1 | The local 0.39.1 patch merge used the annotated 0.39.0 base and preserved its fixture tree. All 943 fixtures passed, both annotated tags verified, and both packages installed. Tests refuse a mismatched PR, baseline, ancestry, dispatch, or corpus step. |
| AC2 | The controlled release notes compared 0.39.1 with 0.39.0. The gate verified the annotated comparison tag and preserved that choice through promotion. |
| AC3 | Controlled promotion published the checked assets with `make_latest: false`. A retry verified the result without another promotion. The live Latest release reported 0.40.2. |
| AC4 | The guide walkthrough matched branch preparation, the exact-merge dispatch, tag validation, package checks and the simulated forward-port reference. Documentation checks passed, including links across 487 documents. |

[Older-line gate and package rehearsal](../2026-12-04-939-i21-e05-w01-validate-and-publish-an/validation.md) · [Maintainer guide walkthrough](../2026-12-04-939-i21-e05-w02-document-the-hotfix-cut/validation.md) · [Stable release](https://github.com/m2ux/prosiform/releases/tag/python/v0.40.2)

## Hosted integration

Full integration Checks passed on the exact reviewed head. The read-only release run built both stable packages and passed Linux and macOS wheel installation and the Debian 13 and Ubuntu 26.04 apt jobs. Both independently downloaded packages matched the run's manifest.

| Package | SHA-256 |
| --- | --- |
| `prosiform-0.40.2-py3-none-any.whl` | `ec3ead58a620a414f0e9958afa04d80f1f7f78d36ceaf341b5841f45b24e0dcd` |
| `prosiform_0.40.2-1_all.deb` | `81adff383531c147a0550b31b9cb87ccd0232debe8cc2852ce1b5adf65a32fc6` |

[Full integration Checks](https://github.com/m2ux/prosiform/actions/runs/47395763819) · [Integration package rehearsal](https://github.com/m2ux/prosiform/actions/runs/47395763848)
