# E01 Retrospective Review

Review merged E01 #870 / PR #896 against its ten task rows, thirteen acceptance criteria and approved choice-group contract. Apply confirmed surviving defects on E02 branch i20/e02/main / PR #901. Preserve E01 completion and its original evidence.

## Source Boundaries

- E01 before: cbcfd090ae48b4df6e62edd5913aada151c1cd2a
- E01 delivered: 2e49afdf359f0aad9419bb1d47352f9eaf60f3f9; merged as dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f
- E02 review start: 770bea2b35360f69200f1a40e3eb6e433c63b93f
- Plan: ../../2026-11-26-prosiform-preset-architecture/choice-groups-contract.md and choice-groups-matrix.md; live issue #870 task and acceptance inventory

## Review

Read the complete behavioral changeset and connected callers: metadata and name validation, local resolution and precedence, dispatch/deferral/brief selection, preset listing, evaluation entry reconstruction, native child transport and observation projection. Cross-check plan claims against delivered tests and source-bound evidence. Reproduce suspected failures on the historical and current source, accounting for E02 scoped-substitution grammar.

## Verification

Add focused regression fixtures or harness tests for confirmed defects, show failure before repair and success afterward, and run required checks appropriate to changed paths. Preserve prior failed attempts and distinguish fresh compiler checks from native execution. Publish review scope, findings, repair identities and verification limits. If no surviving defect is found, record that result without speculative edits.

## Confirmed E02 Repair Scope

**Component:** main:src/prosiform/cli.py, main:evals/diagram-following/test_score.py, main:fixtures/run-substitution-scope/picked-run-whole-key-shadows-local-choice/, main:fixtures/run-substitution-scope/picked-run-exact-key-shadows-local-choice/, main:fixtures/run-substitution-refusals/picked-run-profile-shadowed-request/, main:fixtures/run-substitution-refusals/picked-run-profile-selector-before-invalid-pick/

Fixed and picked references to the same run profile must compute the same local relevance. Bind a prospective valid choice in each run-affecting group through the existing local-choice resolver before computing the entry map. Full selector, pick and cardinality validation remains at its existing boundary. Each group is projected independently so an unrelated missing group cannot hide a valid run-map contribution. Invalid candidates supply no binding. Deferred references and inherited child maps keep their scope.

The original E01 exact-local-choice/trial-whole-key and trial-conflict/unknown-selector defects reproduce historically and already pass on E02 through commits 4f41e2bd and 770bea2b. Preserve their original repair records. The new defect belongs to the E01 selection path as extended by E02 run-scoped profiles; no historical E01 profile support is claimed.

The [component inventory](component-inventory.txt) and [committed file hashes](repair-files.json) identify every repaired product path.
