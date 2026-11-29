# Joined Scope Results

Product head: `4cb3999ae9aae413e60d8e59b0fedb0a60530ac9`; target before integration: `dd5a4817683f3f639d5dd4d9943218b1a4ed0b6f`. Contract admission: `f3d10cafb79ae9c6baf0b08232653ef7a5269c96`. The operator-approved policy permits explicitly selected unused and empty run profiles. Document-local relevance remains required.

## Source Identity

[Final inventory](ownership-final-source.json) pins all 5,091 files, every changed path against the published Component inventories, and all 685 original expected files with equal bytes. [Checked-source stability](ownership-checked-source-stability.json) records the frozen full-check inputs. After both checks, one missing article in a closure docstring was corrected; its exact hashes and executable-AST equality are in the final inventory. No executable code, test, fixture or expected bundle changed after the checks. Original failures and earlier snapshots remain historical observations.

## Full Checks

T-FULL: `PROSIFORM_BUILD=<task>/src/.venv/bin/pf PROSIFORM_CORPUS_WORKERS=8 make check` passes: 2,192 build tests, 1,470 harness tests, 897/897 corpus cases, lock, lint, formatting, typing, reachability, smoke, layout, tables, links, vocabulary, invocation, conformance, independence and release checks. [Actual log](pf-e02-make-check-ownership.log).

T-EVAL: `make eval-harness` passes 904 checks in 120.19 seconds on the same frozen implementation. This deterministic harness exercises the migrated active eval sources and updated caller; it performs no paid/native inference. [Actual log](pf-e02-eval-harness-ownership.log).

## Criterion Observations

| Criterion | Check IDs | Observing inputs and outputs |
| --- | --- | --- |
| AC2 | T-FULL; T-SHAPE | Metadata unit assertions and the `shape-*`, `default-run`, `stub-document-scope`, `stub-omitted-scope` source controls observe nested object validation, defaults, types, unknown and duplicate keys, ordered pairs and legacy-list refusal. Valid empty pairs publish; malformed forms refuse. All manifests and source hashes are indexed in the final inventory. |
| AC3 | T-FULL; T-EVAL; T-PRESERVE | [Maintained output preservation](maintained-output-preservation.json), the original [paired source/bundle results](../fit-checkpoint/paired-results.json), and final inventory retain initial source identities, four paired cases/seven actual bundle hashes and 685 established expected files. Lifecycle images were regenerated through the existing owner. Exact maintained-source additions and pre-change hashes remain in the parent inventories. |
| AC4 | T-FULL; T-MAP | Scope-family cases `codex-fixture`, `codex-production`, `claude-fixture`, `claude-production`, `pick-time-capture`, `key-relative-transport`, `explicit-value-fragment`, `fragment-only-value`, `trial-over-configuration`, `exact-configuration-over-whole-trial`, `exact-writer-over-whole-run`, `exact-writer-over-whole-trial`, `equal-configuration-contributions`, `transitive-composition-brief-grouping`, `deferred-workflow-boundary`, `fresh-deferred-profile`, `unused-run-profile`, `unused-once-across-bundle-set`, `empty-run-choice` and `empty-run-choice-beside-mapping` observe captured maps, specificity, provenance, dispatch, briefs, grouping, fresh deferred maps, unused and empty profile policy. [Captured layer records](captured-layer-records.json) retain equal contribution origins and distinct trial/configuration usage. |
| AC5 | T-FULL; T-REFUSAL; T-ENTRY-ROLE | Refusal-family conflict, missing-profile, ordinary local irrelevant-choice, cached/fresh off-entry and same-source controls observe refusal before publication. [Diagnostic/publication observations](diagnostic-and-publication-observations.json) retain actual codes, selecting/declaration origins and no output. [Same-source observations](same-entry-review/after.json) assert distinct selecting/declaration positions and no bundles for configuration/stub activation; valid document-local child produces two expected bundles. |
| AC9 | T-FULL; T-INERT; T-ENTRY-ROLE | Existing inclusion/mock trial controls plus `inactive-nested-run-choice`, `inactive-nested-run-choice-without-entry-tag`, `inactive-wrapper-workflow` and `matching-name-inactive-configuration` keep unselected nested declarations inert, including matching tags and group/layout paths. Explicit activation refuses on fresh, cached and same-source references. |

T-SHAPE, T-MAP, T-REFUSAL, T-INERT and T-ENTRY-ROLE are named observing subsets of T-FULL, not additional run counts. Current source manifests and their expected bundles are available at the immutable product head under [scope controls](https://github.com/m2ux/prosiform/tree/4cb3999ae9aae413e60d8e59b0fedb0a60530ac9/fixtures/run-substitution-scope) and [refusal controls](https://github.com/m2ux/prosiform/tree/4cb3999ae9aae413e60d8e59b0fedb0a60530ac9/fixtures/run-substitution-refusals); exact file hashes are in the final inventory. [Principal emitted specimens](emitted) retain actual bundle bytes beside the earlier source-bound method. The full corpus compares current output bytes against the immutable expected bundles.

## Independent Boundary Review

The coordinator's original [dispatch method](same-entry-review/original-method.py) and [ordinary cached-reference method](same-entry-review/original-ordinary-method.py) exposed a same-source child claiming production while consuming the fixture map. Original bad outputs remain under [original observation](same-entry-review/original-observation) and [ordinary observation](same-entry-review/independent-ordinary). Fixed reruns retain [dispatch](same-entry-review/independent-dispatch-fixed) and [ordinary](same-entry-review/independent-ordinary-fixed) diagnostics: status 2, `E_INVALID_USAGE`, `entry.md#child` selecting reference, distinct declaration location, no published bundles.

The production fix binds activation to the original entry reference and gives inherited child views an off-entry role. A genuine deferred compilation establishes its own entry/map. The required agent review must inspect both paths, the existing fresh-deferral controls, valid same-source document-local child, and atomic refusal controls. Review and merge remain pending; this report does not tick live criteria or complete the joined unit.

## Boundaries

No paid/native execution (W05) or broader guide/listing work (W04) is included. Earlier cache setup errors, mixed-source checks, malformed manifest schema failures, shim-output contamination and duplicate-parent parallel collector failure remain recorded with their original assertions. The duplicate parent fixture was retired in favor of its existing sibling witness; no serialization workaround was added.
