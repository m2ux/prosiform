# Prosiform 0.39.0 Release Validation

Release head 8cb6208996286f23b1857ebcaf5e15e04b51979c is compared with main c772dadbf209e118f7657b78b3c4fb9867b44cb0. The complete release diff changes README.md, src/pyproject.toml and src/uv.lock in one commit, "Declare Python build version 0.39.0". Package and lock declare 0.39.0; the README's substitution-metadata note names 0.39.0. All 25 compiler modules match main byte-for-byte ([source identity](source-identity.json)).

## Current Checks

make check at the release head, with PROSIFORM_BUILD naming "uv run --project <release worktree>/src --frozen pf", exits 0 ([log](required-checks.log)).

- 2,318 compiler tests, 1,549 harness tests and all 943 corpus fixtures pass.
- Lock, lint, format, types, reachability, installed-wheel smoke (pf 0.39.0 (prosiform-markdown)), layout, tables, vocabulary, invocation, conformance and independence checks pass.
- The releases check reports no release tag naming the head; it runs again on the merge with both annotated tags present before publication.
- All 906 deterministic evaluation tests pass in 127.77 seconds; no model context starts ([log](evaluation.log)).
- Online references resolve across 467 documents ([log](links.log)).

## Compatibility

The published contract/v0.38.0 corpus has 914 fixtures. Run from a worktree of that tag against the release build, all 914 pass and none fail ([log](previous-corpus.log)). The current corpus adds the I20:E03 ledger fixtures, 943 in all. Every previous fixture passing with fixtures added is a minor change; the user selected 0.39.0, which that evidence gives ([version decision](version-decision.md)).

## Delivered Work

Main merges one pull request since the 0.38.0 release merge: [#905](https://github.com/m2ux/prosiform/pull/905), epic I20:E03 Build Ledger — --ledger, the check-mode ledger on standard output, pf --verify FOLDER, the ledger schema and its fixtures.

## Publication Boundary

The user merges the release pull request. Annotated contract/v0.39.0 and python/v0.39.0 then name that merge on main; make releases on the merge confirms the reported version and tag agreement before the tags are pushed. The exact Python tag is then installed and its VCS commit and installed compiler modules verified. Drafted tag messages: [contract](contract-tag-message.txt), [python](python-tag-message.txt).
