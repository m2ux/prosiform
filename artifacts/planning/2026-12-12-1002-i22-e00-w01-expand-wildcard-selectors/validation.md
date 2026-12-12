# W01 Validation

The W01 candidate is [b08e47455](https://github.com/m2ux/prosiform/commit/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334) against Prosiform 0.46.0 [9daaccdab](https://github.com/m2ux/prosiform/commit/9daaccdabb99b7c8d488d5a1657b08efdf517625). The maintainer confirmed that repository issue auto-close is disabled for this delivery. I22 occupies priority 1 on Board 18.

## Selector Controls

AC1 is observed by the [nested wildcard corpus specimen](https://github.com/m2ux/prosiform/tree/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334/fixtures/imports/a-wildcard-import-expands-in-declaration-order) and the [preset import checks](https://github.com/m2ux/prosiform/blob/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334/src/tests/test_preset_imports.py). Matching follows selector order, then YAML declaration order. In the generated 1,024-declaration nested diamond, wildcard and exact controls agree in builds and listings. Each reached YAML source is captured once and each concrete declaration is flattened once for each traversal.

## Selector Refusals

The focused import checks observe AC2 in build and listing paths. They cover a missing match, overlap with both selector locations, ambiguity with both declaration locations, a reserved wildcard character in a YAML preset name, E00's settings-only eligibility, and same-file and cross-file cycles.

## Import Work Budget

The focused import and limit checks observe AC5. They cover indexed exact and wildcard matching, a shared catalog with cached matches and charged concrete edges, charges for coalesced origins and provenance, and the first step over the limit at the active selector. Refusal preserves existing publication. The ledger records the default and an explicit override. The long acyclic control uses a sufficient import budget and reaches 2,000 same-file edges without recursion.

## Repository Checks

The committed candidate passed make check. It ran 2,398 build tests, 1,689 check-harness tests and 1,004 corpus fixtures, plus the locked dependency check, Ruff, mypy, reachability, installed-wheel smoke, layout, command tables, links, vocabulary, prose, invocation, conformance, independence and release-tag checks.

The frozen 0.46.0 corpus passed all 1,003 fixtures with its own build. When run with the committed W01 candidate, 982 pass with the preceding expectations. The other 21 ledgers each differ only by the invocation.budgets.import-steps field with value 65536. Each corresponding fixture update adds one line. The current corpus verifies the new ledgers and their digests.

[GitHub Checks for the same head](https://github.com/m2ux/prosiform/actions/runs/48963973654) supplies remote run evidence.

An independent publication check compiled a bundle with its ledger and digest, then repeated the build with an import budget of one. The command exited 1 with a located E_RESOURCE_LIMIT and preserved the existing files byte for byte.
