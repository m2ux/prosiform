# Maintenance gate validation

## Older-line rehearsal

The scratch `maintenance/v0.39` branch started at the annotated `python/v0.39.0` and `contract/v0.39.0` tags. The reviewed-merge specimen `851fc4368cd845f493dac20cc0948e2f63a66ca5` carries the paired `0.39.1` tags. Its diff contains the version declaration, release tooling and installation documentation. The product source and the `fixtures/` tree match the baseline. The historical wheel smoke checker accepts the downloaded wheel and verifies its own line's bundle layout.

The tag gate accepted both annotated tags and all 943 fixtures passed. The wheel smoke installed the archive outside the checkout and verified the installed version, fresh bundles and packaged glossary. The Debian archive reported apt version `0.39.1-1` and installed, bundled and removed cleanly on Debian 13 and Ubuntu 26.04. Both package digests match the shared manifest.

The older branch also passed its full `make check` with the final publisher and the formatted wheel adapter. The branch kept its own corpus and packaged behavior checks.

| Package | SHA-256 |
| --- | --- |
| `prosiform-0.39.1-py3-none-any.whl` | `53f1674e7a2f86530aa5f2fd619f2dfe3a71852dc620c458db56181671f9d68e` |
| `prosiform_0.39.1-1_all.deb` | `5ea67ca02e4c5ac19ab9b76bb8fced02fc1b1c37dc9f7df63282ce27777e8de7` |

## Gate and publication

A controlled GitHub endpoint supplied the maintenance PR and exact dispatch receipt while the production publisher read the real annotated tags, first-parent history, fixtures tree and package files from the rehearsal. The release notes compared with `python/v0.39.0` and linked the exact maintenance corpus, dispatch and PR. The simulated promotion recorded `make_latest: false`. A rerun verified the existing release and made no additional promotion. GitHub's live Latest endpoint reported `python/v0.40.2`. [Stable release](https://github.com/m2ux/prosiform/releases/tag/python/v0.40.2)

All 72 focused tests passed. The tests refuse the wrong line, a missing baseline, a moved tag, a later line in ancestry, a changed corpus tree, a mismatched dispatch, a skipped corpus step and a failed rerun. Repository lint, formatting and type checks passed. The live read-only PR query and Checks gate resolved the existing stable merge. [Existing release PR](https://github.com/m2ux/prosiform/pull/954) · [Exact Checks](https://github.com/m2ux/prosiform/actions/runs/47380599693) · [GitHub pull-request API](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests)

## Hosted package rehearsal

All four hosted smoke jobs passed. An independent download of the stable 0.40.2 build verified the wheel and Debian package against the shared manifest. [Release rehearsal](https://github.com/m2ux/prosiform/actions/runs/47394027407)
