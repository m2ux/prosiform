# W01 Validation

The W01 candidate is [b08e47455](https://github.com/m2ux/prosiform/commit/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334) against Prosiform 0.46.0 [9daaccdab](https://github.com/m2ux/prosiform/commit/9daaccdabb99b7c8d488d5a1657b08efdf517625). The maintainer confirmed that repository issue auto-close is disabled for this delivery. I22 occupies priority 1 on Board 18.

## Selector Controls

AC1 is observed by the [nested wildcard corpus specimen](https://github.com/m2ux/prosiform/tree/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334/fixtures/imports/a-wildcard-import-expands-in-declaration-order) and the [preset import checks](https://github.com/m2ux/prosiform/blob/b08e47455dc11cbcad66dfb35b9b3e6e6aac4334/src/tests/test_preset_imports.py). Matching follows selector order, then YAML declaration order. In the generated 1,024-declaration nested diamond, wildcard and exact controls agree in builds and listings. Each reached YAML source is captured once and each concrete declaration is flattened once for each traversal.

## Selector Refusals

The focused import checks observe AC2 in build and listing paths. They cover a missing match, overlap with both selector locations, ambiguity with both declaration locations, a reserved wildcard character in a YAML preset name, E00's settings-only eligibility, and same-file and cross-file cycles.

## Import Work Budget

The focused import and limit checks observe AC5. They cover indexed exact and wildcard matching, a shared catalog with cached matches and charged concrete edges, charges for coalesced origins and provenance, and the first step over the limit at the active selector. Refusal preserves existing publication. The ledger records the default and an explicit override. The long acyclic control uses a sufficient import budget and reaches 2,000 same-file edges without recursion.

## Repository Checks

The full committed-candidate check and exact prior corpus run are tracked in the pull request.
